from audit import *
from longdoc import scope
import prompts,model,solve,cert
def compact(ir,ar,g=None,lean=None):
 # No gold scores or other agents' conclusions are available here.
 x=dict(model=ir,exactCenters={n:{i:v for i,v in item.items() if i not in ('lean','guards')} for n,item in ar.items()},policy='All values normalized to base units. Centers check only displayed figures, not a defect test.')
 if g:
    x.update(globalStatus=dict(premises=g['premises'],disclosures=g['all'],checks={n:{i:v for i,v in item.items() if i not in ('premises','goal','differentGoal','conflict')} for n,item in g['queries'].items()},policy='All admitted equalities and source bounds + input/assumption observations at half-last-place inclusive. Output, target and return observations excluded from independent premises. o_NAME_index denotes printed observation. Holds / violated SAT IDs are exact feasible states. Non-uniqueness only within admitted model. Do not extend to omitted constraints. MUS deletion checks only within that core.'))
 if lean:x['kernel']=dict(receipt=lean,scope='Kernel checks rational center comparisons and every named ground constraint in each rational witness, never source meaning or an SMT UNSAT result.')
 return js(x)
def freeze(k):
 d=D/k;tag='design2' if (A/(k+'-design2.json')).exists() else 'design'
 before=result(k,tag)
 if before.get('eligible') is not True:raise ValueError('未确认是英文 NVIDIA 公司材料')
 ir=model.make(k,before)
 seal(d/'ir.json',ir)
 seal(d/'freeze.json',{p.name:sha(p) for p in [file(k),d/'input.json',A/(k+'-'+tag+'.json'),d/'ir.json']})
 return ir
def verify(k):
 for n,h in read(D/k/'freeze.json').items():
    assert h==sha((A if n.endswith(('-design.json','-design2.json')) else D/k)/n)
def compute(k,baseline=False):
 d=D/k;ts=time.monotonic();pieces={}
 def save(name,x):
    nonlocal ts
    pieces[name]=time.monotonic()-ts;ts=time.monotonic()
    seal(d/(name+'.json'),x)
 comparison=k.startswith('pair')
 brief='Keep reasoning economical, print a complete compact JSON under 4300 tokens, concise evidence. No fixed item count.\n' if comparison else ''
 if baseline:
    import sandbox
    a=sandbox.compute(k)
    print('python',k,a['exit'],len(a['stdout']),a['stdout'][:140] if a['exit'] else '',flush=True)
    if a['exit'] and not a['stdout']:raise ValueError(a['stdout'][:380])
    save('free',a)
    emit(k,'a',brief+guide+prompts.answer+js(a)+'\nORIGINAL\n'+scope(k))
 else:
    ir=freeze(k);verify(k)
    ar=model.local(ir);save('local',ar)
    print(k,'claims,vars,rules,tests',*[len(ir[t]) for t in ('claims','vars','rules','tests')],len(ir['errors']),'issues',str([v[:3] for v in ir['errors']])[:450],flush=True)
    if k in NEW or comparison:emit(k,'b',brief+guide+prompts.answer+compact(ir,ar)+'\nORIGINAL\n'+scope(k))
    g=read(d/'global.json') if (d/'global.json').exists() else solve.solve(ir);save('global',g)
    print(k,'joint',g['premises'][0]['status'],g['all'][0]['status'],len(g['worlds']),collections.Counter(r['status'] for r in g['queries'].values()),flush=True)
    if k in NEW or comparison:emit(k,'c',brief+guide+prompts.answer+compact(ir,ar,g)+'\nORIGINAL\n'+scope(k))
    verify(k);r=cert.run(k,ir,ar,g);save('kernel',r)
    print(k,r,flush=True)
    emit(k,'d',brief+guide+prompts.answer+compact(ir,ar,g,r)+'\nORIGINAL\n'+scope(k))
    import review
    review.prompt(k,ir,ar,g,r)
 timefile=d/('timeA.json' if baseline else 'timeD.json')
 if not timefile.exists():seal(timefile,pieces)
def stage(step,*args):
 if step in ('free','compute'):return compute(args[0],step=='free')
 if step=='intakeone':
    k=args[0];prepare(k)
    if len(source(k))>207000:
        import longdoc
        longdoc.makeparts(k)
    else:prompts.design(k)
    return
 if step in ('judge','score','finish','inventory'):
    import review
    return getattr(review,step)(*args)
 import acceptance
 return getattr(acceptance,step)(*args)
