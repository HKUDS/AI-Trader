"""Audit P0, compare every Lean trace and the complete counterexample sets with exact rational arithmetic."""
from fractions import Fraction as F
from pathlib import Path
import json,math
from .store import Store,PROJECT,write_json,now
from .verification_helpers import Runner
from .verify_investment_chain import public_theorems
from .generate_thesis import generate,sha,CORE,PROTOCOL,read_case
from .thesis_search import STAGES,point,order
from .argument_graphs import build_graph

def truth(s):
    if s not in ('true','false'):raise ValueError(s)
    return s=='true'

def verify_trace(log,docs,grids):
    lookups={};seen={};flips={};index_sets={}
    for d in docs:
        slug=d['slug'];spec=d['spec']
        lookups[slug]={tuple(point(spec,i).values()):i for i in grids[slug]}
        seen[slug]=set();flips[slug]=set()
    for line in log.splitlines():
        if not line.startswith(('CASE|','FLIP|')):continue
        kind,slug,coords,*rest=line.split('|')
        index=lookups[slug][tuple(map(F,coords.split(',')))]
        row=grids[slug][index]
        dest=seen[slug] if kind=='CASE' else flips[slug]
        if index in dest:raise ValueError('Duplicate grid point')
        dest.add(index)
        if kind=='FLIP':continue
        vals,valid,passed,premise,changed,barrier,meets=rest
        if not truth(valid):raise ValueError('Invalid domain point '+line)
        exact=[F(v) for v in vals.split(',')]
        if exact!=[row[k] for k in STAGES] or F(barrier)!=row['reportHurdle']:
            raise ValueError('Stage mismatch '+line)
        if [truth(passed),truth(premise),truth(meets),int(changed)]!=[row['pass'],row['premise'],row['meetsReport'],order(index)[0]]:
            raise ValueError('Classification mismatch '+line)
    for slug,rows in grids.items():
        if set(rows)!=seen[slug]:raise ValueError('Grid incomplete '+slug)
        base=rows[(0,)*6]['pass']
        expected={i for i,row in rows.items() if row['premise'] and row['pass']!=base}
        if flips[slug]!=expected:raise ValueError('Counterexample set mismatch '+slug)
        index_sets[slug]=len(flips[slug])
    return index_sets

def numerical_check(s,docs,grids):
    import numpy as np
    import numpy_financial as nf
    if (np.__version__,nf.__version__)!=('2.3.5','1.0.0'):raise ValueError('Reference version mismatch')
    checks={}
    for d in docs:
        slug=d['slug'];spec=d['spec'];_,x,_=read_case(s,slug,spec)
        samples=list(grids[slug].items())
        if spec['method']=='DCF':
            w=float(x['wacc'])/100
            cf=[];terminal=[]
            for index,row in samples:
                k=point(spec,index);g=float(k.get('g',x.get('growth',0)/100))
                flow=float(row['fcf']);shield=float(x.get('charge',0)*k.get('tax',0))
                roll=float(k.get('roll',1))
                cf.append(flow*roll)
                terminal.append((flow-shield)*roll*float(k['tail'])*(1+g)/(w-g))
            estimates=-nf.pv(w,1,0,np.array(cf)+np.array(terminal))
            ref=[float(row['target']) for _,row in samples]
            metric='single-period PV of explicit cash plus terminal amount'
        else:
            price=float(x['price'] if slug=='dbs-nov' else x['quote'])
            div=float(x.get('dps',0))
            quotes=np.array([price]*len(samples))
            gross=np.array([float(row['target'])+div for _,row in samples])
            estimates=nf.rate(1,0,-quotes,gross)*100
            ref=[100*(z/price-1) for z in gross]
            if any(bool(z>10)!=row['pass'] for z,(_,row) in zip(estimates,samples,strict=True)):
                raise ValueError('Return hurdle mismatch')
            metric='12 month conditional total return in percent'
        if not np.isfinite(estimates).all() or not np.allclose(estimates,ref,atol=1e-8,rtol=1e-10):
            raise ValueError('Financial library comparison failed '+slug)
        checks[slug]={'metric':metric,'rows':len(ref),'max_absolute_error':float(np.max(np.abs(estimates-ref)))}
    return checks

