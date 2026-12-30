from scan import *
from core import dec
BASE=Path.cwd()
def cents(x):
 v=DD(x)*100;assert v==int(v);return int(v)
def emit():
 a=read(R/'pass1.json');items=[]
 def add(name,prop,ref):items.append(dict(name=name,prop=prop,ref=ref))
 q=book('600519*利润表*20260930').active
 assert q['I9'].value=='2023-03-31' and q['H9'].value=='2022-10-17' and q['A8'].value=='归母净利润'
 x,y=[cents(DD(q[c].value)*10**6) for c in ['I8','H8']]
 annual=next(p for p in load() if '2022年年度报告' in p.name).read_text()
 later=next(p for p in load() if '2023年年度报告' in p.name).read_text()
 q3=next(p for p in load() if '2022年第三季度' in p.name).read_text()
 t=[cents(r['official']) for r in a['quarters'] if r['year']==2022 and r['name']=='归母净利润']
 first3=sum(t[:3]);fy=sum(t)
 assert f'{first3/100:,.2f}' in q3 and f'{fy/100:,.2f}' in annual
 m=re.search(r'([\d,]+\.\d\d)\s+62,716,443,738.27\s+19.16',later)
 adj=cents(dec(m[1]));assert '调整后 调整前' in later
 add('reported_reconciles',f'({first3} : Int) + {t[3]} = {fy}','Q3 statement and FY2022 in cents')
 add('annual_revised_only',f'({x} : Int) - 5000000 > {fy} ∧ ({x} : Int) - 5000000 ≤ {adj} ∧ ({x} : Int) + 5000000 ≥ {adj}','I8 compared with original and revised columns, nearest 0.1 million')
 add('q4_gap',f'({x} : Int) - {y} - {t[3]} = 107184527 ∧ ({x} : Int) - {y} - 10000000 > {t[3]}','I8 minus H8 against originally disclosed fourth quarter')
 add('bridge',f'({adj} : Int) - {fy} = 102413185 ∧ ({x} : Int) - {y} - {t[3]} - ({adj} - {fy}) = 4771342 ∧ (4771342 : Int) < 10000000','increment and residual, no assumption of Q4 allocation')
 for y0 in range(2021,2026):
    checks=[]
    for r in a['quarters']:
        if r['year']!=y0 or (r['cell']=='I8'):continue
        i,o,h=[cents(r[k]) for k in ['export','official','limit']]
        checks.append(f'(({i} : Int) - {h} ≤ {o} ∧ ({i} : Int) + {h} ≥ {o})')
    add('other_'+str(y0),' ∧ '.join(checks),'Other quarter checks, revenue and attributable net profit')
 p=next(Path('../fle-more/results').glob('泸州*2023年年*txt'))
 raw=p.read_text();rows=[s for s in raw.splitlines() if '其他收入 156,022,528.68' in s]
 assert len(rows)==3 and '0.51%' in rows[-1] and '0.52%' in rows[0]
 v=cents(dec(rows[0].split()[1]));amt=cents(dec(re.search(r'营业收入合计\s+([\d,]+\.\d+)',raw)[1]))
 assert '94.79%' in raw and '4.70%' in raw
 add('direct_ratio',f'({amt} : Int) * 515 < {v} * 100000 ∧ ({v} : Int) * 100000 < {amt} * 525','Luzhou row: 0.515% to 0.525%')
 add('residual_ratio','(10000 : Int) - 9479 - 470 = 51 ∧ (9479 : Int) + 470 + 52 = 10001','Percentage-point residual')
 lrevs=[cents(dec(re.search(rx,raw)[1])) for rx in [r'其中：营业成本\s+([\d,]+\.\d\d)',r'中高档酒类 26,841,342,073.14\s+([\d,]+\.\d\d)(?!%)',r'其他酒类 3,235,936,786.44\s+([\d,]+\.\d\d)(?!%)']]
 ct,c1,c2=lrevs;assert all(v>10**10 for v in lrevs)
 assert book('白酒可比公司*')['泸州老窖_分产品']['D12'].value==52.6
 add('implied_cost',f'(5255000000 : Int) ≤ {ct} - {c1} - {c2} ∧ ({ct} : Int) - {c1} - {c2} ≤ 5265000000','Residual operating cost, product categories')
 print('frozen facts',fy,adj,first3,t[3],ct-c1-c2,100*v/amt)
 refs=[blob(next((MA/'source').glob('600519*利润表*20260930.xlsx'))),blob(next((MA/'source').glob('白酒可比公司*.xlsx')))]
 for y0 in (2022,2023):refs.append(blob(next((MA/'source').glob('*_'+str(y0)+'年年度报告*.pdf'))))
 refs.extend([d for d in read(R/'quarters.json')+read('../fle-more/results/reports.json') if '600519_贵州茅台_2022年第三' in d['key'] or '泸州老窖_2023年年' in d['key']])
 freeze=dict(items=items,refs=refs,hashes={str(p):sha(p) for p in [R/'pass1.json',R/'fund.json',R/'parts.json',Path('phase1.py'),Path('parts.py'),Path('checks.py')]})
 if (R/'revised.json').exists():assert read(R/'revised.json')==freeze
 else:save(R/'revised.json',freeze);(R/'revised.json').chmod(0o400)
 return '\n'.join(['import Init','namespace Recheck']+['-- '+t['ref']+'\ntheorem '+t['name']+' : '+t['prop']+' := by decide +kernel\n#print axioms '+t['name'] for t in items]+['end Recheck',''])

def verify():
 text=emit();p=Path('Recheck.lean');p.write_text(text)
 sys.path.insert(0,str(BASE.parents[1]))
 from research_pipeline.ontology_host import remote
 from research_pipeline.verification_helpers import ALLOWED_AXIOMS
 remote(['artifacts/fle-cross/Recheck.lean','artifacts/fle-cross/run_lean.py'],'python -m artifacts.fle-cross.run_lean')
 cfg=Path.home()/'.config/finlean';prof=read(cfg/'config.json')
 ssh=['ssh','-oBatchMode=yes','-oConnectTimeout=12']
 if prof.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
 log=subprocess.check_output([*ssh,prof['alias'],'cd '+prof['project']+' && cat artifacts/fle-cross/Recheck.log'],text=True,timeout=45)
 assert log.startswith('sha256 '+sha(p)) and log.endswith('exit 0\n')
 checks=re.findall(r"'Recheck\.(\w+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])",log)
 assert [n for n,v in checks]==[x['name'] for x in read(R/'revised.json')['items']] and all(not v or set(v.split(', '))<=ALLOWED_AXIOMS for n,v in checks)
 Path('Recheck.log').write_text(log)
 save('verified.json',dict(host='Claude Code',source=sha(R/'revised.json'),lean=sha(p),log=sha(Path('Recheck.log')),theorems=[n for n,v in checks]))
 print('checked',len(checks))

if __name__=='__main__':verify()
