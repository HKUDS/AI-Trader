"""Run the frozen 6a/b workflow using Claude Code's configured default. No model override."""
import os,sys,shutil,subprocess,json,pathlib,concurrent.futures,time
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base);os.umask(0o077)
cases=('henry','sigma','iowa','alba')
python=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3'
def host(step):
    cmd=f'{python} audit.py {step}'
    log=Path('logs')/f'{step}-{time.time_ns()}.jsonl'
    args=['claude','-p','Use Bash exactly once. Run this exact foreground command in the current working directory (timeout 300000 ms). No other commands or inspections. Respond OK only.\n'+cmd,'--max-turns','2','--strict-mcp-config','--no-session-persistence','--permission-mode','dontAsk','--tools','Bash','--allowedTools',f'Bash({cmd})','--output-format','stream-json','--verbose']
    with log.open('x') as out:
        proc=subprocess.run(args,stdout=out,stderr=subprocess.PIPE,env={**os.environ,'CLAUDE_CODE_DISABLE_AUTO_MEMORY':'1'},timeout=350)
    called=[];ok=False
    for line in log.read_text().splitlines():
        event=json.loads(line)
        if event['type']=='assistant':
            for t in event['message']['content']:
                if t.get('type')=='tool_use' and t['input'].get('command')==cmd:called.append(t['id'])
        if event['type']=='user':
            for t in event['message']['content']:
                if t.get('type')=='tool_result' and t.get('tool_use_id') in called:
                    result=str(t.get('content',''));ok=not t.get('is_error') and 'Traceback (' not in result and 'Exit code ' not in result
                    print(step,ok,result[-420:],flush=True)
        if event['type']=='result' and event.get('is_error'):print(str(event.get('result'))[:180])
    if not ok:raise RuntimeError(str(log))
def batch(phases):
    from sem import call
    jobs=[k+'-'+phase for k in cases for phase in phases if not Path('sessions/'+k+'-'+phase+'.json').is_file()]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(call,jobs))
if __name__=='__main__':
    for step in sys.argv[1:]:
        if step.startswith('+'):batch(step[1:].split(','))
        else:host(step)
