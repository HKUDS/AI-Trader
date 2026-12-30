"""Inspect real immutable records only. No corruptions, generated challenges, or stress fixtures."""
import os,json,sys,subprocess,collections,re,runpy,zipfile
from pathlib import Path
from .store import PROJECT,DEFAULT_CORPUS as ROOT,write_json
from .ontology import digest,ensure
from .c4_document import key
from .d4_host import CASES,PARENTS,BASE,SCRIPTS,PLUGIN,outcome,read,remote
from .verification_helpers import ALLOWED_AXIOMS
OUT=ROOT/'frozen'
def roles():
    from .d4_runtime import BASE as vault,limits,SPEC_UID,PROOF_UID
    from .d4_worker import sealed,attempts,engine,authenticated
    records=[read(BASE/'results'/(k+'.report'))['data']['result'] for k in CASES]
    files=[vault/'key.pem']
    runtime=engine()
    for r in records:
        h=r['run_id'];d=vault/'seals'/h
        ensure(sealed(h)['spec_hash']==r['spec_hash'] and r['spec']['engine']==runtime and attempts(h)==r['history'],'store drift')
        ensure(digest(d/'admission.log')==r['preflightHash'],'preflight')
        files.extend([d/'seal.json',vault/'originals'/r['spec']['source']])
        for a in r['history']:
            file=d/'submissions'/(a['attempt']+'.json')
            ensure(key(read(file))==a['attempt'],'submission altered')
            files.extend([file,d/'attempts'/('%08d.json'%a['seq'])])
    for z in files:ensure(z.stat().st_uid==0 and (z.stat().st_mode&0o777)==0o400,'not read-only')
    checks=[]
    for uid in (SPEC_UID,PROOF_UID):
        program="""import os,json,sys
paths=json.load(sys.stdin)
print(json.dumps(dict(uid=os.geteuid(),groups=os.getgroups(),readable=sum(os.access(p,os.R_OK) for p in paths),writable=sum(os.access(p,os.W_OK) for p in paths),parentsWritable=sum(os.access(os.path.dirname(p),os.W_OK) for p in paths),count=len(paths),noNewPrivs='NoNewPrivs:\\t1' in open('/proc/self/status').read())))"""
        proc=subprocess.run(['/usr/bin/python3','-I','-c',program],input=json.dumps([str(p.relative_to(PROJECT)) for p in set(files)]),text=True,capture_output=True,user=uid,group=uid,extra_groups=[],cwd=PROJECT,env=dict(PATH='/usr/bin:/bin'),preexec_fn=limits,check=True)
        c=json.loads(proc.stdout)
        ensure(c['uid']==uid and c['noNewPrivs'] and not c['groups'] and c['readable']==c['writable']==c['parentsWritable']==0,'insufficient isolation')
        checks.append(c)
    write_json(BASE/'results/permissions.json',checks)
    print(checks)
def isolation():
    remote(['research_pipeline/d4_audit.py','research_pipeline/d4_host.py'],'python -m research_pipeline.d4_audit roles')
