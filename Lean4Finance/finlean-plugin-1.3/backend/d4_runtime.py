"""Run generated Lean input via stdin, without a project-writable user or inherited descriptors."""
import os,subprocess,resource,ctypes,sys,pwd,functools,hashlib
from pathlib import Path
from .store import PROJECT
from .ontology import ensure
BASE=PROJECT/'artifacts'/'frozen-v1'
SPEC_UID=61471
PROOF_UID=61472
def limits():
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_CPU,(50,55))
    resource.setrlimit(resource.RLIMIT_AS,(12<<30,12<<30))
    resource.setrlimit(resource.RLIMIT_FSIZE,(0,0))
    os.umask(0o077)
    if ctypes.CDLL(None).prctl(38,1,0,0,0):os._exit(71)

@functools.lru_cache
def setup():
    ensure(os.geteuid()==0,'restricted executor requires NAS supervisor')
    for uid in (SPEC_UID,PROOF_UID):
        try:pwd.getpwuid(uid)
        except KeyError:continue
        raise RuntimeError('reserved UID conflict')
    lp=subprocess.check_output(['lake','env','printenv','LEAN_PATH'],text=True,cwd=PROJECT).strip()
    lean=Path(subprocess.check_output(['lake','env','which','lean'],text=True,cwd=PROJECT).strip()).resolve()
    root=lean.parents[1]
    rel=lambda p:os.path.relpath(p,PROJECT)
    paths=[rel(p) for p in lp.split(':') if p]+[rel(root/'lib/lean')]
    env=dict(LANG='C.UTF-8',HOME='/nonexistent',PATH='/usr/bin:/bin',LEAN_SYSROOT=rel(root),
        LEAN_PATH=':'.join(paths),LD_LIBRARY_PATH=rel(root/'lib/lean')+':'+rel(root/'lib'))
    import tempfile,shutil
    tmp=tempfile.TemporaryDirectory(prefix='finlean-runtime-',dir='/tmp')
    setup.temp=tmp
    r=Path(tmp.name);(r/'bin').mkdir(mode=0o755)
    dest=r/'bin/lean';shutil.copyfile(lean,dest)
    dest.chmod(0o555);dest.parent.chmod(0o755);r.chmod(0o755)
    return str(dest),env
def run(code,role):
    exe,env=setup()
    uid={'premises':SPEC_UID,'proof':PROOF_UID}[role]
    res=subprocess.run([exe,'-j1','--stdin'],input=code,text=True,capture_output=True,
        cwd=PROJECT,env=env,user=uid,group=uid,extra_groups=[],close_fds=True,preexec_fn=limits,timeout=75)
    return res.returncode,res.stdout+res.stderr
def probe():
    BASE.mkdir(parents=True,exist_ok=True,mode=0o700)
    exe,env=setup()
    print('vault',oct(BASE.stat().st_mode & 511),'tool',exe)
    for role,uid in [('premises',SPEC_UID),('proof',PROOF_UID)]:
        p=subprocess.run(['/usr/bin/python3','-I','-c',
             "import os;print(os.geteuid(),os.getgroups(),os.access('.',os.W_OK),os.access('artifacts/frozen-v1',os.R_OK|os.X_OK))"],
             cwd=PROJECT,user=uid,group=uid,extra_groups=[],env=dict(PATH='/usr/bin:/bin'),capture_output=True,text=True,preexec_fn=limits)
        print(role,p.stdout,p.stderr[:140])
        rc,out=run('import Std\n#check Rat\n#check Rat.div_def\n',role)
        print(rc,out[:680])
if __name__=='__main__':probe()
