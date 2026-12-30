"""Audit the complete authored batch, actual execution and independent ratios."""
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import time
from .generate_phillip import generate, validate_batch
from .store import Store, PROJECT, now, write_json


def reference_compare(protocol, docs, actual):
    if (PROJECT/'vendor/python_ref').exists():sys.path.insert(0,str(PROJECT/'vendor/python_ref'))
    import numpy as np
    import numpy_financial as npf
    import numpy_financial._financial as impl
    e=protocol['reference_engine']
    if np.__version__!=e['numpy_version'] or npf.__version__!=e['version']:raise ValueError('Reference library version mismatch')
    if hashlib.sha256(Path(impl.__file__).read_bytes()).hexdigest()!=e['implementation_sha256']:raise ValueError('Reference library source changed')
    comparisons=[];not_compared=[]
    for _,d in docs:
        for m in d['models']:
            k=m['kind'];key=m['id'];q=actual[key]
            if q is None:raise ValueError('Unexpected model rejection '+key)
            if k=='margin_revision':ref=100*float(npf.rate(1,0,-(100+float(m['revenue_pct'])),100+float(m['profit_pct'])))
            elif k=='target_revision':ref=100*float(npf.rate(1,0,-float(m['old']),float(m['new'])))
            elif k=='revenue_revision':ref=float(npf.fv(float(m['delta_pct'])/100,1,0,-1))
            elif k=='growth_assumption_revision':ref=100*float(npf.rate(1,0,-(100+float(m['old'])),100+float(m['new'])))
            elif k=='valuation_discount':ref=-100*float(npf.rate(1,0,-float(m['reference']),float(m['current'])))
            else:
                not_compared.append({'model_id':key,'kind':k,'reason':'Subtraction/unit conversion is proved in Lean but not counted as third-party numerical-engine agreement.'});continue
            value=float(q);t=protocol['tolerance'];bound=t['absolute']+t['relative']*abs(ref);error=abs(value-ref)
            if not math.isfinite(ref) or not math.isfinite(value):raise ValueError('Nonfinite reference result '+key)
            comparisons.append({'model_id':key,'kind':k,'lean_numerator':q.numerator,'lean_denominator':q.denominator,
              'reference':ref,'absolute_error':error,'allowed_error':bound,'agrees':error<=bound,'method':protocol['methods'][k]})
    return {'numeric_comparisons':comparisons,'not_externally_compared':not_compared,
      'all_agree':all(c['agrees'] for c in comparisons),'reference_engine':e,
      'scope':'Independent numerical equation implementation, not independent source reading or investment validation.'}


