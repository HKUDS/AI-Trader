"""Keep the blind scores separate. Validate final replays with another source-only read."""
from audit import *
import publish
def ready(k):
 d=D/k
 if not (d/'current.json').exists():publish.create(k)
 r=read(d/'current.json');g=r['solver']
 v=result(k,'faith') if (A/f'{k}-faith.json').exists() else {}
 vg={str(x[0]):x[1] for x in r['review']['variables'] if len(x)>1}
 orig=r['records'];grades={};undecided=[]
 for n,x in orig.items():
    if n.startswith('blocked'):continue
    hits=[tag for tag in ('F','P','X') if n in v.get(tag,[])]
    grades[n]=hits[0] if len(hits)==1 else 'M'
    if len(hits)!=1:undecided.append(n)
 for n,rec in orig.items():
    if n not in grades:continue
    rec['grade']=grades[n];q=g['queries'].get(n,{});item=rec.get('review')
    if q:
        rec['variablesPending']=[x for x in q['names'] if vg.get(x)!='F']
        q['scopeWarnings']=[t for t in q['premises'] if t.startswith('r') and grades.get(t)!='F']
        rec['conditional']=q['status']
        if grades[n]=='X':rec.update(status='FormalizationError',cause='FormalizationError')
        elif grades[n]=='F' and not rec['variablesPending'] and item and item[2]==q['status'] and item[1] not in ('P','X') and not rec.get('basisChanged') and not q['scopeWarnings'] and item[5]:
            rec.update(status=q['status'],cause=item[3])
        elif rec['status']=='Verified' and (grades[n]!='F' or q['scopeWarnings']):rec.update(status='Unknown',cause='VerificationLimitation')
    elif grades[n]=='X':rec.update(status='FormalizationError',cause='FormalizationError')
    if g['premises'][0]['status']!='sat' and rec.get('status')=='Verified' and not rec.get('localOnly'):rec.update(status='Inconsistent',cause='Inconsistency')
 for c in g['all']:
    if not c.get('core'):continue
    c['interpretationFlags']=sorted(set(c.get('interpretationFlags',[]))|{n for n in c['core'] if n.startswith('r') and grades.get(n)!='F'})
 r['metrics'].update(fidelity=collections.Counter(grades.values()),statuses=collections.Counter(x['status'] for x in orig.values()),unclassified=undecided)
 r['finalReview']=v
 r['modelLimits']='全部见证仅对清单中的已建模约束有效。存在建模失败、口径争议或原文缺项时不能将反向见证升级为全篇反例。'
 r['input']['name']=k
 seal(d/'validated.json',r)
 print(k,r['metrics']['fidelity'],r['metrics']['statuses'])
def allcases():
 for f in sorted(D.glob('*/report.json')):
    k=f.parent.name
    if (f.parent/'validated.json').exists() or not (A/f'{k}-faith.json').exists():continue
    if read(f)['solver']['all'][0]['status']=='unsat' and not (A/f'{k}-scope.json').exists():continue
    ready(k)
