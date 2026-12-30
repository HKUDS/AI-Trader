from audit import *
import zipfile
def build():
 p=ROOT/'releases/FinLean-Global-P08.zip'
 from authority import keys
 import metrics
 assert len(keys())==10
 evidence=read(BASE/'verified.json')
 assert evidence['comparison']==sha(BASE/'comparison.json') and evidence['ui']==read(ROOT/'workbench/build/full-qa.json')
 for k in NEW:assert metrics.measure(k)==read(BASE/'comparison.json')['cases'][k]
 assert '[ ] P0-' not in (ROOT/'research_v2/FINLEAN_TODO_6.md').read_text()
 src={'research_pipeline/e4_prompts.py','research_pipeline/__init__.py','artifacts/e4/sources/urls.json','artifacts/maotai/excel_ir.py'}
 src.update('research_v2/'+n for n in ['P0_8.md','MUS_12_SOURCE_REVIEW.md','P0_6C_7B.md','FINLEAN_TODO_6.md'])
 src.update(str(p.relative_to(ROOT)) for p in (ROOT/'finlean-plugin-1.4').rglob('*') if p.is_file() and p.suffix not in ('.pyc',) and p.name!='.DS_Store')
 src.update('workbench/'+n for n in ['server.py','global_jobs.py','remote.py','public/audit.js','public/basis.js','tests/basis.cjs','public/audit.html','public/audit.css','public/assets/pdf.min.mjs','public/assets/pdf.worker.min.mjs','public/assets/LICENSE','public/assets/brand.svg'])
 src.update(str(p.relative_to(ROOT)) for p in (BASE.parent/'adaptive/logs/tools/node_modules/jsonrepair').rglob('*') if p.is_file() and p.name!='.DS_Store')
 src.update(str(p.relative_to(ROOT)) for p in BASE.glob('*.py'))
 src.update(str(p.relative_to(ROOT)) for p in (BASE/'locked').glob('*') if p.is_file())
 src.update('artifacts/full/'+n for n in ['README.md','verified.json','comparison.json','urls.json','registration.json','protocol.md','repeat.md','rerun.json'])
 current=read(BASE/'v8/acceptance.json')
 assert len(current['evidence'])==10
 for n in ['acceptance.json','issuer.json','sources.json','regression.json','Applicability.lean','Applicability.log']:
    src.add('artifacts/full/v8/'+n)
 for n in (BASE/'v8/consistency').rglob('*'):
    if n.is_file() and n.suffix in ('.lean','.log'):src.add(str(n.relative_to(ROOT)))
 for item in current['evidence'].values():
    for n in (D/item['run']).glob('*'):
        if n.suffix in ('.lean','.log'):src.add(str(n.relative_to(ROOT)))
 for k in keys():
    d=D/k
    assert sha(d/'final.json')==evidence['cases'][k]['sha']
    for pth in [*d.glob('Bridges.*'),*d.glob('Periods.*'),*list((d/'replay').glob('*.lean')),*list((d/'replay').glob('*.log'))]:
        if pth.suffix not in ('.lean','.log'):continue
        src.add(str(pth.relative_to(ROOT)))
 with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as z:
    for n in sorted(src):z.write(ROOT/n,n)
    z.writestr('workbench/public/index.html','<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=audit.html"><a href="audit.html">FinLean</a>')
    z.writestr('README.md',(ROOT/'finlean-plugin-1.4/README.md').read_bytes())
    z.writestr('artifacts/full/logs/','')
 with zipfile.ZipFile(p) as z:
    assert not z.testzip() and all(not n.endswith(('.pdf','.xlsx','.jsonl','.pem','.key')) for n in z.namelist())
    assert all('/sessions/' not in n and 'config.json' not in n and 'ssh_config' not in n for n in z.namelist())
    for n in src:
        if n.endswith('.py'):compile(z.read(n),n,'exec')
    with tempfile.TemporaryDirectory() as tmp:
        z.extractall(tmp)
        root=Path(tmp)
        jsfile=root/'workbench/public/audit.js'
        subprocess.run(['node','--check',str(jsfile)],check=True)
        subprocess.run(['node','--check',str(jsfile.with_name('basis.js'))],check=True)
        r=subprocess.run([sys.executable,'artifacts/full/cli.py','--list'],cwd=tmp,check=True,capture_output=True)
        assert json.loads(r.stdout)==[]
        subprocess.run(['claude','plugin','validate',str(root/'finlean-plugin-1.4/plugins/finlean')],check=True)
        subprocess.run(['claude','plugin','validate',str(root/'finlean-plugin-1.4/.claude-plugin/marketplace.json')],check=True)
 p.with_suffix('.zip.sha256').write_text(sha(p)+'  '+p.name+'\n')
 print('RELEASE OK',len(src),p.stat().st_size,sha(p))
