"""Replay the frozen prior submission through the new grading packet format. No new generation."""
import audit,assess,compare,sem,rounds
from audit import *
old=BASE.parent/'six_default'
out=BASE/'control/output'
inp=BASE/'control/sessions'
def configure():
 for mod in (audit,assess,compare,sem,rounds):
    mod.O=out;mod.A=inp
def init():
 seal(out/"submission.json",read(old/"output/submission.json"))
 s=read(old/'output/submission.json');f=read(old/'output/freeze.json')
 assert sha(old/'output/submission.json')==read(old/'output/scores.json')['run']
 assert sha(old/'output/freeze.json')==s['spec'] and sha(old/'Verified.lean')==s['lean'] and sha(old/'Verified.log')==s['log']
 assert all(sha(old/name)==h for name,h in f.items())
 for k in CASES:
    d=read(old/'output'/f'{k}.json')
    assert d['original']['source']==sha(file(k))==read('protocol.json')['reports'][k]['sha']
    seal(out/f'{k}.json',d)
 configure()
 assess.build(s['verified'])
 print('Control packets match old frozen model',s['spec'])
def score():
 configure()
 cases=[compare.compare(k,next(x for x in read(old/'output/scores.json')['cases'] if x['key']==k)) for k in CASES]
 overall={f:sum(c['now'][f] for c in cases) for f in cases[0]['now']}
 events=[]
 for f in inp.glob('*.json'):
    x=read(f);assert sha(f.with_suffix('.txt'))==x['prompt'] and x['start']>(old/'output/submission.json').stat().st_mtime
    events.append({n:z for n,z in x.items() if n!='result'})
 print(overall)
 seal(out/'review.json',dict(now=overall,cases=cases,events=sorted(events,key=lambda x:x['session']),input=sha(old/'output/submission.json')))

