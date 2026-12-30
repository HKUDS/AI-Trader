"""P0.1. Bind the frozen English report, classify conversions, and keep ambiguity explicit."""
from dataclasses import dataclass,asdict,replace
from fractions import Fraction as F
from decimal import Decimal,ROUND_HALF_UP,ROUND_DOWN
from .november_global import generate,need
from .verify_november_attribution import current
from .store import Store

@dataclass(frozen=True)
class Observation:
    key:str
    metric:str
    period:str
    unit:str
    source:list
    value:str|None
    role:str
    basis:str
    issuer:str='NVDA'
    vintage:str='DBS-20261118-snapshot'
    currency:str='USD'
    precision:str='printed'
    def compatible(self,other):
        return all(getattr(self,k)==getattr(other,k) for k in
                   ['metric','issuer','period','unit','currency','role','basis','vintage','precision'])
    def delta(self,other):
        if not self.compatible(other) or self.value is None or other.value is None or self.precision!='printed':
            raise ValueError('Explicit bridge required')
        return F(self.value)-F(other.value)

def rounded(n,policy):
    a=F(n);v=Decimal(a.numerator)/Decimal(a.denominator)
    if policy=='double':v=v.quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
    return F(v.quantize(Decimal('0.1'),rounding=ROUND_DOWN if policy=='truncate' else ROUND_HALF_UP))

def policy(s):
    d=generate(s);prior=current(s)
    obs={}
    for r in d['rows']:
        i=r['row'];head=r['head']
        unit=('USDm' if i in [0,2,4,6,8,10] else 'days' if i>=30 else
              'multiple' if '(x)' in r['label'] else 'percent')
        for j,value in enumerate(r['values']):
            k='t'+str(head+1+j)
            role='historical' if j<3 else 'forecast'
            basis='undisclosed/'+r['label']
            if i==12 or i==4 or i==5:basis='SBC unknown/'+r['label']
            if i in (8,9):basis='principal payments unknown/'+r['label']
            obs[k]=Observation(k,r['label'],f'FY Jan {2024+j}',unit,[head,head+j+1,(80 if head<188 else 190 if head<226 else 228)+j+1],value,role,basis,
                currency='USD' if unit=='USDm' else 'n/a',precision='nm' if value is None else 'printed')
    for key,metric,period,unit,blocks,val,role,basis,precision in [
      ('quote','Price','2026-11-20','USD/share',[21,22,57],'125.53','snapshot','close','printed'),
      ('pe','P/E','CY 2027','multiple',[64],'13','explicit','target policy','printed'),
      ('fw','P/E','forward unknown','multiple',[47,48],'8.19','snapshot','market','printed'),
      ('yield','Yield','unknown','percent',[42,43],'0.03','snapshot','unmatched','printed'),
      ('industry','Backlog','undated','USDtrn',[58],'2.5','reported','industry only','printed'),
      ('guide','Growth','FY Jan 2028','percent',[50,53],'75','guidance','management','approximate'),
      ('quarter','Sales','Q4 FY27','USDbn',[50],'130','guidance','management','printed'),
      ('ramp','Rubin shipments','first production quarter','USDbn',[31,34],'20','reported','component','nearly'),
      ('gm','Gross margin','FY Jan 2028','percent',[66,67],'72–73','forecast','expected','range'),
      ('gmQ','Gross margin','Q4 FY27','percent',[66,67],'71–72','forecast','expected','range'),
      ('large','Total return','12 months','percent',[324,328],'10','strict lower bound','large','printed'),
      ('small','Total return','12 months','percent',[324,328],'15','strict lower bound','small','printed'),
      ('tp','Price','12 months','USD/share',[28,64],'200','goal','published','printed')]:
        obs[key]=Observation(key,metric,period,unit,blocks,val,role,basis,'cloud industry' if key=='industry' else 'NVDA',
             currency='n/a' if unit in ['percent','multiple'] else 'USD',precision=precision)
    decisions=[]
    for x in prior['payload']['checks']:
        k=x['key'];p=F(x['inputs'][2])
        alternatives=[m for m in ('double','truncate') if rounded(x['derived'],m)==p]
        if k=='yoyCAPEX2025':alternatives+=['oldBase']
        if k in ('rateEBITDA2026','yoyEBITDA2026'):alternatives+=['SBC']
        decisions.append(dict(id=k,title=x['title'],printed=str(p),computed=x['derived'],alternatives=alternatives,
            scope='earnings' if 'NetProfit' in k else 'diagnostic'))
    need(len(obs)==178 and sum(x.value is None for x in obs.values())==1,'semantic coverage')
    # Diagnostic readings of the 16 rows only. A match explains a printed
    # value conditionally, never overwrites it or licenses an upstream rule.
    flags=[]
    for title,modes in [('同一口径与一次舍入',[]),('旧版 CAPEX 基数',['oldBase']),
        ('仅 FY26 计回股权激励',['SBC']),('FY25 与 FY26 都计回股权激励',['both']),
        ('16 项统一两次舍入',['double']),('16 项统一截断',['truncate']),
        ('逐行候选解释的并集',['oldBase','SBC','double','truncate'])]:
        matches=[]
        for x in decisions:
            val=F(x['computed']);target=F(x['printed']);k=x['id']
            if 'oldBase' in modes and k=='yoyCAPEX2025':val=(F(3236,1068)-1)*100
            if 'SBC' in modes or 'both' in modes:
                new=140142-6386;older=88652-(4737 if 'both' in modes else 0)
                if k=='rateEBITDA2026':val=100*F(new,215938)
                if k=='yoyEBITDA2026':val=100*(F(new,older)-1)
                if k=='yoyEBITDA2027':val=100*(F(281840,new)-1)
            options=['single'] if not modes or len(modes)>1 else modes
            if len(modes)>1:options+=modes
            if any(rounded(val,opt)==target for opt in options):matches.append(k)
        flags.append(dict(label=title,matched=matches))
    return d,dict(readings=flags,metrics={k:asdict(v) for k,v in obs.items()},diagnostics=decisions,
                  header='2026-11-18',priceDate='2026-11-20',backtest=False)

