import json,subprocess,concurrent.futures,urllib.parse
from pathlib import Path
tree=json.load(open('tree.json'))
def select(p):
 return p.endswith(('.xlsx','.xls','.xlsm','模型说明_前任.md','交付格式规范.md')) or ('600519' in p and ('年年度报告_' in p or '2026年半年度报告_' in p))
def get(d):
 p=d['path']
 if not p.startswith('public_tasks/maotai-valuation-long/environment/') or d['type']!='blob' or not select(p):return
 out=Path('source')/p.split('/')[-1];out.parent.mkdir(exist_ok=True)
 if out.exists():return
 url='https://raw.githubusercontent.com/MiniMax-AI/Finance-Last-Exam/'+tree['sha']+'/'+urllib.parse.quote(p)
 tmp=out.with_suffix(out.suffix+'.part')
 subprocess.run(['curl','--max-time','95','--retry','3','-fsSL',url,'-o',str(tmp)],check=True)
 tmp.rename(out)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(7) as pool:list(pool.map(get,tree['tree']))
