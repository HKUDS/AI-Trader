"""One assertion register per source. All independent queries keep the original premises."""
from model import *
def zz(f):return Z.RealVal(str(f))
def band(x,l,h):return Z.And(x>=zz(l),x<=zz(h))
def textband(x,l,h):return '('+rat(l)+' ≤ '+x+' ∧ '+x+' ≤ '+rat(h)+')'
def symbolic(ir):
 atoms={};base=[];obs={};targets={};catalog={}
 defined={r['a'].strip() for r in ir['rules'] if r['op']=='='}
 def add(n,p,st,names,ids,desc):
    atoms[n]=p;catalog[n]=dict(lean=st,names=sorted(names),ids=ids,desc=desc)
 for n,r in ir['vars'].items():
    for j,v in enumerate(r['obs']):
        name='o_'+n+'_'+str(j);f,e=map(F,(v['value'],v['radius']))
        add(name,band(Z.Real(n),f-e,f+e),textband('w.v_'+n,f-e,f+e),[n],[v['block']]+v['support'],r['metric']+' '+r['period'])
        obs[name]=n
        if r['role'] in ('input','assumption') and n not in defined:base.append(name)
        else:targets[name]=n
 for r in ir['rules']:
    c=Context(ir);x,s=c.relation(r)
    for g,l in c.guards:x=Z.And(g,x);s='('+l+' ∧ '+s+')'
    add(r['id'],x,s,c.names,r['ids'],r['title']);base.append(r['id'])
 return atoms,base,targets,obs,catalog