def rejection_file():
    cases=['.nvda, .fyJan 2027, .gaap, .scenario, 20261120',
           '.nvda, .forward, .gaap, .scenario, 20261120',
           '.nvda, .cy 2027, .gaap, .historical, 20261120',
           '.cloudIndustry, .cy 2027, .gaap, .scenario, 20261120']
    base='.nvda, .cy 2027, .gaap, .scenario, 20261120'
    def typ(scope,k='.eps',u='.usdPerShare'):return f'Metric ⟨{scope}⟩ {k} {u}'
    tests=[f'example (x : {typ(t)}) : ℚ := (price13 x).value' for t in cases]
    tests += [f'example (x : {typ(base,k,u)}) : ℚ := (price13 x).value'
              for k,u in [('.eps','.usdMillion'),('.profit','.usdPerShare')]]
    for b1,b2 in [('.gaap','.nonGaapOut'),('.nonGaapIn','.nonGaapOut'),('20261120','20261118')]:
        tests.append(f'example (x : {typ(base.replace(".gaap",b1) if b1.startswith(".") else base)}) (y : {typ(base.replace(b1,b2) if not b1.startswith(".") else base.replace(".gaap",b2))}) : ℚ := compareLike x y')
    tests.append('example (x y : Metric ⟨'+base+'⟩ .rate .pct) : Metric ⟨'+base+'⟩ .rate .pct := rateGap x y')
    return 'import ResearchCore.MetricPolicy\nopen ResearchCore.MetricPolicy\n'+'\n'.join(tests)+'\n'

if __name__=='__main__':
    s=Store()
    try:
        d,r=policy(s);print(len(r['metrics']),[(x['id'],x['alternatives']) for x in r['diagnostics'] if x['alternatives']])
    finally:s.close()
