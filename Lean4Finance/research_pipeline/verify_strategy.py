"""Execute and audit conditional strategy models; empirical claims remain open."""
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import time
from .generate_strategy import generate,load_batch
from .store import Store,PROJECT,now,write_json

def compare(protocol,docs,actual):
    if (PROJECT/'vendor/python_ref').exists():sys.path.insert(0,str(PROJECT/'vendor/python_ref'))
    import numpy as np
    import numpy_financial as nf
    import numpy_financial._financial as implementation
    e=protocol['reference_engine']
    if nf.__version__!=e['version'] or np.__version__!=e['numpy_version'] or hashlib.sha256(Path(implementation.__file__).read_bytes()).hexdigest()!=e['implementation_sha256']:raise ValueError('Reference engine drift')
    results=[];not_external=[]
    for _,d in docs:
        for m in d['numeric_models']:
            vals={k:float(Fraction(x['value']['numerator'],x['value']['denominator'])) for k,x in m['inputs'].items()};kind=m['kind']
            if kind=='return':ref=100*float(nf.rate(1,0,-vals['entry'],vals['exit']))*(1 if m['side']=='long' else -1);method='numpy_financial.rate, with declared directional sign'
            elif kind=='growth':ref=100*float(nf.rate(1,0,-vals['previous'],vals['current']));method='numpy_financial.rate'
            elif kind=='reward_risk':
                side=1 if m['side']=='long' else -1;profit=side*float(nf.npv(0,[-vals['entry'],vals['target']]));loss=-side*float(nf.npv(0,[-vals['entry'],vals['stop']]));ref=profit/loss;method='numpy_financial.npv of reference price cash flows, then reward/risk division'
            elif kind in {'share','multiple'}:ref=(float(nf.rate(1,0,-vals['denominator'],vals['numerator']))+1)*(100 if kind=='share' else 1);method='numpy_financial.rate normalized ratio'
            elif kind=='compound':ref=100*(float(nf.fv(vals['second']/100,1,0,-float(nf.fv(vals['first']/100,1,0,-1))))-1);method='two sequential numpy_financial.fv evaluations'
            elif kind=='implied_weight':
                ref=float(np.linalg.solve(np.array([[vals['component'],vals['remainder']],[1.,1.]]),np.array([vals['total'],1.]))[0]);method='numpy.linalg.solve of two-component fixed-weight system'
            else:
                not_external.append({'id':m['id'],'kind':kind,'reason':'Arithmetic-only check, not counted as independent financial-engine validation.'});continue
            result=float(actual[m['id']]);t=protocol['tolerance'];bound=t['absolute']+t['relative']*abs(ref);error=abs(result-ref)
            if not math.isfinite(ref) or not math.isfinite(result):raise ValueError('Nonfinite reference calculation')
            results.append({'id':m['id'],'kind':kind,'lean_value':result,'reference_value':ref,'absolute_error':error,'allowed_error':bound,'agrees':error<=bound,'method':method})
    return {'results':results,'not_externally_compared':not_external,'all_agree':all(r['agrees'] for r in results),
      'scope':'Independent numerical primitive/solver checks; no execution records, chart-pattern backtest or semantic gold.'}

def main():
    start=time.monotonic();store=Store();out=store.root/'verification';(out/'strategy_result.json').unlink(missing_ok=True)
    def run(cmd,logfile):
        p=subprocess.run(cmd,cwd=PROJECT,capture_output=True,text=True);log=p.stdout+p.stderr;(out/logfile).write_text(log)
        if p.returncode:raise RuntimeError(logfile+': '+log[-6000:])
        return log
    try:
        manifest=generate(store,True);_,docs=load_batch(store);pp=PROJECT/'research_v2/strategy_protocol.json';protocol=json.loads(pp.read_text())
        if protocol['reading_index_sha256']!=manifest['reading_index_sha256']:raise ValueError('Reference population changed')
        run(['lake','build','ResearchCore.Strategy','ReportModels.StrategyCases'],'strategy_build.log')
        names=['ResearchCore.Strategy.'+n for n in ['long_short_opposites','costs_do_not_improve_pnl','long_fill_below_stop_worse',
          'short_fill_above_stop_worse','zero_entry_rejected','negative_exit_rejected','zero_planned_risk_rejected','equal_component_returns_do_not_identify_weight','mixture_between']]
        names += [g['theorem'] for r in manifest['records'] for g in r['goals']]
        audit=out/'StrategyAudit.lean';audit.write_text('module\nimport ReportModels.StrategyCases\n'+'\n'.join('#print axioms '+n for n in names)+'\n');log=run(['lake','env','lean',str(audit)],'strategy_axioms.log');axioms={}
        for name in names:
            found=re.search(re.escape(name)+r"['’]? depends on axioms:\s*\[([^\]]*)\]",log)
            if found:a={x.strip() for x in found.group(1).split(',') if x.strip()}
            elif re.search(re.escape(name)+r"['’]? does not depend on any axioms",log):a=set()
            else:raise ValueError('Missing axiom audit')
            if not a<={'propext','Classical.choice','Quot.sound'}:raise ValueError('Unexpected axiom')
            axioms[name]=sorted(a)
        log=run(['lake','env','lean',str(out/'StrategyEval.lean')],'strategy_execution.log');actual={}
        for line in log.splitlines():
            if line.startswith('NUM|'):
                _,k,n,d=line.split('|')
                if k in actual:raise ValueError('Duplicate execution key')
                actual[k]=Fraction(int(n),int(d))
            elif line.startswith('NONE|'):raise ValueError('Unexpected scenario rejection')
        if set(actual)!={r['model_id'] for r in manifest['records']}:raise ValueError('Execution coverage mismatch')
        comparison=compare(protocol,docs,actual)
        result={'success':comparison['all_agree'],'verified_at':now(),'source_count':manifest['source_count'],'model_count':manifest['model_count'],
          'reading_index_sha256':manifest['reading_index_sha256'],'protocol_sha256':hashlib.sha256(pp.read_bytes()).hexdigest(),
          'files':manifest['files'],'core_hashes':{f:hashlib.sha256((PROJECT/f).read_bytes()).hexdigest() for f in ['ResearchCore/Strategy.lean','ResearchCore/Finance.lean']},
          'proof_axioms':axioms,'models':manifest['records'],'comparison':comparison,'seconds':round(time.monotonic()-start,2),
          'actual_execution_verified':False,'technical_pattern_efficacy_verified':False,'independent_semantic_review':'pending','heldout':False,'complete_goal':False}
        write_json(out/'strategy_result.json',result)
        print(json.dumps({'success':result['success'],'sources':result['source_count'],'models':result['model_count'],'audited_theorems':len(axioms),
          'numeric_comparisons':len(comparison['results']),'not_externally_compared':len(comparison['not_externally_compared']),'max_error':max(r['absolute_error'] for r in comparison['results']),'seconds':result['seconds']}))
        if not comparison['all_agree']:raise ValueError('Comparison discrepancy retained in result')
    finally:store.close()

if __name__=='__main__':main()
