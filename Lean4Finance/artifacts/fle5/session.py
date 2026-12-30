"""One stateless Claude Code call, file permissions enforced independently of the prompt."""
from pipeline import *
import time,shutil
def profile():
    return '(version 1)(allow default)'+''.join('(deny file-read* file-write* (subpath '+json.dumps(str(p.resolve()))+'))' for p in [ROOT.parents[2],Path.home()/'.ssh',Path.home()/'.config/finlean',Path.home()/'.local/share/finlean-e4'])
def call(label):
    assert re.fullmatch('[a-z0-9-]+',label)
    path=A/(label+'.txt');out=A/(label+'.json')
    if out.exists():print('sealed',label);return
    if label.startswith(('score-','task-')):assert digest(path)==load(V/'protocol.json')['input'][path.name]
    if label.startswith('map-'):assert (V/'interpretations.lock').exists()
    with tempfile.TemporaryDirectory(dir='/private/tmp',prefix='finlean-fle-') as cwd:
        action=['sandbox-exec','-p',profile(),shutil.which('claude'),'-p','--tools','','--permission-mode','dontAsk','--no-session-persistence','--strict-mcp-config','--disable-slash-commands','--output-format','json','--effort','medium','--max-turns',('3' if label.startswith('retry') else '1')]
        env={**os.environ,'CLAUDE_CODE_DISABLE_AUTO_MEMORY':'1','CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC':'1','PWD':cwd}
        for name in ['OLDPWD','SSH_AUTH_SOCK']:env.pop(name,None)
        ts=time.time()
        proc=subprocess.run(action,cwd=cwd,env=env,input=path.read_bytes(),capture_output=True,timeout=540)
        r=json.loads(proc.stdout)
        assert not proc.returncode and not r['is_error'] and r.get('result'),r.get('subtype')
        seal(out,dict(host='Claude Code',model=list(r.get('modelUsage',{})),cwd=Path(cwd).name,session=sha(r['session_id'].encode()),prompt=digest(path),start=ts,finish=time.time(),profile=sha(profile().encode()),result=r['result']))
        print(label,len(r['result']),flush=True)
if __name__=='__main__':call(sys.argv[1])
