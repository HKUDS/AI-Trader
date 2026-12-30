from audit import *
import time
A=BASE/'sessions';ROOT=BASE
def digest(p):return sha(p)
def seal(p,x):
 with p.open('x') as f:json.dump(x,f,ensure_ascii=False,indent=2)
 p.chmod(0o400)
def profile():
    return '(version 1)(allow default)'+''.join('(deny file-read* file-write* (subpath '+json.dumps(str(p.resolve()))+'))' for p in [ROOT.parents[2],Path.home()/'.ssh',Path.home()/'.config/finlean',Path.home()/'.local/share/finlean-e4'])
def call(label):
    assert re.fullmatch('[a-z0-9-]+',label)
    path=A/(label+'.txt');out=A/(label+'.json')
    if out.exists():print('sealed',label);return
    with tempfile.TemporaryDirectory(dir='/private/tmp',prefix='finlean-six-') as cwd:
        action=['sandbox-exec','-p',profile(),shutil.which('claude'),'-p','--tools','','--permission-mode','dontAsk','--no-session-persistence','--strict-mcp-config','--disable-slash-commands','--output-format','stream-json','--verbose','--effort','medium','--max-turns','2']
        env={**os.environ,'CLAUDE_CODE_DISABLE_AUTO_MEMORY':'1','CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC':'1','PWD':cwd}
        for name in ['OLDPWD','SSH_AUTH_SOCK','CLAUDECODE']:env.pop(name,None)
        ts=time.time()
        proc=subprocess.run(action,cwd=cwd,env=env,input=path.read_bytes(),capture_output=True,timeout=1800)
        # A broken event cannot be accepted as a complete answer or mixed into a repair.
        try:events=[json.loads(x) for x in proc.stdout.splitlines() if x.strip()]
        except (ValueError,UnicodeError) as err:
            seal(A/(label+'-'+str(time.time_ns())+'.error'),dict(subtype='damaged_stream',code=proc.returncode,start=ts,finish=time.time(),prompt=digest(path)))
            raise AssertionError('Incomplete Claude Code stream') from err
        if events and events[-1].get('type')!='result':raise AssertionError('Missing final response')
        if not events:
            raise RuntimeError('No Claude Code events. Exit '+str(proc.returncode)+' '+proc.stderr.decode(errors='replace')[:220])
        r=events[-1]
        parts=[v['text'] for x in events if x['type']=='assistant' for v in x['message']['content'] if v.get('type')=='text']
        if len(parts)>1 and r.get('result')==parts[-1] and not parts[-1].strip().startswith(('{','```')):r['result']=''.join(parts)
        if proc.returncode or r['is_error'] or not r.get('result'):
            seal(A/(label+'-'+str(time.time_ns())+'.error'),dict(usage=r.get('usage'),code=proc.returncode,model=list(r.get('modelUsage',{})),start=ts,finish=time.time(),subtype=r.get('subtype'),stop=r.get('stop_reason'),size=len(str(r.get('result')))))
        assert not proc.returncode and not r['is_error'] and r.get('result'),str(r.get('result',''))[:120]
        seal(out,dict(usage=r.get('usage'),cost=r.get('total_cost_usd'),host='Claude Code',model=list(r.get('modelUsage',{})),cwd=Path(cwd).name,session=hashlib.sha256(r['session_id'].encode()).hexdigest(),prompt=digest(path),start=ts,finish=time.time(),profile=hashlib.sha256(profile().encode()).hexdigest(),result=r['result']))
        print(label,len(r['result']),flush=True)
if __name__=='__main__':call(sys.argv[1])
