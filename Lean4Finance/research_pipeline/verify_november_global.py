"""Check exact rational outputs of the compiled model and reconstruct the masks from the PDF cells."""
from fractions import Fraction as F
import json
from .store import PROJECT,Store,write_json,now
from .november_global import CORE,TABLE,MODEL,OUT,generate,need,sha,number,NAMES
from .verification_helpers import Runner,ALLOWED_AXIOMS
from .verify_investment_chain import public_theorems
from .verify_source_audit import current as local_certificate

RESULT='verification/november_global_result.json'
TESTS=['november_global_build.log','november_global_axioms.log','november_global_execution.log',
       'NovemberAxioms.lean','NovemberExecution.lean']
FILES=['research_pipeline/november_global.py','research_pipeline/verify_november_global.py',
       'research_pipeline/verification_helpers.py','research_pipeline/verify_investment_chain.py',
       'research_pipeline/source_audit.py','lake-manifest.json','lean-toolchain','lakefile.toml']
MODULE='ReportModels.NovemberGlobal'

def names():
    return [t for f in [CORE,TABLE,MODEL] for t in public_theorems(PROJECT/f,f[:-5].replace('/','.'))]

def independent(doc):
    """Recompute a second way. Ratios use output/base bounds, and earnings add
    the eleven-month subtotal before the one-month replacement."""
    rows=doc['rows'];b=doc['blocks'];value=lambda i:number(b[i]['text'])
    by_id={};failed=[]
    for r in doc['rules']:
        a,y,rate=map(value,r['blocks']);k=(100 if r['key'].startswith('yoy') else 0)+rate
        lo=100*(y-F(1,2))/(a+F(1,2));hi=100*(y+F(1,2))/(a-F(1,2))
        feasible=max(lo,k-F(1,20))<=min(hi,k+F(1,20))
        need(feasible==r['keep'],r['key'])
        if not feasible:failed.append(r['key'])
        need([a,y,k/100,F(1,2),F(1,2),F(1,2000)]==list(map(F,r['box'])),'wrong inputs '+r['key'])
        if feasible:need(abs(100*y/a-k)<=F(1,20),'no common center')
        by_id[r['key']]=(a if feasible else 100*y/k)
    need(len(failed)==16,'unexpected conflicts')
    q=value(22);p27=value(126);p28=value(127);expect={}
    # Compare fiscal EPS = quote / fiscal PE, then use annual profit divided by EPS.
    shares=(p27/(q/value(200))+11*p28/(q/value(201)))/12
    div=q*value(43)/100
    for label,w in doc['worlds'].items():
        z={k:(v if isinstance(v,bool) else F(v)) for k,v in w.items()}
        j=z['jan28'];earn=(p28-j)+p27/12
        need(0<=j<=p28 and z['jan27']==p27/12 and z['shares']==shares and z['income']==earn,label)
        div=F(0) if label.startswith('zero') else q*value(43)/100
        need(z['dividend']==div and z['eps']*shares==earn and z['target']==13*z['eps'],label)
        need((z['pct']+100)*q==100*(z['target']+div),label)
        for k,h in [('large',110),('small',115)]:
            need(z[k]==(100*13*earn>(h*q-100*div)*shares),label+'/'+k)
        expect[label]=z
    for key,bound in [('zeroLarge','0.693'),('zeroSmall','0.7245')]:
        need(expect[key]['eps']*value(48)==F(bound)*q,'ratio at zero dividend')
    need(expect['edge']['pct']==10 and expect['smallEdge']['pct']==15,'strict crossing')
    need(expect['smooth']['small'] and not expect['edge']['large'],'both sides')
    need(expect['forward']['eps']*value(48)==q and expect['published']['target']==value(28),'target isolation')
    need(72*value(91)<=100*value(103)<=73*value(91),'gross margin')
    need(value(139)+value(151)==358150,'conditional cash bridge')
    return by_id,expect

