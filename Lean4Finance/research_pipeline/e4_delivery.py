"""Deliver the closed assessment and separate diagnostic runs; never transfer the private answer vault."""
import zipfile,csv,hashlib,shlex
from .e4_display import *
from .ontology_host import remote
def bundle():
    build()
    f=read(SH/'focusfixed.freeze')
    r=signed('alba',f)
    assert r['status']=='counterexample' and r['states']=={'dcf_weight_larger':'refuted'}
    assert r['spec']['model']==read(SH/'focusfixed.json')
    verify=runpy.run_path(str(PROJECT/'finlean-plugin-1.3/plugins/finlean/scripts/sealed.py'))
    write_json(OUT/'counter.json',read(Path(f['report']).parent/'receipt.json'))
    (OUT/'counter.html').write_text(verify['html']([r]))
    browser()
    with (OUT/'ledger.csv').open(encoding='utf-8-sig') as f:assert len(list(csv.reader(f)))==129
    assert '[x] 4e' in (PROJECT/'research_v2/FINLEAN_TODO_4E.md').read_text()
    retirement=[]
    receipts={}
    for k in CASES:
        x,e=diagnostic(k);receipts[k]=x
        initial=read(OUT/(k+'.original.json'));final=x['spec']['model']
        ensure(initial['question']==final['question'] and [c['id'] for c in initial['claims']]==[c['id'] for c in final['claims']],'coverage drift')
        retirement.append(dict(source=x['spec']['source'],url=read(SRC/'urls.json')[k],futureBlindEligible=False,reason='P0-4e consumed original family including solution and derivatives'))
    write_json(OUT/'spent.json',retirement)
    receipts['counter']=r
    primary=Path.home()/'.config/finlean/d4-public.pem'
    assert digest(primary)==read(ROOT/'frozen/summary.json')['anchor']
    dest=PROJECT/'releases/finlean-p04e-evidence.zip'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        z.write(PROJECT/'research_v2/P0_4E.md','research_v2/P0_4E.md')
        z.write(PROJECT/'research_v2/FINLEAN_TODO_4E.md','research_v2/FINLEAN_TODO_4E.md')
        z.write(ROOT/'holdout.html','corpus/nvidia/holdout.html')
        for file in OUT.iterdir():
            if file.is_file() and file.name!='delivery.json':z.write(file,str(file.relative_to(PROJECT)))
        z.write(primary,'keys/primary-public.pem')
        z.write(B/'shadow-public.pem','keys/replay-public.pem')
        for k,data in receipts.items():
            base=('primary/' if k=='iowa' else 'separate-challenge/' if k=='counter' else 'conditional-replay/')+k+'/'
            z.writestr(base+'Model.lean',data['spec']['preflight'])
            for a in data['history']:
                if 'lean' not in a:continue
                ext='.lean' if a['result'] in ['proved','refuted'] else '.lean.txt'
                z.writestr(base+str(a['seq'])+'-'+a['obligation']+ext,a['lean'])
            if k in CASES:
                for file in (B/'intake'/k/'diagnostics').glob('*.json'):
                    if read(file)['data']['result']['requestHash'] in [g.get('requestHash') for g in read(OUT/(k+'.rejections.json'))]:
                        z.write(file,'primary/'+k+'/diagnostics/'+file.name)
    with zipfile.ZipFile(dest) as z:
        assert not z.testzip() and not any(b'PRIVATE KEY' in z.read(s) or s.endswith('.pdf') for s in z.namelist())
    dest.with_suffix('.zip.sha256').write_text(digest(dest)+'  '+dest.name+'\n')
    print('Package',digest(dest),flush=True)
def release():
    files=[str(p.relative_to(PROJECT)) for p in [*OUT.glob('*'),*(PROJECT/'releases').glob('finlean-p04e-evidence.zip*'),
       ROOT/'holdout.html',PROJECT/'research_v2/FINLEAN_TODO_4E.md',PROJECT/'research_v2/P0_4E.md',PROJECT/'research_pipeline/check_holdout.cjs',*(PROJECT/'research_pipeline').glob('e4_*.py')] if p.is_file() and p.name!='delivery.json']
    assert len(read(OUT/'spent.json'))==4 and '5 signature pages' in (B/'browser.log').read_text()
    data={p:digest(PROJECT/p) for p in files}
    check=''.join(v+'  '+k+'\n' for k,v in data.items())
    remote(files,'printf %s '+shlex.quote(check)+' | sha256sum --check --quiet -')
    write_json(OUT/'delivery.json',dict(host='Claude Code',verifiedFiles=data,browser=(B/'browser.log').read_text(),result='independent assessment completed; full thesis acceptance failed'))
    remote(['corpus/nvidia/holdout/delivery.json'],'sha256sum corpus/nvidia/holdout/delivery.json')
    print('Matching',len(files),digest(OUT/'delivery.json'))
def status():
    r=read(OUT/'delivery.json')
    assert all(digest(PROJECT/k)==h for k,h in r['verifiedFiles'].items())
    print(r['result'],len(r['verifiedFiles']),r['browser'],read(OUT/'results.json')['stats'])
    print('separate challenge',read(OUT/'counter.json')['data']['result']['status'])