def review():
    sealed=runpy.run_path(str(SCRIPTS/'sealed.py'))
    inst=read(BASE/'installation.json');bundle=PROJECT/'releases/finlean-1.3.0.zip'
    assert inst['version']=='1.3.0' and inst['archive']==digest(bundle)
    with zipfile.ZipFile(bundle) as z:
        for fn in z.namelist():
            item=fn.split('/',1)[1];assert z.read(fn)==(PLUGIN/item).read_bytes()
            if item.startswith('backend/d4_'):assert z.read(fn)==(PROJECT/'research_pipeline'/Path(item).name).read_bytes()
    rs=[];stats=collections.Counter();blocked=[];receipts={}
    for p in (BASE/'results').glob('*.freeze'):
        a=read(p);r=sealed['check_envelope'](a)
        if 'error' in r:blocked.append(dict(case=p.stem,receipt=a))
    assert sorted(t['receipt']['data']['result']['status'] for t in blocked)==['cutoff_error','evidence_error','premise_error','premise_error','type_error']
    for k in CASES:
        frozen=sealed['check_envelope'](read(BASE/'results'/(k+'.freeze')))
        e=read(BASE/'results'/(k+'.report'))
        r=sealed['check_envelope'](e,dict(op='status',run_id=frozen['run_id']))
        f=r['spec'];h=f['source']
        assert r['spec_hash']==frozen['spec_hash'] and f==frozen['spec'] and f['model']==read(BASE/'data'/(k+'.json'))
        assert digest(next((ROOT/'raw').glob(h+'.*')))==h
        assert f['document']==key(read(ROOT/'dynamic'/h/'document.json'))
        assert set(f['obligations'])==set(r['states']) and all(set(a)<=ALLOWED_AXIOMS for a in r['axioms'])
        assert r['proofUid']!=r['preflightUid'] and r['proofUid']!=0
        if k in PARENTS:assert r['parent']==receipts[PARENTS[k]]['run_id'] and r['diff']['patch']
        if k=='b29f5':
            assert r['admission']=='inconsistent' and not r['history'] and not r['complete'] and len(r['open'])==2
        else:assert r['admission']=='ready' and r['complete'] and not r['open']
        stats.update(r['states'].values())
        success=set()
        submitted=[]
        for ext in ('proof','repair','repair2'):
            p=BASE/(k+'.'+ext)
            if p.exists():submitted.extend(outcome(p))
        expected={key(dict(op='submit',run_id=r['run_id'],**t)) for t in submitted}
        assert expected=={a['attempt'] for a in r['history']}
        for a in r['history']:
            o=f['obligations'][a['obligation']]
            assert a['goal_digest']==o['digest']
            target=o['statement' if a['kind']=='prove' else 'refutation']
            assert a['workerUid']==r['proofUid'] and a['lean'].startswith(f['prefix']+'theorem verifiedClaim : '+target+' := by\n')
            if a['result']=='failed':stats['failed']+=1;continue
            assert a['result']==r['states'][a['obligation']] and set(a['axioms'])<=ALLOWED_AXIOMS
            success.add(a['obligation'])
        assert success==set(r['states'])-set(r['open'])
        assert not r['history'] or r['status']==('counterexample' if k=='ff4c3d' else 'proved')
        receipts[k]=r;rs.append(r)
        write_json(OUT/(k+'.json'),e)
    assert len(set(r['spec']['source'] for r in rs))==6
    assert stats==dict(proved=8,refuted=1,open=2,failed=7)
    assert receipts['aa61c']['spec']['lateInputs']
    assert receipts['3c30es']['diff']['added'] and receipts['ff4c3d']['diff']['removed']
    archive=read(BASE/'cli.json')
    assert archive['parent']==receipts['3c30e']['run_id'] and archive['child']==receipts['3c30es']['run_id']
    perms=read(BASE/'results/permissions.json')
    assert all(not p['writable'] and not p['readable'] for p in perms)
    assert all(digest(PROJECT/k)==v for k,v in read(ROOT/'dynamic/delivery.json')['digests'].items())
    write_json(OUT/'rejections.json',blocked)
    write_json(OUT/'summary.json',dict(**inst,host='Claude Code',versions=8,sourceCount=6,goals=11,stats=dict(proved=stats['proved'],refuted=stats['refuted'],blocked=stats['open']),failedAttempts=stats['failed'],
               permissionChecks=perms,cli=archive,cases={k:{t:r[t] for t in ['run_id','parent','spec_hash','status','states']} for k,r in receipts.items()}))
    (ROOT/'frozen.html').write_text(sealed['html'](rs))
    print('8 signed versions, 6 reports, 11 obligations',dict(stats),'signed registration diagnostics',len(blocked))
