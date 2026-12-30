from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D
import os,sys,re,subprocess,hashlib,json,shutil,tempfile,concurrent.futures,urllib.parse
BASE=Path(__file__).resolve().parent
os.chdir(BASE)
MA=Path('../maotai');FUN=Path('../fle-data');R=Path('results');A=Path('sessions');S=Path('raw')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,x):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2,default=str)+'\n')
def seal(p,x):
 if p.exists():assert read(p)==x,p
 else:save(p,x);p.chmod(0o400)
def fetch(row):
 p=S/row['key']
 if not p.exists():
    tmp=p.with_suffix(p.suffix+'.part')
    subprocess.run(['curl','--max-time','80','--retry','2','-fsSL',row['url'],'-o',str(tmp)],check=True)
    tmp.rename(p)
 b=p.read_bytes()
 if row.get('blob'):assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['blob'],p
 else:assert b.startswith(b'%PDF'),p
 return dict(row,sha256=sha(p))
def select():
 tree=read(MA/'tree.json');pin=tree['sha'];assert pin=='d00e01870df20522841be5210b47d502f4e9642c'
 rows=[]
 for o in tree['tree']:
    p=o['path'];n=p.split('/')[-1]
    if o['type']!='blob' or '-long/environment/' not in p:continue
    if '/us-megacap-earnings-long/environment/workspace/公开披露/META/' in p and '/exhibits/' not in p and ('_10-Q_' in n or '_10-K_' in n or 'exhibit991' in n) and n[:10]>='2023-04-01':k=n
    elif '/maotai-valuation-long/environment/' in p and n.endswith('.pdf'):
        if n.startswith('000858_') and ('2025年半年度报告' in n or '差错更正' in n or '2025年年度报告' in n):k='w_'+('new' if '更新后' in n else 'old' if '更新前' in n else 'notice' if '差错' in n else 'annual')+'.pdf'
        elif n.startswith('600519_') and '回购股份实施结果' in n:k='mt_'+n[-14:-10]+'.pdf'
        else:continue
    else:continue
    rows.append(dict(key=k,path=p,blob=o['sha'],url='https://raw.githubusercontent.com/MiniMax-AI/Finance-Last-Exam/'+pin+'/'+urllib.parse.quote(p)))
 assert len({r['key'] for r in rows})==34,len(rows)
 plan=dict(pin=pin,files=rows,holdout='FLE Meta user environment only. Every available quarter from 2023Q1 to 2026Q2. 14 release and 14 SEC reporting documents. No generated forecasts, no synthetic data, no rubric or answers.',metrics=['revenue','operating income','income before taxes','tax provision','net income'],procedure=['A: blind isolated Claude Code, no tools, detect conflicts from actual displayed rows, identify addresses and quantities.','B: same rows, exact signed add/subtract and paired period checks, preserve rounding tolerance.','C: single set of shared variables across all releases, quarterly and year-to-date SEC disclosures and profit equations, model differences and show exact feasibility witness or inconsistency core. Check with Lean.'],budget='Identical fixed financial facts, one pass each with no model feedback. Report additional findings vs prior stage. No implied benefit if zero. Exclude unobserved fields explicitly. EPS excluded from additive checks.',separation='Wuliangye reissued H1 and accounting firm report for version adjudication only. Not a holdout. Do not count announcement data as fund receipts.')
 seal(Path('protocol.json'),plan)
 with concurrent.futures.ThreadPoolExecutor(6) as pool:reg=list(pool.map(fetch,rows))
 seal(R/'registered.json',reg)
 import importlib.util
 print(len(reg),sha('protocol.json'),[(m,bool(importlib.util.find_spec(m))) for m in ['bs4','lxml','z3','pypdf','fitz']])
def layouts():
 from collect import layout
 layout()
def official():
 from collect import pdf
 pdf()
def facts():
 import meta
 meta.dataset()
def globalcheck():
 import meta
 meta.check()
def prep():
 from sourcecheck import prepare
 prepare()
def reconcile():
 import sourcecheck
 sourcecheck.checks()
def quarter():
 import sourcecheck
 sourcecheck.quarter()
def freeze():
 import proof
 proof.build()
def kernel():
 import proof
 proof.verify()
def context():
 import context as scope
 scope.examine()
def timeline():
 from period import dates
 dates()
def grouping():
 from issues import registry
 registry()
def view():
 import view as show
 show.build()
def review():
 import review as verify
 verify.review()
def deliver():
 from bundle import package
 package()
if __name__=='__main__':globals()[sys.argv[1]]()
