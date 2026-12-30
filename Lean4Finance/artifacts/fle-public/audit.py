from pathlib import Path
import sys,hashlib,json,csv
from fractions import Fraction as F
P=Path('public_tasks')
def load(p):return json.loads(p.read_text())
tree=load(Path('tree.json')); objects={x['path']:x for x in tree['tree']}
def check(p,url):
 b=p.read_bytes()
 assert objects[url]['sha']==hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),url
for p in P.rglob('*'):
 if p.is_file():check(p,str(p))
for name in ('README.md','tasks.md'):check(Path(name),'public_tasks/README.md' if name=='tasks.md' else name)
for pat in ['*0816.csv','product-contract*md','*合同*.md']:
 p=next(Path().glob(pat))
 check(p,next(k for k in objects if 'cn-redemption-shock-long/' in k and k.endswith('/'+p.name)))
report={'commit':tree['sha'],'pairs':{}}
for task in sorted(P.glob('*-short')):
 name=task.name[:-6];rows=[]
 for variant in ['short','long']:
  root=P/(name+'-'+variant)/'tests'
  path=next(p for p in root.rglob('*.json') if p.name in ('rubric_full.json','rubric_maotai_valuation.json','rubric.json'))
  x=load(path);items=x.get('items') or x.get('rubrics') or x.get('criteria')
  weights={i['id']:i.get('points',i.get('weight')) for i in items}
  assert len(weights)==len(items)
  if (root/'grader_config.json').exists():
   gates=load(root/'grader_config.json')['hard_gates']
   assert set(gates)<=weights.keys()
   assert all(g in x['scoring'] for g in gates)
   code=(root/'verify.py').read_text()
   assert 'hard_gates=grader_cfg.get("hard_gates")' in code and 'gated = ungated if gate_pass else 0.0' in code
  else:gates=[i['id'] for i in items if i.get('is_gate')]
  rows.append((weights,gates,items,path))
 a,b=rows;diff={i['id']:[k for k in i if i.get(k)!=j.get(k)] for i,j in zip(a[2],b[2]) if i!=j}
 record=dict(size=len(a[0]),weightsEqual=a[0]==b[0],rawWeight=sum(t or 0 for t in a[0].values()),short=a[1],long=b[1],sameGates=set(a[1])==set(b[1]),sameRubricFile=a[3].read_bytes()==b[3].read_bytes(),itemDiff=diff)
 report['pairs'][name]=record
 print(name,record['size'],record['weightsEqual'],record['rawWeight'],a[1],b[1],str(diff)[:240],flush=True)
 if name=='cn-redemption-shock':
  s=Path('FLEAudit.lean').read_text()
  for label,gates in [('short',a[1]),('long',b[1])]:assert 'def '+label+' : List String := '+json.dumps(gates) in s
  it={i['id']:i for i in b[2]}
  assert '69.8' in it['R09a']['text'] and '164.8' in it['R09a']['text'] and '0.08%' in it['R09b']['text']
  assert '0.08%' in next(Path().glob('product-contract*md')).read_text()
  print('weight R05b',a[0]['R05b'],b[0]['R05b'])
  print('gate rows',[(j,a[0][j],it[j]['critical']) for j in a[1]+b[1]])
  print('weight=3, not 5?',it['R05b']['weight'])
t=next(Path().glob('*0816.csv')).read_text().splitlines()
assert all(v in ' '.join(t[:8]) for v in ['12.96','11.11','1.85'])
positions=list(csv.reader(t[9:]))
print('actual per-row holdings in RMB millions',float(sum(F(r[4]) for r in positions)*100),float(sum(F(r[3])*F(r[6]) for r in positions)/1000000))
for d,sold in [(2,F('69.8')),(3,F('164.8'))]:
 n=1296-d*100;cap=F('.95');fee=F('.0008')
 print(d,'weight %',float(100*(1111-sold)/(n-sold*fee)),'boundary',float((1111-cap*n)/(1-cap*fee)))
Path('audit.json').write_text(json.dumps(report,indent=2))
sys.stdout.flush()
sys.path.insert(0,str(Path.cwd().parents[1]))
from research_pipeline.ontology_host import remote
remote(['artifacts/fle-public/FLEAudit.lean','artifacts/fle-public/run_lean.py'],'python -m artifacts.fle-public.run_lean')
import subprocess,re
from research_pipeline.verification_helpers import ALLOWED_AXIOMS
from pathlib import Path
cfg=Path.home()/'.config/finlean'
profile=load(cfg/'config.json')
ssh=['ssh','-oBatchMode=yes','-oConnectTimeout=12']
if profile.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
log=subprocess.check_output([*ssh,profile['alias'],'cd '+profile['project']+' && cat artifacts/fle-public/FLEAudit.log'],text=True,timeout=45)
h=hashlib.sha256(Path('FLEAudit.lean').read_bytes()).hexdigest()
assert log.startswith('sha256 '+h) and log.endswith('exit 0\n')
proved=re.findall(r"'FLE\.(\w+)' depends on axioms: \[([^\]]*)\]",log)
assert len(proved)==9 and all(set(v.split(', '))<=ALLOWED_AXIOMS for n,v in proved)
Path('FLEAudit.log').write_text(log)
report.update(lean_sha256=h,host='Claude Code',proved=[n for n,v in proved])
Path('audit.json').write_text(json.dumps(report,indent=2))
print('Kernel verification OK',len(proved),flush=True)
