"""Evidence-led cluster explanations, no report-specific identifiers or expected counts."""
from audit import *
from model import F,Z,rat
import solve,precision8,cert
def check(keys,atoms):
 s=Z.SolverFor('QF_NRA');s.set(timeout=5000)
 s.add(*[atoms[i] for i in keys])
 res=s.check()
 if res!=Z.sat:return dict(status=str(res))
 m=s.model()
 variables={v.name():m[v] for v in m.decls() if v.arity()==0 and Z.is_real(m[v])}
 if any(not Z.is_rational_value(x) for x in variables.values()):return dict(status='unknown')
 vals={key:str(v.as_fraction()) for key,v in variables.items()}
 sub=[(Z.Real(n),Z.RealVal(x)) for n,x in vals.items()]
 for name in keys:
    expr=Z.simplify(Z.substitute(atoms[name],*sub))
    if not Z.is_true(expr):return dict(status='unknown')
 return dict(status='sat',values=vals)
def impact(ir,ns):
 reached=set(ns)
 changed=True
 while changed:
    prev=len(reached)
    for r in ir['rules']:
        if reached.intersection(r['outputs']):reached.update(r['inputs'])
    for r in ir['tests']:
        if reached.intersection(r['inputs']):reached.update(r['outputs'])
    changed=len(reached)!=prev
 return sorted(n for n in reached if ir['vars'][n]['role'] in ('return','target'))
def compatible(x,reg,core):
 # Require original line identities and equation shape to match, not just shared tags.
 return x['valueLine'] in {reg[n]['ids'][0] for n in core if n.startswith('o_')}
def retest(ir,fixed,probes,work,meta,cores):
 original,_,_,_,reg=solve.symbolic(ir)
 atoms,_,_,_,_=solve.symbolic(fixed)
 matrix=[];proofs={}
 for j,c in enumerate(cores,1):
    if c['status']!='unsat':continue
    keys=c['core'];ns={n for t in keys for n in reg[t]['names']}
    direct={reg[t]['ids'][0] for t in keys if t.startswith('o_')}
    ruleids={t for t in keys if t.startswith('r')}
    rows=[x for x in probes if compatible(x,reg,keys)]
    rec=dict(index=j,core=keys,ids=sorted(direct),impact=impact(ir,ns),status='unresolved',cause=[],note='尚无充分证据定责')
    frozen=check(keys,original)['status']
    rec['minimal']=frozen=='unsat' and all(check([v for v in keys if v!=t],original)['status']=='sat' for t in keys)
    matrix.append(rec)
    if not rec['minimal']:continue
    margins=[x for x in rows if x['kind']=='margin' and x['numerator'] in direct]
    quote=[x for x in rows if x['kind']=='forwardBasis']
    if margins:
        roots=[x for x in margins if x['denominator'] in direct] or margins
        rec.update(status='direct' if any(x['denominator'] in direct for x in margins) else 'propagated',
                   cause=['margin:'+str(x['valueLine']) for x in roots],note='同期间利润率与金额直接不符，其他传导路径不重复计作独立原文错误')
    elif quote:
        rec.update(status='ambiguous',cause=['forward:'+str(x['valueLine']) for x in quote],note='共享 EPS 和报价步长证据不足，保留条件差异')
    for x in rows:
        if x['kind']!='shareBasis' or x['status']!='alternative' or len(ruleids)!=1:continue
        # Bind numerator, denominator and multiple individually to the exact original lines.
        lineNames={reg[t]['ids'][0]:reg[t]['names'][0] for t in keys if t.startswith('o_')}
        if not all(i in lineNames for i in (x['ids'][1],x['ids'][3],x['valueLine'])):continue
        cap,den,mult=[lineNames[i] for i in (x['ids'][1],x['ids'][3],x['valueLine'])]
        rule=next(r for r in ir['rules'] if r['id'] in ruleids)
        if rule['a']!=mult or re.sub(r'[ ()]','',rule['b'])!=cap+'/'+den or rule['op']!='=':continue
        if not all('TTM' in str(ir['vars'][n]['period']).upper() for n in [den,mult]):continue
        replacement=Z.And(Z.Real(den)>0,Z.Real(mult)*Z.Real(den)==Z.RealVal(x['equivalentNumerator']))
        updated={**atoms,rule['id']:replacement}
        # All three printed observations remain constrained.
        proof=check(keys,updated)
        if proof['status']=='sat':
            proofs[rule['id']]=replacement
            rec.update(status='excluded',cause=['perShare:'+str(x['ids'][0])],note='市值化简缺少同一股数依据。按报告价格和公告稀释股数复现，供应商底稿未验证',replacement=str(replacement),witness=proof)
    if work:
        info=[v for n in ns for v in meta.get(n,[])]
        path=precision8.trail(work,[x['address'] for x in info])
        result=check(keys,atoms)
        rec.update(recalc=path,precision=[{i:x.get(i) for i in ('address','step','stored','center','verified')} for x in info])
        if info and all(x['verified'] for x in info) and path['formulas'] and not path['unverified'] and result['status']=='sat':
            rec.update(status='excluded',cause=['cache-as-exact'],note='实际计算路径复算一致。使用单元格本身显示精度后同组等式可满足',witness=result)
 union=sorted({k for r in matrix if r['status']=='excluded' for k in r['core']})
 combined=check(union,{**atoms,**proofs}) if union else None
 if combined and combined['status']!='sat':
    for r in matrix:
        if r['status']=='excluded':r.update(status='unresolved',note='单组相容，合并未确认')
 return dict(rows=matrix,combined=combined,union=union,substitutions={n:str(f) for n,f in proofs.items()})
