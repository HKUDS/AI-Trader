from audit import *
import zipfile
def build():
 p=ROOT/'releases/FinLean-Shared-1.6.zip'
 acc=read(BASE/'library/acceptance.json');assert len(acc['reports'])>=4
 assert acc['checker']==sha(BASE/'NativeCheck.lean') and acc['runner']==sha(BASE/'native_runner.py')
 manifest=ROOT/'research_v2/FINLEAN_TODO_6.md'
 assert all('[x] 10'+k in manifest.read_text() for k in 'abc')
 files=set()
 def include(f):
    f=ROOT/f
    if f.is_file() and f.name!='.DS_Store' and '__pycache__' not in f.parts:files.add(f.relative_to(ROOT))
 for src in (ROOT/'finlean-plugin-1.6',BASE.parent/'adaptive/logs/tools/node_modules/jsonrepair'):
    for f in src.rglob('*'):include(f)
 for f in ('__init__.py','e4_prompts.py'):include('research_pipeline/'+f)
 for f in ('FINLEAN_TODO_6.md','P0_10.md','P0_9.md','P0_8.md','P0_6C_7B.md'):include('research_v2/'+f)
 for f in ('native_jobs.py','server.py','global_jobs.py','remote.py','tests/native.cjs','tests/shared.cjs','public/reuse.js','public/assets/brand.svg','public/assets/pdf.min.mjs','public/assets/pdf.worker.min.mjs','public/assets/LICENSE','public/native.js','public/native.css','public/native.html','public/basis.js','public/audit.css','public/audit.js','public/audit.html'):include('workbench/'+f)
 include('artifacts/e4/sources/urls.json');include('artifacts/maotai/excel_ir.py')
 for f in BASE.glob('*.py'):
    if f.name not in ['continue_native.py','complete_native.py','start_native.py']:include(f)
 for f in ('NativeCheck.lean','NativeCheckInitial.lean','native-acceptance.json','README.md','urls.json','v8/issuer.json','v8/sources.json','v8/Applicability.lean','v8/Applicability.log'):include(BASE/f)
 for f in ('ResearchCore.lean','ReportModels/NovemberSupport.lean','lean-toolchain','artifacts/full/library/acceptance.json','artifacts/full/library/ZacksUse.lean'):
    include(f)
 for name in ['check-all.json','axiom-audit.json','versions-tested.json','smoke.json','TypeReview.lean','TypeReview.json']:
    include(BASE/'library'/name)
 for directory in ['ResearchCore','ResearchExtensions','artifacts/full/library/reuse-trial','artifacts/full/library/extensions']:
    for f in (ROOT/directory).rglob('*'):
        if not f.name.startswith('._') and f.suffix in ('.json','.lean'):include(f)
 for filename in ['catalog.json','exports.json']:
    include(BASE/'library/versions'/acc['version']/filename)
 for item in acc['reports'].values():
    d=D/item['key'];assert sha(d/'delivery.json')==item['delivery']
    for name in ('Audit.lean','Audit.log','frozen.json','retrieval.json'):
        include(d/name)
 with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as archive:
    archive.write(ROOT/'finlean-plugin-1.6/README.md','README.md')
    for notice in ('LICENSE', 'THIRD_PARTY_NOTICES.md'):
        archive.write(ROOT/notice, notice)
    for f in sorted(files):
        n=str(f).replace('artifacts/full/cases/','evidence/')
        archive.write(ROOT/f,n)
    archive.writestr('workbench/public/index.html','<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=native.html"><a href="native.html">FinLean Native</a>')
 with zipfile.ZipFile(p) as archive:
    assert archive.testzip()==None
    assert all(not f.endswith(('.pdf','.xlsx','.pem','.jsonl','.key')) and 'ssh_config' not in f and '/sessions/' not in f for f in archive.namelist())
    with tempfile.TemporaryDirectory() as wd:
        archive.extractall(wd);w=Path(wd)
        for src in w.rglob('*.py'):compile(src.read_bytes(),str(src),'exec')
        subprocess.run(['node','--check','workbench/public/native.js'],cwd=wd,check=True)
        for f in ['plugins/finlean','.claude-plugin/marketplace.json']:
            subprocess.run(['claude','plugin','validate',str(w/'finlean-plugin-1.6'/f)],check=True)
        for args in [['--list'],['--help'],['--dsl','--list']]:
            output=subprocess.check_output([sys.executable,'artifacts/full/cli.py',*args],cwd=wd)
            assert b'--lean' in output if '--help' in args else json.loads(output)==[]
        subprocess.run([sys.executable,'-c',"import native,sys;assert not {'model','finance','pipeline','cert','z3','basis8','runtime8','solve','excel_ir'} & set(sys.modules)"],cwd=w/'artifacts/full',check=True)
        subprocess.run(['node','--check','workbench/public/reuse.js'],cwd=wd,check=True)
        subprocess.run([sys.executable,'-c',"import library;assert library.version(library.sources())=='"+acc['version']+"'"],cwd=w/'artifacts/full',check=True)
        assert '1.6.0'==json.loads((w/'finlean-plugin-1.6/plugins/finlean/.claude-plugin/plugin.json').read_text())['version']
        for x in acc['reports'].values():assert sha(w/'evidence'/x['key']/'Audit.lean')==x['lean']
 p.with_suffix('.zip.sha256').write_text(sha(p)+'  '+p.name+'\n')
 print('PACKAGE OK',p.name,sha(p))
