"""Claude Code audit replay in a temporary working copy. Does not modify the original files."""
from maotai import *
import openpyxl,pypdf
def canonical(path):
 v=read(path)
 def normalize(d):
    if isinstance(d,dict):
        return {k:sorted(sorted(s) for s in x) if k in ('cycles','activeCycles') else normalize(x) for k,x in d.items()}
    if isinstance(d,list):return [normalize(i) for i in d]
    return d
 return normalize(v)
def replay():
    import display
    before={str(x):sha(x) for d in (Path('public'),SRC) for x in d.iterdir() if x.is_file()}
    assert len(list(SRC.glob('*.xlsx')))==24
    checks=[]
    with tempfile.TemporaryDirectory() as root:
        tmp=Path(root)/'maotai';tmp.mkdir()
        for p in [*Path('.').glob('*.py'),Path('compare.cjs')]:shutil.copy(p,tmp)
        for d in (SRC,Path('public')): (tmp/d).symlink_to((BASE/d).resolve(),target_is_directory=True)
        (tmp/'sessions').mkdir()
        for k in ('public','legacy'):shutil.copy(Path('sessions')/(k+'.json'),tmp/'sessions')
        # Rebuild the pinned tree subset from the source manifest when distributed as an archive.
        pin=read(OUT/'sources.json')
        if Path('tree.json').exists():shutil.copy('tree.json',tmp)
        else:
            items={i['path']:i['blob'] for i in pin['files'].values()}
            for k,fileset in pin['variants'].items():
                for name,h in fileset.items():items['public_tasks/maotai-valuation-'+k+'/environment/'+name]=h
            save(tmp/'tree.json',dict(sha=pin['pin'],tree=[dict(type='blob',path=k,sha=h) for k,h in items.items()]))
        node_path=Path('../fleLogs/hf-gpl/node_modules').resolve()
        if not node_path.exists():node_path=Path('node_modules').resolve()
        for phase in ['overview','inputs','run','review','compare','extra','prepare']:
            cmd=[sys.executable,'maotai.py',phase] if phase!='compare' else ['node','compare.cjs']
            ret=subprocess.run(cmd,cwd=tmp,capture_output=True,text=True,timeout=105,env={**os.environ,'NODE_PATH':os.pathsep.join([str(node_path),os.environ.get('NODE_PATH','')])})
            if ret.returncode:raise RuntimeError(phase+ret.stderr[-1100:])
            checks.append(phase)
        for k in ('public','legacy'):
            packet=Path('sessions')/(k+'.txt')
            assert sha(tmp/packet)==sha(packet)==read(packet.with_suffix('.json'))['prompt']
        for p in [*OUT.glob('*.graph.json'),*[OUT/(k+'.json') for k in ['sources','inventory','all','audit','hf','bridge','supplement']]]:
            assert canonical(p)==canonical(tmp/p),str(p)
        lock=read(OUT/'spec.json')
        assert read(tmp/OUT/'spec.json')['items']==lock['items']
        assert sha(OUT/'spec.json') in Path('sessions/proofs.txt').read_text()
        from review import response
        choice=response('proofs')
        body=Path('Workbook.lean').read_text()
        assert body.count('theorem ')==len(lock['items'])==124
        assert not re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b',body)
        for x in lock['items']:assert x['decl']+choice[x['kind']]+'\n' in body
        log=Path('Workbook.log').read_text()
        assert log.endswith('exit 0\n') and log.startswith('sha256 '+sha(Path('Workbook.lean')))
        assert re.findall(r"'Workbook\.(\w+)' (?:does not depend on any axioms|depends on axioms)",log)==[x['name'] for x in lock['items']]
        assert all(set(x.split(', '))<={'propext','Classical.choice','Quot.sound'} for x in re.findall(r'depends on axioms: \[([^\]]+)\]',log))
        checks+=['spec regenerated','Lean receipt matched']
    display.inspect()
    assert all(sha(Path(k))==v for k,v in before.items())
    inv=read(OUT/'inventory.json');g=read(OUT/'all.json');assert len(g)==23
    for n in inv.values():assert g[n['sha'][:9]]['sha']==n['sha']
    assert sum(x['formulas'] for x in g.values())==1933==sum(x['parsed'] for x in g.values())
    assert sum(len(x['formulas']) for x in inv.values())==286
    assert len(read(OUT/'bridge.json')['cut'])==43
    assert sum(x['ok'] for x in read(OUT/'audit.json')['issuer'])==32
    h=read(OUT/'hf.json');assert h['engine']=='3.1.0'
    checks+=['responsive UI','input SHA256','raw OOXML and AST counts']
    save('replay.json',dict(host='Claude Code',checks=checks,inputs=before,manifest=sha(OUT/'sources.json'),python=sys.version.split()[0],openpyxl=openpyxl.__version__,pypdf=pypdf.__version__,hf=h['engine'],html=sha(Path('index.html')),receipt=sha(Path('verified.json'))))
    print('Read-only replay completed:',checks)
if __name__=='__main__':replay()
