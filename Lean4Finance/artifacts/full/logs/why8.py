import json,pathlib,re,collections as c,hashlib
from pathlib import Path as P
def read(p):return json.loads(P(p).read_text())
d=read('v8/acceptance.json');counts=c.Counter();causes=c.Counter();examples={};allerr={};items=[]
for k,v in d['evidence'].items():
 p=P('v8/reports/'+v['input']+'.json')
 assert hashlib.sha256(p.read_bytes()).hexdigest()==v['hash']
 r=read(p);b=read('cases/'+v['run']+'/input.json')['blocks']
 kinds=c.Counter();err=c.Counter();bad={x[1] for x in r['blocked'] if x[0]=='variable'}
 for t,n,msg,o in r['blocked']:
    tag=msg
    if msg.startswith('not unique or missing token'):tag='token'
    if msg.startswith('recycled token'):tag='recycled'
    if msg.startswith('invalid number'):tag='numeric'
    if msg.startswith("'") and msg.endswith("'"):tag='blocked name' if msg[1:-1] in bad else 'other name'
    if msg=='rule lhs' and o[0] in bad:tag='blocked lhs'
    err[t,tag]+=1;kinds[t]+=1
    text=''
    if tag=='token':
        i=int(msg.split('@')[-1]);text=b[i][2][:112]
    examples.setdefault(str((t,tag)),[k,n,msg,str(o)[:166],text])
    items.append((k,t,n,tag,msg,o,text))
 assert sum(kinds.values())==v['blocked']
 print(k[:12],kinds,err)
 counts.update(kinds);causes.update(err)
print(counts,causes)
assert sum(counts.values())==272
P('logs/why8.json').write_text(json.dumps(dict(examples=examples,items=items),ensure_ascii=False))

