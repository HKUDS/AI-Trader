from scan import *
from core import dec
from fractions import Fraction as F
def run():
 import bisect
 bydate={p.name[-18:-8]:p for p in load()}
 t=book('600519*利润表*20260930').active
 seen=[];allrows=[];years={};last={}
 for c in range(2,24):
    dt=t.cell(9,c).value; p=bydate[dt];a=p.read_text()
    year=int(t.cell(3,c).value[:4]);quarter=int(t.cell(3,c).value[5:7])//3
    assert p.name.find('_'+str(year)+'年')>=0
    nums=sorted(set(dec(x) for x in re.findall(r'\d{1,3}(?:,\d{3})+\.\d\d',a)))
    for r in range(4,9):
        y=t.cell(r,c);v=DD(y.value)*1000000
        gross=v-last.get((year,r),0)
        last[year,r]=v
        near=min(nums,key=lambda j:abs(v-j))
        seen.append(dict(metric=t.cell(r,1).value,date=dt,cell=y.coordinate,implied=gross,display=v,nearest=near,diff=v-near))
    if quarter==4:
        qtxt=a.split('年分季度主要财务数据')[1]
        values=list(map(dec,re.findall(r'(?<![\d,])\d{1,3}(?:,\d{3})+\.\d\d',qtxt)[:8]))
        assert len(values)==8
        for r in [5,8]:
            for j in range(4):
                dat=seen[-20+5*j+r-4];raw=values[j+4*(r==8)]
                allrows.append(dict(year=year,q=j+1,cell=dat['cell'],name=dat['metric'],official=raw,export=dat['implied'],delta=dat['implied']-raw,limit=100000 if j else 50000))
    years[dt]=p.name
 print('quarter cumulative flags',[(x['cell'],x['metric'],x['date'],str(x['diff'])) for x in seen if abs(x['diff'])>50000])
 print('quarter standalone flags',[x for x in allrows if abs(x['delta'])>x['limit']])
 saved=[]
 for r in list(book('600519_贵州茅台_财务*20260930')['产销量与基酒'].values)[6:]:
    p=next(x for x in load() if '_'+str(r[0])+'年年度报告' in x.name)
    a=re.sub(r'\s+','',p.read_text())
    for i,x in enumerate(r[1:]):
        if f'{x:,.2f}' not in a and f'{x:.2f}' not in a:saved.append([r[0],i+2,x])
 print('mt production miss',saved)
 save(R/'pass1.json',dict(filings=years,seen=seen,quarters=allrows,productionMiss=saved))
def fund():
 s=Path('../fle-data/source')
 def rows(k):
    p=next(s.glob(k));assert sha(p)==read('../fle-data/sources.json')[str(p.relative_to(s))]
    return list(csv.DictReader(v for v in p.read_text(encoding='utf-8-sig').splitlines() if not v.startswith('#')))
 out=[];issues=[]
 for h in rows('03*/*.csv'):
    name=h['标的'];b=rows('05_日线*/'+name+'*.csv');d=next(i for i in b if i['date']=='2024-07-12')
    ff=DD(h['流通市值亿元_0712'])*10**8
    share=ff/DD(d['close']);turn=DD(d['vol'])/share*100
    out.append([name,str(turn),d['turnover_pct'],abs(turn-DD(d['turnover_pct']))<D('0.0051')])
    for k in ['近一月日均成交亿元_0712']:
        if k not in h:k=next(j for j in h if '日均' in j)
        a=[DD(x['amt']) for x in b if '2024-06-12'<=x['date']<='2024-07-12']
        if abs(sum(a)/len(a)-DD(h[k])*10**8)>500000:issues.append((name,k))
 print('fund date checks',issues,'turnover', [r for r in out if not r[-1]])
 save(R/'fund.json',out)
run();fund()

