"""Run FinLean global audit using Claude Code's configured default. No model override."""
import os,sys,shutil,subprocess,json,pathlib,concurrent.futures,time
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base);os.umask(0o077)
import re
installed=Path.home()/'.config/finlean/global.json'
python=Path(json.loads(installed.read_text())['python']) if installed.is_file() else Path(sys.executable)
Path('logs').mkdir(parents=True,exist_ok=True)
def host(step):
    assert re.fullmatch("[a-z0-9]+(?: [a-z0-9]+)*",step)
    import shlex
    cmd=shlex.quote(str(python))+' audit.py '+step
    if os.environ.get('CLAUDECODE')=='1':
        # Already running as a tool of Claude Code. Keep the same host, never nest another Bash agent.
        subprocess.run([str(python),'audit.py',*step.split()],cwd=base,stdout=sys.stderr,check=True,timeout=350)
        return
    log=Path('logs')/f'''{step.replace(' ','-')}-{time.time_ns()}.jsonl'''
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
    if not ok:raise RuntimeError(str(log)+' '+proc.stderr.decode(errors='replace')[:270])
if __name__=='__main__':host(' '.join(sys.argv[1:]))
