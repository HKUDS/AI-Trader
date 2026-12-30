"""Emit only registered symbols, numbers and hash identifiers. No Lean fragments from documents."""
from .ontology import ensure,PROJECT
from .verification_helpers import ALLOWED_AXIOMS
from .c4_document import key,sha
from .store import write_json
from fractions import Fraction as F
from pathlib import Path
import re,subprocess,json

def rat(x):
    x=F(x)
    return f'({x.numerator}/{x.denominator} : ℚ)'
def day(s):return int(s.replace('-','')) if s!='unknown' else 0
def expression(f,i):
    calls={x['id']:x for x in f['calls']}
    def expr(h):
        if h not in calls:return rat(f['nodes'][h]['value'])
        c=calls[h]
        return '('+c['lean']+' '+' '.join(expr(z) if z in calls else rat(v) for z,v in zip(c['inputs'],c['args']))+')'
    return expr(i)

def obligations(f):
    for c in f['calls']:
        yield c['id'],expression(f,c['id'])+' = '+rat(c['value']),'decide +kernel'
    for j,row in enumerate(f['properties']):
        if row['kind'] in ('reported_beat','peer_print'):
            actual,reference=[rat(f['nodes'][v]['value']) for v in row['inputs']]
            yield 'property'+str(j),actual+(' > ' if row['higher'] else ' ≤ ')+reference,'decide +kernel'
        elif row['kind']=='margin_ratio':
            ds,dp=[rat(f['nodes'][v]['value']) for v in row['inputs']]
            yield 'property'+str(j),'∀ s p : ℚ, 0 < s → revised p '+dp+' / revised s '+ds+' = p / s * ((1+'+dp+'/100)/(1+'+ds+'/100))','intro s p hs; apply margin_ratio _ _ _ _ hs; decide +kernel'
        elif row['kind']=='fulfillment':
            yield 'property'+str(j),'∀ s o c : ℚ, s < o → (s < fulfill o c ↔ s < c)','intro s o c h; exact delivery_repair s o h c'
    for j,c in enumerate(f['controls']):
        obj='⟨'+','.join(map(rat,c['box']))+'⟩'
        if c['witness']:
            stmt='Feasible '+obj;body='exact ⟨'+','.join(map(rat,c['witness']))+', by unfold InBox inside; decide +kernel, by decide +kernel⟩'
        else:stmt='MinimalConflict '+obj;body='apply separated <;> decide +kernel'
        yield 'table'+str(j),stmt,body
    for j,r in enumerate(f['rules']):
        p,t,h=[rat(f['nodes'][i]['value']) for i in r['inputs']]
        gap=rat(r['gap'])
        pred='Clears '+p+' '+t+' '+h
        yield 'cut'+str(j),'∀ d : ℚ, '+pred+' d ↔ '+gap+' < d','intro d; unfold Clears; constructor <;> intro h <;> linarith'
        if r.get('peg'):
            mult=rat(f['nodes'][r['peg']]['value'])
            yield 'base'+str(j),('∀ d v : ℚ, Clears '+p+' ('+mult+' * v) '+h+' d ↔ ('+p+' * (1+'+h+'/100)-d)/'+mult+' < v'),'intro d v; apply value_iff; decide +kernel'
        if F(r['gap'])<0:
            yield 'floor'+str(j),'Forced (fun d => 0 ≤ d) ('+pred+')','apply dividend_floor; decide +kernel'
    for k,n in f['nodes'].items():
        if n.get('concept')=='meta.date' and n['role']=='market' and n['origin']=='pattern' and f['date']!='unknown':
            rel='>' if n['period']>f['date'] else '≤'
            yield 'time'+k,f"({day(n['period'])} : Nat) {rel} {day(f['date'])}",'decide'
def lean(programs,bridges=()):
    lines=['import ResearchCore.ReportBridge','open ResearchCore.SourceAudit ResearchCore.ReportBridge','set_option maxHeartbeats 1800000','namespace Replay']
    names={}
    def emit(name,stmt,body,ref):
        ensure(name not in names and re.fullmatch('[A-Za-z0-9_]+',name),'duplicate or unsafe assertion')
        names[name]=dict(reference=ref,statement=stmt,line=len(lines)+1)
        lines.extend(['theorem '+name+' : '+stmt+' := by','  '+body,'#print axioms '+name])
    for f in sorted(programs,key=lambda x:x['source']):
        for k,s,b in obligations(f):emit('r'+f['source'][:16]+'_'+k,s,b,f['fingerprint'])
    for r in bridges:
        def scope(v):return '(⟨'+','.join('"'+key(x)+'"' for x in v)+'⟩ : Scope)'
        a,b=[scope(v) for v in r['scopes']]
        cond=' '.join([a,b,*map(str,r['dates']),str(r['independent']).lower(),str(r['known']).lower()])
        emit(r['id'],'permits '+cond+' = '+str(r['allowed']).lower(),'decide +kernel',r['id'])
        if r.get('values'):
            prior,stated=r['values']
            op='=' if F(prior)==F(stated) else '≠'
            emit(r['id']+'Printed',rat(prior)+' '+op+' '+rat(stated),'decide +kernel',r['id'])
            if 'conditionalSplit' in r:
                a=r['conditionalSplit']
                expr='ResearchCore.FinancialOntology.preSplit '+rat(prior)+' '+rat(a['ratio'])
                emit(r['id']+'Split',expr+(' = ' if a['aligned'] else ' ≠ ')+rat(stated),'decide +kernel',r['id'])
            if op=='=' and r['allowed'] and r.get('current'):
                x,y,z=map(rat,[prior,stated,r['current']])
                emit(r['id']+'Equivalent','waccBps '+x+' '+z+' = waccBps '+y+' '+z,'decide +kernel',r['id'])
    return '\n'.join(lines+['end Replay','']),names

def verify(out,programs,bridges=()):
    out.mkdir(parents=True,exist_ok=True)
    text,names=lean(programs,bridges)
    spec=dict(inputs={f['source']:f['fingerprint'] for f in programs},goals=names,bridges=list(bridges))
    write_json(out/'obligations.json',spec)
    path=out/'Replay.lean';path.write_text(text)
    p=subprocess.run(['lake','env','lean',str(path)],cwd=PROJECT,capture_output=True,text=True,timeout=440)
    log=p.stdout+p.stderr;(out/'check.log').write_text(log)
    ensure(not p.returncode and 'sorryAx' not in log,'Lean: '+' '.join(x for x in log.splitlines() if 'error' in x)[:520])
    axioms={}
    for k in names:
        m=re.search(r"Replay\."+k+r"['’]? (?:depends on axioms:\s*\[([^\]]*)\]|does not depend on any axioms)",log)
        ensure(m,'missing axiom audit '+k)
        axioms[k]=sorted(set(x.strip() for x in (m[1] or '').split(',') if x.strip()))
        ensure(set(axioms[k])<=ALLOWED_AXIOMS,'axioms')
    ensure(path.read_text()==text and json.loads((out/'obligations.json').read_text())==spec,'spec changed')
    receipt=dict(spec=key(spec),lean=sha(text.encode()),log=sha(log.encode()),axioms=axioms,
        status='kernel_checked' if names else 'no_numeric_obligations',
        limits='Conditional on the anchored interpretation. No certification of the investment opinion or full-text semantics.')
    write_json(out/'receipt.json',receipt)
    return receipt
