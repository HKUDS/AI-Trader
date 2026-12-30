"""Offline source-only development replay. Host proposals and raw bytes are the only inputs."""
import json,re
from collections import Counter
from .c4_document import read_document,packet,sha,key
from .c4_registry import registry
from .c4_graph import compile_report
from .c4_joint import join,verify_bridge_inputs
from .c4_lean import verify
from .store import write_json,DEFAULT_CORPUS as ROOT,PROJECT
from .ontology import ensure
BASE=PROJECT/'artifacts/c4'
OUT=ROOT/'dynamic'

def batch():
    cat=registry()
    docs={};programs=[];files=[];total=Counter()
    for p in sorted((BASE/'sealed').glob('*.json')):
        h=p.stem;ensure(re.fullmatch('[0-9a-f]{64}',h),'invalid digest')
        path,=list((ROOT/'raw').glob(h+'.*'))
        d=read_document(path)
        host=json.loads(p.read_text())
        ensure(sha(packet(d).encode())==host['packet'] and h==d['source'] and host['document']==key(d),'read changed')
        f=compile_report(d,host['reply'],cat)
        ensure(f==compile_report(d,host['reply'],cat),'non deterministic')
        docs[h]=d;programs.append(f)
        write_json(OUT/h/'program.json',f)
        write_json(OUT/h/'document.json',d)
        write_json(OUT/h/'candidate.json',host)
        total.update(dict(reports=1,claims=len(f['host']),calls=len(f['calls']),cells=sum(len(r['data']) for r in f['rows']),controls=len(f['controls']),
            conflicts=sum(r['status']=='conflict' for r in f['controls']),rules=len(f['rules']),later=sum(r['afterTitle'] for r in f['rules'])))
        files.append(dict(source=h,program=key(f),date=f['date'],publisher=f['publisher'],calls=len(f['calls']),routes=f['routes']))
    joint=join(programs,docs)
    verify_bridge_inputs(joint,programs)
    total.update(families=len(set(joint['families'].values())),bridges=len(joint['relations']),comparable=sum(x['allowed'] for x in joint['relations']))
    print(dict(total),flush=True)
    receipt=verify(OUT,programs,joint['relations'])
    write_json(OUT/'joint.json',joint)
    write_json(OUT/'index.json',dict(totals=dict(total),reports=files,receipt=key(receipt),joint=key(joint),registry=key(cat)))
    print('Lean',len(receipt['axioms']),'calls by op',dict(Counter(x['op'] for f in programs for x in f['calls'])))
    print('bridges',dict(Counter(x['kind'] for x in joint['relations'])))
