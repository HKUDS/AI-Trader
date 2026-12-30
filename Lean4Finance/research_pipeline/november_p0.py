"""Rebuild and verify DBS's four P0 layers, with no change to prior certificates."""
from fractions import Fraction as F
from itertools import product
import re,json
from .november_evidence import policy,evidence,H,RULES,EVIDENCE
from .november_policy import rejection_file
from .november_global import need,sha
from .store import PROJECT,Store,write_json,now
from .verification_helpers import Runner,ALLOWED_AXIOMS
from .verify_investment_chain import public_theorems
from .generate_company_revisions import q

FILES=['ResearchCore/MetricPolicy.lean']+['ReportModels/November'+x+'.lean' for x in ('Support','Mechanism','Interventions','Robust')]
CODE=FILES+['research_pipeline/november_'+x+'.py' for x in ('policy','evidence','p0')]+['research_pipeline/verification_helpers.py','research_pipeline/verify_investment_chain.py']
MODULE='ReportModels.NovemberRobust'
OUT='november_p0.json'
CERT='verification/november_p0_result.json'
LOGS=['RejectNovemberPolicy.lean','NovemberP0Trace.lean','NovemberP0Axioms.lean']+['november_p0_'+x+'.log' for x in ['build','invalid','axioms','execution']]
def names():
    return [t for f in FILES for t in public_theorems(PROJECT/f,f[:-5].replace('/','.'))]

