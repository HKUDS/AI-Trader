from stage import *
BASE=Path.cwd()
def cents(x):
 n=D(x)*100
 assert int(n)==n
 return int(n)
def emit():
 hist=read(R/'history.json');exports=read(R/'export.json')
 items=[]
 def add(n,p,s):items.append(dict(name=n,claim=p,source=s))
 for k,r in enumerate(hist):
    if r['tag'] not in ['调整后','更正后'] or r['delta']==None or D(r['delta'])==0:continue
    a,b,c=[cents(r[t]) for t in ('original','amt','delta')]
    add('diff_'+str(k),f'({b} : Int) - {a} = ({c}) ∧ ({b} : Int) ≠ {a}',r['file']+' p'+str(r['page'])+' '+r['period']+r['key'])
 def fen(year,key):return cents(next(r['amt'] for r in hist if r['co']=='山西汾酒' and r['period']=='2022FY' and r['report']==str(year)+'FY' and r['key']==key and r['tag']=='调整后'))
 eq,assets,rev,inc=[fen(2024,k) for k in ['归母权益','资产总计','营业收入','归母净利润']]
 e,a=[fen(2023,k) for k in ['归母权益','资产总计']]
 add('fen_collision',f'({eq} : Int) = {rev} ∧ ({assets} : Int) = {inc} ∧ ({eq} : Int) > {assets}','2024 annual table, 2022 adjusted block')
 add('fen_not_same',f'({eq} : Int) ≠ {e} ∧ ({assets} : Int) ≠ {a}','Successive adjusted blocks')
 counted=set()
 for i,r in enumerate(exports):
    if not r['versions']:continue
    key=(r['co'],r['period'],r['key'],r['amount'],r['kind'])
    if key in counted:continue
    counted.add(key)
    v=cents(r['amount']);a=cents(r['before']);b=cents(r['versions'][0]);gap=cents(r['tol'])
    def cmp(amt,tol):
        return f'(({max(v,amt)} : Int) - {min(v,amt)} '+('≤' if abs(v-amt)<=tol else '>')+f' {tol})'
    add('basis_'+str(i),' ∧ '.join([cmp(a,gap),cmp(b,gap),cmp(a,5500000),cmp(b,5500000)]),r['co']+' '+r['period']+' '+r['key']+' '+r['cell'])
 z=next(r for r in exports if r['co']=='洋河股份' and r['period']=='2022FY' and r['key']=='归母权益')
 old=cents(z['before']);new=cents(z['versions'][0]);v=cents(z['amount'])
 add('yanghe_staged_rounding',f'((({old} + 500000 : Nat) / 1000000 + 5) / 10) * 10000000 = {v} ∧ (({new} + 5000000 : Nat) / 10000000) * 10000000 = {v}','RMB cents to ten thousand, then to 100000; versus direct post-change')
 early=[x for x in exports if x['early']]
 assert len(early)==90 and all(x['cutoff']=='2025-01-15' and x['firstday']=='2025-04-03' for x in early)
 add('early_date','(20250115 : Nat) < 20250403','Moutai 90 rows')
 x,=[x for x in exports if x['dateMismatch']]
 assert x['cell']=='I8' and x['ann']=='2023-03-31' and x['earliestMatch']=='2024-04-03'
 add('vintage_date','(20230331 : Nat) < 20240403','Q4 annual announcement vs first matching annual within corpus')
 spec=dict(items=items,pin=pin,hashes={str(p):sha(p) for p in list(R.glob('*.json')) if p.name not in ['freeze.json','final.json'] and p.name in ['history.json','reports.json','books.json','export.json','review.json','statement.json','overview.json']})
 if (R/'freeze.json').exists():assert spec==read(R/'freeze.json')
 else:save(R/'freeze.json',spec);(R/'freeze.json').chmod(0o400)
 return '\n'.join(['import Init','namespace Vintage']+['-- '+x['source']+'\ntheorem '+x['name']+' : '+x['claim']+' := by decide +kernel\n#print axioms '+x['name'] for x in items]+['end Vintage',''])

def verify():
 text=emit();p=Path('Vintage.lean');p.write_text(text)
 sys.path.insert(0,str(BASE.parents[1]))
 from research_pipeline.ontology_host import remote
 from research_pipeline.verification_helpers import ALLOWED_AXIOMS
 remote(['artifacts/fle-vintage/Vintage.lean','artifacts/fle-vintage/run_lean.py'],'python -m artifacts.fle-vintage.run_lean')
 cfg=Path.home()/'.config/finlean';prof=read(cfg/'config.json')
 ssh=['ssh','-oBatchMode=yes','-oConnectTimeout=12']
 if prof.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
 log=subprocess.check_output([*ssh,prof['alias'],'cd '+prof['project']+' && cat artifacts/fle-vintage/Vintage.log'],text=True,timeout=45)
 assert log.startswith('sha256 '+sha(p)) and log.endswith('exit 0\n')
 checks=re.findall(r"'Vintage\.(\w+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])",log)
 assert [n for n,v in checks]==[x['name'] for x in read(R/'freeze.json')['items']] and all(not v or set(v.split(', '))<=ALLOWED_AXIOMS for n,v in checks)
 Path('Vintage.log').write_text(log)
 save('verified.json',dict(host='Claude Code',source=sha(R/'freeze.json'),lean=sha(p),log=sha(Path('Vintage.log')),theorems=[n for n,v in checks]))
 print('checked',len(checks))

if __name__=='__main__':verify()
