from audit import *
import zipfile
def package():
 docs=Path('../../research_v2')
 report=docs/'FINLEAN_TODO_5EH.md';plan=docs/'FINLEAN_TODO_5.md'
 assert re.findall(r'^- \[x\] P0-5([a-h])',plan.read_text(),re.M)==list('abcdefgh')
 for page in (report,plan):
    for ref in re.findall(r'\]\(([^)]+)\)',page.read_text()):
        if not ref.startswith('https://'):assert (page.parent/ref).exists(),ref
 receipt=read('review.json')
 for p,h in receipt['immutable'].items():assert sha(p)==h,p
 assert sha('verified.json')==receipt['kernel']
 assert len(receipt['stages'])==13
 assert not any('codex' in x['model'].lower() for x in receipt['stages'].values())
 checks=read(R/'lineage.json')
 for x in checks['raw']:assert sha(S/x['key'])==x['sha256']
 for p,h in checks['prior'].items():assert sha(p)==h
 assert len(read(R/'period.json')['dates'])==2
 assert read(R/'period.json')['dates'][1]['status']=='retrospective-only'
 assert read(R/'meta.json')['summary']['added']==[]
 assert read(R/'sources.json')['wuliangye']['versions'][1]['N']['yoy']=='-75.74'
 target=Path('../../releases/finlean-fle-5e-5h.zip')
 files=[*Path('.').glob('*.py'),Path('inspect.cjs'),Path('index.html'),Path('page.html'),Path('Shared.lean'),Path('Shared.log'),*Path('.').glob('*.json'),*R.glob('*.json'),R/'groups.csv',A/'blind.json',A/'blind.txt']
 paths={'artifacts/fle-next/'+str(p):p for p in files}
 paths['research_v2/'+report.name]=report
 paths['README.md']=Path('README.md')
 with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for n,p in paths.items():
        assert p.is_file() and not p.name.startswith('.')
        z.write(p,n)
    z.writestr('SHA256SUMS',''.join(sha(p)+'  '+n+'\n' for n,p in paths.items()))
 with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None;z.extractall(tmp)
    root=Path(tmp);wd=root/'artifacts/fle-next'
    for item in (root/'SHA256SUMS').read_text().splitlines():
        h,n=item.split('  ',1);assert sha(root/n)==h
    for ref in re.findall(r'\]\(([^)]+)\)',report.read_text()):
        if not ref.startswith('https://'):assert (root/'research_v2'/ref).is_file(),ref
    subprocess.run([sys.executable,'-B','evidence_check.py'],cwd=wd,check=True,timeout=60)
    subprocess.run(['node','inspect.cjs'],cwd=wd,env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},check=True,timeout=90)
 target.with_suffix('.zip.sha256').write_text(sha(target)+'  '+target.name+'\n')
 print('PASS P0-5a..h current plan + source links + clean unpack and verification. Entries',len(paths),'SHA-256',sha(target))
