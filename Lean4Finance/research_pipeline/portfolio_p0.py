"""Per-issue P0 runs. All inputs come from frozen, revalidated English NVDA readings."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
import json,re
from .store import Store,PROJECT,write_json,now
from .source_audit import generate as audit,sha
from .verify_source_audit import current as review
from .november_global import need
from .november_p0 import current as november
from .portfolio_evidence import ledger,SPECS
from .generate_company_revisions import rat,q
from .generate_thesis import generate as stress,read_case
from .verify_thesis import current as stress_current
from .thesis_search import point,encode
from .verification_helpers import Runner,ALLOWED_AXIOMS
from .verify_investment_chain import public_theorems

MOD='ReportModels.OtherReports'
LEAN=['ResearchCore/ReportRoutes.lean','ReportModels/OtherReports.lean']
FILES=LEAN+['research_pipeline/portfolio_evidence.py','research_pipeline/portfolio_p0.py',
            'research_pipeline/verification_helpers.py','research_pipeline/verify_investment_chain.py']
LOGS=['PortfolioTypeErrors.lean','PortfolioAxioms.lean','PortfolioEval.lean']+['portfolio_'+k+'.log' for k in ('build','invalid','axioms','execution')]
OUT='portfolio_p0.json'
CERT='verification/portfolio_p0_result.json'

def names():
    return [k for file in LEAN for k in public_theorems(PROJECT/file,file[:-5].replace('/','.'))]

def type_controls():
    return """import ReportModels.OtherReports
