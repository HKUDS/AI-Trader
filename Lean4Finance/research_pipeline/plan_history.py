"""Report changes between existing audit plans on one source. Never infer why a step was removed."""
from pathlib import Path
from .c4_registry import read
from .ontology import ensure,digest
from .c4_document import key
def history(folders):
    versions=[];prev={};src=None
    for p in folders:
        plan=read(p/'plan.json')
        f,=read(p/'programs.json')
        src=src or f['source']
        ensure(f['source']==src and f['planHash']==key(plan),'different plan or source')
        receipt=read(p/'receipt.json')
        spec=read(p/'obligations.json')
        ensure(key(spec)==receipt['spec'] and set(spec['goals'])==set(receipt['axioms']) and digest(p/'Replay.lean')==receipt['lean'],'receipt mismatch')
        steps={s['id']:s for s in plan.get('steps',[])}
        current={'questions':{q['title']:q for q in plan['questions']},'evidence':plan['evidence'],'steps':steps,'tools':plan.get('tools',{})}
        changed={}
        for name,fields in current.items():
            old=prev.get(name,{})
            changed[name]=dict(added=sorted(set(fields)-set(old)),removed=sorted(set(old)-set(fields)),modified=sorted(i for i in fields if i in old and old[i]!=fields[i]))
        proofs=[c['id'] for c in f['calls'] if c['id'] in steps and ('r'+src[:16]+'_'+c['id']) in receipt['axioms']]
        versions.append(dict(run=p.name,plan=f['planHash'],change=changed,steps=list(steps),provedSteps=proofs,diagnostics=len(f['pending']),requested=len(f['gaps']),goals=len(receipt['axioms'])))
        prev=current
    return dict(source=src,versions=versions)

