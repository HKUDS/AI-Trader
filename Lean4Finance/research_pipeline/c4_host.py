"""Claude Code replay tools. Inventory supplies bytes only. Evaluation joins only after compilation."""
import sys, json,subprocess,os
from .store import PROJECT,write_json,DEFAULT_CORPUS as ROOT
from .c4_document import read_document,packet,key,sha
from .ontology import ensure
from .ontology_host import remote
BASE=PROJECT/'artifacts/c4'
def sources():
    for rec in json.loads((ROOT/'registry.json').read_text())['sources'].values():
        if rec.get('kind')!='report' or not rec.get('logical'):continue
        h=rec['active_sha256']
        paths=list((ROOT/'raw').glob(h+'.*'))
        ensure(len(paths)==1 and sha(paths[0].read_bytes())==h,'source')
        yield paths[0]
def ingest():
    idx=[]
    for path in sources():
        d=read_document(path)
        out=BASE/'reading'/d['source']
        write_json(out/'document.json',d)
        prompt=packet(d)
        (out/'input.txt').write_text(prompt)
        idx.append(dict(source=d['source'],type=d['kind'],blocks=len(d['blocks']),tables=len(d['tables']),notes=len(d['notes']),pending=len(d['unread']),length=len(prompt),review=d['review'],digest=key(d),packet=sha(prompt.encode())))
    write_json(BASE/'reading/index.json',idx)
    print(len(idx),'read. blocks',sum(x['blocks'] for x in idx),'tables',sum(x['tables'] for x in idx),'max length',max(x['length'] for x in idx),'scope warnings',sum(bool(x['review']) for x in idx))
    print([x for x in idx if x['type']=='pdf'])
def main(stage):
    if stage=='release':
        from .c4_release import release
        release()
    elif stage=='nas':
        from .c4_release import check_nas
        check_nas()
    elif stage=='status':
        from .c4_batch import OUT
        from .ontology import digest
        receipt=load(OUT/'delivery.json')
        ensure(all(digest(PROJECT/f)==h for f,h in receipt['digests'].items()),'changed delivery')
        print(len(receipt['digests']),receipt['host'],receipt['proofs'],receipt['plugin'],receipt['verifiedCopies'])
        print((OUT/'browser.log').read_text())
        print('per-report kernel coverage',len({r['reference'] for r in load(OUT/'obligations.json')['goals'].values() if len(r['reference'])==64}))
        print('delivery',digest(OUT/'delivery.json'))
    elif stage=='live':
        from .c4_qa import live
        live()
    elif stage in ['assess','audit']:
        from .c4_qa import assessment,render
        payload=assessment(stage=='audit')
        from .c4_qa import catalogue_outputs
        catalogue_outputs(payload)
        render(payload)
    elif stage=='plugin':
        items=json.loads(subprocess.check_output(['claude','plugin','list','--json']))
        print([(x['id'],x['version'],x['enabled']) for x in items if x['id'].startswith('finlean')])
        print('CLI',subprocess.check_output(['finlean','--version'],text=True))
        test_plugin()
    elif stage=='install':
        from .package_plugin import build
        build()
        remote(['research_pipeline/finlean_worker.py']+['research_pipeline/'+f.name for f in (PROJECT/'research_pipeline').glob('c4_*.py')],'python -c "from research_pipeline.c4_service import handle"')
        subprocess.run([sys.executable,'finlean-plugin/install.py','install','--host','claude'],check=True)
    elif stage=='send':
        paths=['research_pipeline/'+f.name for f in (PROJECT/'research_pipeline').glob('c4_*.py')]
        for d,txt in candidates():
            h=d['source']
            f=BASE/'sealed'/(h+'.json')
            write_json(f,dict(source=h,host='Claude Code',packet=sha(packet(d).encode()),document=key(d),reply=txt))
            paths.append(str(f.relative_to(PROJECT)))
        remote(paths,'python -m research_pipeline.c4_host batch')
    elif stage=='batch':
        from .c4_batch import batch
        batch()
    elif stage=='preview':preview()
    elif stage=='publish':
        remote(['research_pipeline/c4_registry.py','research_pipeline/c4_host.py','research_v2/extensions/wacc'],'python -m research_pipeline.c4_host promote')
    elif stage=='promote':
        from .c4_registry import publish,registry
        publish()
        for ver in ['1.0.0','1.1.0']:
            cat=registry(ver);print(ver,len(cat['concepts']),len(cat['operators']))
    elif stage=='bridge':
        remote(['ResearchCore/ReportBridge.lean','research_pipeline/c4_host.py'],'lake build ResearchCore.ReportBridge > /tmp/bridge4_build.log 2>&1; status=$?; tail -10 /tmp/bridge4_build.log;exit $status')
    elif stage=='read':remote(['research_pipeline/c4_host.py','research_pipeline/c4_document.py'],'python -m research_pipeline.c4_host ingest')
    elif stage=='ingest':ingest()
    else:raise ValueError(stage)

def load(p):return json.loads(p.read_text())
def candidates():
    for row in load(BASE/'reading/index.json'):
        h=row['source'];path=BASE/'claims'/(h+'.json')
        if not path.is_file():continue
        resp=load(path);d=load(BASE/'reading'/h/'document.json')
        ensure(not resp.get('is_error') and resp['type']=='result' and row['digest']==key(d) and sha(packet(d).encode())==row['packet'],'snapshot or host')
        yield d,resp['result']
def preview():
    from .c4_registry import registry
    from .c4_graph import compile_report
    cat=registry()
    for d,txt in candidates():
        f=compile_report(d,txt,cat)
        print(d['source'][:6],f['date'],len(f['host']),'cells',sum(len(r['data']) for r in f['rows']),len(f['controls']),len(f['rules']),len(f['calls']),f['routes'],[x['why'] for x in f['gaps']][:5])
    print('end')

def test_plugin():
    out=BASE/'cli'
    def invoke(*args):
        p=subprocess.run(['finlean',*args,'--out',str(out),'--json'],capture_output=True,text=True)
        if p.returncode:raise RuntimeError((p.stdout+p.stderr)[-280:])
        return json.loads(p.stdout)
    runs=[]
    for d,txt in candidates():
        if d['kind']!='pdf' and 'WACC to' not in txt and 'WACC to' not in packet(d):continue
        if d['kind']=='html' and any(k=='html' for k,v in runs):continue
        h=d['source']
        response=invoke('read',str(next((ROOT/'raw').glob(h+'.*'))))
        ensure(response['source']==h and response['document']==key(d) and Path(response['packet']).read_text()==packet(d),'document drift')
        path=out/h/'claims.txt';path.write_text(txt)
        c=invoke('compile',h,'--claims',str(path))
        print(h[:7],c['status'],c['kernel'],c['obligations'],flush=True)
        ensure(c['kernel']=='kernel_checked','empty run')
        runs.append((d['kind'],c['run']))
    ensure(len(runs)==3,'expected both PDF and HTML')
    joint=invoke('compare',*[v for k,v in runs])
    print('joint',joint['kernel'],joint['bridges'],joint['obligations'])
    write_json(out/'results.json',dict(runs=runs,joint=joint))
from pathlib import Path
if __name__=='__main__':main(sys.argv[1])
