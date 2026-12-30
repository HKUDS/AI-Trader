"""Cross-report controls: provenance, target hand-offs, attainment intervals, Lean."""
from .joint_readings import read,OFFICIAL
from .store import Store,PROJECT,write_json,now
from .november_global import need,sha
from .generate_company_revisions import q,rat,emit
from .verify_investment_chain import public_theorems
from .verification_helpers import Runner,ALLOWED_AXIOMS
from fractions import Fraction as F
import json

CORE='ResearchCore/JointResearch.lean'
MODEL='ReportModels/Joint.lean'
TEMPLATE='research_v2/joint.lean.in'
OUT='joint_validation.json'
CERT='verification/joint_result.json'
FILES=[CORE,MODEL,TEMPLATE,OFFICIAL,'research_pipeline/joint_readings.py','research_pipeline/joint_validation.py',
       'research_pipeline/verification_helpers.py','research_pipeline/verify_investment_chain.py']
LOGS=['JointAxioms.lean','JointExecution.lean','joint_build.log','joint_axioms.log','joint_execution.log']

def sources(d):
    lines=[]
    def option(x):return 'none' if x==None else 'some '+str(x)
    ps=d['phillip']
    for i,r in enumerate(ps+d['dbs']):
        name='p'+str(i) if i<len(ps) else 'may' if i==len(ps) else 'nov'
        day=r['day'].replace('-','')
        quote=option((r.get('quoteDay') or '').replace('-','') or None)
        lines.append(f"""def {name} : Note := ⟨.{r['broker'].lower()}, {day}, {quote}, {r['target']}, {option(r.get("prev"))}, {r['basis']}, "{r['rating']}"⟩""")
    lines+=['def sequence : List Note := ['+', '.join('p'+str(i) for i in range(len(ps)))+']']
    for i,r in enumerate(d['official']['revenue']):
        lines+=['def r'+str(i)+' : Reading := ⟨'+str(r['usdMillion'])+', '+str(r['rate'])+'⟩']
    lines+=['def labels : List String := '+json.dumps([p['status'] for p in ps[1:]])]
    lines+=['def quarterOnly : Reading := ⟨46743,44⟩']
    return '\n'.join(lines)

def bounds(a,p):
    need(a>0 and p>F(1,2),'positive rate')
    return (F(2*a-1)*100/(2*p+1),F(2*a+1)*100/(2*p-1))

