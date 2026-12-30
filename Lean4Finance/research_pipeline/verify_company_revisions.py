"""Kernel audit and development comparisons. No economic or semantic certification."""
from fractions import Fraction as F
from pathlib import Path
import json
from .store import Store,PROJECT,write_json,now
from .generate_company_revisions import generate,sha,CORE,PROTOCOL
from .verify_investment_chain import public_theorems
from .verification_helpers import Runner,compare_outputs

def comparison(d,p,np,nf):
    x={k:float(F(item['value'])) for k,item in d['inputs'].items() if item['value'] is not None}
    r={}
    def rate(a,b):return float(nf.rate(1,0,-a,b))*100
    if d['slug']=='dbs-may':
        sales=float(nf.fv(x['growth']/100,1,0,-x['salesBase']))
        profit=sales*x['margin']*.01
        shares=x['marketCap']/(x['quote']*.001)
        opening=x['quote']/x['openingPB']
        end=opening+profit/shares-x['dps']
        target=end*x['peg']
        r.update(salesPath=sales,salesGap=sales-x['salesPlan'],incomePath=profit,
                 incomeGap=profit-x['netPlan'],shareProxy=shares,earningsPS=profit/shares,
                 openingBook=opening,bookPath=end,pathTarget=target,
                 multipleProxy=x['quote']*(x['peg']/x['forwardPB']),targetGap=target-x['target'],
                 impliedBook=x['target']/x['peg'],sourceOnlyAvailable=False,
                 bookCutoff=(float(nf.fv(x['large']/100,1,0,-x['quote']))-x['dps'])/x['peg'])
        r['stressTarget']=(end-3)*x['peg']
        for k,t in [('path',target),('reported',x['target']),('stress',r['stressTarget'])]:
            r[k+'Return']=rate(x['quote'],t+x['dps'])
            r[k+'LargeBuy']=(t+x['dps'])>x['quote']*(1+x['large']/100)
        r['reportedSmallBuy']=(x['target']+x['dps'])>x['quote']*(1+x['small']/100)
    else:
        a,b=x['salesDelta'],x['profitDelta']
        r.update(salesIndex=float(nf.fv(a/100,1,0,-100)),profitIndex=float(nf.fv(b/100,1,0,-100)),
                 marginChange=rate(100+a,100+b),targetChange=rate(x['oldTarget'],x['target']))
        def tv(w,g):
            # Direct discounted geometric series, stopping only if the residual is negligible.
            if not -100 < g < w:raise ValueError('Invalid terminal rate')
            ratio=(1+g/100)/(1+w/100)
            if ratio**4096>1e-13:raise ValueError('Unbounded comparison error')
            flows=np.concatenate(([0.],(1+g/100)**np.arange(4096)))
            return float(nf.npv(w/100,flows))
        def delta(oldW,newW,oldG,newG):
            return rate(tv(oldW,oldG),tv(newW,newG)*(1+b/100))
        if d['slug']=='ai-guidance':
            low=x['guidance']*(1-x['tolerance']/100)
            r.update(lowerGuide=low,upperGuide=2*x['guidance']-low,floorPremium=rate(x['consensus'],low),
                     perCash=tv(x['wacc'],x['growth']),priceHurdle=1+r['targetChange']/100)
        elif d['slug'] in ['blackwell','inventory']:
            r.update(waccChange=x['wacc']-x['oldWacc'],sourceOnlyAvailable=False)
            for j,g in enumerate(p['growth_scenarios']):
                r['terminalCase'+str(j)]=delta(x['oldWacc'],x['wacc'],float(g),float(g))
            if d['slug']=='blackwell':
                r['gamePriorShare']=float(nf.pv(x['gameDrop']/100,1,0,-x['gameShare']))
            else:r['attainmentGap']=x['revAttain']-x['patAttain']
        else:
            r.update(gChange=x['growth']-x['oldGrowth'],rollEffect=delta(x['wacc'],x['wacc'],x['oldGrowth'],x['growth']),
                     pointDiscount=-rate(x['peers'],x['pe']))
            r['discountGap']=r['pointDiscount']-x['discount']
            r['roundingWitness']=abs(x['peers']*(1-x['discount']/100)-x['pe'])<.5
    return {d['module'].split('.')[-1]+'_'+k:v for k,v in r.items()}

