from pathlib import Path
import sys,json,subprocess,os
root=Path(__file__).resolve().parent
os.chdir(root)
def prepare():
 from build import build
 build()

def kernel():
 import re,hashlib,shlex,time
 start=int(time.time());src=Path('public/data/Verified.lean').read_bytes()
 fingerprint='436e6affac6ac844f4526f7c31250de81f66d5fb640389d7acaf5c25f64f9d5a'
 assert hashlib.sha256(src).hexdigest()==fingerprint
 logs=remote(src)
 def receipts(t):return re.findall(r"'Fidelity\.([\w.]+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",t)
 hits=receipts(logs);assert hits==receipts(Path('public/data/Verified.log').read_text()) and len(hits)==103
 assert all(not v or set(v.split(', '))<={'propext','Quot.sound','Classical.choice'} for n,v in hits)
 (root/'build').mkdir(exist_ok=True)
 Path('build/kernel.json').write_text(json.dumps(dict(started=start,finished=int(time.time()),count=len(hits),sha=fingerprint,engine='Lean 4.36.0',receipt=logs)))
 print('KERNEL_OK',len(hits),fingerprint)
def exercise():
 import urllib.request as http,time
 base='http://127.0.0.1:8787'
 def state():
    return json.load(http.urlopen(base+'/api/status'))
 first=state();print('enabled',first['available'])
 job=json.load(http.urlopen(http.Request(base+'/api/verify',headers={'Origin':base,'X-FinLean':first['token']},method='POST',data=b'')))
 for _ in range(160):
    r=state()
    if r['status']!='running':break
    time.sleep(1)
 print(r['status'],r.get('count'),r.get('sha'));assert r['id']==job['id'] and r['status']=='ok'
def browser(script):
 subprocess.run(['node','tests/'+script+'.cjs'],env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},timeout=230,check=True)
def screens():
 for k in ('alba','henry','iowa','sigma'):
    if not Path('public/assets/'+k+'.png').exists():
        from pypdf import PdfReader
        assert len(PdfReader('public/data/'+k+'.pdf').pages)>0
        sys.path.insert(0,str(Path('../artifacts/fleLogs/solver').resolve()))
        import pymupdf
        with pymupdf.open('public/data/'+k+'.pdf') as d:d[0].get_pixmap(matrix=pymupdf.Matrix(.76,.76)).save('public/assets/'+k+'.png')
 browser('screen')
def flows():browser('workflows')

def remote(src):
 import shlex,re
 cfg=Path.home()/'.config/finlean';pr=json.loads((cfg/'config.json').read_text())
 ssh=['ssh','-oBatchMode=yes','-oConnectTimeout=12']
 if pr.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
 program=Path('remote.py').read_text()
 assert all(re.fullmatch('/[A-Za-z0-9/_-]+',pr[x]) for x in ('project','env'))
 cmd='cd '+pr['project']+' && source '+pr['env']+'/env.sh && '+pr['env']+'/pipeline-venv/bin/python -c '+shlex.quote(program)
 res=subprocess.run(ssh+[pr['alias'],cmd],input=src,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=145)
 if res.returncode:raise RuntimeError((res.stdout+res.stderr).decode(errors='replace')[-490:])
 return res.stdout.decode()
def verify_draft():
 import draft
 draft.verify()
def trial():
 import urllib.request as http,time
 base='http://127.0.0.1:8787'
 data=json.load(http.urlopen(base+'/data/alba.json'))
 token=json.load(http.urlopen(base+'/api/status'))['token']
 sample=[[i,x[0],x[2]] for i,x in enumerate(data['blocks']) if x[0]<=2]
 headers={'Origin':base,'X-FinLean':token}
 job=json.load(http.urlopen(http.Request(base+'/api/draft',headers=headers,method='POST',data=json.dumps(dict(rows=sample)).encode())))
 Path('build/session.txt').write_text(job['id'])
 for _ in range(225):
    j=json.load(http.urlopen(http.Request(base+'/api/draft/'+job['id'],headers=headers)))
    if j['stage'] in ('done','error'):break
    time.sleep(1)
 print(j['stage'],j.get('why',''))
 if j.get('doc'):
    d=j['doc'];print('model',d['model'],'claims',len(d['rows']),'checks',len(d['tests']),'receipt',d.get('receipt',{}).get('count'),'blocked',len(d['errors']))
    Path('build/trial.json').write_text(json.dumps(d,ensure_ascii=False))
 assert j['stage']=='done' and d['rows']
 if d['tests']:assert d.get('receipt')
def studio():browser('studio')
def validate():browser('validate')
def saved():browser('saved')
def recover():browser('recover')
def pack():
 import pack as p
 p.build_release()
if __name__=='__main__':globals()[sys.argv[1]]()
