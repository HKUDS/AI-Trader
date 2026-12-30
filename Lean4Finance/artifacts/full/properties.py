"""Source-dependent properties supplemental to paired experiments. No generated assumptions."""
from audit import *
from solve import *
from cert import remote
def analyze(k):
 d=D/k;ir=read(d/'ir.json');g=read(d/'global.json');vs=ir['vars']
 atoms,base,targets,obs,reg=symbolic(ir)
 assert set(base)==set(g['base']) and reg==g['catalog']
 report=dict(properties=[],directions=[],registry={},skipped=[])
 for name,v in vs.items():
    identity=v['identity']
    p=v['period'];calendar='fiscal' if re.search(r'FY|财年',p,re.I) else 'calendar' if re.search('CY|自然年',p,re.I) else 'unresolved/as-stated'
    report['registry'][name]=dict(document=ir['source'],localKey=hashlib.sha256(js([ir['source'],identity]).encode()).hexdigest(),basis=identity,unit=v['unit'],scale=str(F(10)**units[v['unit']][2]),currency=v['currency'],calendar=calendar,version=v['version'],role=v['role'],unresolved=[j for j in ['split','version','basis','period','state'] if v[j].lower() in ('unknown','未知','未披露','na')])
 if g['premises'][0]['status']!='sat':
    report['skipped'].append('独立前提未证可满足，停止推论')
    return report
 lines=['import Init','namespace Bridges','set_option maxRecDepth 6000','set_option maxHeartbeats 3000000','structure State where']
 for n in vs:lines.append('  v_'+n+' : Rat')
 eq={};inputs=collections.defaultdict(list)
 for r in ir['rules']:
    if r['op']=='=':inputs[r['inputs'][0]].append(r)
 for n,rs in inputs.items():
    if len(rs)==1:eq[n]=rs[0]
    else:report['skipped'].append(n+' 有多重定义，保留在全局约束中')
 def expand(n,stack):
    if n in stack:raise ValueError('循环依赖')
    if n not in eq:return 'w.v_'+n,{}
    r=eq[n];subs={r['id']:r};exp=Context(ir).expr(r['b'])[2]
    def replace(m):
        value,other=expand(m[1],stack+[n]);subs.update(other);return value
    if len(stack)>30:raise ValueError('表达式深度')
    x=re.sub(r'w\.v_([A-Za-z][A-Za-z0-9_]*)',replace,exp)
    if len(x)>18000:raise ValueError('展开长度')
    return x,subs
 for key,n in targets.items():
    if n not in eq:continue
    try:expr,subs=expand(n,[])
    except ValueError as e:report['skipped'].append(n+' '+str(e));continue
    seen=set();order=[]
    while len(order)<len(subs):
        nxt=[r for r in subs.values() if r['id'] not in seen and not any(r['inputs'][0] in b['outputs'] for b in subs.values() if b['id'] not in seen)]
        assert nxt
        for r in nxt:seen.add(r['id']);order.append(r)
    st=reg[key]['lean'];expanded=st.replace('w.v_'+n+' ',expr+' ').replace('w.v_'+n+')',expr+')')
    assert expanded!=st
    ident='bridge'+str(len(report['properties']))
    header='theorem '+ident+' (w : State) '
    for r in order:
        c=Context(ir);_,body=c.relation(r)
        header+='(h'+r['id']+' : '+body+') '
        for _,cond in c.guards:header+='(_ : '+cond+') '
    statement=header+':\n    '+st+' ↔ '+expanded+' := by\n  rw ['+', '.join('h'+r['id'] for r in order)+']'
    lines.extend([statement,'#print axioms Bridges.'+ident])
    report['properties'].append(dict(id=ident,subject=key,dependencies=[r['id'] for r in order],statement=statement))
 if report['properties']:
    lines.append('end Bridges')
    src='\n'.join(lines)+'\n'
    f=d/'Bridges.lean';lf=d/'Bridges.log'
    if f.exists():assert f.read_text()==src
    logs=lf.read_text() if lf.exists() else remote(src)
    hits=re.findall(r"'Bridges\.(bridge[0-9]+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",logs)
    assert [n for n,v in hits]==[r['id'] for r in report['properties']] and 'sha256 '+hashlib.sha256(src.encode()).hexdigest() in logs and all(not v or set(v.split(', '))<={'propext','Quot.sound','Classical.choice'} for n,v in hits)
    seal(f,src);seal(lf,logs);report.update(sha=sha(f),log=sha(lf))
 # Two copies of the ENTIRE independent premise set. Other exogenous variables are fixed between copies.
 start=time.monotonic();ns={n:Z.Real(n) for n in vs};copies={n:Z.Real('copy!'+n) for n in vs}
 phi=Z.And(*[atoms[n] for n in base]);dup=Z.substitute(phi,*[(ns[n],copies[n]) for n in ns]);ind=set(vs)-set(inputs)
 for n,r in eq.items():
    for driver in r['outputs']:
        row=dict(id=r['id'],driver=driver,outcome=n,status='unknown')
        report['directions'].append(row)
        if time.monotonic()-start>24:row['reason']='预算';continue
        s=Z.SolverFor('QF_NRA');s.set(timeout=350)
        s.add(phi,dup,ns[driver]<copies[driver],*[ns[t]==copies[t] for t in ind if t!=driver])
        # For a derived driver, hold peer arguments fixed instead of its own source variables.
        if driver not in ind:
            s=Z.SolverFor('QF_NRA');s.set(timeout=350)
            s.add(phi,dup,ns[driver]<copies[driver],*[ns[t]==copies[t] for t in r['outputs'] if t!=driver])
        ok=s.check();row['domain']=str(ok)
        if ok!=Z.sat:continue
        def ask(x):
            s.push();s.add(x);status=str(s.check());s.pop();return status
        a=ask(ns[n]>=copies[n]);b=ask(ns[n]<=copies[n]);row.update(nonIncreasingPair=a,nonDecreasingPair=b,status='strictlyIncreasing' if a=='unsat' else 'strictlyDecreasing' if b=='unsat' else 'notStrict' if a==b=='sat' else 'unknown')
 return report
def run(k):
 d=D/k
 x=analyze(k)
 seal(d/'properties.json',x)
 print('CONDITIONS',k,len(x['properties']),collections.Counter(r['status'] for r in x['directions']))

