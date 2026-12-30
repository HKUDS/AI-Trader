import json,subprocess,concurrent.futures,urllib.parse
from pathlib import Path
manifest=json.load(open('tree.json'))
base='https://raw.githubusercontent.com/MiniMax-AI/Finance-Last-Exam/'+manifest['sha']+'/'
def fetch(x):
 p=x['path']
 if x['type']!='blob' or not (p.startswith('public_tasks/cn-redemption-shock-') or p in ['README.md','public_tasks/dataset_manifest.json','public_tasks/README.md','LICENSE']):return
 dest=Path('raw')/p;dest.parent.mkdir(exist_ok=True,parents=True)
 if dest.exists():return
 url=base+urllib.parse.quote(p)
 tmp=dest.with_name(dest.name+'.part')
 subprocess.run(['curl','--retry','2','--connect-timeout','15','--max-time','60','-fsSL',url,'-o',str(tmp)],check=True)
 tmp.rename(dest)
with concurrent.futures.ThreadPoolExecutor(8) as ex:list(ex.map(fetch,manifest['tree']))
