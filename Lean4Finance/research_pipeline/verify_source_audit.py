"""Verify all six source slices, certify Lean dependencies and cross-check witnesses by exact division."""
from fractions import Fraction as F
from collections import Counter
import json
from .source_audit import generate, CORE, BATCH, LEDGER, sha, NAMES
from .store import Store, PROJECT, now, write_json
from .verification_helpers import Runner, ALLOWED_AXIOMS
from .verify_investment_chain import public_theorems

RESULT='verification/source_audit_result.json'
MODULE='ReportModels.SourceAuditBatch'
FILES=[CORE,BATCH,'research_pipeline/source_audit.py','research_pipeline/verify_source_audit.py',
       'research_pipeline/verification_helpers.py','research_pipeline/verify_investment_chain.py',
       'research_pipeline/revision_readings.py','research_pipeline/investment_chain_reading.py',
       'lake-manifest.json','lakefile.toml','lean-toolchain']
LOGS=['source_audit_build.log','source_audit_axioms.log','SourceAuditAxioms.lean',
      'SourceAuditNegative.lean','source_audit_negative.log']

def require(test,label):
    if not test:raise ValueError('Source audit mismatch '+label)

def cross_check(doc):
    """Use extrema of y/x rather than extrema of x*k. Check each witness and repair separately."""
    counts=Counter()
    for d in doc['reports']:
        nums={k:F(v['value']) for k,v in d['claims'].items() if v.get('value') is not None}
        for n in d['nodes']:
            tag=d['slug']+'.'+n['id'];z=n['data'];kind=n['status'];key=n['id']
            if 'box' in z:
                a,b,c,da,db,dc=map(F,z['box']);how=z['identity']
                aa,bb,pp=[nums[k] for k in n['inputs']]
                expected={'margin':pp/100,'growth':1+pp/100,'discount':1-pp/100}[how]
                require((aa,bb,expected)==(a,b,c) and da==db==F(1,2) and dc==F(1,200 if how=='discount' else 2000),tag)
                low=(b-db)/(a+da); high=(b+db)/(a-da)
                ok=max(low,c-dc)<=min(high,c+dc)
                require(kind==('compatible' if ok else 'conflict'),tag)
                if ok:
                    x,y,k=map(F,z['witness'])
                    require(abs(x-a)<=da and abs(y-b)<=db and abs(k-c)<=dc and y/x==k,tag)
                else:
                    w=z['removed']
                    require(F(w['base'])*c==b and F(w['output'])/a==c and F(w['factor'])==F(z['restored'])==b/a,tag)
                    require(F(z['gap'])==max((low-c-dc)*(a+da),(c-dc-high)*(a-da))>0,tag)
                    counts['minimal_conflicts']+=1
                counts['boxes']+=1
            if kind=='open':
                for direction in ['yes','no']:
                    v=F(z[direction]);require(v>=0,tag)
                    if key=='upsideGap':
                        require(v>0,tag)
                        flag=nums['target']/v-1>nums['oldTarget']-1
                    elif key=='valueGap':
                        q,m,h,_=n['inputs'];require(v>0,tag)
                        flag=100*(nums[m]*v/nums[q]-1)>nums[h]
                    elif key in ('largeBuy','smallBuy'):
                        t,q,h,_=n['inputs']
                        flag=100*((nums[t]+v)/nums[q]-1)>nums[h]
                    else:raise ValueError('Unhandled countermodel '+tag)
                    require(flag==(direction=='yes'),tag)
                    counts['witnesses']+=1
            if key in ('largeBuy','smallBuy') and kind=='forced':
                t,q,h,_=n['inputs'];require(100*(nums[t]/nums[q]-1)>nums[h],tag)
                require(F(z['buffer'])==nums[t]-F(1,2)-(nums[q]+F(1,200))*(1+nums[h]/100)>0,tag)
                counts['rating_floors']+=1
            if key=='valueCut':
                q,m,h,_=n['inputs'];require((F(z['zero_dividend'])*nums[m]/nums[q]-1)*100==nums[h],tag)
                counts['cutoffs']+=1
            if key=='marginEffect' and 'ratio' in z:
                require(F(z['ratio'])*(100+nums['salesDelta'])==100+nums['profitDelta'],tag)
                counts['margin_ratios']+=1
    return dict(counts)

def theorem_names(doc):
    core=public_theorems(PROJECT/CORE,'ResearchCore.SourceAudit')
    names=core.copy()
    for d in doc['reports']:
        items=public_theorems(PROJECT/d['file'],d['module'])
        require(items==[d['module']+'.'+p for n in d['nodes'] for p in n['proofs']],d['slug']+' coverage')
        names+=items
    return names

def current(s,doc=None):
    if doc is None:doc=generate(s)
    cert=json.loads((s.root/RESULT).read_text())
    require(cert['success'] and cert['ledger_sha256']==sha(s.root/LEDGER),'ledger')
    require(cert['dependencies']=={k:sha(PROJECT/k) for k in FILES},'dependencies')
    require(cert['logs']=={k:sha(s.root/'verification'/k) for k in LOGS},'logs')
    require(cert['checks']==cross_check(doc),'checks')
    require(cert['totals']==doc['totals'] and list(cert['proof_axioms'])==theorem_names(doc),'coverage')
    require(all(set(xs)<=ALLOWED_AXIOMS for xs in cert['proof_axioms'].values()),'axioms')
    return cert

def main():
    s=Store()
    try:
        out=s.root/'verification'
        write_json(s.root/RESULT,{'success':False,'started':now()})
        doc=generate(s)
        require([d['slug'] for d in doc['reports']]==list(NAMES),'reports')
        runner=Runner(PROJECT,out,'source_audit')
        runner.run(['lake','build',MODULE],'build')
        names=theorem_names(doc)
        proofs=runner.audit(MODULE,names,out/'SourceAuditAxioms.lean')
        # Each example must fail at the proposition itself, never for a missing import.
        negative=out/'SourceAuditNegative.lean'
        negative.write_text("""module
import ReportModels.SourceAuditBatch
open ResearchCore.SourceAudit
example : (13 : ℚ) = 9 := by norm_num
example : Clears 100 110 10 0 := by norm_num [Clears]
example : (392144 : ℚ) = 215938 * (1 + 81.2 / 100) := by norm_num
""")
        p,log=runner.run(['lake','env','lean',str(negative)],'negative',False)
        require(p.returncode!=0 and log.count('error:')==3 and log.count('⊢ False')==3,'negative controls '+log[:600])
        checks=cross_check(doc)
        result=dict(success=True,verified_at=now(),ledger_sha256=sha(s.root/LEDGER),
                    dependencies={k:sha(PROJECT/k) for k in FILES},logs={k:sha(out/k) for k in LOGS},
                    report_count=len(doc['reports']),nodes=sum(doc['totals'].values()),totals=doc['totals'],
                    proof_axioms=proofs,checks=checks,rejected_controls=['changed_multiple','equality_at_threshold','printed_sales_identity'],
                    complete_source_conclusion_verified=False,independent_semantic_review='pending',heldout=False,
                    scope='Local inference slices under declared readings, not a joint model of the entire report.')
        write_json(s.root/RESULT,result)
        current(s,doc)
        print(dict(theorems=len(names),checks=checks,nodes=result['nodes'],totals=doc['totals']))
    finally:s.close()

if __name__=='__main__':main()