def check_sets(e):
    # One bit per candidate evidence subset. Compute reachability independently
    # of the set-product minimizer and check both directions for every goal.
    total=1<<len(H);all_bits=(1<<total)-1
    truth={k:all_bits for k in EVIDENCE}
    for i,k in enumerate(H):
        stride=1<<i
        truth[k]=(all_bits//((1<<stride)+1))<<stride
    def conj(keys):
        result=all_bits
        for k in keys:result&=truth[k]
        return result
    def dnf(clauses):
        result=0
        for branch in clauses:result|=conj(branch)
        return result
    for k,clauses in RULES.items():
        truth[k]=dnf(clauses)
        need(truth[k]==dnf(e['nodes'][k]['minimal']),'unsupported path '+k)
        e['nodes'][k]['assignments']=truth[k].bit_count()
    return total

def compute(s):
    d,p=policy(s);e=evidence(d);e['total']=check_sets(e)
    value=lambda k:F(p['metrics'][k]['value'])
    q0=value('quote');peg=value('pe');backlog=value('industry')*1000000
    s0=F(d['worlds']['smooth']['shares'])
    j0=value('t126')/12;j1=value('t127')/12
    caps=[q0*(1+value(k)/100) for k in ('large','small')]
    src=['import '+MODULE,
        'open ReportModels.NovemberMechanism ReportModels.NovemberInterventions ReportModels.NovemberRobust',
        'def emit (k : String) (v : ℚ) : IO Unit := IO.println s!"RAT|{k}|{v.num}|{v.den}"']
    expected=[]
    def check(key,expr,z):
        expected.append(dict(id=key,type='rat',expected=q(z)))
        src.append(f'#eval emit "{key}" ({expr})')
    # Intervene upstream, not on the desired output. This deliberately
    # reproduces one point from disclosed forecasts for an arithmetic check.
    params=dict(realize=F('.8'),procure=F('.5'),capture=F('.5'),fund=F('.8'),ready=F('.77445'),
              memory=F(309780),pack=F(309780),price=F(1),other=value('t90'),scope=F(0))
    trials=[]
    for cut in ['base',*params,'zero']:
        z=params.copy()
        if cut in ['price','scope','other']:z[cut]={'price':F('.9'),'scope':F(1),'other':z['other']-1}[cut]
        elif cut=='zero':z['fund']=0
        elif cut!='base':z[cut]/=2
        expr='calibrated' if cut=='base' else '(finance 0)' if cut=='zero' else '(intervene .'+cut+')'
        vals={};flow=backlog
        for key,field in zip(['realize','procure','capture','fund','ready'],['released','procurement','awards','funded','eligible']):
            flow*=z[key];vals[field]=flow;check(cut+field,field+' '+expr+'.funnel',flow)
        qty=min(z['memory'],z['pack'],flow)
        sale=z['other']+z['price']*qty-z['scope']
        gp=sale-(F(126123)+qty/4)
        income=gp-51803-80971
        price=peg*(income+j0-j1)/s0
        stage=dict(units=qty,sales=sale,gross=gp,ebitda=gp-51803,net=income,cfo=income-39441,
                   cyProfit=income+j0-j1,eps=price/peg,target=price,returnPct=100*(price/q0-1))
        for key,y in stage.items():check(cut+key,key+' '+expr,y)
        fcf=income-39441-value('t151');check(cut+'cash','freeCash '+expr+' true',fcf)
        trials.append(dict(cut=cut,inputs={k:str(v) for k,v in z.items()},values={k:str(v) for k,v in {**vals,**stage,'fcf':fcf}.items()},
            large=price>caps[0],small=price>caps[1],meets=sale>=value('t91')))
    cuts=[]
    for i,h in enumerate(caps):
        passing=(h*s0/peg-j0+j1-params['other']+126123+51803+80971)/(F('.75')*(F(309780)/params['fund']))
        cuts.append(str(passing));check('fundCut'+str(i),'fundCut '+str(bool(i)).lower(),passing)
    repairs=[]
    for i,j,k,pay in product(range(3),range(3),range(3),range(2)):
        a=[value('t126'),value('t125')*(1+value('t132')/100),value('t90')*value('t168')/100][i]
        b=[value('t127'),a*(1+value('t133')/100),value('t91')*value('t169')/100][j]
        denom=[s0,(a*value('t200')+11*b*value('t201'))/(q0*12),value_cap(d)/q0][k]
        div=q0*value('yield')/100 if pay else 0
        label=f'{i}{j}{k}{pay}'
        route=['.reported','.byGrowth','.byMargin']
        args=' '.join([route[i],route[j],['.fixed','.refreshed','.spot'][k]])
        center=peg*(a+11*b)/(12*denom)
        check(label+'.price','revisedPrice '+args+' (ReportModels.NovemberAttribution.profit28 '+route[i]+' '+route[j]+' / 12)',center)
        cutoffs=[];funding=[]
        for m,h in enumerate(caps):
            cutoff=(b+a/12)-(h-div)/peg*denom
            check(label+'.cut'+str(m),'needJanBelow '+args+' '+str(bool(pay)).lower()+' '+str(bool(m)).lower(),cutoff)
            need(0<b/12<cutoff<b,'invalid calendar region')
            cutoffs.append(str(cutoff))
            drop=(center+div-h)*denom/peg
            fc=F(4,5)-drop*12/11/F('.75')/387225
            funding.append(str(fc))
            check(label+'.funding'+str(m),'fundingFloor '+args+' '+str(bool(pay)).lower()+' '+str(bool(m)).lower(),fc)
            need(0<fc<F('0.8'),'funding domain')
        repairs.append(dict(id=label,profit27=str(a),profit28=str(b),shares=str(denom),div=str(div),
            center=str(center),pct=str(100*((center+div)/q0-1)),bounds=cutoffs,funding=funding))
    worst=[min(repairs,key=lambda r:F(r['bounds'][m])) for m in range(2)]
    need(all(r['id']=='1120' for r in worst),'worst not attained')
    need(all(max(repairs,key=lambda r:F(r['funding'][m]))['id']=='1120' for m in range(2)),'funding worst')
    info=dict(source=d['pdf'],typed=p,evidence=e,interventions=trials,cuts=cuts,repairs=repairs,
              worst=worst[0]['bounds'],quote=str(q0),shares=str(s0))
    return info,expected,'\n'.join(src)+'\n'

def value_cap(d):
    return F(d['blocks'][33]['text'])*1000

def verify(s):
    runner=Runner(PROJECT,s.root/'verification','november_p0')
    out=runner.out
    doc,outputs,trace=compute(s)
    write_json(s.root/OUT,doc)
    runner.run(['lake','build',MODULE],'build')
    f=out/LOGS[0];f.write_text(rejection_file())
    pr,log=runner.run(['lake','env','lean',str(f)],'invalid',False)
    rejects=list(map(int,re.findall('RejectNovemberPolicy.lean:([0-9]+):[0-9]+: error: (?:Application type mismatch|Type mismatch)',log)))
    need(pr.returncode and log.count('error:')==10 and rejects==list(range(3,13)),'type injection failure '+log[:350])
    proofs=runner.audit(MODULE,names(),out/LOGS[2])
    (out/LOGS[1]).write_text(trace);runner.execute(out/LOGS[1],outputs)
    result=dict(success=True,time=now(),digest=sha(s.root/OUT),files={f:sha(PROJECT/f) for f in CODE},
          logs={f:sha(out/f) for f in LOGS},proofs=proofs,outputs=len(outputs),type_rejections=len(rejects),
          limitations='Conditional certificates, no external validation of the estimates or causal identification.')
    write_json(s.root/CERT,result)
    print('Verified',len(proofs),len(outputs),len(rejects))

def current(s):
    doc,outputs,trace=compute(s)
    c=json.loads((s.root/CERT).read_text());out=s.root/'verification'
    need(c['success'] and sha(s.root/OUT)==c['digest'] and json.loads((s.root/OUT).read_text())==doc,'manifest')
    need(c['files']=={f:sha(PROJECT/f) for f in CODE} and c['logs']=={f:sha(out/f) for f in LOGS},'artifacts')
    need(list(c['proofs'])==names() and all(set(ax)<=ALLOWED_AXIOMS for ax in c['proofs'].values()),'proof check')
    need(len(outputs)==c['outputs'] and trace==(out/LOGS[1]).read_text() and (out/LOGS[0]).read_text()==rejection_file(),'executable')
    return doc,c

if __name__=='__main__':
    s=Store()
    try:verify(s);current(s)
    finally:s.close()