def solve(ir,timeout=100,strict=False):
 start=time.monotonic();vs=ir['vars'];atoms,base,targets,obs,reg=symbolic(ir);models={};queries={};counter=0
 full=list(atoms)
 if strict:
    # A disclosed exogenous premise remains a constraint even if also used in a definitional identity.
    for oid,n in obs.items():
        if vs[n]['role'] in ('input','assumption') and oid not in base:base.append(oid)
    targets={i:n for i,n in targets.items() if i not in base}
 def put(s,keys,extra=None):
    s.add(*[atoms[k] for k in keys])
    if extra is not None:s.add(extra)
 def sat(keys,extra=None,core=False):
    nonlocal counter
    if time.monotonic()-start>timeout:return 'unknown',None
    s=Z.SolverFor('QF_NRA');s.set(timeout=1800);counter+=1
    if core:
        for n in keys:s.assert_and_track(atoms[n],'tag!'+n)
    else:put(s,keys)
    if extra is not None:s.add(extra)
    res=s.check()
    if res==Z.unsat:return 'unsat',[str(t)[4:] for t in s.unsat_core()] if core else None
    if res!=Z.sat:return 'unknown',None
    m=s.model();world={}
    for n in vs:
        v=m.eval(Z.Real(n),model_completion=True)
        if not Z.is_rational_value(v):return 'sat',None
        world[n]=str(v.as_fraction())
    # Re-evaluate every named atom and guard using exact substitutions.
    ss=[(Z.Real(n),zz(f)) for n,f in world.items()]
    if not all(Z.is_true(Z.simplify(Z.substitute(t,*ss))) for t in [atoms[n] for n in keys]+([] if extra is None else [extra])):raise ValueError('invalid witness')
    idx=hashlib.sha256(js(world).encode()).hexdigest()[:16];models[idx]=world
    return 'sat',idx
 def minimal(keys):
    status,c=sat(keys,core=True)
    if status!='unsat':return dict(status=status,witness=c)
    if not c or sat(c)[0]!='unsat':c=list(keys)
    dropped={}
    for n in c[:]:
        if sat([v for v in c if v!=n])[0]=='unsat':c.remove(n)
    for n in c:
        dropped[n]=sat([v for v in c if v!=n])
    return dict(status=status,core=c,removals=dropped,minimal=all(q[0]=='sat' for q in dropped.values()) and sat(c)[0]=='unsat')
 def cores(keys):
    stack=[keys];seen=set();found=[]
    while stack and time.monotonic()-start<timeout and len(found)<12 and len(seen)<35:
        sub=stack.pop(0);key=tuple(sub)
        if key in seen:continue
        seen.add(key);w=minimal(sub)
        if not found or w['status']!='unsat' and not found:found.append(w)
        elif w.get('core') and not any(set(w['core'])==set(old.get('core',[])) for old in found):found.append(w)
        if w.get('core') and len(found)<12:
            # First look for other independent conflicts, then overlapping ones.
            stack[:0]=[[n for n in sub if n not in w['core']]]
            stack.extend([[n for n in sub if n!=e] for e in w['core']])
    return found or [dict(status='unknown')]
 premises=cores(base);joint=cores(full)
 def query(n,keys,goal,st,ids,drivers,name,desc):
    same=keys==base;ok=premises[0]['status'] if same else sat(keys)[0]
    q=queries[n]=dict(premises=keys,consistent=ok,goal=st,ids=ids,names=sorted(drivers),subject=name,desc=desc,status='Unknown')
    if ok!='sat':
        if ok=='unsat':q.update(status='Inconsistent',conflict=(premises[0] if same else minimal(keys)))
        return
    yes=sat(keys,goal);no=sat(keys,Z.Not(goal));q.update(holds=yes,violated=no)
    pair=(yes[0],no[0])
    q['status']={('sat','unsat'):'Verified',('unsat','sat'):'Refuted',('sat','sat'):'Underdetermined'}.get(pair,'Unknown')
    if 'sat' in pair and any(v[0]=='sat' and not v[1] for v in (yes,no)):q['status']='Unknown'
    if name:
        # No free unfounded output gets reported as a real counterexample.
        connected=any(name in reg[t]['names'] for t in keys)
        if not connected:
            q.update(status='Unsupported',holds=None,violated=None)
        elif yes[1] or no[1]:
            f=(yes[1] or no[1]);x=models[f][name]
            other=sat(keys,Z.Real(name)!=zz(x))
            q.update(unique={'sat':False,'unsat':True}.get(other[0]),different=other,first=f,differentGoal='w.v_'+name+' ≠ '+rat(x))
 for n,name in targets.items():
    r=reg[n];query(n,base,atoms[n],r['lean'],r['ids'],r['names'],name,r['desc'])
 if strict:
    # Leave out the subject and observations derived downstream. Every other bound disclosure is retained.
    # This is a separate test of compatibility, never evidence for independent derivation.
    for n,name in targets.items():
        if vs[name]['role'] not in ('target','return'):continue
        descendants={name}
        while True:
            old=len(descendants)
            for rule in ir['rules']:
                if set(rule['outputs']) & descendants:descendants.update(rule['inputs'])
            if len(descendants)==old:break
        dependent=[i for i in full if obs.get(i) not in descendants]
        r=reg[n];query('leave_'+n,dependent,atoms[n],r['lean'],r['ids'],r['names'],name,r['desc'])
 for r in ir['tests']:
    c=Context(ir);g,s=c.relation(r);keys=base[:];name=r['b'].strip()
    # Audit a printed value at its own resolution, without treating it as its own premise.
    if name in vs and vs[name]['obs'] and r['op']=='=':
        v=vs[name]['obs'][0];f,e=map(F,(v['value'],v['radius']))
        g=band(c.xy[0],f-e,f+e);s=textband(Context(ir).expr(r['a'])[2],f-e,f+e)
        keys=[k for k in base if obs.get(k)!=name]
    if c.guards:
        guard=Z.And(*[g for g,l in c.guards])
        if sat(keys,Z.Not(guard))[0]!='unsat':
            queries[r['id']]=dict(status='Unknown',reason='分母未保证非零',ids=r['ids'],desc=r['title'],names=r['names'],goal=s,premises=keys);continue
    query(r['id'],keys,g,s,r['ids'],c.names,None,r['title'])
 # Omit model assignments used only for internal search.
 live={key:m for key,m in models.items() if key in js([premises,joint,queries])}
 return dict(catalog=reg,premises=premises,all=joint,base=base,disclosures=full,queries=queries,worlds=live,calls=counter,seconds=round(time.monotonic()-start,3),boundedConflictSearch=True)
