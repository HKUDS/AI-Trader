"""Fixed report RPC. Accepts document bytes, inert candidate text or existing artifact IDs."""
import base64,json,re,tempfile,fcntl
from datetime import date
from .c4_document import read_document,sha,key
from .plan_input import live_packet as packet
from .c4_registry import registry,read
from .plan_model import compile_plan as compile_report
from .c4_lean import verify
from .c4_joint import join,verify_bridge_inputs
from .store import PROJECT,write_json
from .ontology import ensure
BASE=PROJECT/'artifacts/plan-rpc'
def handle(req):
    op=req['op'];common={'op','version'}
    extra={'read':{'source','raw'},'compile':{'source','candidate','cutoff','document'},'compare':{'runs','cutoff'}}
    ensure(op in extra and set(req)==common|extra[op],'bad fields')
    cat=registry()
    def valid(k):
        ensure(re.fullmatch('[a-f0-9]{64}',k),'bad identifier');return k
    def fetch(h):
        raw=BASE/'sources'/valid(h)
        ensure(sha(raw.read_bytes())==h,'source digest mismatch')
        return read_document(raw)
    def result(files,**kw):
        return dict(version=req['version'],files=files,hashes={k:sha(v.encode()) for k,v in files.items()},**kw)
    (BASE/'sources').mkdir(parents=True,exist_ok=True,mode=0o700)
    if op=='read':
        h=valid(req['source']);raw=base64.b64decode(req['raw'],validate=True)
        ensure(sha(raw)==h and len(raw)<=24*1024**2,'bad input')
        path=BASE/'sources'/h
        if not path.exists():
            with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:f.write(raw)
            from pathlib import Path
            Path(f.name).replace(path)
        d=fetch(h)
        return result({'document.json':json.dumps(d,ensure_ascii=False),'input.txt':packet(d,cat)},
                      status='review' if d['review'] else 'read',source=h,kind=d['kind'],document=key(d),blocks=len(d['blocks']),unread=len(d['unread']))
    cutoff=req['cutoff']
    if cutoff is not None:date.fromisoformat(cutoff)
    if op=='compile':
        h=valid(req['source']);d=fetch(h)
        ensure(key(d)==req['document'],'different document version')
        candidate=req['candidate']
        ensure(isinstance(candidate,str) and len(candidate)<=100000 and candidate.strip(),'invalid claim input')
        f=compile_report(d,candidate,cat,cutoff)
        ensure(f['host'],'no admissible host evidence')
        docs={h:d};programs=[f];joint=dict(relations=[],families={h:h})
    else:
        runs=req['runs'];ensure(2<=len(runs)<=32 and len(set(runs))==len(runs),'expected 2..32 distinct runs')
        docs={};programs=[]
        for k in sorted(runs):
            orig=BASE/valid(k)
            record=read(orig/'record.json')
            ensure(record['op']=='compile' and key(record)==k,'invalid source run')
            h=record['source'];d=fetch(h)
            ensure(h not in docs,'repeated source')
            docs[h]=d;f=compile_report(d,record['candidate'],cat,record['cutoff'])
            ensure(f['fingerprint']==record['programs'][0] and f['cutoff']==cutoff,'different cutoff or program, recompile with common settings')
            programs.append(f)
        # Reuse the published conservative comparison gates only on explicit numeric observations.
        from copy import deepcopy
        eligible=deepcopy(programs)
        for f in eligible:
            for n in f['nodes'].values():
                if n['origin']=='agent' and n['registered'] and n['available'] and n['precision']=='printed' and n['entity']=='NVDA' and f['publisher']!='unknown' and f['date']!='unknown' and n['concept'] in ['valuation.wacc','valuation.target_price']:
                    n['origin']='pattern'
        joint=join(eligible,docs,cutoff);verify_bridge_inputs(joint,programs)
    record=dict(req,programs=[f['fingerprint'] for f in programs],sources=[key(f) for f in programs],joint=key(joint))
    run=key(record);out=BASE/run;out.mkdir(mode=0o700,exist_ok=True)
    with (out/'lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        write_json(out/'record.json',record)
        write_json(out/'programs.json',programs)
        write_json(out/'joint.json',joint)
        receipt=verify(out,programs,joint['relations'])
        files={k:(out/k).read_text() for k in ('programs.json','joint.json','receipt.json','obligations.json','Replay.lean','check.log')}
    return result(files,status='compiled',kernel=receipt['status'],run=run,programs=len(programs),bridges=len(joint['relations']),
        obligations=len(receipt['axioms']),pending=sum(len(f['pending']) for f in programs),
        questions=sum(len(f['questions']) for f in programs),diagnostics=[x['phrase'] for f in programs for x in f['pending']][:24],
        requested_tools=[f['toolResults'] for f in programs],gaps=sum(len(f['gaps']) for f in programs),conclusions=[f['status'] for f in programs])

if __name__=='__main__':
    import sys,os
    os.umask(0o077)
    try:
        request=json.loads(sys.stdin.buffer.read(34*1024**2))
        ensure(request.get('version')=='1.0.0','protocol')
        response=handle(request)
    except Exception as exc:
        response=dict(status='tool_error',error=str(exc)[:250])
    print(json.dumps(response,ensure_ascii=False))