open ResearchCore.ReportRoutes ReportModels.OtherReports
example (x : Input .inventoryFY26 .salesChange .displayed) := impliedMargin x approximateCut
example (x : Input .blackwellFY26 .salesChange .displayed) (p : Input .inventoryFY26 .profitChange .displayed) := impliedMargin x p
example (x : Input .guidanceFY24 .salesChange .displayed) (p : Input .rollFY27 .profitChange .displayed) := impliedMargin x p
example (x : Input .rollFY27 .book .scenario) := bookPrice x ⟨20,"wrong issuer"⟩
example (x : Input .mayFYApr27 .price .scenario) := bookPrice x ⟨20,"price as book"⟩
example (x : Input .mayFYApr27 .book .scenario) (m : Input .mayFYApr27 .wacc .displayed) := bookPrice x m
"""

def trials(d,t,grid,emit):
    """One-at-a-time diagnostics using existing, explicitly hypothetical stress axes.
    The DBS valuation peg stays fixed in every operating intervention."""
    spec=t['spec'];slug=t['slug']
    chosen=[(0,)*6]
    for i,(key,_,levels) in enumerate(spec['axes']):
        if key=='multiple':continue
        for j in range(1,len(levels)):
            chosen.append(tuple(j if k==i else 0 for k in range(6)))
    outputs=[]
    for ix in chosen:
        pt=point(spec,ix);v=grid[ix];label=''.join(map(str,ix))
        expr='('+t['module']+'.make ⟨'+','.join(map(rat,pt.values()))+'⟩)'
        values={'sales':'sales '+expr+'.ops','net':'net '+expr+'.ops','fcf':'fcf (cash '+expr+') (net '+expr+'.ops)',
                'target':'target '+expr,'hurdle':expr+'.hurdle'}
        for k,code in values.items():emit(slug+label+k,code,v[k])
        outputs.append(dict(label='校准基准' if not any(ix) else next(spec['axes'][j][1]+' = '+spec['axes'][j][2][i] for j,i in enumerate(ix) if i),
               values={k:str(v[k]) for k in values},passes=v['pass'],direction=v['premise'],point={k:str(x) for k,x in pt.items()}))
    return outputs

def book_cases(x,emit):
    rows=[];q0=x['quote'];shares=x['marketCap']*1000/q0
    for i,(basis,profit) in enumerate([('printed',x['netPlan']),('salesMargin',x['salesPlan']*x['margin']/100),
        ('growthMargin',x['salesBase']*(1+x['growth']/100)*x['margin']/100)]):
        for paid in (False,True):
            d=x['dps'] if paid else 0
            b=q0/x['openingPB']+profit/shares-x['dps']
            tp=b*x['peg'];cuts=[]
            label='book'+str(i)+str(int(paid))
            emit(label+'price','mayPrice .'+basis+' 0',tp)
            for k in ['large','small']:
                cut=(q0*(1+x[k]/100)-d)/x['peg']-b
                cuts.append(str(cut))
                emit(label+k,'equityCut .'+basis+' '+str(paid).lower()+' '+str(k=='small').lower(),cut)
            rows.append(dict(basis=basis,paid=paid,profit=str(profit),book=str(b),target=str(tp),cuts=cuts,
                    total=str(100*((tp+d)/q0-1))))
    proxy=q0/x['forwardPB']*x['peg'];emit('may.market','forwardProxy',proxy)
    return dict(rows=rows,proxy=str(proxy),worst=[str(max(F(r['cuts'][j]) for r in rows)) for j in (0,1)])

def terminal_cases(slug,x,spec,emit):
    """Illustrative cash bridges only. Never set a target or a broker rating from this component."""
    axes={k:list(map(F,v)) for k,_,v in spec['axes']}
    rates=axes.get('g',[x.get('growth',0)/100])
    rolls=axes.get('roll',[F(1)])
    rows=[]
    for idx,(g,carry,adjust) in enumerate(product(rates,rolls,(False,True))):
        s0=x.get('oldWacc',x['wacc'])-x.get('oldGrowth',100*g)
        s1=x['wacc']-100*g
        need(0<s0 and 0<s1,'invalid spread')
        c=carry*(1+x['profitDelta']/100 if adjust else 1)
        mult=(c/s1)/(1/s0)
        key=slug+'.terminal'+str(idx)
        emit(key,'terminalRatio '+rat(c)+' '+rat(s0)+' '+rat(s1),mult)
        r=dict(g=str(g*100),carry=str(carry),adjust=adjust,cash=str(c),multiple=str(mult),
               cut=str(s1/s0),state=('up' if mult>1 else 'down' if mult<1 else 'flat'))
        rows.append(r)
    # Separation of the target comparison from the forward calculations.
    for r in rows:
        r['comparisonOnly']=str(F(r['cut'])*x['target']/x['oldTarget'])
    return dict(rows=rows,counts=dict(Counter(r['state'] for r in rows)),rating=None)

def compute(s):
    a=audit(s);slices=review(s,a)
    _,nc=november(s)
    old=json.loads((s.root/'verification/thesis_result.json').read_text())
    need(stress_current(s,old),'stale scenario model')
    _,legacy,grids=stress(s,True)
    cases={d['slug']:d for d in legacy}
    code=['import '+MOD,'open ResearchCore.Thesis ResearchCore.ReportRoutes ReportModels.OtherReports',
          'def emitQ (k : String) (x : ℚ) : IO Unit := IO.println s!"RAT|{k}|{x.num}|{x.den}"']
    outputs=[]
    def emit(key,expr,z):
        code.append(f'#eval emitQ "{key}" ({expr})')
        outputs.append(dict(id=key,type='rat',expected=q(z)))
    reports={}
    for d in a['reports']:
        slug=d['slug']
        if slug=='dbs-nov':continue
        t=cases[slug];spec=t['spec'];read,x,_=read_case(s,slug,spec)
        need(read['source_sha256']==d['source_sha256'] and t['source_id']==d['source_id'],'incorrect issue')
        book=slug=='dbs-may';l=ledger(d,read)
        if book:
            need(x['peg']==20 and x['large']==10 and x['small']==15,'valuation regime')
        else:
            need(not {'large','small','peg'}&x.keys(),'policy transfer')
            need((l['metrics']['profitDelta']['precision']=='approximate')==(slug=='inventory'),'approximation')
        r={k:d[k] for k in ['slug','date','period','publisher','source_id','source_sha256','theme']}
        r.update(l)
        r.update(spec=SPECS[slug],mechanism=spec['mechanism'],assumptions=spec['assumptions'],missing=spec['missing'],unit=spec['unit'],
          method=spec['method'],rule=spec['rule'],grid=len(grids[slug]),salesConflicts=[n['id'] for n in d['nodes'] if n['status']=='conflict'],
          operating=trials(d,t,grids[slug],emit),
          variants=book_cases(x,emit) if book else terminal_cases(slug,x,spec,emit),
          ratingVerified=False,originalTargetProved=False,
          comparison=str(x['target']/x['oldTarget']) if not book else str(x['target']/x['peg']))
        reports[slug]=r
    need(set(reports)==set(SPECS),'five report coverage')
    return dict(reports=reports,november=nc['digest'],slices=slices['ledger_sha256'],legacy=old['manifest_sha256']),outputs,'\n'.join(code)+'\n'

def current(s):
    d,outputs,code=compute(s)
    out=s.root/'verification';c=json.loads((s.root/CERT).read_text())
    need(c['success'] and c['data']==sha(s.root/OUT) and d==json.loads((s.root/OUT).read_text()),'data integrity')
    need(c['files']=={k:sha(PROJECT/k) for k in FILES} and c['logs']=={k:sha(out/k) for k in LOGS},'source integrity')
    need(c['outputs']==len(outputs) and (out/LOGS[2]).read_text()==code and type_controls()==(out/LOGS[0]).read_text(),'output coverage')
    need(list(c['proofs'])==names() and all(set(v)<=ALLOWED_AXIOMS for v in c['proofs'].values()),'proof audit')
    return d,c

def verify(s):
    d,outputs,code=compute(s)
    out=s.root/'verification';runner=Runner(PROJECT,out,'portfolio')
    runner.run(['lake','build',MOD],'build')
    path=out/LOGS[0];path.write_text(type_controls())
    proc,msg=runner.run(['lake','env','lean',str(path)],'invalid',False)
    rejects=re.findall(r'PortfolioTypeErrors.lean:(\d+):\d+: error: (?:Application type mismatch|Type mismatch)',msg)
    need(proc.returncode and list(map(int,rejects))==list(range(3,9)) and msg.count('error:')==6,'type guards '+msg[:450])
    proofs=runner.audit(MOD,names(),out/LOGS[1])
    (out/LOGS[2]).write_text(code);runner.execute(out/LOGS[2],outputs)
    write_json(s.root/OUT,d)
    write_json(s.root/CERT,dict(success=True,data=sha(s.root/OUT),proofs=proofs,at=now(),outputs=len(outputs),
        files={k:sha(PROJECT/k) for k in FILES},logs={k:sha(out/k) for k in LOGS},rejected=len(rejects),
        scope='Conditional models on 1 PDF and 4 public notes. No issuer policy imputed, no held-out or independent semantic acceptance.'))
    print('verified',len(proofs),len(outputs),len(rejects))
if __name__=='__main__':
    s=Store()
    try:verify(s);current(s)
    finally:s.close()
