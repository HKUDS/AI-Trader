from pipeline import *
import zipfile,shlex
def package():
    register()
    lockdoc=load(V/'freeze.json');rec=load(V/'receipt.json')
    assert rec['lock']==digest(V/'freeze.json') and rec['targets']==digest(V/'goals.json')==lockdoc['targets']
    assert rec['lean']==digest('Redemption.lean') and rec['log']==digest(Path('attempts')/(rec['lean']+'.log'))
    assert len(rec['axioms'])==46 and all(set(x)<={'propext','Quot.sound','Classical.choice'} for x in rec['axioms'].values())
    assert 'Desktop/mobile OK' in Path('browser.log').read_text()
    for k,d in [('sources',V),('agents',A)]:
        assert all(digest(d/p)==v for p,v in lockdoc[k].items())
    for p in A.glob('*.json'):
        r=load(p);assert r['host']=='Claude Code' and r['prompt']==digest(p.with_suffix('.txt'))
    assert len(list(csv.reader(open('mapping.csv',encoding='utf-8-sig'))))==43
    for i,row in enumerate(load(V/'review.json')['pairs']):
        for v in SIDES:
            assert set(row[v]['linked'])<={x['id'] for x in load(V/('task-'+v+'.json'))['rules']}
    for path in Path('raw').rglob('*'):
        if path.is_file():path.chmod(0o400)
    docs=[Path('../../research_v2')/p for p in ['P0_5ABC.md','FINLEAN_TODO_5.md','FINLEAN_FLE.md']]
    for x in 'abc':assert f'[x] **P0-5{x}' in docs[1].read_text()
    for link in re.findall(r'\]\(([^)]+)\)',docs[0].read_text()):
        if not link.startswith('https://'):assert (docs[0].parent/link).exists(),link
    f=[p for p in Path('.').rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='.DS_Store' and p.name!='delivery.json']
    files={str(p):digest(p) for p in f}
    seal(V/'delivery.json',dict(commit=PIN,verified=files,host='Claude Code',documents={p.name:digest(p) for p in docs}))
    dest=Path('../../releases/finlean-fle-redemption.zip')
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        for p in f+[V/'delivery.json']:z.write(p,'artifacts/fle5/'+str(p))
        for p in docs:z.write(p,'research_v2/'+p.name)
    with zipfile.ZipFile(dest) as z: assert not z.testzip() and all(sha(z.read('artifacts/fle5/'+p))==h for p,h in files.items())
    dest.with_suffix('.zip.sha256').write_text(digest(dest)+'  '+dest.name+'\n')
    print('archive',len(files),'files',digest(dest),flush=True)
    sys.path.insert(0,str(ROOT.parents[1]))
    from research_pipeline.ontology_host import remote
    paths=['releases/'+dest.name,'releases/'+dest.name+'.sha256']+['research_v2/'+p.name for p in docs]+['artifacts/fle5/'+str(p) for p in [Path('index.html'),V/'receipt.json',V/'delivery.json',Path('mapping.csv'),Path('Redemption.lean')]]
    manifest=''.join(digest(ROOT.parents[1]/p)+'  '+p+'\n' for p in paths)
    remote(paths,'printf %s '+shlex.quote(manifest)+' | sha256sum --check --quiet -')
    print('NAS matched package and reports',len(paths))
    Path('../fleLogs/completed.txt').write_text(digest(dest))
