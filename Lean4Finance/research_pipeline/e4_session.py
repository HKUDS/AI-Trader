"""A single isolated Claude Code invocation. No model API, grader tools, history or repository access."""
from pathlib import Path
import tempfile,subprocess,os,json,sys,hashlib,time,shutil
from .e4_host import PROJECT,B,VAULT,REF,RUN,CASES,seal
from .ontology import digest
def profile():
    private=[PROJECT.parent,VAULT,Path.home()/'.config/finlean',Path.home()/'.ssh']
    return '(version 1)(allow default)' + ''.join('(deny file-read* file-write* (subpath '+json.dumps(str(x.resolve()))+'))' for x in private)
def go(k,step):
    assert k in CASES
    base=REF if step.startswith(('gold','check','judge','loc','review')) else RUN
    prompt=base/(k+('.prompt' if step=='gold' else '.'+step+'.prompt'))
    out=base/(k+'.'+step+'.json')
    if out.exists():print('retained',out.name);return
    assert prompt.is_file() and (REF/'registration.json').exists()
    if base==RUN:assert (REF/'gold.lock').exists()
    if step.startswith(('judge','loc')):assert (RUN/'submission.lock').exists()
    from datetime import datetime,timezone
    t=time.monotonic()
    with tempfile.TemporaryDirectory(prefix='finlean-'+step+'-',dir='/private/tmp') as wd:
        args=['sandbox-exec','-p',profile(),shutil.which('claude'),'-p','--tools','','--permission-mode','dontAsk','--no-session-persistence','--strict-mcp-config','--disable-slash-commands','--output-format','json','--effort','medium','--max-turns','1']
        env={**os.environ,'PWD':wd,'CLAUDE_CODE_DISABLE_AUTO_MEMORY':'1','CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC':'1'}
        for name in ('OLDPWD','SSH_AUTH_SOCK'):env.pop(name,None)
        proc=subprocess.run(args,cwd=wd,env=env,input=prompt.read_bytes(),capture_output=True,timeout=640)
        try:result=json.loads(proc.stdout)
        except Exception:print(k,step,proc.returncode,proc.stderr.decode()[-440:]);sys.exit(2)
        if proc.returncode or result.get('is_error') or 'result' not in result:
            print(k,step,proc.returncode,result.get('subtype'),str(result.get('result',''))[:160]);sys.exit(3)
        seal(out,dict(host='Claude Code',workdir=Path(wd).name,profile=hashlib.sha256(profile().encode()).hexdigest(),
            session=result.get('session_id'),packet=digest(prompt),elapsed=round(time.monotonic()-t,2),
            finished=datetime.now(timezone.utc).isoformat(),cost=result.get('total_cost_usd'),usage=result.get('usage'),model=list(result.get('modelUsage',{})),result=result['result']))
        print(k,step,len(result['result']),round(time.monotonic()-t),flush=True)
if __name__=='__main__':go(sys.argv[1],sys.argv[2])
