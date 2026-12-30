"""Use an immutable secondary run for audit policy revisions. No input paths go to the model."""
from audit import *
from run_default import host
from sem import call
from batch import batch
from source8 import V
import fcntl
def perform(p):
 p=Path(p)
 if p.suffix.lower() not in ('.html','.xlsx','.pdf') or not 0<p.stat().st_size<=24*1024**2:raise ValueError('invalid input')
 fingerprint=sha(p);k='v8'+fingerprint[:18]
 d=D/k;d.mkdir(exist_ok=True)
 out=V/'reports'/(fingerprint+'.json')
 with (d/'lock').open('a') as f:
    fcntl.flock(f,fcntl.LOCK_EX)
    dest=d/('source'+p.suffix.lower())
    if not dest.exists():
        if list(d.glob('source.*')):raise ValueError('source type mismatch')
        shutil.copyfile(p,dest);dest.chmod(0o400)
    assert sha(dest)==fingerprint
    if out.exists():
        host('audit8 verifyone '+k)
    else:
        if not (A/(k+'-design.txt')).exists():
            host('audit8 intake '+k)
            parts=list(A.glob(k+'-read*.txt'))
            if parts:batch([v.stem for v in parts],3);host('audit8 merge '+k)
        if not (d/'analysis8.json').exists():
            call(k+'-design')
            host('audit8 build '+k)
        call(k+'-check8')
        host('audit8 production '+k)
    if not out.exists():raise RuntimeError('review packet missing')
    return str(out)
