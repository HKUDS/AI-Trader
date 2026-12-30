"""Reassess the previous immutable submission with the current default reviewer."""
from audit import *
import compare
previous=BASE.parent/'six'
def prepare():
 assert sha('protocol.json')==sha(previous/'protocol.json')
 assert sha('assess.py')==sha(previous/'assess.py')
 assert sha('ledger.py')==sha(previous/'ledger.py')
 reg=read(previous/'output/sessions.json')
 checks={};prior=read(previous/'output/scores.json')
 for k in CASES:
    for s in ('read','math'):
        assert sha(A/f'{k}-{s}.txt')==sha(previous/'sessions'/f'{k}-{s}.txt')
    doc=previous/'output'/f'{k}.json'
    assert sha(doc)==read(previous/'output/freeze.json')['output/'+doc.name]
    for s in compare.stages:
        old=previous/'sessions'/f'{k}-{s}.txt'
        event=read(old.with_suffix('.json'))
        assert sha(old)==event['prompt']==reg[event['session']]['packet']
        assert event['model']==['MiniMax-M2.7-highspeed']
        key=k+'-prior'+s
        seal(A/(key+'.txt'),old.read_text())
        checks[key]=sha(old)
 assert prior['now']['joint']==61 and prior['now']['topics']==32
 seal(O/'prior-registration.json',dict(prior=sha(previous/'output/scores.json'),source=sha(previous/'output/submission.json'),review=checks))
 print('Same initial packets, comparison protocol, scoring instructions, original PDFs and frozen prior submission verified.')
def scope():
 # Reader and scorer use the same unmodified grading code, targeting prior case artifacts.
 compare.O=previous/'output'
 from formatcheck import reconcile
 compare.result=lambda k,s:reconcile(k,'prior'+s,previous/'output','prior')
 compare.A=BASE/'prior-scope'
def diagnose():
 scope()
 for k in CASES:
    for s in compare.stages:
        try:print(k,s,'ok',list(map(len,compare.parse(k,s))))
        except Exception as e:print(k,s,'invalid',str(e)[:200])
def score():
 scope()
 meta=read(O/'prior-registration.json')
 source=read(H/'results.json')
 cases=[compare.compare(k,next(x for x in source['cases'] if x['k']==k)) for k in CASES]
 runs=[]
 for label,h in meta['review'].items():
    f=A/f'{label}.json';v=read(f)
    assert v['prompt']==h==sha(f.with_suffix('.txt')) and v['host']=='Claude Code'
    runs.append({k:v[k] for k in ['prompt','host','model','session','start','finish']})
 assert len(set(r['session'] for r in runs))==16
 fields=cases[0]['now']
 now={a:sum(c['now'][a] for c in cases) for a in fields}
 print('Reassessed previous',now)
 seal(O/'prior-review.json',dict(cases=cases,now=now,runs=runs,source=meta['source']))

