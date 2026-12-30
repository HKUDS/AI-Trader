"""Frozen evidence checks, data comparisons and offline packaging."""
from audit import *
import offline, report, zipfile
def release():
 import gates,formatcheck,compare
 formatcheck.bind_current()
 compare.summarize()
 gates.audit()
 report.display()
 import notes;notes.render()
 offline.run()
 info=read(O/'comparison.json')
 logs=[]
 for p in sorted(Path('logs').glob('*.jsonl')):
    events=[json.loads(q) for q in p.read_text().splitlines() if q.strip()]
    results={x['tool_use_id'] for e in events if e.get('type')=='user' for x in e['message']['content'] if x.get('type')=='tool_result' and not x.get('is_error') and 'Traceback (' not in str(x.get('content'))}
    for event in events:
        if event['type']!='assistant':continue
        for x in event['message']['content']:
            if x.get('type')!='tool_use' or x.get('id') not in results:continue
            cmd=x.get('input',{}).get('command','')
            if re.fullmatch(r'\S+python3 audit.py \w+',cmd):
                logs.append(dict(stage=cmd.split()[-1],model=event['message']['model'],session=hashlib.sha256(event['session_id'].encode()).hexdigest()))
 assert {'setup','refresh','benchmark','assess_new','priorgrade'}<={r['stage'] for r in logs}
 assert {r['model'] for r in logs}=={info['backend']}
 assert all('--model' not in Path(p).read_text() for p in ['run_default.py','sem.py'])
 retries=[p.stem for p in A.glob('*retry.json')]
 seal(O/'host.json',dict(host='Claude Code',defaultModel=info['backend'],stages=logs,formatRetries=retries,score=sha(O/'scores.json'),protocol=sha('protocol.json'),html=sha('index.html')))
 archive=ROOT/'releases/finlean-p06ab-default.zip'
 members=[*Path('.').glob('*.py'),*Path('output').glob('*.csv'),*Path('output').glob('*.json'),Path('report.html'),Path('inspect.cjs'),Path('index.html'),Path('Verified.lean'),Path('Verified.log'),Path('protocol.json'),Path('README.md')]
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in members:z.write(p)
    z.writestr('SHA256SUMS',''.join(sha(p)+'  '+str(p)+'\n' for p in members))
 with tempfile.TemporaryDirectory() as tmp:
    tmp=Path(tmp)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None;z.extractall(tmp)
    for line in (tmp/'SHA256SUMS').read_text().splitlines():
        digest,path=line.split('  ',1);assert sha(tmp/path)==digest
    subprocess.run([sys.executable,'-B','offline.py'],cwd=tmp,check=True)
    subprocess.run(['node','inspect.cjs'],cwd=tmp,check=True,timeout=75,env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')})
 archive.with_suffix('.zip.sha256').write_text(sha(archive)+'  '+archive.name+'\n')
 print('Release checked',len(members),sha(archive))

