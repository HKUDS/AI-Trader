"""Claude Code entry points. Read only real, published data. Do not run stress suites."""
import json,subprocess,sys,os,tarfile,io
from pathlib import Path
from .store import PROJECT

def remote(paths,cmd):
    cfg=Path.home()/'.config/finlean'
    profile=json.loads((cfg/'config.json').read_text())
    import re
    assert all(re.fullmatch('/[A-Za-z0-9/_-]+',profile[k]) for k in ('env','project'))
    ssh=['ssh','-oBatchMode=yes','-oConnectTimeout=12']
    if profile.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
    ssh.append(profile['alias'])
    root='cd '+profile['project']+' && '
    payload=io.BytesIO()
    with tarfile.open(fileobj=payload,mode='w:gz') as bundle:
        for name in paths:bundle.add(PROJECT/name,arcname=name,filter=lambda t:None if '__pycache__' in t.name else t)
    subprocess.run(ssh+[root+'tar -xzf -'],input=payload.getvalue(),check=True)
    env=profile['env']
    subprocess.run(ssh+[root+'source '+env+'/env.sh && export PATH='+env+'/pipeline-venv/bin:$PATH && '+cmd],check=True)

def release():
    from .ontology import ART,digest,ensure,read_archive
    from .store import write_json
    from collections import Counter
    import re,shlex
    d=read_archive()
    ensure(Counter(x['depth'] for x in d['reports'].values())==dict(primary=6,linked=13,mirror=1,context=2),'source groups')
    files=['research_pipeline/ontology_host.py','research_pipeline/ontology_view.py',
           'research_pipeline/check_ontology.cjs','research_pipeline/test_ontology.py',
           'research_v2/ontology/README.md','research_v2/FINLEAN_TODO.md','research_v2/FINLEAN_AGENT.md',
           'research_v2/PROJECT_PLAN.md','README.md','research_pipeline/build_review.py','corpus/nvidia/review.html']
    files+=[str(p.relative_to(PROJECT)) for p in (PROJECT/'research_pipeline/ontology_ui').glob('*') if p.is_file()]
    for f in files:
        if f.endswith('.md'):
            path=PROJECT/f
            for link in re.findall(r'\]\(([^() ]+)\)',path.read_text()):
                if 'ontology' in link and '://' not in link:
                    ensure((path.parent/link.split('#')[0]).exists(),'missing link '+link)
    ensure(all('href="ontology.html"' in (PROJECT/f).read_text() for f in ['research_pipeline/build_review.py','corpus/nvidia/review.html']),'review nav')
    evidence={}
    # Keep only the execution command and a digest of its result, never host session data.
    for task in ('kernel','local'):
        cmd='python3 -m research_pipeline.ontology_host '+task
        for log in sorted((PROJECT.parent/'tmp/onto-accept').glob(task+'*.jsonl'),key=lambda p:p.stat().st_mtime,reverse=True):
            events=[json.loads(z) for z in log.read_text().splitlines()]
            if not events or events[-1]['type']!='result' or events[-1].get('is_error'):continue
            chunks=[t for e in events if e['type'] in ('assistant','user') for t in e['message']['content'] if isinstance(t,dict)]
            commands=[t for t in chunks if t['type']=='tool_use']
            results=[t for t in chunks if t['type']=='tool_result']
            if len(commands)!=1 or commands[0]['name']!='Bash' or commands[0]['input']['command']!=cmd:continue
            if len(results)!=1 or results[0].get('is_error') or results[0]['tool_use_id']!=commands[0]['id']:continue
            output=str(results[0]['content'])
            ensure(('6 new Lean theorems' if task=='kernel' else 'PDF highlight:') in output,'execution evidence '+task)
            import hashlib
            evidence[task]=dict(command=cmd,output_sha256=hashlib.sha256(output.encode()).hexdigest())
            break
        ensure(task in evidence,'missing Claude Code host receipt '+task)
    html='corpus/nvidia/ontology.html'
    write_json(ART/'host.json',dict(host='Claude Code',runs=evidence,
               receipt_sha256=digest(ART/'receipt.json'),html_sha256=digest(PROJECT/html),
               scope='Real English NVIDIA reports, development replay only. No holdout score.'))
    files+=['corpus/nvidia/ontology/host.json']
    paths=files+[html,'corpus/nvidia/ontology/receipt.json','corpus/nvidia/ontology/registry.json']
    manifest=''.join(digest(PROJECT/f)+'  '+f+chr(10) for f in paths)
    remote(files,'python -m research_pipeline.ontology_view && python -m research_pipeline.test_ontology && printf %s '+shlex.quote(manifest)+' | sha256sum --check --quiet -')
    print(len(paths),'matching local and NAS files. Documentation, navigation and host receipts checked.')

def main(stage):
    if stage=='release':return release()
    if stage=='local':
        from .ontology_view import build,Store
        s=Store()
        try:build(s)
        finally:s.close()
        subprocess.run([sys.executable,'-m','research_pipeline.test_ontology'],check=True)
        env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')}
        subprocess.run(['node','research_pipeline/check_ontology.cjs'],env=env,check=True)
        return
    if stage in ['index','kernel']:
        from .ontology_verify import Store,generate,audit_real
        s=Store()
        try: print('Local',audit_real(generate(s)),flush=True)
        finally:s.close()
        if stage=='kernel':
            paths=['research_v2/ontology','ResearchCore/FinancialOntology.lean','research_pipeline/ontology.py','research_pipeline/ontology_bindings.py','research_pipeline/ontology_verify.py']
            remote(paths,'python -m research_pipeline.ontology_verify')
        return
    if stage=='bindings':
        from .ontology_bindings import bind
        from .store import Store
        s=Store()
        try:
            d=bind(s)
            print({k:len(d[k]) for k in ['concepts','operators','reports','observations','calls']})
        finally:s.close()
        return
    if stage=='core':
        remote(['ResearchCore/FinancialOntology.lean'],'lake build ResearchCore.FinancialOntology >/tmp/finontology.log 2>&1; status=$?; grep -E "FinancialOntology.lean:|^error:|completed successfully" /tmp/finontology.log|cut -c1-150|tail -10; exit $status')
        return
    if stage=='inventory':
        subprocess.run(['finlean','doctor','--json'],check=True)
        reg=json.loads((PROJECT/'corpus/nvidia/registry.json').read_text())['sources']
        print('parsed English reports:',sum(bool(x.get('logical')) and x.get('kind')=='report' and x.get('language')=='en' for x in reg.values()))
        return
    raise ValueError(stage)

if __name__=='__main__':main(sys.argv[1])

