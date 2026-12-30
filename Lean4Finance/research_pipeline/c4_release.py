"""Check distribution, anchors, replay in the NAS project and compare every published file."""
from .c4_qa import read,assessment,catalogue_outputs,render
from .c4_lean import lean
from .c4_document import key,sha
from .c4_registry import registry
from .c4_batch import OUT,BASE,ROOT,PROJECT
from .c4_graph import compile_report
from .c4_joint import join
from .ontology import ensure,digest
from .ontology_host import remote
from .store import write_json
import re,shlex

def check_nas():
    cat=registry();fs=[];docs={}
    for it in read(OUT/'index.json')['reports']:
        h=it['source'];p=OUT/h
        doc=read(p/'document.json');host=read(p/'candidate.json');f=read(p/'program.json')
        ensure(f==compile_report(doc,host['reply'],cat),'NAS reproduction')
        docs[h]=doc;fs.append(f)
    joint=join(fs,docs)
    ensure(joint==read(OUT/'joint.json'),'joint drift')
    text,names=lean(fs,joint['relations'])
    ensure(text==(OUT/'Replay.lean').read_text() and names==read(OUT/'obligations.json')['goals'],'Lean drift')
    print('NAS verified',len(fs),'programs',len(names),'proofs',len(joint['relations']),'comparisons')

def release():
    payload=assessment(True);catalogue_outputs(payload);render(payload)
    host=read(OUT/'host.json')
    ensure(host['assessment']==digest(OUT/'assessment.json') and host['browser']==digest(OUT/'browser.log') and host['dashboard']==digest(ROOT/'dynamic.html'),'website checks')
    print((OUT/'browser.log').read_text().strip(),'Claude Code',host['plugin'],'kernel counts',[r['proofs'] for r in host['tests']],flush=True)
    sources=['README.md','research_v2/FINLEAN_AGENT.md','research_v2/FINLEAN_TODO.md','research_v2/PROJECT_PLAN.md','research_v2/ontology/README.md','research_v2/P0_4C.md','research_pipeline/build_review.py','research_pipeline/package_plugin.py','research_pipeline/check_c4.cjs','research_pipeline/finlean_worker.py','corpus/nvidia/dynamic.html','corpus/nvidia/review.html','releases/finlean-1.1.1.zip','releases/finlean-1.1.1.zip.sha256']
    sources+=[str(f.relative_to(PROJECT)) for f in (PROJECT/'research_pipeline').glob('c4_*.py')]
    sources+=[str(f.relative_to(PROJECT)) for f in (PROJECT/'finlean-plugin').rglob('*') if f.is_file() and f.suffix not in ['.pyc'] and f.name!='.DS_Store']
    sources+=['corpus/nvidia/dynamic/'+f for f in ['host.json','assessment.json','browser.log','forms.json','registry.json','quarantine.json']]
    for path in sources:
        if path.endswith('P0_4C.md'):
            p=PROJECT/path
            for link in re.findall(r'\]\(([^() ]+)\)',p.read_text()):
                ensure((p.parent/link).exists(),'missing link '+link)
    ensure(all('href="dynamic.html"' in (PROJECT/p).read_text() for p in ['corpus/nvidia/review.html','research_pipeline/build_review.py']),'nav')
    ensure(all('[x] 4c.'+str(i) in (PROJECT/'research_v2/FINLEAN_TODO.md').read_text() for i in range(8)),'plan')
    manifest=sorted(set(sources+['ResearchCore/ReportBridge.lean']+[str(f.relative_to(PROJECT)) for top in [OUT,PROJECT/'research_v2/extensions/wacc'] for f in top.rglob('*') if f.is_file() and f.name not in ['delivery.json','.DS_Store']]))
    hashes={k:digest(PROJECT/k) for k in manifest}
    data=''.join(h+'  '+k+chr(10) for k,h in hashes.items())
    remote(sources,"python -m research_pipeline.c4_host nas && printf %s "+shlex.quote(data)+" | sha256sum --check --quiet -")
    write_json(OUT/'delivery.json',dict(digests=hashes,verifiedCopies=['local','NAS'],proofs=len(payload['proofs']),plugin=host['plugin'],host='Claude Code'))
    remote(['corpus/nvidia/dynamic/delivery.json'],'sha256sum corpus/nvidia/dynamic/delivery.json')
    print('local',digest(OUT/'delivery.json'),'identical files',len(manifest))