def browser():
    review()
    client=runpy.run_path(str(SCRIPTS/'sealed.py'))
    file,=list((BASE/'skill').glob('*/receipt.json'))
    r=client['check_envelope'](read(file))
    assert r['status']=='proved' and len(r['history'])==len(r['states'])==5 and all(v=='proved' for v in r['states'].values())
    assert r['spec']['model']==read(BASE/'skill/model.json')
    assert all(a['attempt']==key(dict(op='submit',run_id=r['run_id'],**x)) for a,x in zip(r['history'],read(BASE/'skill/proofs.json'),strict=True))
    assert all(set(a['axioms'])<=ALLOWED_AXIOMS for a in r['history'])
    lines=list(map(json.loads,(PROJECT.parent/'tmp/d4-accept/skill1.jsonl').read_text().splitlines()))
    assert 'finlean:audit' in lines[0].get('slash_commands',[])
    actions=[t for e in lines if e['type']=='assistant' for t in e['message']['content'] if t.get('type')=='tool_use']
    for name in ('proofs.json','model.json'):
        assert any(t['name']=='Write' and t['input'].get('file_path','').endswith('/'+name) and json.loads(t['input']['content'])==read(BASE/'skill'/name) for t in actions)
    assert all(any(t['name']=='Bash' and t['input']['command'].startswith('finlean '+k+' ') for t in actions) for k in ('design','freeze','prove'))
    paths=[file.parent/'audit.html',*(BASE/'plugin').glob('*/audit.html')]
    assert len(paths)==3
    env=dict(os.environ,NODE_PATH=str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'))
    z=subprocess.run(['node','research_pipeline/check_d4.cjs',*map(str,paths)],env=env,capture_output=True,text=True)
    (BASE/'ui.log').write_text(z.stdout+z.stderr)
    print(z.stdout,z.stderr[:520],flush=True)
    z.check_returncode()
    write_json(OUT/'skill.json',read(file))
    (ROOT/'frozen_skill.html').write_text(client['html']([r]))
    assert (ROOT/'frozen_skill.html').read_bytes()==paths[0].read_bytes()
    write_json(OUT/'host.json',dict(installed=read(BASE/'installation.json'),liveRun=r['run_id'],liveGoals=r['states'],
        cliTurn=lines[-1].get('subtype'),dashboard=digest(ROOT/'frozen.html'),browser=z.stdout))
    print('Claude Code model and proof authorship; separate live proofs',len(r['states']))

def deliver():
    import shlex
    review()
    client=runpy.run_path(str(SCRIPTS/'sealed.py'))
    host=read(OUT/'host.json')
    ensure(host['dashboard']==digest(ROOT/'frozen.html'),'stale browser test')
    events=list(map(json.loads,(PROJECT.parent/'tmp/d4-accept/skill-status.jsonl').read_text().splitlines()))
    assert events[-1]['subtype']=='success'
    ensure('[x] 4d' in (PROJECT/'research_v2/FINLEAN_TODO_1_3.md').read_text(),'todo')
    zpath=PROJECT/'releases/finlean-1.3.0-evidence.zip'
    with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
        z.write(BASE/'public.pem','public.pem')
        z.write(ROOT/'frozen.html','audit.html')
        z.write(ROOT/'frozen_skill.html','plugin.html')
        z.write(PROJECT/'research_v2/P0_4D.md','README.md')
        for p in sorted(OUT.glob('*.json')):
            z.write(p,'receipts/'+p.name)
            if p.stem not in CASES+['skill']:continue
            r=client['check_envelope'](read(p))
            folder='models/'+p.stem+'/'
            z.writestr(folder+'Model.lean',r['spec']['preflight'])
            z.writestr(folder+'model.json',json.dumps(r['spec']['model'],ensure_ascii=False,indent=2))
            for a in r['history']:
                if 'lean' in a:
                    ext='.lean' if a['result'] in ('proved','refuted') else '.lean.txt'
                    z.writestr(folder+str(a['seq'])+'-'+a['obligation']+ext,a['lean'])
    with zipfile.ZipFile(zpath) as z:
        assert not z.testzip() and not any('PRIVATE KEY' in z.read(p).decode(errors='ignore') for p in z.namelist())
    zpath.with_suffix('.zip.sha256').write_text(digest(zpath)+'  '+zpath.name+'\n')
    local=['research_pipeline/d4_host.py','research_pipeline/d4_audit.py','research_pipeline/check_d4.cjs','research_pipeline/d4_package.py','research_pipeline/d4_prompt.py','research_v2/P0_4D.md','research_v2/FINLEAN_TODO_1_3.md','corpus/nvidia/frozen.html','corpus/nvidia/frozen_skill.html']
    local += [str(p.relative_to(PROJECT)) for p in [*OUT.glob('*.json'),*(PROJECT/'releases').glob('finlean-1.3.0*'),*PLUGIN.rglob('*')] if p.is_file() and p.suffix!='.pyc' and p.name!='.DS_Store']
    allfiles=sorted(set(local+['research_pipeline/d4_'+k+'.py' for k in ('spec','language','runtime','worker','design')]))
    for link in re.findall(r'\]\(([^() ]+)\)',(PROJECT/'research_v2/P0_4D.md').read_text()):
        ensure((PROJECT/'research_v2'/link).exists(),'bad link '+link)
    data={p:digest(PROJECT/p) for p in allfiles}
    manifest=''.join(h+'  '+k+chr(10) for k,h in data.items())
    remote(local,'printf %s '+shlex.quote(manifest)+' | sha256sum --check --quiet -')
    write_json(OUT/'delivery.json',dict(host='Claude Code',version='1.3.0',localNasMatches=len(allfiles),files=data))
    remote(['corpus/nvidia/frozen/delivery.json'],'sha256sum corpus/nvidia/frozen/delivery.json')
    print('Synchronized files',len(data),'local digest',digest(OUT/'delivery.json'))
if __name__=='__main__':{'roles':roles,'isolation':isolation,'review':review,'browser':browser}[sys.argv[1]]()