def current(s,result):
    try:
        if not result or not result['success']:return False
        m,_=generate(s,True)
        return (result['protocol_sha256']==m['protocol_sha256'] and
                result['manifest_sha256']==sha(s.root/'company_revisions_manifest.json') and
                all(sha(PROJECT/f)==h for f,h in result['core_hashes'].items()))
    except (ValueError,KeyError,TypeError,StopIteration,OSError):return False

def main():
    import numpy as np
    import numpy_financial as nf
    s=Store()
    try:
        m,ds=generate(s,True)
        p=json.loads(PROTOCOL.read_text())
        if p['reference']!={'numpy':np.__version__,'numpy_financial':nf.__version__}:raise ValueError('Reference engine drift')
        out=s.root/'verification'
        dest=out/'company_revisions_result.json'
        dest.unlink(missing_ok=True)
        runner=Runner(PROJECT,out,'company_revisions')
        runner.run(['lake','build','ReportModels.CompanyRevisions'],'build')
        core=public_theorems(PROJECT/CORE,'ResearchCore.CompanyRevisions')
        names=core[:]
        counts={}
        for d in ds:
            case=public_theorems(PROJECT/d['lean_file'],d['module'])
            expected={d['module']+'.'+k+('_checked' if x['kind']=='derived' else '') for k,x in d['items'].items() if x['kind']!='data'}
            if set(case)!=expected:raise ValueError('Theorem roster mismatch')
            counts[d['slug']]=dict(theorems=len(case),outputs=len(d['outputs']),anchors=len(d['inputs']))
            names+=case
        proofs=runner.audit('ReportModels.CompanyRevisions',names,out/'RevisionsAudit.lean')
        actual=runner.execute(out/'RevisionsEval.lean',m['outputs'])
        refs={}
        for d in ds:refs.update(comparison(d,p,np,nf))
        comparisons=compare_outputs(m['outputs'],actual,refs,p['atol'],p['rtol'])
        if not all(row['agrees'] for row in comparisons):raise ValueError([row for row in comparisons if not row['agrees']])
        pre='module\nimport ReportModels.CompanyRevisions\nopen ResearchCore.CompanyRevisions ReportModels\n'
        test=out/'RevisionsControl.lean'
        test.write_text(pre+'#check strictPB (period:="FY27F") (some (⟨12⟩ : Book "FY27F" .supplied)) 20\n')
        runner.run(['lake','env','lean',str(test)],'control')
        cases={
            'inverted':('#check strictPB (period:="FY27F") (some (⟨12⟩ : Book "FY27F" .inverted)) 20','type mismatch'),
            'period':('#check strictPB (period:="FY27F") (some (⟨12⟩ : Book "CY27F" .supplied)) 20','type mismatch'),
            'missingGrowth':('example : PhillipInventory.sourceOnlyAvailable = true := by rw [PhillipInventory.sourceOnlyAvailable_checked]; decide','decide'),
            'stressRating':('example : DBSMayPB.stressLargeBuy = true := by rw [DBSMayPB.stressLargeBuy_checked]; decide','decide'),
            'invalidSpread':('example : (perpetuity 100 4 4).isSome = true := by norm_num [perpetuity]','unsolved goals')}
        rejects=[runner.reject(k,pre+code+'\n',out/('RevisionReject_'+k+'.lean'),msg) for k,(code,msg) in cases.items()]
        files=[CORE,'ResearchCore/Finance.lean','ResearchCore/InvestmentChain.lean','research_pipeline/revision_readings.py',
               'research_pipeline/generate_company_revisions.py','research_pipeline/verify_company_revisions.py',
               'research_pipeline/verify_investment_chain.py','research_pipeline/verification_helpers.py']
        record=dict(success=True,verified_at=now(),counts=counts,core_theorems=len(core),proof_axioms=proofs,
                    comparisons=comparisons,negative_checks=rejects,manifest_sha256=sha(s.root/'company_revisions_manifest.json'),
                    reference=p['reference'],protocol_sha256=sha(PROTOCOL),core_hashes={f:sha(PROJECT/f) for f in files},
                    comparison_basis='Development cross-checks. NPV series for the terminal component, rate/fv/pv for ratios and forecasts, direct arithmetic and logical controls for the rest.',
                    source_valuation_reproductions=0,independent_semantic_review='pending',heldout=False)
        write_json(dest,record)
        print(dict(success=True,proofs=len(proofs),outputs=len(comparisons),rejects=len(rejects),counts=counts))
    finally:s.close()
if __name__=='__main__':main()
