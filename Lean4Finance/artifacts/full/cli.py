"""FinLean global. Production pipeline has no baseline code execution or access to evaluation prompts."""
import os,sys
HERE=os.getcwd()
from pathlib import Path
import os,sys,shutil,hashlib,tempfile,argparse,json,fcntl,re,subprocess,time
from run_default import host,base
from sem import call
from batch import batch
def stage(k,s):
 f=base/'cases'/k/'progress.json';tmp=f.with_suffix('.tmp')
 tmp.write_text(json.dumps(dict(key=k,stage=s,at=time.time())));tmp.replace(f)
def key(p):return 'u'+hashlib.sha256(p.read_bytes()).hexdigest()
def attach(p,done):
 from runtime8 import perform
 stage(done['key'],'basis')
 try:done['basis']=perform(p)
 except Exception:stage(done['key'],'error');raise
 stage(done['key'],'done')
 return done
def run_dsl(p):
 if p.suffix.lower() not in ('.pdf','.xlsx','.html') or not p.is_file() or not 1<=p.stat().st_size<=24*1024**2:raise ValueError('需要 24 MB 内 PDF、HTML 或 XLSX')
 k=key(p);d=base/'cases'/k;d.mkdir(parents=True,exist_ok=True)
 dest=d/('source'+p.suffix.lower())
 with (d/'lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    if not dest.exists():
        if list(d.glob('source.*')):raise ValueError('来源类型冲突')
        shutil.copyfile(p,dest);dest.chmod(0o400)
    if key(dest)!=k:raise ValueError('文件指纹发生变化')
    done=dict(key=k,report=str(d/'final.json'),url='http://127.0.0.1:8787/audit.html#'+k)
    if (d/'final.json').is_file():
        host('checkcache '+k)
        return attach(p,done)
    if not (d/'report.json').exists():
        try:
            stage(k,'intake');host('intakeone '+k)
            parts=list((base/'sessions').glob(k+'-read*.txt'))
            if parts:
                stage(k,'read');batch([s.stem for s in parts],3);host('join '+k)
            stage(k,'design')
            try:call(k+'-design')
            except (ValueError,AssertionError):
                from shorten import shorter
                shorter(k+'-design')
            stage(k,'compute')
            from audit import result,emit,A
            try:
                model=result(k,'design')
                if 'PLACEHOLDER' in str(model) or not isinstance(model.get('vars'),dict):raise ValueError('incomplete payload')
            except ValueError:
                emit(k,'design2','First machine-readable delivery incomplete. Read the original again and supply a complete, shorter valid JSON object. No placeholders, compact (around 3600 output tokens). Double check bracket matching and citation IDs.\n'+(A/(k+'-design.txt')).read_text())
                call(k+'-design2')
            host('compute '+k)
            stage(k,'review')
            import concurrent.futures
            def review_one(q):
                from shorten import shorter
                try:
                    call(k+'-'+q)
                    if not isinstance(result(k,q),dict):raise ValueError('incomplete')
                except (ValueError,AssertionError):shorter(k+'-'+q)
            with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(review_one,['d','review']))
            stage(k,'seal')
        except Exception:
            stage(k,'error');raise
    try:host('finish '+k);host('enrich '+k)
    except Exception:stage(k,'error');raise
    host('strict '+k)
    from inspect_cores import inspect
    inspect(k)
    from final_read import read_final
    read_final(k)
    from core_read import bind
    bind(k)
    host('deliver '+k)
    from supplement import supplement
    supplement(k)
    if (base/'sessions'/(k+'-omissions.json')).exists():host('extraone '+k)
    return attach(p,done)
if __name__=='__main__':
 p=argparse.ArgumentParser(prog='finlean global',description='Claude Code 默认模型 · 全局一致性、原文审计、Lean 回执')
 p.add_argument('source',type=Path,nargs='?');p.add_argument('--list',action='store_true');p.add_argument('--serve',action='store_true')
 modes=p.add_mutually_exclusive_group()
 modes.add_argument('--basis',action='store_true',help='可选的旧版口径与根因复核')
 modes.add_argument('--dsl',action='store_true',help='显式使用历史金融 DSL 与求解器')
 modes.add_argument('--lean',type=Path,help='直接核验已有 Lean 文件，关联原件，无需转换')
 versions=p.add_mutually_exclusive_group()
 versions.add_argument('--library-version',help='使用已保存的完整库版本号')
 versions.add_argument('--stdlib',action='store_true',help='无共享库、无检索的原生 Lean 工作流')
 p.add_argument('--json',action='store_true',help='返回机器可读的结果路径')
 a=p.parse_args()
 if a.basis:
    if not a.source:p.error('需要来源文件')
    from runtime8 import perform
    print(json.dumps(dict(basis=perform((Path(HERE)/a.source).resolve())),ensure_ascii=False))
    sys.exit(0)
 if a.serve:os.execv(sys.executable,[sys.executable,str(base.parents[1]/'workbench/server.py')])
 if a.list:print(json.dumps([f.parent.name for f in (base/'cases').glob('*/'+('final.json' if a.dsl else 'delivery.json'))]))
 elif not a.source:p.error('需要来源文件')
 else:
    import contextlib
    original=(Path(HERE)/a.source).resolve()
    with contextlib.redirect_stdout(sys.stderr):
        if a.dsl:out=run_dsl(original)
        else:
            from native import run
            out=run(original,(Path(HERE)/a.lean).resolve() if a.lean else None,use_library=not a.stdlib,version=a.library_version)
    print(json.dumps(out,ensure_ascii=False))
    if out.get('status')=='failed':sys.exit(2)
