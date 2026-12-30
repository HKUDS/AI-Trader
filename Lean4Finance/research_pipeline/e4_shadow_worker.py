"""Fixed-schema boundary. The repository owner stores seals. Only isolated Lean processes elaborate terms."""
import os,sys,hashlib,base64,json,subprocess,re,fcntl,time,tempfile,difflib
from pathlib import Path
from cryptography.hazmat.primitives import serialization,hashes
from cryptography.hazmat.primitives.asymmetric import rsa,padding
from .d4_runtime import SPEC_UID,PROOF_UID,run,setup
from .e4_shadow_language import keys,need,text,Invalid,proof_body
from .e4_shadow_spec import compile_spec
from .d4_design import design
from .plan_model import parse
from .c4_document import encoded,key,sha,read_document
from .store import PROJECT,now
from .verification_helpers import ALLOWED_AXIOMS

BASE=PROJECT/'artifacts'/'e4-shadow-ledger'
def valid(h):
    need(isinstance(h,str) and re.fullmatch('[0-9a-f]{64}',h),'invalid identifier')
    return h
def put(path,data):
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(data);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),0o400)
    try:os.link(f.name,path)
    except FileExistsError:need(path.read_bytes()==data,'immutable record differs')
    finally:os.unlink(f.name)
def load(p):return json.loads(p.read_bytes())
def sign(data):
    priv=serialization.load_pem_private_key((BASE/'key.pem').read_bytes(),password=None)
    return dict(data=data,signature=base64.b64encode(priv.sign(encoded(data),padding.PKCS1v15(),hashes.SHA256())).decode())
def authenticated(p):
    env=load(p)
    pub=serialization.load_pem_public_key((BASE/'public.pem').read_bytes())
    pub.verify(base64.b64decode(env['signature']),encoded(env['data']),padding.PKCS1v15(),hashes.SHA256())
    return env['data']
