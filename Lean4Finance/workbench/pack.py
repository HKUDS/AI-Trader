from pathlib import Path
import os,sys,json,zipfile,subprocess,tempfile,hashlib,re,urllib.request as http
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate(root):
 data=root/'public/data';idx=json.loads((data/'index.json').read_text())
 code,log=[(data/n).read_text() for n in ['Verified.lean','Verified.log']]
 assert log.startswith('sha256 '+idx['hash']) and log.rstrip().endswith('exit 0')
 assert digest(data/'Verified.lean')==idx['hash']
 totals=dict(pages=0,blocks=0,edges=0,rows=0,candidates=0,checks=0,proved=0,rejected=0)
 for rec in idx['cases']:
    k=rec['key'];c=json.loads((data/(k+'.json')).read_text())
    assert digest(data/(k+'.pdf'))==rec['hash']==c['sourceHash']
    totals['pages']+=rec['pages'];totals['blocks']+=len(c['blocks']);totals['candidates']+=len(c['index']['candidates']);totals['rows']+=len(c['rows'])
    for r in c['rows']:
        totals['edges']+=len(r['parents'])
        assert all(r['id'] in c['byId'][str(j)]['children'] if 'byId' in c else r['id'] in c['rows'][j-1]['children'] for j in r['parents'])
        for i in r['citations']:
            assert r['id'] in c['index']['trace'][i][3] and 1<=c['blocks'][i][0]<=rec['pages']
    for n,g in c['goals'].items():
        assert g['receipt'] in log and g['fullName'] in g['receipt']
        for i,line in g['code']:assert code.splitlines()[i-1]==line
        totals['checks']+=1;totals['proved' if g['direction']=='prove' else 'rejected']+=1
        for v in g['against']+g['depends']:
            x=c['inputs'][v];i,j=x['span'];assert c['blocks'][x['block']][2][i:j]==x['token']
 assert list(totals.values())==[140,14674,1169,1401,1991,103,68,35],totals
 print(totals)
 return totals
def build_release():
 root=Path(__file__).resolve().parent
 count=validate(root)
 assert json.loads((root/'build/kernel.json').read_text())['count']==count['checks']
 files=[p for p in Path('public').rglob('*') if p.is_file()]+[Path(x) for x in ['server.py','check.py','draft.py','finance.py','remote.py','jobs.py','run_default.py','pack.py','README.md','启动工作台.command','build.py','icons.cjs']]+list(Path('tests').glob('*.cjs'))
 output=Path('../releases/FinLean-Workbench.zip')
 with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,'FinLean/'+str(p))
    z.writestr('FinLean/SHA256SUMS',''.join(digest(p)+'  '+str(p)+'\n' for p in files))
 with tempfile.TemporaryDirectory() as t:
    with zipfile.ZipFile(output) as z:
        assert z.testzip() is None;z.extractall(t)
    app=Path(t)/'FinLean'
    for item in (app/'SHA256SUMS').read_text().splitlines():
        h,p=item.split('  ',1);assert digest(app/p)==h
    validate(app)
    proc=subprocess.Popen([sys.executable,'-u','server.py','--port','0'],cwd=app,stdout=subprocess.PIPE,text=True)
    try:
        url=proc.stdout.readline().split()[-1]
        assert url.startswith('http://127.0.0.1:')
        with http.urlopen(url,timeout=10) as r:assert b'FinLean' in r.read()
        subprocess.run(['node','tests/validate.cjs'],env={**os.environ,'FL_ROOT':url,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},timeout=110,check=True)
    finally:
        proc.terminate();proc.wait(timeout=10)
 output.with_suffix('.zip.sha256').write_text(digest(output)+'  '+output.name+'\n')
 print('Package passed',len(files),output.stat().st_size,digest(output))
