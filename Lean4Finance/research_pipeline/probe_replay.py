"""Post-freeze comparison with two previously reviewed reports. Development only."""
import json,sys
from pathlib import Path
from fractions import Fraction as F
from .store import PROJECT,write_json
from .auto_probe import digest,statements,ALLOWED_AXIOMS

def read(p):return json.loads(p.read_text())
def check(condition,msg):
    if not condition:raise ValueError(msg)

def compare(folder):
    r=PROJECT/'corpus/nvidia'
    refs={d['source_sha256']:d for d in read(r/'source_audit.json')['reports'] if d['publisher']=='DBS'}
    result=[]
    for sha,old in refs.items():
        p=folder/sha
        receipt=read(p/'receipt.json')
        check(receipt['status']=='verified','not verified')
        for k,f in [('contract','contract.json'),('lean','Probe.lean'),('log','check.log')]:
            check(receipt[k]==digest((p/f).read_bytes()),'changed '+k)
        x=read(p/'contract.json');d=x['doc']
        check(sha==d['source']==receipt['source']==digest((r/'raw'/(sha+'.pdf')).read_bytes()),'source')
        check({k:v for k,v,_ in statements(d)}==x['obligations'],'obligation mismatch')
        check(set(receipt['axioms'])==set(x['obligations']) and all(set(v)<=ALLOWED_AXIOMS for v in receipt['axioms'].values()),'axiom coverage')
        last={n['id']:n for n in old['nodes'] if 'box' in n['data']}
        for row in d['checks']:
            k=('yoy' if row['kind']=='growth' else 'rate')+row['metric'].replace(' ','')+str(row['year'])
            ref=last.pop(k)
            check(ref['data']['box']==row['box'],'wrong numbers')
            check((row['query']=='minimal_conflict')==(ref['status']=='conflict'),'wrong status')
            for a,key in zip(row['source'][-3:],ref['inputs'],strict=True):
                ev=old['claims'][key];loc=ev['locations'][0]
                check((a['text'],a['page'],a['bbox'])==(ev['quote'],loc['page'],loc['rects'][0]),'location')
        check(not last,'missing rows')
        for branch in ('large','small'):
            pre=next(n for n in old['nodes'] if n['id']==branch+'Buy')
            check((branch in x['obligations'])==(pre['status']=='forced'),'threshold')
        m=next(a for a in read(r/'joint_validation.json')['dbs'] if a['sha']==sha)
        check(m['day']==d['title'] and m['quoteDay']==d['quoteDate'],'date')
        for k,field in [('spot','price'),('target','target')]:
            check(F(d['anchors'][k][1]['text'])==F(m[field]),'price')
        result.append(dict(date=d['title'],pdf=sha,rows=len(d['checks']),amountAnchors=3*len(d['checks']),
          conflicts=sum(row['query']=='minimal_conflict' for row in d['checks']),proofs=len(receipt['axioms']),
          quoteAfterHeader=d['quoteDate']>d['title'],contract=receipt['contract']))
    return dict(scope='Development replay, not held-out or whole-document accuracy',llm=False,reports=result)

if __name__=='__main__':
    p=Path(sys.argv[1]);v=compare(p);write_json(p/'comparison.json',v);print(v)

