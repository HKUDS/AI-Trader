from audit import *
import proof,core,report,supp
def run():
 v=read('verified.json')
 assert read(R/"freeze.json")["items"]==read(R/"final-freeze.json")["items"]==read(R/"locked.json")["items"]
 assert proof.emit()==Path('Findings.lean').read_text() and sha(Path('Findings.lean'))==v['lean']
 log=Path('Findings.log').read_text()
 assert log.startswith('sha256 '+v['lean']) and log.endswith('exit 0\n') and sha(Path('Findings.log'))==v['log']
 assert len(v['theorems'])==21 and re.findall(r"'Findings\.(\w+)' (?:does not depend on any axioms|depends on axioms)",log)==v['theorems']
 assert all(set(s.split(', '))<={'propext','Quot.sound','Classical.choice'} for s in re.findall(r'depends on axioms: \[([^\]]+)\]',log))
 assert not re.search(r'\b(axiom|sorry|unsafe|admit|native_decide)\b',proof.emit())
 for name in ['intro','div','peers','reports']:
    for x in read(R/(name+'.json')):
        p=S/x['key']
        assert sha(p)==x['sha']
        b=p.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==items[x['source']]['sha']
 assert sha(S/'SamsoniteHK.pdf')==read(R/'issuer.json')['sha']
 expected={n:sha(R/(n+'.json')) for n in ('core','additional','retrieval','arithmetic')}
 import pypdf
 for i in (2021,2022,2023):
    p=next((MA/'source').glob(f'*_{i}年年度报告*.pdf'))
    orig=pypdf.PdfReader(p)
    for n in ([5,6,13,14] if i==2021 else [5,6]):
        assert orig.pages[n-1].extract_text()==(R/(p.name+'.txt')).read_text().split('\f')[n-1]
 dump(next(S.glob('samsonite__01*docx')))
 chase();core.bind();supp.screens()
 for n,h in expected.items():assert sha(R/(n+'.json'))==h,n
 a=read(R/'additional.json')
 assert [r['year'] for r in a['cross'] if not r['compatible']]==[2021]
 assert [r['line'] for r in read(R/'core.json')['meta']['checks'] if not r['compatible']]==[101]
 assert [r['key'] for r in read(R/'arithmetic.json') if not r['ok']]==['tonnes']
 assert all('2021' in r['doc'] or '2022' in r['doc'] or '2023' in r['doc'] or '2026' in r['doc'] for r in a['peerRounding'])
 report.report()
 stages=[]
 for label in ['intro','sources2','arch','chase','payouts','rel','core2','kernel2','supp','refresh']:
    rows=list(map(json.loads,Path('../fleLogs/more'+label+'.jsonl').read_text().splitlines()))
    for r in rows:
        if r['type']!='assistant':continue
        for act in r['message']['content']:
            if act['type']=='tool_use' and act['name']=='Bash' and re.fullmatch(r'[^ ]*python3 (?:audit.py [a-z]+|supp.py|refresh.py)',act['input']['command']):
                ok=any(not val.get('is_error') and 'Traceback (' not in str(val['content']) for x in rows if x['type']=='user' for val in x['message']['content'] if val.get('tool_use_id')==act['id'])
                assert ok,label
                stages.append(dict(stage=act['input']['command'].split('/')[-1],model=r['message']['model'],id=hashlib.sha256(r['session_id'].encode()).hexdigest()))
 assert len(stages)>=9,len(stages)
 save(R/'host.json',dict(host='Claude Code',receipts=stages))
 html=Path('index.html').read_text()
 assert html.count('href="https://')>=12 and 'file://' not in html
 subprocess.run(['node','ui.cjs'],env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},timeout=55,check=True)
 files=[*Path().glob('*.py'),Path('ui.cjs'),Path('protocol.md'),*Path().glob('Findings.*'),Path('verified.json'),Path('index.html'),Path('review.md')]+[p for p in R.glob('*.json') if p.name!='first-freeze.json']
 out=Path('../../releases/finlean-fle-more.zip')
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p)
    z.writestr('SHA256SUMS',''.join(sha(p)+'  '+str(p)+'\n' for p in files))
 with zipfile.ZipFile(out) as z:
    assert z.testzip()==None
    for p in files:assert z.read(str(p))==p.read_bytes()
 import tempfile
 with tempfile.TemporaryDirectory() as d:
    with zipfile.ZipFile(out) as z:z.extractall(d)
    subprocess.run([sys.executable,'-B','offline.py'],cwd=d,check=True)
 print('PASS',len(stages),'Claude stages. 21 Lean checks. Source re-extraction and report OK.',sha(out))

