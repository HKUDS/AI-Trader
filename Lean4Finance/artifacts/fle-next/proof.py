from audit import *
from fractions import Fraction as F
import csv
def money(x):
 f=F(str(x))*100;assert f.denominator==1;return f.numerator
def cash():
 src=read(R/'sources.json')['fund']
 p=next((FUN/'source').glob('05_第二轮*/持仓表_20240816.csv'))
 raw=p.read_text().splitlines()
 rows=list(csv.DictReader([x for x in raw if not x.startswith('#')]))
 assert len(rows)==15
 lower=[];upper=[];stock=F(0)
 for x in rows:
    position=F(x['持股数'])*F(x['收盘价_0816']);stock+=position
    weight=F(x['占净值'])
    lower.append((position/(weight+F(1,20000)),x['标的']))
    upper.append((position/(weight-F(1,20000)),x['标的']))
 lo,which=max(lower);hi=min(min(upper)[0],F(1296500000))
 assert stock==F(src['market']) and which=='中国电信' and abs(lo-F(src['navFloor']))<F(1,10**15)
 assert '0.08%' in next((FUN/'source').glob('08_*/*.md')).read_text()
 fee=F('0.0008');gross=F(read(FUN/'liquidity.json')['salesTotal'])
 base=F(400000000)-650000000+F(src['fii'])
 l=max((lo-stock-base)/(1-fee),gross-500000,F(345000)/fee,(F(184500000)-base)/(1-fee))
 h=min((hi-stock-base)/(1-fee),gross+500000,F(355000)/fee,(F(185500000)-base)/(1-fee))
 assert gross<l<h
 print('Feasible sales interval strict',float(l),float(h))
 return dict(binding=which,stock=str(stock),navLower=str(lo),navUpper=str(hi),base=str(base),salesLower=str(l),salesUpper=str(h),approx=[float(l),float(h)],assumption='Opening cash and redemptions at displayed centers. Only FII added after opening. 0.08% fee. No other cash flows. Aggregate rounding bounds only. No daily execution claim.')
