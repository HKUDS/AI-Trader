from audit import *
import csv
def ui():
 data=read(O/'scores.json');raw=Path('Verified.lean').read_text()
 data['residual']=read(O/'residual.json');data['quality']=read(O/'quality.json');data['example']=read(O/'examples.json')
 data['log']=Path('Verified.log').read_text()
 data['theorems']={}
 for name in read(O/'submission.json')['verified']:
    k,n=name.split('.')
    data['theorems'][name]=next(t for t in raw.split('namespace '+k+'\n')[1].split('end '+k)[0].splitlines() if t.startswith('theorem '+n+' '))
 page=Path('report.html').read_text().replace('__SCORES__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
 Path('index.html').write_text(page)
 subprocess.run(['node','inspect.cjs'],check=True,env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},timeout=80)


def bundle():
 import compare,gates,offline,zipfile
 from assess import prompts
 assert sha(H/'ledger.csv')==read('protocol.json')['oldledger']
 prompts()
 compare.summarize()
 gates.audit()
 offline.run()
 ui()
 sources=read(O/'sessions.json')
 assert len(sources)==41
 challenge=read(O/'residual.json');assert len(challenge['candidates'])==16 and sum(v['match'] for v in challenge['candidates'])==13
 assert len(challenge['trace'])==80 and sum(bool(v['pairedCandidates']) for v in challenge['trace'])==26
 docs=ROOT/'research_v2';plan=docs/'FINLEAN_TODO_6.md';desc=docs/'P0_6AB.md'
 assert '- [x] P0-6a' in plan.read_text() and '- [x] P0-6b' in plan.read_text()
 for p in (plan,desc):
    for url in re.findall(r'\]\(([^)]+)\)',p.read_text()):
        if not url.startswith('https://'):assert (docs/url).exists(),url
 # Claim only tool calls whose exact command and successful result appear in a Claude Code transcript.
 host=[]
 for log in ['setup2','refresh','freeze1','score','qa','post1']:
    records=list(map(json.loads,Path('logs/'+log+'.jsonl').read_text().splitlines()))
    ok=set()
    for event in records:
        if event['type']=='user':
            for block in event['message']['content']:
                if block.get('type')=='tool_result' and not block.get('is_error') and 'Traceback (' not in str(block.get('content')):ok.add(block.get('tool_use_id'))
    hit=[]
    for event in records:
        if event['type']=='assistant':
            for block in event['message']['content']:
                if block['type']=='tool_use' and block.get('id') in ok:
                    cmd=block.get('input',{}).get('command','')
                    if re.fullmatch(r'\S+python3 audit.py [a-z0-9]+',cmd):hit.append(dict(stage=cmd.split()[-1],session=hashlib.sha256(event['session_id'].encode()).hexdigest(),model=event['message']['model']))
    assert hit,log
    host+=hit
 seal(O/'host.json',dict(host='Claude Code',stages=host,score=sha(O/'scores.json'),ui=sha('index.html'),lean=sha('Verified.lean')))
 paths=[*Path('.').glob('*.py'),Path('Verified.log'),Path('Verified.lean'),Path('protocol.json'),Path('inspect.cjs'),Path('report.html'),Path('index.html'),*Path('output').glob('*.csv'),*Path('output').glob('*.json')]
 files={'artifacts/six/'+str(p):p for p in paths}
 files['research_v2/'+desc.name]=desc;files['README.md']=Path('README.md')
 target=ROOT/'releases/finlean-p06ab-evidence.zip'
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
    for k,p in files.items():z.write(p,k)
    z.writestr('SHA256SUMS',''.join(sha(p)+'  '+k+'\n' for k,p in files.items()))
 with tempfile.TemporaryDirectory() as temp:
    root=Path(temp)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None;z.extractall(temp)
    for s in (root/'SHA256SUMS').read_text().splitlines():
        h,n=s.split('  ',1);assert sha(root/n)==h
    for url in re.findall(r'\]\(([^)]+)\)',desc.read_text()):
        if not url.startswith('https://'):assert (root/'research_v2'/url).exists()
    cwd=root/'artifacts/six'
    subprocess.run([sys.executable,'-B','offline.py'],cwd=cwd,check=True)
    subprocess.run(['node','inspect.cjs'],cwd=cwd,env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},timeout=80,check=True)
 target.with_suffix('.zip.sha256').write_text(sha(target)+'  '+target.name+'\n')
 print('Verified archive',len(files),sha(target))

