"""Operator-run CLI for deployment and real-document acceptance under Claude Code."""
from .store import PROJECT,DEFAULT_CORPUS as ROOT,write_json
from .ontology_host import remote
from .ontology import digest,ensure
from pathlib import Path
import re,json,sys,subprocess,os,hashlib
BASE=PROJECT/'artifacts/d4'
def environment():
    remote([],'''id -u; uname -sr; grep 'CapEff' /proc/self/status; command -v setpriv; command -v bwrap; command -v openssl; command -v unshare; command -v setfacl; command -v runuser; stat -c '%a %u %n' .. . /tmp; df -h . /tmp; lake env which lean; lake env printenv LEAN_PATH |cut -c1-550; python -V; cat /sys/fs/cgroup/memory.max; python -c "import ctypes;print('landlock abi',ctypes.CDLL(None).syscall(444,0,0,1))"; du -sh .lake/build/lib/lean/ResearchCore; ls -ld ../lean-env''')
def runtime():remote(['research_pipeline/d4_runtime.py'],'python -m research_pipeline.d4_runtime')
def paths():
    remote([],'''namei -l .lake/packages/mathlib/.lake/build/lib/lean/Mathlib/Basic/Real/Basic.olean; ls -l .lake/build/lib/lean/ResearchCore/ReportBridge.olean; lake env lean --print-prefix; ls -lh .lake/build/lib/lean/ResearchCore/ReportBridge.*; which strace; cat .lake/build/lib/lean/ResearchCore/ReportBridge.trace|head -c 364; python -c "import importlib.util;print('crypto',importlib.util.find_spec('cryptography') is not None)"''')

from .plan_model import parse
def read(p):return json.loads(p.read_text())
def outcome(p):
    r=read(p);ensure(r['type']=='result' and not r.get('is_error'),'Claude error '+p.name)
    return parse(re.sub(r'^\s*\x60{3}(?:json)?\s*|\s*\x60{3}\s*$','',r['result']))
def prepare():
    from .d4_spec import compile_spec
    from .d4_runtime import run
    for path in sorted((BASE/'data').glob('*.json')):
        k=path.stem
        d=read(next((ROOT/'dynamic').glob(k[:5]+'*/document.json')))
        try:
            f=compile_spec(d,read(path),None)
            rc,msg=run(f['preflight'],'premises')
            print(k,rc,msg[:285],f['failures'])
        except Exception as e:print(k,'error',type(e).__name__,str(e)[:175])
def stage():
    for file in BASE.glob('*.draft'):
        if not file.stat().st_size:continue
        k=file.stem
        fix=BASE/(k+'.rev')
        s=outcome(fix if fix.exists() and fix.stat().st_size else file)
        write_json(BASE/'data'/(k+'.json'),s)
    remote(['research_pipeline/d4_'+k+'.py' for k in ('host','language','runtime','spec')]+['artifacts/d4/data'],'python -m research_pipeline.d4_host prepare')

CASES=['3c30e','3c30es','ff4c3','ff4c3d','45c24','aa61c','ad04a','b29f5']
PARENTS={'3c30es':'3c30e','ff4c3d':'ff4c3'}
def initialize():
    paths=['research_pipeline/d4_'+n+'.py' for n in ('runtime','design','spec','language','worker','host')]
    remote(paths,'python -m research_pipeline.d4_worker init && cp artifacts/frozen-v1/public.pem artifacts/d4/public.pem')
def rpc(req):
    from .c4_document import encoded,key
    import base64
    from cryptography.hazmat.primitives import serialization,hashes
    from cryptography.hazmat.primitives.asymmetric import padding
    p=subprocess.run([sys.executable,'-m','research_pipeline.d4_worker',req['op']],input=encoded(req),capture_output=True,timeout=150)
    if p.returncode:raise RuntimeError(p.stderr.decode()[-430:])
    e=json.loads(p.stdout)
    if 'data' not in e:raise RuntimeError(str(e)[:260])
    pub=serialization.load_pem_public_key((BASE/'public.pem').read_bytes())
    pub.verify(base64.b64decode(e['signature']),encoded(e['data']),padding.PKCS1v15(),hashes.SHA256())
    ensure(e['data']['requestHash']==key(req),'request digest')
    return e,e['data']['result']
