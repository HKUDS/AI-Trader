"""Compare actual Lean execution with the pinned independent financial engine."""
from fractions import Fraction
import hashlib
import json
import math
import re
import subprocess
import sys
import time
from .generate_engine import generate, validate_reading
from .store import Store, PROJECT, now, write_json


def compare_reference(protocol, reading, actual):
    # Mac uses the unmodified vendored wheel; server uses its offline venv.
    vendor=PROJECT/'vendor/python_ref'
    if vendor.exists():sys.path.insert(0,str(vendor))
    import numpy as np
    import numpy_financial as npf
    import numpy_financial._financial as implementation
    engine=protocol['reference_engine']
    if npf.__version__!=engine['version'] or np.__version__!=engine['numpy_version']:raise ValueError('Reference engine version drift')
    impl_hash=hashlib.sha256(__import__('pathlib').Path(implementation.__file__).read_bytes()).hexdigest()
    if impl_hash!=engine['implementation_sha256']:raise ValueError('Reference implementation hash drift')
    tol=protocol['tolerance'];rows=[];rejections=[]
    def record(name,value,method,tail=0):
        q=actual[name]
        if q is None:raise ValueError('Unexpected model rejection '+name)
        ref=float(value);computed=float(q)
        if not math.isfinite(ref) or not math.isfinite(computed):raise ValueError('Nonfinite numerical comparison')
        error=abs(computed-ref);bound=tol['absolute']+tol['relative']*abs(ref)+tail
        rows.append({'id':name,'lean_numerator':q.numerator,'lean_denominator':q.denominator,
          'lean_as_float':computed,'reference':ref,'absolute_error':error,'allowed_error':bound,
          'documented_tail_bound':tail,'method':method,'agrees':error<=bound})
    for c in protocol['cases']:
        name=c['id'];kind=c['kind'];r=float(c['rate'])
        if kind.endswith('_rejection'):
            rejected=actual[name] is None;rejections.append({'id':name,'rejected':rejected,'basis':'declared_model_domain','reference_agreement_claim':False})
            if not rejected:raise ValueError('Domain rejection failed '+name)
        elif kind=='npv':record(name,npf.npv(r,np.array([float(x) for x in c['cashflows']],dtype=np.float64)),'numpy_financial.npv')
        elif kind=='terminal':
            last,g,n=float(c['last_cash']),float(c['growth']),c['reference_horizon']
            flows=np.concatenate(([0.0],last*np.power(1+g,np.arange(1,n+1,dtype=np.float64))))
            terminal=last*(1+g)/(r-g);tail=abs(terminal*((1+g)/(1+r))**n)
            record(name,npf.npv(r,flows),'numpy_financial.npv: finite growing annuity with geometric tail bound',tail)
    points={p['id']:p for p in reading['chart_points']};annual=[]
    for year in protocol['source_chain']['periods']:
        a=float(points[f'PSR23:figure2:revenue:FY{year-1}']['raw_label']);b=float(points[f'PSR23:figure2:revenue:FY{year}']['raw_label'])
        growth=float(npf.rate(1,0,-a,b))*100;annual.append(growth)
        record(f'PSR23:step:growth{year}',growth,'numpy_financial.rate: one period, zero payment, pv=-previous, fv=current')
    mean=float(np.mean(annual));margin=float(next(a for a in reading['assertions'] if a['id']=='PSR23:ebitda_margin')['quantity']['value'])
    record('PSR23:step:mean_growth',mean,'numpy.mean of independently solved annual rates')
    record('PSR23:step:rubric_score',mean+margin,'independent annual-rate mean + frozen reported margin')
    return {'engine_version':npf.__version__,'numpy_version':np.__version__,'implementation_sha256':impl_hash,
      'numerical_comparisons':rows,'domain_rejections':rejections,'all_agree':all(r['agrees'] for r in rows),
      'independence_scope':'Numeric algorithm implementation; not independent semantic interpretation or gold-label evaluation.'}


