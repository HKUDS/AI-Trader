"""Fixed SSH endpoint for the FinLean audit plugin. JSON on stdin/stdout.
Accepts report bytes, anchored candidate text and content hashes. Paths, commands, proof terms and
expected conclusions cannot be supplied by the caller.
"""
import base64, fcntl, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
from importlib.metadata import version
from .store import PROJECT,write_json,now
from .auto_probe import run,digest,statements,ALLOWED_AXIOMS

VERSION='1.0.0'
ROOT=PROJECT/'artifacts'/'plugin-v1'
LIMIT=24*1024*1024
FILES=('contract.json','Probe.lean','check.log','receipt.json')
def engine():
    paths=['research_pipeline/'+s+'.py' for s in ('auto_probe','parse','logical','verification_helpers','finlean_worker','store')]
    paths+=['ResearchCore/SourceAudit.lean','.lake/build/lib/lean/ResearchCore/SourceAudit.olean','lean-toolchain','lake-manifest.json']
    return digest((''.join(digest((PROJECT/p).read_bytes()) for p in paths)+version('pdfplumber')).encode())

def read(p):return json.loads(p.read_text())
def require(cond,reason):
    if not cond:raise ValueError(reason)
def inside(folder,request):
    return dict(id=request['id'],source=request['source'],version=VERSION)

def checked(folder,meta):
    path=folder/'result'/meta['source']
    files={name:(path/name).read_bytes() for name in FILES}
    receipt=json.loads(files['receipt.json']);spec=json.loads(files['contract.json'])
    require(receipt['status']=='verified' and receipt['source']==spec['doc']['source']==meta['source'],'source mismatch')
    require(spec['obligations']=={k:v for k,v,_ in statements(spec['doc'])},'obligation mismatch')
    require(set(receipt['axioms'])==set(spec['obligations']) and
            all(set(a)<=ALLOWED_AXIOMS for a in receipt['axioms'].values()),'proof audit failure')
    for name,k in zip(FILES,['contract','lean','log']):
        require(digest(files[name])==receipt[k],'artifact changed')
    return files

def execute(key):
    folder=ROOT/key
    with (folder/'running.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        meta=read(folder/'state.json')
        if meta['status']!='running':return
        try:
            require(digest((folder/'source.pdf').read_bytes())==meta['source'],'input changed')
            require(meta['engine']==engine(),'backend changed')
            with tempfile.TemporaryDirectory(dir=folder) as tmp:
                run(folder/'source.pdf',Path(tmp))
                dest=folder/'result'
                if not dest.exists():Path(tmp).rename(dest)
            files=checked(folder,meta)
            require(meta['engine']==engine(),'backend changed during verification')
            meta.update(status='verified',hashes={k:digest(v) for k,v in files.items()})
        except Exception as exc:
            meta.update(status='review' if isinstance(exc,ValueError) and 'Kernel' not in str(exc) else 'tool_error',
                        error=(type(exc).__name__+' '+str(exc))[:260])
        meta.update(finished=now())
        write_json(folder/'state.json',meta)

def main(req):
    require(isinstance(req,dict) and req.get('version')==VERSION,'protocol mismatch')
    op=req.get('op')
    if op in ('read','compile','compare'):
        from .c4_service import handle
        return handle(req)
    if op=='doctor':
        require(set(req)=={'op','version'},'unexpected fields')
        tool=subprocess.check_output(['lean','--version'],cwd=PROJECT,timeout=20,text=True).strip()
        require((PROJECT/'lean-toolchain').read_text().strip().split(':v')[-1] in tool,'Lean version mismatch')
        ROOT.mkdir(mode=0o700,parents=True,exist_ok=True)
        require(os.access(ROOT,os.W_OK),'server output unavailable')
        return dict(status='ready',version=VERSION,lean=tool,parser=version('pdfplumber'),engine=engine())
    require(op in ('audit','status') and set(req)==({'version','op','id','source','pdf'} if op=='audit' else {'version','op','id','source'}),'invalid request')
    key=req['id'];sha=req['source']
    require(re.fullmatch('[a-f0-9]{32}',key) and re.fullmatch('[a-f0-9]{64}',sha),'invalid handle')
    folder=ROOT/key
    ROOT.mkdir(mode=0o700,parents=True,exist_ok=True)
    if op=='status' and not folder.exists():return dict(status='not_found',**inside(folder,req))
    folder.mkdir(exist_ok=True,mode=0o700)
    with (folder/'submit.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        state=folder/'state.json'
        if not state.exists():
            require(op=='audit','job not submitted')
            raw=base64.b64decode(req['pdf'],validate=True)
            require(raw.startswith(b'%PDF-') and len(raw)<=LIMIT and digest(raw)==sha,'invalid PDF or digest')
            (folder/'source.pdf').write_bytes(raw)
            meta=dict(status='running',started=now(),engine=engine(),**inside(folder,req))
            write_json(state,meta)
        meta=read(state)
        require(meta['source']==sha and meta['id']==key,'handle collision')
        if meta['status']=='running':
            # Restart only an orphaned worker. A live worker always holds this lock.
            with (folder/'running.lock').open('a+') as worker:
                try:fcntl.flock(worker,fcntl.LOCK_EX|fcntl.LOCK_NB)
                except BlockingIOError:return meta
                with (folder/'worker.log').open('ab') as log:
                    subprocess.Popen([sys.executable,'-m','research_pipeline.finlean_worker','--execute',key],
                       cwd=PROJECT,start_new_session=True,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
        if meta['status']=='verified':
            files=checked(folder,meta)
            require(meta['hashes']=={k:digest(v) for k,v in files.items()},'receipt changed')
            meta['files']={k:v.decode() for k,v in files.items()}
        return meta
if __name__=='__main__':
    os.umask(0o077)
    if len(sys.argv)==3 and sys.argv[1]=='--execute' and re.fullmatch('[a-f0-9]{32}',sys.argv[2]):
        execute(sys.argv[2])
    else:
        try:
            request=json.loads(sys.stdin.buffer.read(4*LIMIT//3+4096))
            response=main(request)
        except Exception as exc:response={'status':'tool_error','error':str(exc)[:250]}
        print(json.dumps(response,ensure_ascii=False))