def init():
    BASE.mkdir(mode=0o700,exist_ok=True,parents=True)
    need(BASE.stat().st_uid==0 and BASE.stat().st_mode & 0o077==0,'vault permissions')
    with (BASE/'init.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        p=BASE/'key.pem'
        if not p.exists():
            k=rsa.generate_private_key(public_exponent=65537,key_size=3072)
            put(p,k.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
        priv=serialization.load_pem_private_key(p.read_bytes(),password=None)
        put(BASE/'public.pem',priv.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo))
    print('Provenance key',sha((BASE/'public.pem').read_bytes()))
def engine():
    exe,_=setup()
    return key(dict(lean=sha(Path(exe).read_bytes()),packages={n:sha((PROJECT/'research_pipeline'/(n+'.py')).read_bytes())
        for n in ('e4_shadow_language','d4_runtime','e4_shadow_spec','e4_shadow_worker','c4_document','parse','plan_model','verification_helpers')},
        toolchain=(PROJECT/'lean-toolchain').read_text().strip()))
def log_axioms(log,label):
    m=re.search(r"Frozen\."+re.escape(label)+r"['’]? (?:depends on axioms:\s*\[([^\]]*)\]|does not depend on any axioms)",log)
    need(m,'missing kernel audit '+label)
    axioms=sorted(set(x.strip() for x in (m[1] or '').split(',') if x.strip()))
    need(set(axioms)<=ALLOWED_AXIOMS,'unapproved dependencies')
    return axioms
def public_error(s):
    s=re.sub(r'/(?:root|tmp|home|opt|var)/[^\s:]*','[restricted]',s)
    return s[:1400]
def path_for(h):return BASE/'seals'/valid(h)
def sealed(h):
    m=authenticated(path_for(h)/'seal.json')
    need(m['run_id']==h==key([m['parent'],m['spec_hash']]) and m['spec_hash']==key(m['spec']),'seal mismatch')
    need(sha((BASE/'originals'/m['spec']['source']).read_bytes())==m['spec']['source'],'bytes changed')
    return m
def compare(old,f):
    if not old:return {}
    a=old['spec'];prior=a['obligations'];cur=f['obligations']
    diff=dict(added=sorted(cur.keys()-prior.keys()),removed=sorted(prior.keys()-cur.keys()),
        changed=sorted(i for i in cur.keys()&prior.keys() if cur[i]['digest']!=prior[i]['digest']),
        fields=sorted(k for k in f['model'] if f['model'][k]!=a['model'].get(k)),
        cutoffChanged=f['cutoff']!=a['cutoff'])
    diff['patch']='\n'.join(difflib.unified_diff(*[json.dumps(t['model'],sort_keys=True,ensure_ascii=False,indent=2).splitlines() for t in (a,f)],fromfile='parent',tofile='branch',lineterm=''))
    return diff
def freeze(req):
    keys(req,['op','source','model','cutoff','parent','reason'])
    h=valid(req['source']);path=BASE/'originals'/h
    need(path.exists() and sha(path.read_bytes())==h,'original report unavailable','evidence_error')
    parent=req['parent'];old=sealed(parent) if parent else None
    if old:
        need(old['spec']['source']==h,'revision must use the same source')
        text(req['reason'])
    else:need(parent is None and req['reason'] is None,'unexpected parent')
    f=compile_spec(read_document(path),req['model'],req['cutoff'])
    f['engine']=engine();spec_hash=key(f);run_id=key([parent,spec_hash])
    if old:need(spec_hash!=old['spec_hash'],'no change, use original run')
    out=path_for(run_id);out.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (out/'seal.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if (out/'seal.json').exists():return status(run_id)
        rc,log=run(f['preflight'],'premises')
        need(rc==0,public_error(log),'lean_type_error')
        axioms=[log_axioms(log,'preflight'+str(i)) for i in range(len(f['checks']))]
        state='ready'
        if f['failures']:state='inconsistent' if any(v['kind']=='inconsistent' for v in f['failures']) else 'witness_invalid'
        rec=dict(run_id=run_id,spec_hash=spec_hash,parent=parent,reason=req['reason'],spec=f,
                 created=now(),diff=compare(old,f),admission=state,preflightUid=SPEC_UID,preflightHash=sha(log.encode()),axioms=axioms)
        put(out/'admission.log',log.encode())
        put(out/'seal.json',encoded(sign(rec)))
    return status(run_id)
def attempts(run_id):
    root=path_for(run_id)/'attempts'
    result=[]
    for path in sorted(root.glob('*.json')):
        a=authenticated(path)
        need(a['run_id']==run_id and a['seq']==len(result)+1 and a['previous']==(key(result[-1]) if result else None),'attempt provenance')
        result.append(a)
    return result
def status(h):
    rec=sealed(h);f=rec['spec'];history=attempts(h)
    states={k:'open' for k in f['obligations']}
    for a in history:
        need(a['spec_hash']==rec['spec_hash'],'attempt seal mismatch')
        if a['result'] in ('proved','refuted'):
            need(a['obligation'] in states and a['goal_digest']==f['obligations'][a['obligation']]['digest'],'obligation mismatch')
            states[a['obligation']]=a['result']
    state=rec['admission']
    if state=='ready':
        state='counterexample' if 'refuted' in states.values() else 'open' if 'open' in states.values() else 'proved'
    return dict(**rec,status=state,states=states,history=history,open=[k for k,v in states.items() if v=='open'],
                branchOnly=bool(rec['parent']),complete=rec['admission']=='ready' and 'open' not in states.values(),
                proofUid=PROOF_UID)
def prove(req):
    h=valid(req['run_id']);out=path_for(h);rec=sealed(h);f=rec['spec']
    with (out/'submit.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        view=status(h);hist=view['history'];attempt=key(req)
        if any(a['attempt']==attempt for a in hist):return view
        name=req.get('obligation','');goal=f['obligations'].get(name) if isinstance(name,str) else None
        a=dict(run_id=h,spec_hash=rec['spec_hash'],seq=len(hist)+1,obligation=str(name)[:80],goal_digest=goal['digest'] if goal else None,
               attempt=attempt,previous=key(hist[-1]) if hist else None,submitted=now(),kind=req.get('kind',''),result='rejected')
        try:
            keys(req,['op','run_id','spec_hash','obligation','kind','proof'])
            need(valid(req['spec_hash'])==rec['spec_hash'],'wrong specification hash')
            need(rec['admission']=='ready','blocked by '+rec['admission'])
            need(rec['spec']['engine']==engine(),'engine changed, create an explicit revision')
            need(goal and view['states'][name]=='open','unknown or already closed obligation')
            need(req['kind'] in ('prove','refute'),'invalid proof direction')
            body=proof_body(req['proof'],f['symbols']+list(goal['parameters']))
            stmt=goal['statement'] if req['kind']=='prove' else goal['refutation']
            src=f['prefix']+'theorem verifiedClaim : '+stmt+' := by\n  '+body+'\n#print axioms verifiedClaim\nend Frozen\n'
            rc,log=run(src,'proof')
            a.update(lean=src,workerUid=PROOF_UID,logHash=sha(log.encode()))
            if rc:a.update(result='failed',diagnostic=public_error(log))
            else:
                a['axioms']=log_axioms(log,'verifiedClaim')
                a['result']='proved' if req['kind']=='prove' else 'refuted'
        except Invalid as e:a['diagnostic']=public_error(str(e))
        except (subprocess.SubprocessError,OSError) as e:a.update(result='tool_error',diagnostic=type(e).__name__)
        put(out/'submissions'/(attempt+'.json'),encoded(req))
        put(out/'attempts'/('%08d.json'%a['seq']),encoded(sign(a)))
    return status(h)
def request(req,role):
    if role=='design':
        keys(req,['op','raw'])
        raw=base64.b64decode(req['raw'],validate=True)
        need(0<len(raw)<=24*1024**2,'invalid bytes')
        h=sha(raw);p=BASE/'originals'/h;put(p,raw)
        doc=read_document(p)
        need(not doc['review'],'document outside scope or unreadable','evidence_error')
        return dict(status='read',source=h,document=key(doc),packet=design(doc))
    if role=='freeze':return freeze(req)
    if role=='submit':return prove(req)
    if role=='status':
        keys(req,['op','run_id'])
        return status(req['run_id'])
    raise Invalid('unknown endpoint')
def dispatch(req,role):
    need(isinstance(req,dict) and req.get('op')==role,'endpoint mismatch')
    try:return request(req,role)
    except (ValueError,KeyError,IndexError,TypeError,ArithmeticError,RecursionError,subprocess.SubprocessError,OSError) as ex:
        error=getattr(ex,'kind','invalid_request' if isinstance(ex,(KeyError,ValueError,TypeError)) else 'tool_error')
        reason=public_error(str(ex)) if isinstance(ex,Invalid) else type(ex).__name__
        rejected=dict(status=error,error=reason,requestHash=key(req),endpoint=role)
        if role in ('freeze','submit'):put(BASE/'rejected-requests'/(key(req)+'.json'),encoded(req))
        put(BASE/'rejections'/(key(rejected)+'.json'),encoded(sign(rejected)))
        return rejected
if __name__=='__main__':
    os.umask(0o077)
    if sys.argv[1:] == ['init']:init()
    else:
        try:
            role=sys.argv[1];raw=sys.stdin.buffer.read(34*1024**2 if role=='design' else 1024**2)
            req=parse(raw)
            print(json.dumps(sign(dict(requestHash=key(req),result=dispatch(req,role))),ensure_ascii=False))
        except Exception as ex:print(json.dumps(dict(status='tool_error',error=type(ex).__name__)))
