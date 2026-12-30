"""Single use in the pre-registered comparison. Never used on uploaded documents."""
from audit import *
import resource
def compute(k):
 assert k.removeprefix('pair') in NEW and read(BASE/'registration.json')[k.removeprefix('pair')][0]==sha(file(k))
 code=output(k,'program')
 with tempfile.TemporaryDirectory(dir='/private/tmp') as wd:
    # default deny. No user files, network, writable paths, other executable or imported third-party tools.
    exe=Path(sys.executable).resolve()
    allowed=['/usr/lib','/System/Library','/usr/share','/Library/Apple','/dev/null','/dev/urandom','/private/var/db/timezone',str(exe.parent.parent/'lib'),str(exe),str(Path(sys.executable).parent.parent/'lib')]
    profile='(version 1)(deny default)(allow sysctl-read)(allow file-read-metadata)(allow file-read* '+''.join('(subpath '+js(s)+')' for s in allowed)+')'
    init="""import sys,json,resource,ctypes,os
lib=ctypes.CDLL('/usr/lib/libsandbox.dylib')
assert lib.sandbox_init(sys.argv[1].encode(),0,None)==0, 'sandbox failed'
sys.argv=['report.py']
for key,hard in [(resource.RLIMIT_CPU,60),(resource.RLIMIT_FSIZE,1048576),(resource.RLIMIT_NOFILE,32),(resource.RLIMIT_CORE,0)]:
 resource.setrlimit(key,(hard,hard))
lines,program=json.load(sys.stdin)
exec(compile(program,'report.py','exec'),{'lines':lines,'__name__':'__main__'})
"""
    with tempfile.TemporaryFile() as log:
        try:
            p=subprocess.run([str(exe),'-B','-I','-S','-c',init,profile],cwd=wd,env={'LANG':'en_US.UTF-8'},input=js([[x[2] for x in doc(k)['blocks']],code]).encode(),stdout=log,stderr=subprocess.STDOUT,timeout=120)
            rc=p.returncode
        except subprocess.TimeoutExpired:rc=124
        log.seek(0)
        return dict(program=code,stdout=log.read().decode(errors='replace')[:32000],exit=rc)