def main():
    started=time.monotonic();s=Store();out=s.root/'verification';(out/'phillip_result.json').unlink(missing_ok=True)
    def run(cmd,name,required=True):
        p=subprocess.run(cmd,cwd=PROJECT,capture_output=True,text=True);log=p.stdout+p.stderr;(out/name).write_text(log)
        if required and p.returncode:raise RuntimeError(name+': '+log[-7000:])
        return p,log
    try:
        manifest=generate(s,check=True);index,docs=validate_batch(s);pp=PROJECT/'research_v2/phillip_protocol.json';protocol=json.loads(pp.read_text())
        if protocol['reading_batch_sha256']!=manifest['reading_batch_sha256']:raise ValueError('Protocol input population changed')
        run(['lake','build','ResearchCore.Revisions','ReportModels.PhillipRevisions'],'phillip_build.log')
        names=['ResearchCore.Revisions.'+n for n in ['margin_revision_identity','positive_margin_increases','positive_margin_decreases','zero_revenue_multiplier_rejected','nonpositive_target_rejected','nonpositive_reference_rejected']]
        names += [g['name'] for r in manifest['records'] for g in r['theorems']]
        audit=out/'PhillipAudit.lean';audit.write_text('module\nimport ReportModels.PhillipRevisions\n'+'\n'.join('#print axioms '+n for n in names)+'\n')
        _,log=run(['lake','env','lean',str(audit)],'phillip_axioms.log');audits={}
        for name in names:
            m=re.search(re.escape(name)+r"['’]? depends on axioms:\s*\[([^\]]*)\]",log)
            if m:axioms={x.strip() for x in m.group(1).split(',') if x.strip()}
            elif re.search(re.escape(name)+r"['’]? does not depend on any axioms",log):axioms=set()
            else:raise ValueError('Missing theorem audit '+name)
            if not axioms<={'propext','Classical.choice','Quot.sound'}:raise ValueError('Unexpected axiom '+name)
            audits[name]=sorted(axioms)
        _,log=run(['lake','env','lean',str(out/'PhillipEval.lean')],'phillip_execution.log');actual={}
        for line in log.splitlines():
            if line.startswith('NUM|'):
                _,key,n,d=line.split('|')
                if key in actual:raise ValueError('Duplicate execution output')
                actual[key]=Fraction(int(n),int(d))
            elif line.startswith('NONE|'):actual[line.split('|')[1]]=None
        if set(actual)!={r['model_id'] for r in manifest['records']}:raise ValueError('Execution output coverage mismatch')
        prefix='''module
import ResearchCore.Revisions
open ResearchCore.Finance ResearchCore.Revisions
def c : Context := ⟨"NVDA", "revenue", "same-source definition", "FY27e", .usd, .one⟩
def a : Revision c .forecast := ⟨10, "A"⟩
'''
        pos=out/'RevisionPositive.lean';pos.write_text(prefix+'def b : Revision {c with metric := "PATMI"} .forecast := ⟨12, "B"⟩\n#check marginFactorTyped a b (by decide)\n')
        run(['lake','env','lean',str(pos)],'phillip_type_positive.log')
        negatives=[]
        for name,ctx,role,marker in [('forecast_guidance','c','guidance','type mismatch'),('forecast_history','c','sourceReportedHistorical','type mismatch'),
          ('period_mismatch','{c with period := "FY28e"}','forecast','decide')]:
            p=out/('RevisionReject_'+name+'.lean');p.write_text(prefix+f'def b : Revision {ctx} .{role} := ⟨12, "B"⟩\n#check marginFactorTyped a b (by decide)\n')
            process,log=run(['lake','env','lean',str(p)],'phillip_reject_'+name+'.log',False)
            if process.returncode==0 or marker not in log.lower():raise ValueError('Negative control did not reject as intended '+name)
            negatives.append({'case':name,'rejected':True,'basis':'Lean_type_and_context_check'})
        comparison=reference_compare(protocol,docs,actual)
        result={'success':comparison['all_agree'],'verified_at':now(),'source_count':manifest['source_count'],'model_count':manifest['model_count'],
          'reading_batch_sha256':manifest['reading_batch_sha256'],'protocol_sha256':hashlib.sha256(pp.read_bytes()).hexdigest(),
          'generated_files':manifest['files'],'core_file_hashes':{f:hashlib.sha256((PROJECT/f).read_bytes()).hexdigest() for f in ['ResearchCore/Finance.lean','ResearchCore/Revisions.lean']},
          'proof_axioms':audits,'negative_type_checks':negatives,'comparison':comparison,
          'model_records':[{'model_id':r['model_id'],'source_id':r['source_id'],'kind':r['kind'],'reading_sha256':r['reading_sha256'],'theorems':r['theorems'],
             'value':{'numerator':actual[r['model_id']].numerator,'denominator':actual[r['model_id']].denominator},'output_key':r['output_key']} for r in manifest['records']],
          'basis':'conditional_formal_proofs_and_independent_numeric_comparison','independent_semantic_review':'pending',
          'full_report_verified_count':0,'heldout':False,'complete_goal':False,'seconds':round(time.monotonic()-started,2)}
        write_json(out/'phillip_result.json',result)
        print(json.dumps({'success':result['success'],'sources':result['source_count'],'models':result['model_count'],'audited_theorems':len(audits),
          'numeric_comparisons':len(comparison['numeric_comparisons']),'not_externally_compared':len(comparison['not_externally_compared']),
          'negative_type_checks':len(negatives),'max_absolute_error':max(c['absolute_error'] for c in comparison['numeric_comparisons']),'seconds':result['seconds']},ensure_ascii=False))
        if not comparison['all_agree']:raise ValueError('External numerical discrepancy retained in result')
    finally:s.close()

if __name__=='__main__':main()
