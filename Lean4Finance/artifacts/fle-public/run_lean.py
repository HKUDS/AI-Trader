from research_pipeline import d4_runtime as rt
from pathlib import Path
import hashlib,tempfile,shutil,os
p=Path('artifacts/fle-public/FLEAudit.lean')
s=p.read_bytes()
print('sha256',hashlib.sha256(s).hexdigest())
root=Path('../lean-env/elan/toolchains/leanprover--lean4---v4.36.0')
with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
 exe=Path(tmp)/'bin/lean'
 exe.parent.mkdir()
 shutil.copyfile(root/'bin/lean',exe)
 exe.chmod(0o555);exe.parent.chmod(0o755);Path(tmp).chmod(0o755)
 env=dict(LANG='C.UTF-8',HOME='/nonexistent',PATH='/usr/bin:/bin',LEAN_SYSROOT=str(root),LEAN_PATH=str(root/'lib/lean'),LD_LIBRARY_PATH=str(root/'lib/lean')+':'+str(root/'lib'))
 rt.setup=lambda:(str(exe),env)
 import subprocess
 res=subprocess.run([str(exe),'-j1','-s8192','--stdin'],cwd=rt.PROJECT,env=env,input=s,text=False,capture_output=True,user=rt.PROOF_UID,group=rt.PROOF_UID,extra_groups=[],close_fds=True,preexec_fn=rt.limits,timeout=110)
 rc,msg=res.returncode,(res.stdout+res.stderr).decode()
 print(msg[:2650])
 p.with_suffix('.log').write_text('sha256 '+hashlib.sha256(s).hexdigest()+'\n'+msg+'\nexit '+str(rc)+'\n')
 raise SystemExit(rc)