def inputs():
    for k in CASES:
        f=BASE/(k+'.draft');ref=BASE/(k+'.rev')
        write_json(BASE/'data'/(k+'.json'),outcome(ref if ref.exists() else f))
        if ref.exists():write_json(BASE/'data'/(k+'.original.json'),outcome(f))
    remote(['research_pipeline/d4_host.py','artifacts/d4/data'],'python -m research_pipeline.d4_host admit')
def admit():
    from .c4_document import key
    import base64
    ids={};sources={}
    for k in CASES:
        if k[:5] not in sources:
            raw,=list((ROOT/'raw').glob(k[:5]+'*'))
            h=digest(raw);_,doc=rpc(dict(op='design',raw=base64.b64encode(raw.read_bytes()).decode()))
            ensure(doc['source']==h,'original hash')
            sources[k[:5]]=h
        parent=ids.get(PARENTS.get(k))
        if k in PARENTS:ensure(parent,'needs parent')
        req=dict(op='freeze',source=sources[k[:5]],parent=parent,reason=('同一报告的另一项独立解读，保留旧版本' if parent else None),cutoff=None)
        def attempt(tag,model,**options):
            e,r=rpc(dict(req,model=model,**options))
            write_json(BASE/'results'/(tag+'.freeze'),e)
            print(tag,r.get('status'),r.get('error','')[:145],len(r.get('states',{})),flush=True)
            return r
        if (BASE/'data'/(k+'.original.json')).exists():attempt(k+'.original',read(BASE/'data'/(k+'.original.json')))
        model=read(BASE/'data'/(k+'.json'))
        r=attempt(k,model)
        if 'run_id' in r:
            ids[k]=r['run_id']
            if r['spec']['lateInputs']:attempt(k+'.cutoff',model,cutoff=r['spec']['published'])
def main():
    funcs={k:globals()[k] for k in ('prepare','stage','runtime','initialize','inputs','admit')}
    funcs[sys.argv[1]]()

def proofs():
    for p in sorted(list(BASE.glob('*.proof'))+list(BASE.glob('*.repair'))+list(BASE.glob('*.repair2'))):
        if not p.stat().st_size:continue
        answers=outcome(p)
        ensure(isinstance(answers,list),'proof list')
        write_json(BASE/'proofs'/(p.name+'.json'),answers)
    remote(['research_pipeline/d4_host.py','artifacts/d4/proofs'],'python -m research_pipeline.d4_host execute')
def execute():
    for k in CASES:
        idx=read(BASE/'results'/(k+'.freeze'))['data']['result']
        if idx['status']=='inconsistent':
            _,r=rpc(dict(op='status',run_id=idx['run_id']))
            ensure(not r['complete'] and not r['history'],'incompatible spec could not close')
        for file in sorted((BASE/'proofs').glob(k+'.*.json')):
            for item in read(file):
                ensure(set(item)=={'kind','obligation','spec_hash','proof'},'proof body fields')
                req=dict(op='submit',run_id=idx['run_id'],**item)
                e,r=rpc(req)
                if 'history' not in r:raise RuntimeError(str(r)[:275])
                ensure(r['spec']==idx['spec'],'post-freeze model drift')
                z=r['history'][-1];print(k,item['obligation'],r['states'][item['obligation']],z.get('diagnostic','')[:315],flush=True)
        e,r=rpc(dict(op='status',run_id=idx['run_id']))
        write_json(BASE/'results'/(k+'.report'),e)
        if r['history']:
            check,equiv=rpc(req)
            ensure(equiv==r,'duplicate retry')

