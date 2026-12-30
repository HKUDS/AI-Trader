from pathlib import Path
import secrets,threading,subprocess,hashlib,time,json,os
import draft
from run_default import host
jobs={}
lock=threading.Lock()
root=Path(__file__).resolve().parent
def load(key):
    return jobs.get(key)
def launch(data):
    if not isinstance(data,dict) or not isinstance(data.get('rows'),list):raise ValueError()
    job=secrets.token_hex(16)
    with lock:
        if any(t['stage'] in ('extract','lean') for t in jobs.values()):return None
        jobs.clear()
        jobs[job]=dict(stage='extract',id=job,at=int(time.time()))
    threading.Thread(target=worker,args=(job,data),daemon=True).start()
    return jobs[job]
def worker(job,data):
    d=root/'build/verification'
    try:
        doc=draft.analyze(data)
        code,names=draft.source(doc)
        doc['code']=code;doc['sha']=hashlib.sha256(code.encode()).hexdigest()
        if names:
            jobs[job].update(stage='lean',doc=doc)
            d.mkdir(mode=0o700,parents=True,exist_ok=True)
            try:
                (d/'result.json').unlink(missing_ok=True)
                temp={k:doc[k] for k in ['inputs','tests']}
                (d/'bound.json').write_text(json.dumps(temp))
                host('verify_draft')
                r=json.loads((d/'result.json').read_text())
                if r['sha']!=doc['sha'] or r['count']!=len(names):raise ValueError()
                doc['receipt']=r
            except Exception:doc['failure']='数值关系已生成，但 Lean 尚未完成。请检查验证服务器与本地 CLI。'
            finally:
                for f in ['result.json','bound.json']:(d/f).unlink(missing_ok=True)
        jobs[job].update(stage='done',doc=doc)
    except Exception as ex:
        why='所选页面没有可定位的陈述，请换页后再试。' if str(ex)=='no claims' else '拆解未完成，请检查 Claude Code 登录、可用额度或所选文字范围。'
        if isinstance(ex,subprocess.TimeoutExpired):why='当前请求超时，请缩小页码范围后重试。'
        jobs[job].update(stage='error',why=why)

