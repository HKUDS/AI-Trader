"""Re-audit the 16 failed comparisons against the two frozen DBS snapshots.
No alternate interpretation here modifies the input ledger or is attributed to DBS."""
import json
from fractions import Fraction as F
from .store import Store,PROJECT,now,write_json
from .november_global import generate,sha,need,number
from .verification_helpers import Runner,ALLOWED_AXIOMS
from .verify_november_global import current as global_certificate
from .verify_investment_chain import public_theorems
from .generate_company_revisions import q

MODEL='ReportModels/NovemberAttribution.lean'
MODULE='ReportModels.NovemberAttribution'
CERT='verification/november_attribution_result.json'
FILES=['research_pipeline/verify_november_attribution.py',MODEL]
LOGS=['NovemberAttributionAxioms.lean','NovemberAttributionTrace.lean','november_attribution_axioms.log',
      'november_attribution_execution.log','november_attribution_build.log']
MAY='45c24f501aad0d4db812470e0cc1f052ce691e7ea4b89f95b05e8a9864602abd'

def data(s):
    d=generate(s);g=global_certificate(s,d)
    need(sha(s.root/'raw'/(MAY+'.pdf'))==MAY,'prior snapshot')
    b=d['blocks'];v=lambda i:number(b[i]['text'])
    rows=[]
    for r in sorted(d['rules'],key=lambda r:(r['key'][-4:],r['blocks'][1])):
        if r['keep']:continue
        x,y,p=[v(i) for i in r['blocks']]
        offset=100 if r['key'].startswith('yoy') else 0
        a=F(1,2);lo=100*(y-a)/(x+a)-offset;hi=100*(y+a)/(x-a)-offset
        need(p+F(1,20)<lo or hi<p-F(1,20),'interval separation')
        recomputed=100*y/x-offset
        rows.append(dict(key=r['key'],title=r['title'],inputs=[b[i]['text'] for i in r['blocks']],
                   derived=str(recomputed),low=str(lo),high=str(hi),delta=str(recomputed-p),
                   implied=str(x*(p+offset)/100)))
    need(len(rows)==16,'16 checks')
    bases=['reported','byGrowth','byMargin']
    # Freeze a single share denominator across all 9 diagnostics.
    q0=v(22); cap=13
    shares=(v(126)*v(200)+11*v(127)*v(201))/(12*q0)
    need(shares==F(d['worlds']['smooth']['shares']),'matching denominator')
    cases=[];expected=[]
    script=['import '+MODULE,'open ResearchCore.GlobalThesis ReportModels.NovemberTable ReportModels.NovemberGlobal '+MODULE,
            'def printRat (key : String) (v : ℚ) : IO Unit := IO.println s!"RAT|{key}|{v.num}|{v.den}"']
    def output(name,expr,z):
        script.append(f'#eval printRat "{name}" ({expr})')
        expected.append(dict(id=name,type='rat',expected=q(z)))
    for i,x in enumerate([v(126),v(125)*(1+v(132)/100),v(90)*v(168)/100]):
        for j,y in enumerate([v(127),x*(1+v(133)/100),v(91)*v(169)/100]):
            key=f'{i}{j}';pair='.'+bases[i]+' .'+bases[j]
            t=(x+11*y)*cap/(12*shares)
            boundary=cap*(x/12+y-F(d['worlds']['edge']['jan28']))/shares
            r=100*(t/q0-1);edgeR=100*((boundary+F(d['worlds']['edge']['dividend']))/q0-1)
            need(15<r and F('209.07')<t<F('210.25'),'stable rating')
            cases.append(dict(i=i,j=j,profit27=str(x),profit28=str(y),price=str(t),pct=str(r),
                              boundary_price=str(boundary),boundary_pct=str(edgeR)))
            output(key+'uniform','uniform '+pair,t)
            output(key+'boundary','price '+pair+' edge.jan28',boundary)
    need(F(cases[0]['boundary_pct'])==10<F(cases[2]['boundary_pct']),'boundary effect')
    return dict(ledger=g['source'],may=MAY,checks=rows,cases=cases,shares=str(shares)),expected,'\n'.join(script)+'\n'

def current(s):
    payload,outputs,src=data(s)
    c=json.loads((s.root/CERT).read_text())
    need(c['success'] and c['payload']==payload and c['outputs']==len(outputs),'invalid certificate')
    need(c['logs']=={k:sha(s.root/'verification'/k) for k in LOGS} and c['files']=={k:sha(PROJECT/k) for k in FILES},'stale code')
    need(list(c['proofs'])==public_theorems(PROJECT/MODEL,MODULE) and all(set(a)<=ALLOWED_AXIOMS for a in c['proofs'].values()),'proof audit')
    need(src==(s.root/'verification/NovemberAttributionTrace.lean').read_text(),'script')
    return c

if __name__=='__main__':
    s=Store()
    try:
        out=s.root/'verification';payload,outputs,src=data(s)
        runner=Runner(PROJECT,out,'november_attribution')
        runner.run(['lake','build',MODULE],'build')
        proofs=runner.audit(MODULE,public_theorems(PROJECT/MODEL,MODULE),out/LOGS[0])
        (out/LOGS[1]).write_text(src)
        runner.execute(out/LOGS[1],outputs)
        c=dict(success=True,at=now(),proofs=proofs,payload=payload,outputs=len(outputs),
             files={k:sha(PROJECT/k) for k in FILES},logs={k:sha(out/k) for k in LOGS},
             limits='Numerical compatibility and conditional sensitivities only. Source of the discrepancy remains unconfirmed.')
        write_json(s.root/CERT,c);current(s);print('Theorems',len(proofs),'outputs',len(outputs))
    finally:s.close()