PLUGIN=PROJECT/'finlean-plugin-1.3'
SCRIPTS=PLUGIN/'plugins/finlean/scripts'
def install():
    import shutil
    from .d4_package import build
    pem=BASE/'public.pem';pin=Path.home()/'.config/finlean/d4-public.pem'
    ensure(digest(pem)==os.environ['FINLEAN_D4_PUBLIC_SHA256'],'server key mismatch')
    if pin.exists():ensure(pin.read_bytes()==pem.read_bytes(),'existing pin mismatch')
    else:
        with pin.open('xb') as f:f.write(pem.read_bytes())
        pin.chmod(0o600)
    for k in ('language','spec','worker','design','runtime','prompt'):
        s=PROJECT/'research_pipeline'/('d4_'+k+'.py')
        shutil.copyfile(s,SCRIPTS/s.name if k=='prompt' else PLUGIN/'backend'/s.name)
    build()
    subprocess.run([sys.executable,str(PLUGIN/'install.py'),'install','--host','claude'],check=True)
    installed=json.loads(subprocess.check_output(['claude','plugin','list','--json']))
    ensure(any(x['id']=='finlean@finlean-local' and x['version']=='1.3.0' and x['enabled'] for x in installed),'version')
    write_json(BASE/'installation.json',dict(version=subprocess.check_output(['finlean','--version'],text=True).strip(),
        anchor=digest(pin),archive=digest(PROJECT/'releases/finlean-1.3.0.zip')))
def cli():
    folder=BASE/'plugin'
    def invoke(*args):
        p=subprocess.run(['finlean',*args,'--out',str(folder),'--json'],text=True,capture_output=True,timeout=240)
        ensure(p.returncode==0,p.stdout[:420]+p.stderr[:100])
        return json.loads(p.stdout)
    k='3c30e'
    path=next((ROOT/'raw').glob(k+'*.html'))
    d=invoke('design',str(path));ensure(d['source']==digest(path) and Path(d['packet']).read_text()==(BASE/(k+'.ask')).read_text(),'design')
    rec=invoke('freeze',d['source'],'--model',str(BASE/'data/3c30e.json'))
    first=rec['run_id']
    result=invoke('prove',first,'--proofs',str(BASE/'proofs/3c30e.repair2.json'))
    ensure(result['status']=='proved' and result['attempts']==rec['attempts'],'replay')
    rev=invoke('revise',first,'--model',str(BASE/'data/3c30es.json'),'--reason','同一报告的另一项独立解读，保留旧版本')
    child=rev['run_id']
    ensure(child!=first and rev['parent']==first and len(rev['obligations'])==2,'branch')
    state=invoke('frozen-status',first)
    ensure(state==rec,'parent drift')
    final=invoke('render',child)
    ensure(final==rev and Path(final['report']).is_file(),'render')
    write_json(BASE/'cli.json',dict(parent=first,child=child,replayed=result['submitted']))
    print('CLI replay',first[:10],child[:10],result['attempts'],final['status'])
def isolation():
    from .d4_audit import isolation as op
    op()
def review():
    from .d4_audit import review as op
    op()
def browser():
    from .d4_audit import browser as op
    op()
def deliver():
    from .d4_audit import deliver as op
    op()
def status():
    out=ROOT/'frozen'
    d=read(out/'delivery.json')
    ensure(all(digest(PROJECT/item)==h for item,h in d['files'].items()),'file drift')
    s=read(out/'summary.json')
    print('Synchronized',d['localNasMatches'],'files, version',s['version'],'goal statuses',s['stats'],'failed attempts (not extra goals)',s['failedAttempts'])
    print('Installed skill',read(out/'host.json')['liveGoals'])
    print('CLI verified. Receipt',digest(out/'delivery.json'))
if __name__=='__main__':{k:globals()[k] for k in ('prepare','stage','runtime','initialize','inputs','admit','proofs','execute','install','cli','isolation','review','browser','deliver','status')}[sys.argv[1]]()