def groups(report,probes,reg,ir):
 roots={}
 for x in probes:
    if x['status']=='compatible':continue
    root={'margin':'margin:'+str(x['valueLine']),'shareBasis':'perShare:'+str(x['ids'][0]),'forwardBasis':'forward:'+str(x['valueLine']),'growthPeriod':'growth:'+str(x['valueLine'])}[x['kind']]
    roots.setdefault(root,dict(type=x['kind'],direct=[],linked=[],effects=[]))['direct'].append(x['valueLine'])
 for r in report['rows']:
    for key in r['cause'] or ['pending:'+str(r['index'])]:
        item=roots.setdefault(key,dict(type=key.split(':')[0],direct=[],linked=[],effects=[]))
        item['linked'].append(r['index']);item['effects']=sorted(set(item['effects']+r['impact']))
 # For unresolved conflicts record overlap, not an attribution. Shared terms alone do not prove a common defect.
 for r in report['rows']:
    r['overlaps']=[x['index'] for x in report['rows'] if x!=r and set(x['core'])&set(r['core'])]
 return roots
def prove(folder,probes):
 entries=[x for x in probes if 'prop' in x]
 if not entries:return dict(count=0)
 lines=['import Init','namespace Evidence','set_option maxHeartbeats 4000000']
 for i,x in enumerate(entries):
    lines.extend(['theorem p'+str(i)+' : '+x['prop']+' := by decide +kernel','#print axioms Evidence.p'+str(i)])
    x['proof']='p'+str(i)
 src='\n'.join(lines+['end Evidence'])+'\n';f=folder/'Evidence.lean';l=folder/'Evidence.log'
 seal(f,src);log=l.read_text() if l.exists() else cert.remote(src)
 hits=re.findall(r"'Evidence\.(p[0-9]+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",log)
 assert 'sha256 '+sha(f) in log and 'error:' not in log and 'sorry' not in log
 assert [n for n,v in hits]==[x['proof'] for x in entries] and all(not v or set(v.split(', '))<={'propext','Classical.choice','Quot.sound'} for _,v in hits)
 seal(l,log)
 return dict(count=len(hits),sha=sha(f),receipt=sha(l))

