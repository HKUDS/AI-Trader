"""Compile exact calculation targets, audit axioms and reject type mismatches."""
import hashlib
import json
import re
import subprocess
import time
from .generate_finance import generate
from .validate_interpretation import validate
from .store import Store, PROJECT, now, write_json


def main():
    started=time.monotonic();store=Store();out=store.root/'verification';out.mkdir(exist_ok=True)
    (out/'finance_result.json').unlink(missing_ok=True)
    def run(command, name, must_pass=True):
        p=subprocess.run(command,cwd=PROJECT,capture_output=True,text=True);log=p.stdout+p.stderr
        (out/name).write_text(log)
        if must_pass and p.returncode:raise RuntimeError(name+': '+log[-4000:])
        return p,log
    try:
        validate(store)
        manifest=generate(store,check=True)
        run(['lake','build','ResearchCore','ReportModels'],'finance_build.log')
        names=['ResearchCore.Finance.'+n for n in ['convertScale_preserves_base_value','zero_denominator_rejected','evaluate_growth_sound','evaluate_share_sound']]
        for r in manifest['records']:names += [r['execution_theorem'],r['theorem']]
        audit=out/'FinanceAudit.lean';audit.write_text('module\nimport ReportModels\n'+'\n'.join('#print axioms '+n for n in names)+'\n')
        _,log=run(['lake','env','lean',str(audit)],'finance_axioms.log');checked={}
        for name in names:
            m=re.search(re.escape(name)+r"['’]? depends on axioms:\s*\[([^\]]*)\]",log)
            if m:axioms={a.strip() for a in m.group(1).split(',') if a.strip()}
            elif re.search(re.escape(name)+r"['’]? does not depend on any axioms",log):axioms=set()
            else:raise ValueError('Missing axiom audit: '+name)
            if not axioms<={'propext','Classical.choice','Quot.sound'}:raise ValueError('Forbidden axiom: '+name)
            checked[name]=sorted(axioms)
        prefix='''module
import ResearchCore.Finance
open ResearchCore.Finance
def ctx : Context := ⟨"NVDA", "revenue", "source-defined", "FY2027(F)", .usd, .million⟩
def q : Quantity ctx .forecast := ⟨100, "test-anchor"⟩
'''
        positive=out/'TypePositive.lean';positive.write_text(prefix+'#check add q q\n#check convertScale q .billion\n')
        run(['lake','env','lean',str(positive)],'finance_types_positive.log')
        cases={'forecast_to_history':'def bad := historicalInput q\n',
          'currency_mix':'def bad := add q (⟨1, "x"⟩ : Quantity {ctx with currency := .sgd} .forecast)\n',
          'scale_mix':'def bad := add q (⟨1, "x"⟩ : Quantity {ctx with scale := .billion} .forecast)\n',
          'period_mix':'def bad := add q (⟨1, "x"⟩ : Quantity {ctx with period := "1QFY2027(F)"} .forecast)\n',
          'accounting_mix':'def bad := add q (⟨1, "x"⟩ : Quantity {ctx with accountingBasis := "GAAP"} .forecast)\n'}
        negatives=[]
        for name,code in cases.items():
            path=out/('Reject_'+name+'.lean');path.write_text(prefix+code)
            p,log=run(['lake','env','lean',str(path)],'reject_'+name+'.log',False)
            if p.returncode==0 or 'type mismatch' not in log.lower():raise ValueError('Negative case did not reject for expected type mismatch: '+name)
            negatives.append({'case':name,'rejected':True,'basis':'Lean_type_checker','log':'reject_'+name+'.log'})
        result={'success':True,'verified_at':now(),'source_id':'DBS26','interpretation_sha256':manifest['interpretation_sha256'],
          'code_sha256':manifest['code_sha256'],'shared_core_sha256':hashlib.sha256((PROJECT/'ResearchCore/Finance.lean').read_bytes()).hexdigest(),
          'calculation_targets':len(manifest['records']),'execution_and_comparison_proofs':2*len(manifest['records']),
          'kernel_theorems':4,'proof_axioms':checked,'negative_type_checks':negatives,
          'claims':[{'id':r['claim_id'],'target':r['target'],'comparison':r['comparison'],'verified':True} for r in manifest['records']],
          'scope':'Conditional exact-rational calculations on frozen displayed cells; typed API mismatch rejection.',
          'does_not_certify':['Calendar/accounting mapping','Source-to-IR semantic fidelity','Truth of forecasts','Full-report completion'],
          'independent_semantic_review':'pending','heldout_evaluation':False,'complete_goal':False,
          'elapsed_seconds':round(time.monotonic()-started,2)}
        write_json(out/'finance_result.json',result)
        print(json.dumps({k:v for k,v in result.items() if k not in {'proof_axioms','claims'}},ensure_ascii=False))
    finally:store.close()

if __name__=='__main__':main()
