"""Trusted server-side supervisor. Only stdin contains agent text."""
import os,sys,ctypes,resource,tempfile,subprocess,hashlib,json,shutil,signal
from pathlib import Path
from research_pipeline import d4_runtime as rt
source=sys.stdin.buffer.read()
root=Path('../lean-env/elan/toolchains/leanprover--lean4---v4.36.0')
paths=[]
if globals().get('LIBRARY'):
    import re
    assert re.fullmatch('[0-9a-f]{64}',LIBRARY)
    folder=Path('.finlean-library')/LIBRARY
    manifest=json.loads((folder/'manifest.json').read_text())
    assert manifest['key']==LIBRARY
    paths=[folder/'lib']+[Path(p) for p in manifest['packages']]
    assert all(p.is_dir() and p.resolve().is_relative_to(Path('.finlean-library').resolve()) for p in paths)
libc=ctypes.CDLL(None,use_errno=True)
sec=ctypes.CDLL('libseccomp.so.2')
sec.seccomp_init.restype=ctypes.c_void_p
sec.seccomp_rule_add.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint]
sec.seccomp_load.argtypes=[ctypes.c_void_p]
def must(rc):
 if rc<0:os._exit(124)
 return rc
def limit():
 rt.limits()
 resource.setrlimit(resource.RLIMIT_NPROC,(32,32))
 resource.setrlimit(resource.RLIMIT_NOFILE,(256,256))
 if os.geteuid()==0:os._exit(123)
 # Landlock ABI v1: deny all file operations by default. Only the runtime, shared libraries
 # and this job's root-owned, read-only directory are visible. No project or other jobs.
 mask=(1<<13)-1
 policy=must(libc.syscall(444,ctypes.byref(ctypes.c_uint64(mask)),8,0))
 for p,rights in [(str(root/'lib'),12),(str(tmp),13),('/usr/lib',12),('/lib',12),('/lib64',12),('/lib64/ld-linux-x86-64.so.2',5),('/etc/ld.so.cache',4),('/dev/urandom',4),('/dev/null',4)]+[(str(p),12) for p in paths]:
    if not os.path.exists(p):continue
    fd=os.open(p,os.O_PATH|os.O_CLOEXEC)
    rule=(ctypes.c_uint64*2)(rights,fd)
    must(libc.syscall(445,policy,1,ctypes.byref(rule),0));os.close(fd)
 must(libc.syscall(446,policy,0));os.close(policy)
 # Deny network, access to other processes, namespace changes and new filesystem handles.
 f=sec.seccomp_init(0x7fff0000)
 if not f:os._exit(125)
 for op in ('socket socketpair connect accept accept4 bind listen sendto recvfrom sendmsg recvmsg ptrace process_vm_readv process_vm_writev pidfd_getfd kill tkill tgkill mount umount2 pivot_root unshare setns bpf userfaultfd io_uring_setup io_uring_enter io_uring_register open_by_handle_at name_to_handle_at memfd_create fork vfork link linkat symlink symlinkat rename renameat renameat2 mknod mknodat chmod fchmod fchmodat truncate ftruncate chown fchown fchownat keyctl add_key request_key perf_event_open').split():
    nr=sec.seccomp_syscall_resolve_name(op.encode())
    if nr>=0:must(sec.seccomp_rule_add(f,0x50001,nr,0))
 must(sec.seccomp_load(f))
with tempfile.TemporaryDirectory(dir='/tmp') as td:
 tmp=Path(td);exe=tmp/'bin/lean';exe.parent.mkdir()
 shutil.copyfile(root/'bin/lean',exe);exe.chmod(0o555);exe.parent.chmod(0o555)
 path=tmp/'Check.lean';path.write_text(CHECKER);path.chmod(0o444);tmp.chmod(0o555)
 libs=str(root/'lib/lean')
 env=dict(HOME='/nonexistent',LANG='C.UTF-8',PATH=str(exe.parent),LEAN_SYSROOT=str(root),LEAN_PATH=':'.join([*map(str,paths),libs]),LD_LIBRARY_PATH=libs+':'+str(root/'lib'))
 def limits():
    limit()
 # Pipe via a bounded supervisor reader: the Lean process cannot write any file.
 import selectors,time
 p=subprocess.Popen([str(exe),'-j1','-s8192','--run',str(path)],cwd=rt.PROJECT,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,user=UID,group=UID,extra_groups=[],preexec_fn=limits,start_new_session=True)
 sel=selectors.DefaultSelector()
 sel.register(p.stdout,selectors.EVENT_READ);sel.register(p.stdin,selectors.EVENT_WRITE)
 raw=bytearray();pos=0;start=time.monotonic()
 try:
     while p.stdout.fileno() in sel.get_map():
         if len(raw)>2000000 or time.monotonic()-start>135:raise RuntimeError('Lean time/output limit')
         for event,_ in sel.select(1):
             if event.fileobj==p.stdin:
                 try:pos+=os.write(p.stdin.fileno(),source[pos:pos+4096])
                 except BrokenPipeError:pos=len(source)
                 if pos==len(source):sel.unregister(p.stdin);p.stdin.close()
             else:
                 b=os.read(p.stdout.fileno(),65536)
                 if b:raw.extend(b)
                 else:sel.unregister(p.stdout)
     rc=p.wait(timeout=4)
 finally:
     try:os.killpg(p.pid,signal.SIGKILL)
     except ProcessLookupError:pass
 text=raw.decode(errors='replace')
 if rc or not text.strip().split('\n')[-1].startswith('FINLEAN_RESULT '):raise RuntimeError(f'Lean worker {rc}: {text[:2400]}')
 result=json.loads(text.strip().split('\n')[-1][len('FINLEAN_RESULT '):])
 print(json.dumps(dict(result=result,sha=hashlib.sha256(source).hexdigest(),uid=UID,toolchain=root.name,landlock=True,seccomp=True)))
