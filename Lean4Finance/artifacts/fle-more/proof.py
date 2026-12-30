from audit import *
BASE=Path.cwd()
def statements():
 a=read(R/'core.json');m=a['moutai'];u=a['meta']
 out=[]
 def add(k,expr,ref):out.append(dict(name=k,prop=expr,source=ref))
 def scale(x,b=100):
    p=DD(x)*b;assert int(p)==p;return int(p)
 # units are hundredths of a tonne; allow 0.1 ten-thousand tonnes resolution and also truncation
 x=scale(m['books'][0][1],1000000);v=scale(m['tons'])
 add('output_gap',f'({v} : Int) - {x} = 447225 ∧ ({x} : Int) + 50000 < {v} ∧ ({x} : Int) + 100000 < {v}','Both industry tables B9 vs 2021 production p14, 0.01 t')
 def within(display,actual):
    return f'(({display} : Int) - 5000000 ≤ {actual} ∧ ({actual} : Int) ≤ {display} + 5000000)'
 o,p=map(scale,m['before']);r,s=map(scale,m['after']);l,h=map(scale,m['reported'])
 add('change_both',f'({o} : Int) - {r} = 2463775600 ∧ ({p} : Int) - {s} = 2463775600','2023 report p5, FY2021 both rows in cents')
 add('mixed_fit',within(l,o)+' ∧ '+within(h,s),'D30 pre, D32 post, within 0.05 million RMB')
 add('no_single_version',f'¬ (({within(l,o)} ∧ {within(h,p)}) ∨ ({within(l,r)} ∧ {within(h,s)}))','D30 / D32 neither FY2021 pair consistent at display precision')
 add('consistent_difference',f'({o} : Int) - {p} = ({r} : Int) - {s} ∧ ({o} : Int) - {p} = -12095827808','FY2021 reported minus recurring; cents')
 add('derived_gap',f'({l} : Int) - {h} - ({o} - {p}) = 2455827808 ∧ ({l} : Int) - {h} - 10000000 > ({r} - {s})','D30-D32 outside both versions even after two rounding allowances')
 for line in u['checks']:
    source='Snapshot L'+str(line['line'])
    b=line['base'];y=DD(line['amount']);r=DD(line['pct'])
    U=scale(y,1000000000);du=scale(D(5).scaleb(y.as_tuple().exponent-1),1000000000)
    G=scale(r,1000);dg=scale(D(5).scaleb(r.as_tuple().exponent-1),1000)
    low=f'({b*1000000-500000} : Int) * {100000+G-dg}'
    high=f'({b*1000000+500000} : Int) * {100000+G+dg}'
    if line['compatible']:
        prop=f'{low} ≤ {U+du} * 100000 ∧ {high} ≥ {U-du} * 100000'
    else:
        prop=f'{low} > {U+du} * 100000 ∧ {low} - {U+du} * 100000 = 63839250 * 100000'
    add('growth_'+str(line['line']),prop,source+' nearest-display intervals in USD')
    if line['line']==101:
        add('whole_pct_compatible',f'({b*1000000} : Int) * 1235 < {U} * 1000 ∧ ({b*1000000} : Int) * 1245 > {U} * 1000',source+' alternative integer-percent precision')
 rows=u['history']
 add('above_midpoints',' ∧ '.join(f"({r['rev']} : Int) * 2 > {r['lo']} + {r['hi']}" for r in rows),'Meta 2024Q1 to 2026Q2, USD millions')
 terms=' + '.join(f"(({2*r['rev']-r['lo']-r['hi']} / {r['lo']+r['hi']} : Rat) * 10)" for r in rows)
 add('mean_premium',f'(365/100 : Rat) < {terms} ∧ {terms} < (375/100 : Rat)','Mean of percentage beats vs prior guidance midpoint')
 add('income_basis','(15440 : Int) > 2709 ∧ (18640 : Int) * 825 < 15440 * 1000 ∧ (15440 : Int) * 1000 < 18640 * 835','P01 adjusted basis vs GAAP 2025 Q3')
 for i,row in enumerate(a['sam']):
    x=scale(row['amount'],10);z=row['reportedShare']
    add('brand_'+str(i+1),f'({2*z-1} : Int) * 35886 < {x} * 200 ∧ ({x} : Int) * 200 < {2*z+1} * 35886','Samsonite 2024 HKEX p87 / public filing overview')
 add('core_brands','(18666 : Int) + 8602 + 5973 = 33241 ∧ (185 : Int) * 35886 < 33241 * 200 ∧ (33241 : Int) * 200 < 187 * 35886','Three brand sales at published precision')
 return out
def lock():
 paths=[R/n for n in ('core.json','arithmetic.json','retrieval.json','peers.json','issuer.json','reports.json','div.json','intro.json')]+[Path(q) for q in ('core.py','proof.py','audit.py')]
 d=dict(items=statements(),sources={str(k):sha(k) for k in paths},pin=pin)
 p=R/'locked.json'
 if p.exists():assert read(p)==d
 else:save(p,d);p.chmod(0o400)
 print('locked',len(d['items']),sha(p))
def emit():
 lock();out=['import Init','namespace Findings','set_option maxRecDepth 4096','set_option maxHeartbeats 1600000']
 for x in read(R/'locked.json')['items']:
    out+=['-- '+x['source'],'theorem '+x['name']+' : '+x['prop']+' := by decide +kernel','#print axioms '+x['name']]
 return '\n'.join(out+['end Findings',''])

def verify():
 text=emit();p=Path('Findings.lean');p.write_text(text)
 sys.path.insert(0,str(BASE.parents[1]))
 from research_pipeline.ontology_host import remote
 from research_pipeline.verification_helpers import ALLOWED_AXIOMS
 remote(['artifacts/fle-more/Findings.lean','artifacts/fle-more/run_lean.py'],'python -m artifacts.fle-more.run_lean')
 cfg=Path.home()/'.config/finlean';prof=read(cfg/'config.json')
 ssh=['ssh','-oBatchMode=yes','-oConnectTimeout=12']
 if prof.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
 log=subprocess.check_output([*ssh,prof['alias'],'cd '+prof['project']+' && cat artifacts/fle-more/Findings.log'],text=True,timeout=45)
 assert log.startswith('sha256 '+sha(p)) and log.endswith('exit 0\n')
 checks=re.findall(r"'Findings\.(\w+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])",log)
 assert [n for n,v in checks]==[x['name'] for x in read(R/'locked.json')['items']] and all(not v or set(v.split(', '))<=ALLOWED_AXIOMS for n,v in checks)
 Path('Findings.log').write_text(log)
 save('verified.json',dict(host='Claude Code',source=sha(R/'locked.json'),lean=sha(p),log=sha(Path('Findings.log')),theorems=[n for n,v in checks]))
 print('checked',len(checks))