def compute(s,check=True):
    d=read(s)
    src=(PROJECT/TEMPLATE).read_text().replace('@SOURCE@',sources(d))
    emit(PROJECT/MODEL,src,check)
    trace=['import ReportModels.Joint','open ResearchCore.JointResearch ReportModels.Joint',
           'def outQ (key : String) (n : ℚ) : IO Unit := IO.println s!"RAT|{key}|{n.num}|{n.den}"',
           'def outB (key : String) (n : Bool) : IO Unit := IO.println s!"BOOL|{key}|{n}"']
    outputs=[]
    def verify(key,expr,v):
        b=type(v) is bool
        trace.append('#eval out'+('B' if b else 'Q')+' "'+key+'" ('+expr+')')
        outputs.append(dict(id=key,type='bool' if b else 'rat',expected=v if b else q(F(v))))
    for i,n in enumerate(d['phillip']):
        verify('close'+str(i),'adjusted p'+str(i),n['adjusted'])
        if i:
            a=d['phillip'][i-1]
            verify('match'+str(i),f'transition p{i-1} p{i}',F(a['target'],a['basis'])==F(n['prev'],n['basis']))
            verify('label'+str(i),f'labelCheck p{i-1} p{i} "{n["status"]}"',True)
            n['change']=str(100*(F(n['adjusted'])/F(a['adjusted'])-1))
    idx={r['id']:'p'+str(i) for i,r in enumerate(d['phillip'])}
    idx.update({r['id']:k for r,k in zip(d['dbs'],['may','nov'])})
    for i,pair in enumerate(d['pairs']):
        verify('pair'+str(i),'adjusted '+idx[pair['b']]+' - adjusted '+idx[pair['a']],pair['delta'])
    for i,x in enumerate(d['official']['revenue']):
        a,p=x['usdMillion'],x['rate']
        lo,hi=bounds(a,p)
        x.update(low=str(lo),high=str(hi),implied=str(F(100*a,p)))
        verify('low'+str(i),f'lower r{i}',lo)
        verify('high'+str(i),f'upper r{i}',hi)
    rev=d['official']['revenue']
    d['bridges']=[]
    for i,j,scale in [(0,1,F(1)),(1,2,F(1)),(2,3,F('1.04')),(2,3,F(1)),
                     (4,5,F('1.11')),(4,5,F(1)),(5,6,F('1.11')),(5,6,F(1))]:
        a,b=rev[i],rev[j]
        low,high=(scale-F('.005'),scale+F('.005')) if scale>1 else (scale,scale)
        left=F(a['low'])*low;right=F(a['high'])*high
        bottom=F(b['low']);top=F(b['high'])
        need(left<=right and bottom<=top,'ordered intervals')
        d['bridges'].append(dict(i=i,j=j,scale=str(scale),left=str(left),right=str(right),
             gap=str(max(F(0),left-top,bottom-right)),overlap=max(left,bottom)<=min(right,top)))
    metrics={}
    def stat(key,expr,x):
        metrics[key]=str(x);verify(key,expr,x)
    stat('fy26sales','fy26Sales',F('1.05')*F('1.04'))
    stat('fy26nominal','fy26Profit 3',F('.97')**2*F('1.10'))
    stat('fy27sales','fy27Sales',F('1.12')*F('1.11')**2)
    stat('fy27profit','fy27Profit',F('1.04')*F('1.17')*F('1.11'))
    stat('old','old26',F(215938,1)/F('1.01')/F('1.04'))
    stat('gap','lower r5 * (1105/1000) - upper r6',F(d['bridges'][-2]['gap']))
    stat('q4','remaining',int(d['dbs'][1]['sales'])-rev[-1]['usdMillion'])
    stat('example','afterAugust',345000*F('1.11')**2)
    stat('alternative','nineBase',F(29368100,70))
    for i,k in enumerate(['may','nov']):
        ds=d['dbs'][i];other=d['phillip'][14+2*i];r=rev[4+2*i]
        stat(k+'Gap',f'(p{14+2*i}.target / {k}.target - 1)*100',100*(F(other['target'],ds['target'])-1))
        stat(k+'Upside',f'({k}.target / ReportModels.'+('DBSMayPB.src_quote' if not i else 'NVDAInvestment.src_price')+' - 1)*100',
             100*(ds['target']/F(ds['price'])-1))
        ds.update(peer=other['id'],maxRevenue=str(F(r['high'])*(F('1.115') if i==0 else 1)))
    for cut in (20261118,20261120,20261123):
        for name,r in [('nov',d['dbs'][1]),('p16',d['phillip'][16])]:
            verify(name+str(cut),f'online {cut} {name}',max(int(r[k].replace('-','')) for k in ('day','quoteDay') if k in r)<=cut)
    d['metrics']=metrics
    return d,outputs,'\n'.join(trace)+'\n'

def names():
    return [n for path in (CORE,MODEL) for n in public_theorems(PROJECT/path,path[:-5].replace('/','.'))]

def current(s):
    d,outputs,src=compute(s)
    v=json.loads((s.root/CERT).read_text());out=s.root/'verification'
    need(v['success'] and v['digest']==sha(s.root/OUT) and d==json.loads((s.root/OUT).read_text()),'joint ledger')
    need(v['files']=={p:sha(PROJECT/p) for p in FILES} and v['logs']=={p:sha(out/p) for p in LOGS},'joint code')
    need(v['outputs']==len(outputs) and src==(out/LOGS[1]).read_text(),'joint trace')
    need(list(v['proofs'])==names() and all(set(p)<=ALLOWED_AXIOMS for p in v['proofs'].values()),'joint proofs')
    return d,v

def verify(s):
    out=s.root/'verification'
    d,outputs,src=compute(s,False)
    runner=Runner(PROJECT,out,'joint')
    runner.run(['lake','build','ReportModels.Joint'],'build')
    proofs=runner.audit('ReportModels.Joint',names(),out/LOGS[0])
    (out/LOGS[1]).write_text(src)
    runner.execute(out/LOGS[1],outputs)
    write_json(s.root/OUT,d)
    write_json(s.root/CERT,dict(at=now(),success=True,proofs=proofs,digest=sha(s.root/OUT),
         files={p:sha(PROJECT/p) for p in FILES},logs={p:sha(out/p) for p in LOGS},
         outputs=len(outputs),limits='Conditional same-basis and revision chronology tests, not return forecasts.'))
    current(s);print(len(proofs),'theorems',len(outputs),'checks')

if __name__=='__main__':
    s=Store()
    try:verify(s)
    finally:s.close()
