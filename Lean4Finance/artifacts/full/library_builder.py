"""Remote side of a content-addressed build. No download, no lake update and no shell input."""
import re,hashlib,json,concurrent.futures,stat,fcntl
packet=json.loads(sys.stdin.buffer.read());sources=packet['sources']
key=packet['key']
assert re.fullmatch('[a-f0-9]{64}',key)
assert hashlib.sha256(json.dumps(sources,ensure_ascii=False,sort_keys=True).encode()).hexdigest()==key
assert all(re.fullmatch(r'(?:ResearchCore(?:\.[a-zA-Z][a-zA-Z0-9_]*)?|ReportModels.NovemberSupport|ResearchExtensions\.[a-zA-Z][a-zA-Z0-9_]*)',x) for x in sources)
os.umask(0o022)
base=Path('.finlean-library')
base.mkdir(exist_ok=True);dest=base/key
with (base/(key+'.lock')).open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 if (dest/'manifest.json').exists():
    print((dest/'manifest.json').read_text());sys.exit()
 depdir=base/('deps-'+root.name)
 with (base/'deps.lock').open('a') as dep_lock:
    fcntl.flock(dep_lock,fcntl.LOCK_EX)
    if not depdir.exists():
        scratch=Path(tempfile.mkdtemp(dir=base));scratch.chmod(0o755)
        try:
            def copy_dep(row):
                directory,source=row
                if source.name.startswith('._') or source.is_symlink() or not source.name.endswith(('.olean','.olean.server','.olean.private','.ir','.ir.sig')):return
                destfile=scratch/directory.parts[2]/source.relative_to(directory)
                destfile.parent.mkdir(exist_ok=True,parents=True)
                shutil.copyfile(source,destfile)
                destfile.chmod(0o444)
            dirs=sorted(Path('.lake/packages').glob('*/.lake/build/lib/lean'))
            with concurrent.futures.ThreadPoolExecutor(14) as pool:
                list(pool.map(copy_dep,[(directory,f) for directory in dirs for f in directory.rglob('*') if f.is_file()]))
            scratch.rename(depdir)
        finally:shutil.rmtree(scratch,ignore_errors=True)
 deps=sorted(depdir.iterdir())
 with tempfile.TemporaryDirectory(dir=str(base)) as td:
    staging=Path(td);staging.chmod(0o755)
    src=staging/'sources';out=staging/'lib';src.mkdir();out.mkdir()
    tmp=Path(tempfile.mkdtemp(dir='/tmp'))
    try:
        exe=tmp/'bin/lean';exe.parent.mkdir()
        shutil.copyfile(root/'bin/lean',exe);exe.chmod(0o555);exe.parent.chmod(0o555);tmp.chmod(0o755)
        src=tmp/'source';src.mkdir()
        imports={}
        for n,body in sources.items():
            file=src/(n.replace('.','/')+'.lean')
            file.parent.mkdir(exist_ok=True,parents=True);file.write_text(body)
            imports[n]=set(re.findall(r'(?m)^\s*(?:public\s+)?import\s+([\w.]+)',body)) & set(sources)
        info={}
        def compile_one(n):
            path=n.replace('.','/')
            work=tmp/('build-'+n)
            work.mkdir();os.chown(work,61473,61473);work.chmod(0o700)
            libs=[out,*deps,root/'lib/lean']
            env=dict(HOME='/nonexistent',LANG='C.UTF-8',PATH=str(exe.parent),LEAN_SYSROOT=str(root),LEAN_PATH=':'.join(map(str,libs)),LD_LIBRARY_PATH=str(root/'lib/lean')+':'+str(root/'lib'))
            def sandbox():
                limit([src,out,*deps],work)
            args=[str(exe),'-j1','-s8192','--root='+str(src),'-o',str(work/'module.olean'),str(src/(path+'.lean'))]
            # Run the isolated builder in a fresh Python process. Do not fork with Python threads.
            payload=json.dumps([args,env,list(map(str,[src,out,*deps])),str(work),str(tmp)])
            p=subprocess.run([sys.executable,'-c',BUILDER],input=payload,text=True,capture_output=True,timeout=220)
            if p.returncode or 'declaration uses ' + "'sorry'" in p.stdout:
                raise RuntimeError(n+' '+str(p.returncode)+' '+(p.stdout+p.stderr)[:1700])
            result={}
            for suffix in ('.olean','.olean.private','.olean.server','.ir','.ir.sig'):
                f=work/('module'+suffix)
                if not f.exists() and suffix!='.olean':continue
                assert stat.S_ISREG(f.lstat().st_mode) and f.lstat().st_nlink==1
                data=f.read_bytes();target=out/(path+suffix);target.parent.mkdir(exist_ok=True,parents=True)
                target.write_bytes(data);target.chmod(0o444);result[suffix]=hashlib.sha256(data).hexdigest()
            shutil.rmtree(work)
            return n,result
        while imports:
            ready=[n for n,v in imports.items() if not v]
            if not ready:raise RuntimeError('cycle '+str(imports))
            with concurrent.futures.ThreadPoolExecutor(5) as pool:
                for name,hashes in pool.map(compile_one,ready):
                    info[name]=hashes;del imports[name]
                    for s in imports.values():s.discard(name)
        result=json.dumps(dict(key=key,compiled=info,packages=[str(p) for p in deps],lean=root.name))
        (staging/'manifest.json').write_text(result)
        staging.rename(dest)
        print(result)
    finally:shutil.rmtree(tmp,ignore_errors=True)