def evaluation(doc):
    bases,worlds=independent(doc)
    ln=['import '+MODULE,'open ResearchCore.GlobalThesis ReportModels.NovemberTable ReportModels.NovemberGlobal',
        'def reportRat (k : String) (v : ℚ) : IO Unit := IO.println s!"RAT|{k}|{v.num}|{v.den}"',
        'def reportBool (k : String) (v : Bool) : IO Unit := IO.println s!"BOOL|{k}|{v}"']
    outputs=[]
    def check(key,expr,value):
        boolean=type(value) is bool
        ln.append('#eval report'+('Bool' if boolean else 'Rat')+' "'+key+'" ('+expr+')')
        outputs.append(dict(id=key,type='bool' if boolean else 'rat',
               expected=value if boolean else dict(numerator=value.numerator,denominator=value.denominator)))
    for row in doc['rows']:
        for j,raw in enumerate(row['raw']):
            expr=f'(printed[{row["row"]}]!.2[{j}]!)'
            key=f'table.{row["row"]}.{j}'
            if raw=='nm':check(key,expr+'.isNone',True)
            else:check(key,expr+'.get!',number(raw))
    for i in range(5):
        for j,k in enumerate(NAMES):
            key=f'amounts.fy{24+i}.{k}';check(key,key,F(doc['rows'][2*j]['values'][i]))
    for r in doc['rules']:
        k=r['key'];check(k+'.mask','kept .'+k,r['keep'])
        check(k+'.base','baseNeeded .'+k+' amounts',bases[k])
    for k,code in [('smooth','smooth'),('edge','edge'),('smallEdge','smallEdge'),('forward','matching'),('published','atPublished'),('zeroLarge','zeroLarge'),('zeroSmall','zeroSmall')]:
        for field,expr in [('jan27',code+'.jan27'),('jan28',code+'.jan28'),('income',code+'.cyProfit'),
               ('shares',code+'.shares'),('eps','cyEPS '+code),('target','target market '+code),('dividend',code+'.dividend'),
               ('pct',f'((target market {code} + {code}.dividend)/market.quote - 1) * 100')]:
            check(k+'.'+field,expr,worlds[k][field])
        for cap,field in [('true','small'),('false','large')]:
            check(k+'.'+field,'decide (market.quote * (1 + threshold market '+cap+' / 100) < target market '+code+' + '+code+'.dividend)',worlds[k][field])
    for key,v in [('quote',F('125.53')),('forwardPE',F('8.19')),('targetPE',13),('large',10),('small',15)]:
        check('market.'+key,'market.'+key,v)
    return '\n'.join(ln)+'\n',outputs

def current(s,doc):
    cert=json.loads((s.root/RESULT).read_text())
    need(cert['success'] and cert['source']==sha(s.root/OUT),'ledger digest')
    need(cert['files']=={f:sha(PROJECT/f) for f in FILES},'audit code')
    need(cert['logs']=={f:sha(s.root/'verification'/f) for f in TESTS},'verification logs')
    need(list(cert['proofs'])==names() and all(set(ax)<=ALLOWED_AXIOMS for ax in cert['proofs'].values()),'theorem coverage')
    need(cert['local']==local_certificate(s)['ledger_sha256'],'source slices')
    code,outputs=evaluation(doc)
    need(len(outputs)==cert['outputs'] and code==(s.root/'verification/NovemberExecution.lean').read_text(),'evaluation')
    return cert

def main():
    s=Store()
    try:
        out=s.root/'verification'
        write_json(s.root/RESULT,dict(success=False,started=now()))
        doc=generate(s)
        runner=Runner(PROJECT,out,'november_global')
        runner.run(['lake','build',MODULE],'build')
        proof=runner.audit(MODULE,names(),out/'NovemberAxioms.lean')
        code,outputs=evaluation(doc)
        file=out/'NovemberExecution.lean';file.write_text(code)
        runner.execute(file,outputs)
        cert=dict(success=True,at=now(),source=sha(s.root/OUT),local=local_certificate(s)['ledger_sha256'],
              files={f:sha(PROJECT/f) for f in FILES},logs={f:sha(out/f) for f in TESTS},proofs=proof,
              outputs=len(outputs),strict='UNSAT under the declared same-basis interpretation',
              counterexample_all_original=False,reconciled='SAT with witnesses on both sides, no published target locked',
              common_eps='conditional BUY threshold, exact target rejected',given_target='both BUY thresholds',
              semantics='Independent semantic review outstanding. Not empirical validation.')
        write_json(s.root/RESULT,cert)
        current(s,doc)
        print(dict(verified=len(proof),outputs=len(outputs),pages=7,blocks=len(doc['blocks'])))
    finally:s.close()

if __name__=='__main__':main()
