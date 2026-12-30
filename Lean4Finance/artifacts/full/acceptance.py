from audit import *
def install():
 p=ROOT/'finlean-plugin-1.4'
 subprocess.run([sys.executable,str(p/'install.py'),'install','--host','claude'],check=True)
 cli=Path.home()/'.local/bin/finlean'
 subprocess.run([str(cli),'global','--list'],check=True)
 assert subprocess.check_output([str(cli),'--version']).strip()==b'1.4.0'
 pl=json.loads(subprocess.check_output(['claude','plugin','list','--json']))
 assert any(x['id']=='finlean@finlean-local' and x['version']=='1.4.0' and x['enabled'] for x in pl)
 print('claude plugin + global CLI installed')
def health():
 cfg=Path.home()/'.config/finlean'
 pr=read(cfg/'config.json')
 cmd=['ssh','-oBatchMode=yes','-oConnectTimeout=10']
 if pr.get('private_config'):cmd+=['-F',str(cfg/'ssh_config')]
 res=subprocess.run(cmd+[pr['alias'],'uptime; free -h; ps -C lean -o etime,pcpu,rss,state|tail -8; df -h .|tail -1'],capture_output=True,timeout=35)
 print(res.returncode,res.stdout.decode(),res.stderr.decode()[-180:])
 (BASE/"logs/health.txt").write_bytes(res.stdout+res.stderr)
 assert res.returncode==0
def plugin():
 cli=Path.home()/'.local/bin/finlean'
 info=json.loads(subprocess.check_output(['claude','plugin','list','--json']))
 print([(p['id'],p['version'],p['enabled']) for p in info if p['id']=='finlean@finlean-local'])
 subprocess.run([str(cli),'global','--list'],check=True)
 assert subprocess.check_output([str(cli),'--version']).strip()==b'1.4.0'
 (BASE/"logs/plugin.txt").write_text(js([(p["id"],p["version"],p["enabled"]) for p in info if p["id"]=="finlean@finlean-local"]))
 print('OK_PLUGIN')
def bridge(k):
 import properties
 properties.run(k)
def enrich(k):
 import quality
 quality.full(k)
def cached():
 import quality
 for p in D.glob('*/report.json'):
    if not (p.parent/'view.json').exists():quality.full(p.parent.name)
def browser(which='check'):
 subprocess.run(['node','tests/full.cjs',which],cwd=ROOT/'workbench',env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},check=True,timeout=240)
def compare():
 from metrics import compare
 compare()
def strict(k):
 import replay
 replay.run(k)
def lemmas():
 cfg=Path.home()/'.config/finlean';pr=read(cfg/'config.json')
 cmd=['ssh','-oBatchMode=yes','-oConnectTimeout=15']
 if pr.get('private_config'):cmd+=['-F',str(cfg/'ssh_config')]
 root=pr['env']+'/elan/toolchains/leanprover--lean4---v4.36.0/src/lean/Init/Data/Rat'
 assert re.fullmatch('/[a-zA-Z0-9_./-]+',root)
 z=subprocess.check_output(cmd+[pr['alias'],"cd "+root+" && grep -hE 'theorem (mul_le|div_mul|le_trans|not_le|le_of_lt|lt_of_le|mul_nonneg|zero_lt|le_refl|mul_comm|mul_assoc|sub_le|lt_of_lt)' *.lean | head -45"],timeout=35).decode()
 (BASE/'logs/lemmas.txt').write_text(z);print(z[:1700])
def products():
 import products
 for path in sorted(D.glob('*/replay.json')):products.run(path.parent.name)
def publish(k):
 import publish as module
 module.create(k)
def refresh():
 for p in D.glob('*/report.json'):
    k=p.parent.name
    if k=='sigma' or (D/k/'current.json').exists():continue
    if k in ('pairzacks','pairbirling','excel','zacks') and not (A/(k+'-scope.json')).exists():continue
    publish(k)
def preview():
 w=ROOT/'workbench'
 sub=subprocess.Popen([sys.executable,'server.py','--port','8790'],cwd=w,stdout=subprocess.PIPE)
 try:
    assert '8790' in sub.stdout.readline().decode()
    os.environ['FL_ROOT']='http://127.0.0.1:8790/'
    browser()
 finally:sub.terminate();sub.wait(timeout=6)
def assure(k=None):
 import assure as mod
 if k:mod.ready(k)
 else:mod.allcases()
def checkcache(k):
 from pipeline import verify
 verify(k)
 d=D/k;r=read(d/'validated.json')
 assert sha(file(k))==r['input']['source']==r['ir']['source']
 for name,digest in r['files'].items():
    assert '/' not in name and sha(d/'replay'/name)==digest
 print('CACHE VERIFIED',k,r['receipt']['count'])
def verifyall(mode='full'):
 import authority
 authority.run(mode)
def deliver(k=None):
 import deliver as mod
 if k:mod.final(k)
 else:mod.collect()
def rater():
 import metrics
 for k in NEW:
    if not all((A/f'pair{k}-judge{j}.json').is_file() for j in range(4)):continue
    r=metrics.measure(k)
    print(k,r['raw'],r['removed'],r['defects'],[v['reviewed'] for v in r['rows']])
def periodproof():
 from growth import growth
 growth()
def extra():
 import authority
 out={}
 for k in authority.keys():
    d=D/k;r=read(d/'final.json');m=r['metrics']
    expect=set(m['unclassified']+m['unreviewedInputs']+m['reviewMissing'])
    if not expect:continue
    s=result(k,'omissions')
    assert set(s)==expect and all(z[0] in ['F','P','X'] and z[1] for z in s.values()),(k,expect-set(s),set(s)-expect)
    seal(d/'omissions.json',s);out[k]=s
 seal(BASE/'supplement.json',out)
 print('supplement',sum(len(v) for v in out.values()),collections.Counter(x[0] for s in out.values() for x in s.values()))
def extraone(k):
 s=result(k,'omissions');assert isinstance(s,dict)
 seal(D/k/'omissions.json',s)
def pack():
 from bundle import build
 build()