def build():
 c=cash()
 save(R/'cash.json',c)
 dataset=read(R/'meta.json')
 w=dataset['witness'];items=[];lines=['import Init','namespace Shared','set_option maxRecDepth 4096','set_option maxHeartbeats 1600000','structure Series where']
 for k in w:lines.append('  s'+k+' : Int')
 lines.append('def witness : Series where')
 for k,z in w.items():lines.append('  s'+k+' := '+str(z))
 lines+=['abbrev fits (actual displayed : Int) : Prop := displayed - 500000 < actual ∧ actual < displayed + 500000']
 parts=[]
 for period in sorted({s[:6] for s in w}):
    rows=[r for r in dataset['bounds'] if r['id'].startswith(period)]
    name='valid_'+period
    eq=['m.s'+period+'QN = m.s'+period+'QP - m.s'+period+'QT']
    for r in rows:
        eq.append('fits ('+' + '.join('m.s'+s for s in r['keys'])+') ('+str(r['usd'])+')')
    lines+=['-- USD, strict half-million interval. '+', '.join(r['id'] for r in rows),'abbrev '+name+' (m : Series) : Prop :=\n  '+' ∧\n  '.join(eq)]
    items.append(dict(name='check_'+period,claim=name+' witness',source=[r['id'] for r in rows]))
    parts.append(name)
 items.append(dict(name='simultaneous',claim='∃ m : Series, '+' ∧ '.join(i+' m' for i in parts),source=['holdout.json'],joint=True))
 src=read(R/'sources.json');q=read(R/'quarter.json');revs=src['wuliangye']
 for i in range(0,len(revs['ledger']),10):
    rows=revs['ledger'][i:i+10]
    eq=[]
    for r in rows:
        a,b,d=map(money,r['values'])
        eq.append(f'({a} : Int) + ({b}) = {d}')
    items.append(dict(name='revisions_'+str(i//10+1),claim=' ∧ '.join(eq),source=['w_exchange p'+str(x['page'])+' l'+str(x['line']) for x in rows]))
 for f,x in revs['quarterly'].items():
    old,change,rev=[money(s) for s in x['quarters'][1]['cumulative']]
    values=[money(s['new']) for s in x['quarters']]+[money(x['q4'])]
    orig=money(revs['versions'][0][f]['value']);updated=money(revs['versions'][1][f]['value'])
    assert orig==old and updated==rev
    items.append(dict(name='annual_'+f,claim=f'({orig} : Int) + ({change}) = {updated} ∧ ({values[0]} : Int) + {values[1]} = {updated} ∧ ('+' + '.join(map(str,values))+' : Int) = '+str(money(x['annual'])),source=['w_old','w_new','w_exchange','w_annual']))
 old,new=map(money,q['actual']['N']);change=old-new
 items.append(dict(name='q3_standalone',claim=f'({old} : Int) - {new} = {change} ∧ (16500000000 : Int) < {change} ∧ ({change} : Int) < 17500000000',source=['q3_original p1','q3_revised p1']))
 qs=revs['quarterly']['N']['quarters']
 a,b=[-money(x['change']) for x in qs[:2]];t=-money(qs[2]['cumulative'][1])
 def roundt(n):return f'(({n} + 500000000 : Nat) / 1000000000)'
 items.append(dict(name='q3_residual',claim=f'{roundt(t)} - {roundt(a)} - {roundt(b)} = 18 ∧ {roundt(change)} = 17',source=['w_exchange','expert.htm']))
 buy=src['moutai']['buybacks'][0];shares=int(D(src['moutai']['shares']))
 items.append(dict(name='capital',claim=f"({buy['start']} : Int) - {buy['cancel']} = {buy['end']} ∧ ({shares} : Int) - {buy['start']} < 50000 ∧ ({shares} : Int) - {buy['end']} > 50000",source=['mt_2025 p3','mt25 p47','legacy B29']))
 def rat(x):
    n=F(x);return f'({n.numerator} / {n.denominator} : Rat)'
 l,h=rat(c['salesLower']),rat(c['salesUpper'])
 nav=rat(c['base'])+' + '+rat(c['stock'])
 items.append(dict(name='cash_interval',claim=f'(433000000 : Rat) < {l} ∧ {l} < {h} ∧ {h} ≤ 433500000 ∧ {nav} + {l} * (1 - 8/10000) = '+rat(c['navLower'])+' ∧ '+nav+' + '+h+' * (1 - 8/10000) ≤ '+rat(c['navUpper']),source=['cash.json','fii p1','fiber p1']))
 sources={str(p):sha(p) for p in [R/'sources.json',R/'quarter.json',R/'cash.json',R/'holdout.json',R/'meta.json',R/'registered.json',R/'external.json',R/'early.json',A/'blind.json',Path('protocol.json'),Path('proof.py'),Path('sourcecheck.py'),Path('meta.py')]}
 lock=dict(prelude=lines,items=items,sources=sources)
 seal(R/'freeze.json',lock)
 print('frozen',len(items),sha(R/'freeze.json'))
def emit():
 lock=read(R/'freeze.json')
 for p,h in lock['sources'].items():assert sha(p)==h,p
 code=list(lock['prelude']);checks=[]
 for x in lock['items']:
    tac='by decide +kernel'
    if x.get('joint'):tac='⟨witness, '+', '.join(checks)+'⟩'
    code+=['-- '+', '.join(x['source']),'theorem '+x['name']+' : '+x['claim']+' := '+tac,'#print axioms '+x['name']]
    checks.append(x['name'])
 code+=['end Shared','']
 return '\n'.join(code)
def verify():
 text=emit();p=Path('Shared.lean');p.write_text(text)
 sys.path.insert(0,str(BASE.parents[1]))
 from research_pipeline.ontology_host import remote
 from research_pipeline.verification_helpers import ALLOWED_AXIOMS
 remote(['artifacts/fle-next/Shared.lean','artifacts/fle-next/run_lean.py'],'python -m artifacts.fle-next.run_lean')
 cfg=Path.home()/'.config/finlean';prof=read(cfg/'config.json')
 ssh=['ssh','-oBatchMode=yes','-oConnectTimeout=12']
 if prof.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
 log=subprocess.check_output([*ssh,prof['alias'],'cd '+prof['project']+' && cat artifacts/fle-next/Shared.log'],text=True,timeout=45)
 assert log.startswith('sha256 '+sha(p)) and log.endswith('exit 0\n')
 checks=re.findall(r"'Shared\.(\w+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])",log)
 assert [n for n,v in checks]==[x['name'] for x in read(R/'freeze.json')['items']] and all(not v or set(v.split(', '))<=ALLOWED_AXIOMS for n,v in checks)
 Path('Shared.log').write_text(log)
 save('verified.json',dict(host='Claude Code',source=sha(R/'freeze.json'),lean=sha(p),log=sha('Shared.log'),theorems=[n for n,v in checks]))
 print('checked',len(checks))

