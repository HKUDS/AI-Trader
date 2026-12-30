from maotai import *
def deliver():
    import restore
    for x in read('replay.json')['inputs'].items():restore.get(x)
    root=Path('../../releases');root.mkdir(exist_ok=True)
    out=root/'finlean-fle-maotai-5d.zip'
    plan=Path('../../research_v2/FINLEAN_TODO_5D.md')
    docs=[plan,plan.with_name('FINLEAN_TODO_5.md')]
    for link in re.findall(r'\]\(([^)]+)\)',plan.read_text()):
        if not link.startswith('https://'):assert (plan.parent/link).is_file(),link
    records=[]
    for name in ['m1','m2','m3','run1','reviewM','bridgeM','extraM','verifyM2','viewM','replayM2']:
        events=[json.loads(line) for line in Path('../fleLogs/'+name+'.jsonl').read_text().splitlines()]
        hits=[]
        for ev in events:
            if ev['type']!='assistant':continue
            for item in ev['message']['content']:
                if item.get('type')=='tool_use' and item.get('name')=='Bash':
                    cmd=item['input'].get('command','')
                    if re.fullmatch(r'[^ ]*python3 maotai.py [a-z0-9]+',cmd):
                        hits.append(dict(stage=cmd.split()[-1],model=ev['message']['model'],session=hashlib.sha256(ev['session_id'].encode()).hexdigest()))
        assert hits,name
        records.append(hits[0])
    save('host.json',dict(host='Claude Code',stages=records))
    ps=[*Path('.').glob('*.py'),*Path('.').glob('*.cjs'),*Path('.').glob('*.html'),*Path('sessions').glob('*'),*OUT.glob('*.graph.json')]
    ps=[p for p in ps if p.name not in ('fetch.py',)]
    ps+=[OUT/(s+'.json') for s in 'sources inventory all audit spec hf bridge supplement'.split()]
    ps+=[Path(s) for s in ['Workbook.lean','Workbook.log','replay.json','verified.json','host.json']]
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for p in ps:z.write(p,'artifacts/maotai/'+str(p))
        for p in docs:z.write(p,'research_v2/'+p.name)
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(out) as z:
            assert z.testzip() is None
            z.extractall(tmp)
        path=Path(tmp)/'artifacts/maotai'
        for d in ['source','public']:(path/d).symlink_to(BASE/d,target_is_directory=True)
        p=subprocess.run([sys.executable,'maotai.py','replay'],cwd=path,env={**os.environ,'NODE_PATH':str(Path('../fleLogs/hf-gpl/node_modules').resolve())},capture_output=True,text=True,timeout=155)
        print(p.stdout[-650:],p.stderr[-1200:]);p.check_returncode()
        assert read(path/'replay.json')==read('replay.json')
        assert sha(path/'index.html')==sha(Path('index.html'))
    out.with_suffix('.zip.sha256').write_text(sha(out)+'  '+out.name+'\n')
    print('Release OK',out.stat().st_size,sha(out))