def main():
    started=time.monotonic();store=Store();out=store.root/'verification';(out/'engine_result.json').unlink(missing_ok=True)
    def run(command,logname):
        p=subprocess.run(command,cwd=PROJECT,capture_output=True,text=True);log=p.stdout+p.stderr;(out/logname).write_text(log)
        if p.returncode:raise RuntimeError(logname+': '+log[-6000:])
        return log
    try:
        manifest=generate(store,check=True);idx,reading=validate_reading(store)
        protocol=json.loads((PROJECT/'research_v2/engine_protocol.json').read_text())
        run(['lake','build','ResearchCore','ReportModels.EngineCases','ReportModels.PSR23'],'engine_build.log')
        kernel=['ResearchCore.CashFlow.'+x for x in ['npv_empty','npv_scale','checkedNpv_sound','invalid_discount_rejected',
          'equal_terminal_rates_rejected','nonpositive_shares_rejected','empty_mean_rejected']]
        names=kernel+[c['theorem'] for c in manifest['cases']]+manifest['source_theorems']
        audit=out/'EngineAudit.lean';audit.write_text('module\nimport ReportModels.EngineCases\nimport ReportModels.PSR23\n'+'\n'.join('#print axioms '+n for n in names)+'\n')
        log=run(['lake','env','lean',str(audit)],'engine_axioms.log');checked={}
        for name in names:
            m=re.search(re.escape(name)+r"['’]? depends on axioms:\s*\[([^\]]*)\]",log)
            if m:axioms={x.strip() for x in m.group(1).split(',') if x.strip()}
            elif re.search(re.escape(name)+r"['’]? does not depend on any axioms",log):axioms=set()
            else:raise ValueError('Missing axiom audit '+name)
            if not axioms<={'propext','Classical.choice','Quot.sound'}:raise ValueError('Forbidden axiom '+name)
            checked[name]=sorted(axioms)
        log=run(['lake','env','lean',str(out/'EngineEval.lean')],'engine_execution.log');actual={}
        for line in log.splitlines():
            if line.startswith('NUM|'):
                _,key,n,d=line.split('|')
                if key in actual:raise ValueError('Duplicate execution key')
                actual[key]=Fraction(int(n),int(d))
            elif line.startswith('NONE|'):
                _,key=line.split('|');actual[key]=None
        expected={c['id'] for c in protocol['cases']}|{s['id'] for s in manifest['source_steps'] if s['expr']}
        if set(actual)!=expected:raise ValueError('Missing or unexpected Lean execution outputs')
        comparison=compare_reference(protocol,reading,actual)
        result={'success':comparison['all_agree'],'verified_at':now(),'protocol_sha256':manifest['protocol_sha256'],
          'reading_sha256':idx['sha256'],'source_id':reading['source_id'],'generated_file_hashes':manifest['files'],
          'kernel_file_hashes':{f:hashlib.sha256((PROJECT/f).read_bytes()).hexdigest() for f in ['ResearchCore/Finance.lean','ResearchCore/CashFlow.lean']},
          'audited_theorems':checked,'comparison':comparison,'source_steps':manifest['source_steps'],
          'substantive_source_chain_depth':4,'suite_kind':'development_regression_not_heldout',
          'full_broker_DCF_target_reproduced':False,'independent_semantic_review':'pending',
          'complete_goal':False,'elapsed_seconds':round(time.monotonic()-started,2)}
        write_json(out/'engine_result.json',result)
        print(json.dumps({'success':result['success'],'audited_theorems':len(checked),
          'numeric_comparisons':len(comparison['numerical_comparisons']),'domain_rejections':len(comparison['domain_rejections']),
          'max_absolute_error':max(r['absolute_error'] for r in comparison['numerical_comparisons']),
          'chain_depth':4,'heldout':False,'seconds':result['elapsed_seconds']},ensure_ascii=False))
        if not comparison['all_agree']:raise ValueError('Independent-engine comparison discrepancies retained in result')
    finally:store.close()

if __name__=='__main__':main()
