"""FinLean 1.3 sealed protocol. Only the NAS verifies proofs and signs state."""
import argparse,base64,hashlib,json,os,subprocess,shutil,re,tempfile,datetime
from pathlib import Path
HERE=Path(__file__).resolve().parent
CFG=Path.home()/'.config/finlean'
KEY=CFG/'d4-public.pem'
def require(ok,why):
    if not ok:raise ValueError(why)
def unique(kv):
    d=dict(kv);require(len(d)==len(kv),'duplicate JSON key');return d
def read(p):return json.loads(Path(p).read_text(),object_pairs_hook=unique)
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def key(x):return sha(enc(x))
def write(p,b):
    p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
    if not isinstance(b,bytes):b=b.encode() if isinstance(b,str) else (json.dumps(b,ensure_ascii=False,indent=2)+'\n').encode()
    with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as f:f.write(b)
    os.replace(f.name,p)
def valid(s):
    require(re.fullmatch('[0-9a-f]{64}',s),'Expected SHA-256');return s
def check_envelope(e,req=None):
    require(KEY.is_file() and not KEY.stat().st_mode & 0o022,'Missing or writable verifier trust anchor')
    data=e['data']
    with tempfile.NamedTemporaryFile() as s:
        s.write(base64.b64decode(e['signature'],validate=True));s.flush()
        run=subprocess.run(['openssl','dgst','-sha256','-verify',str(KEY),'-signature',s.name],input=enc(data),capture_output=True)
        require(run.returncode==0,'Invalid NAS signature')
    if req is not None:require(data['requestHash']==key(req),'Response does not match request')
    r=data['result']
    if 'spec' in r:
        require(r['spec_hash']==key(r['spec']) and r['run_id']==key([r['parent'],r['spec_hash']]),'Seal digest mismatch')
        require(set(r['states'])==set(r['spec']['obligations']),'Obligations changed')
        prev=None
        for j,a in enumerate(r['history']):
            require(a['seq']==j+1 and a['previous']==prev and a['spec_hash']==r['spec_hash'] and a['run_id']==r['run_id'],'Broken proof record')
            prev=key(a)
    return r
def call(req,cfg):
    role=req['op']
    require(role in ('design','freeze','submit','status'),'invalid endpoint')
    cmd=['ssh','-T','-oBatchMode=yes','-oStrictHostKeyChecking=yes','-oConnectTimeout=12','-oForwardAgent=no','-oClearAllForwardings=yes']
    if cfg.get('private_config'):cmd+=['-F',str(CFG/'ssh_config')]
    cmd+=[cfg['alias'],'cd '+cfg['project']+' && source '+cfg['env']+'/env.sh && exec '+cfg['env']+'/pipeline-venv/bin/python -m research_pipeline.d4_worker '+role]
    p=subprocess.run(cmd,input=enc(req),capture_output=True,timeout=180)
    require(p.returncode==0,'NAS transport failed, query status or retry the same request')
    e=json.loads(p.stdout,object_pairs_hook=unique)
    require('signature' in e,'No signed response')
    return e,check_envelope(e,req)
def proof_packet(r):
    import runpy
    return runpy.run_path(str(HERE/'d4_prompt.py'))['proof_prompt'](r)
def html(r):
    return (HERE/'sealed.html').read_text().replace('__DATA__',json.dumps(r,ensure_ascii=False).replace('<','\\u003c'))
def save(root,e,r):
    if 'spec' not in r:
        write(root/'diagnostics'/(key(e)+'.json'),e)
        return r
    out=root/r['run_id']
    write(out/'receipts'/(key(e)+'.json'),e)
    write(out/'receipt.json',e);write(out/'spec.json',r['spec']);write(out/'audit.html',html([r]))
    write(out/'Model.lean',r['spec']['preflight'])
    write(out/'proof.txt',proof_packet(r) if r['admission']=='ready' and r['open'] else '没有可提交的命题。请检查前提及核验状态。')
    for a in r['history']:
        if 'lean' in a:write(out/('attempt-'+str(a['seq'])+'.lean'),a['lean'])
    if r['parent']:write(out/'diff.json',r['diff'])
    return dict(status=r['status'],run_id=r['run_id'],spec_hash=r['spec_hash'],parent=r['parent'],obligations=r['states'],remaining=r['open'],
        preconditions=r['admission'],blocked=r['spec']['failures'],laterThanTitle=r['spec']['lateInputs'],
        attempts=len(r['history']),lastDiagnostic=r['history'][-1].get('diagnostic') if r['history'] else None,
        proofPacket=str(out/'proof.txt'),report=str(out/'audit.html'))
def add_cli(subs):
    for k in ('design','freeze','revise','prove','frozen-status','render'):
        p=subs.add_parser(k)
        p.add_argument('item');p.add_argument('--out',default='finlean-runs');p.add_argument('--json',action='store_true')
        if k in ('freeze','revise'):
            p.add_argument('--model',required=True);p.add_argument('--as-of',type=lambda x:datetime.date.fromisoformat(x).isoformat())
        if k=='revise':p.add_argument('--reason',required=True)
        if k=='prove':p.add_argument('--proofs',required=True)
def execute(a,cfg):
    root=Path(a.out).expanduser().resolve();k=a.command
    if k=='design':
        b=Path(a.item).expanduser().read_bytes()
        require(0<len(b)<=24*1024**2,'invalid size')
        e,r=call(dict(op='design',raw=base64.b64encode(b).decode()),cfg)
        if r.get('error'):return save(root,e,r)
        require(sha(b)==r['source'],'source differs')
        p=root/r['source']/'design.txt';write(p,r['packet'])
        return dict(status='read',packet=str(p),source=r['source'],document=r['document'])
    h=valid(a.item)
    if k in ('freeze','revise'):
        parent=None;cutoff=a.as_of
        if k=='revise':
            _,old=call(dict(op='status',run_id=h),cfg)
            parent=h;h=old['spec']['source'];cutoff=cutoff or old['spec']['cutoff']
        e,r=call(dict(op='freeze',source=h,parent=parent,cutoff=cutoff,reason=getattr(a,'reason',None),model=read(a.model)),cfg)
        return save(root,e,r)
    if k=='prove':
        items=read(a.proofs)
        require(isinstance(items,list) and 0<len(items)<=24,'请提交非空证明数组')
        results=[]
        for x in items:
            require(set(x)=={'obligation','proof','kind','spec_hash'},'只能提交冻结摘要、义务 ID、证明方向和证明体')
            e,r=call(dict(op='submit',run_id=h,**x),cfg)
            summary=save(root,e,r)
            if 'spec' not in r:return summary
            record=next(z for z in r['history'] if z['attempt']==key(dict(op='submit',run_id=h,**x)))
            results.append({k:record[k] for k in ('obligation','result','diagnostic','seq') if k in record})
        return dict(summary,submitted=results)
    e,r=call(dict(op='status',run_id=h),cfg)
    return save(root,e,r)