def graph_checks(s,docs):
    results={}
    for d in docs:
        sid=d['source_id'];root=sid+':thesis:'
        index=json.loads((s.root/'interpretations'/sid/'index.json').read_text())
        g=build_graph(s,index);pos={node['id']:j for j,node in enumerate(g['nodes'])}
        inputs={g['nodes'][j]['id'] for j in g['closure_rows'][pos[root+'decision']]}
        required={root+k for k in ['delivered','sales','costChange','grossChange','pretaxChange','taxChange','net','target','hurdle']}
        if not required<=inputs:raise ValueError('Broken business chain')
        if (root+'fcf' in inputs)!=(d['spec']['method']=='DCF'):raise ValueError('Wrong cash branch')
        if {d['source_nodes'].get(k) for k in ('target','reportedTarget','oldTarget')} & inputs:
            raise ValueError('Target leaked into valuation')
        if d['slug']=='inventory' and d['source_nodes']['charge'] not in inputs:raise ValueError('Missing charge')
        results[d['slug']]={'source_target_used_for_forecast':False,'fcf_in_valuation':root+'fcf' in inputs,
                            'all_operating_stages':True,'declared_ancestors':len(inputs)}
    return results

def current(s,r):
    try:
        if not r or not r.get('success'):return False
        m,ds,grids=generate(s,True)
        return (r['manifest_sha256']==sha(s.root/'thesis_manifest.json') and
                all(sha(PROJECT/k)==v for k,v in r['core_hashes'].items()) and
                all(sha(s.root/f)==h for f,h in r['audit_files'].items()))
    except (KeyError,ValueError,TypeError,OSError,StopIteration,ZeroDivisionError):return False

def main():
    s=Store()
    try:
        m,docs,grids=generate(s,True)
        out=s.root/'verification';dest=out/'thesis_result.json'
        dest.unlink(missing_ok=True)
        runner=Runner(PROJECT,out,'thesis')
        runner.run(['lake','build','ReportModels.ThesisBatch'],'build')
        core=public_theorems(PROJECT/CORE,'ResearchCore.Thesis')
        names=list(core);case_counts={}
        for d in docs:
            ns=d['module'];case=public_theorems(PROJECT/d['file'],ns)
            for name in ['baseValid','conditions','profitTest','deliveryTest','thresholdIff','guardedThreshold',
                         'exactBoundary','reportIff','reportComparisonReverses','nearestReverses',
                         'jointReverses','ratingFlipIff','matchedReverses','sameSalesAndProfit','properSubsetsDoNotReverse','searchSpecification']:
                if ns+'.'+name not in case:raise ValueError('Missing theorem '+name)
            names.extend(case);case_counts[d['slug']]=len(case)
        proofs=runner.audit('ReportModels.ThesisBatch',names,out/'ThesisAudit.lean')
        _,log=runner.run(['lake','env','lean',str(out/'ThesisEval.lean')],'execution')
        counts=verify_trace(log,docs,grids)
        finance=numerical_check(s,docs,grids)
        scope=graph_checks(s,docs)
        files=[CORE,'ResearchCore/InvestmentChain.lean','ResearchCore/Finance.lean','ResearchCore/CompanyRevisions.lean',
               'research_pipeline/thesis_specs.py','research_pipeline/thesis_lean.py','research_pipeline/generate_thesis.py',
               'research_pipeline/thesis_search.py','research_pipeline/verify_thesis.py','research_pipeline/argument_graphs.py',
               'research_pipeline/verification_helpers.py','research_pipeline/verify_investment_chain.py']
        totals={k:sum(d['summary'][k] for d in docs) for k in ['total','premise_count','preserved_flips','joint_count','matched_count','report_flips']}
        tests=['thesis_execution.log','thesis_axioms.log','ThesisAudit.lean']
        result=dict(success=True,verified_at=now(),manifest_sha256=sha(s.root/'thesis_manifest.json'),
                    core_hashes={k:sha(PROJECT/k) for k in files},audit_files={'verification/'+f:sha(out/f) for f in tests},
                    proof_axioms=proofs,core_theorems=len(core),report_theorems=case_counts,totals=totals,
                    complete_grid_exact_match=True,exact_numeric_values=totals['total']*(len(STAGES)+1),
                    constrained_sets=counts,financial_primitives=finance,graph_checks=scope,
                    limits=['Finite stress grid only. No frequency is a probability.',
                            'Theorems are conditional on the stated accounting, calendar and valuation mappings.',
                            'The four Phillip mandates are unknown. Direction comparisons do not reproduce issuer ratings.'],
                    original_target_reproduced=False,independent_semantic_review='pending',heldout=False)
        write_json(dest,result)
        print(dict(theorems=len(proofs),core=len(core),reports=case_counts,totals=totals,exact=result['exact_numeric_values']))
    finally:s.close()
if __name__=='__main__':main()
