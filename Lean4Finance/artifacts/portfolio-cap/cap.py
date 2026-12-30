from pathlib import Path
import sys,csv,json,hashlib,math,itertools
from fractions import Fraction as F
sys.path.insert(0,str(Path('../fleLogs/solver').resolve()))
import z3 as z
root=Path('../fle-data/source')
for k,h in json.load(open('../fle-data/sources.json')).items():assert hashlib.sha256((root/k).read_bytes()).hexdigest()==h
def lines(pattern):return next(root.glob(pattern)).read_text(encoding='utf-8-sig').splitlines()
def read(pattern):return list(csv.DictReader(x for x in lines(pattern) if x and not x.startswith('#')))
orig={r['标的']:r for r in read('03*/*.csv')}
end={r['标的']:r for r in read('05_第二*/持*.csv')}
doc=lines('05_第二*/7月*.md')
log={r[0]:r for l in doc if l.startswith('| ') and '07/' in l for r in [[x.strip() for x in l.split('|')[1:-1]]]}
DZ='大族数控';CAM='寒武纪';K=60000000*100;T=433000000*100;half=500000*100
assert len(log)==7 and '0.6 亿元' in doc[6] and '4.33 亿元' in doc[23]
dates={};bars={};qty={};gross={};endqty={};hold={}
for s,r in log.items():
 a,b=['2024-'+x.replace('/','-') for x in r[3].split('–')]
 bars[s]={x['date']:x for x in read('05_日线*/'+s+'*.csv') if a<=x['date']<=b}
 dates[s]=list(bars[s]);assert dates[s][0]==a and dates[s][-1]==b
 gross[s]=int(F(r[4])*10**10)
 endqty[s]=int(end.get(s,{}).get('持股数',0))
 hold[s]=2*endqty[s] if s==CAM else round(F(r[2])*10**8/F(orig[s]['收盘价_0712']))
 qty[s]=hold[s]-endqty[s]
 assert abs(hold[s]*F(orig[s]['收盘价_0712'])-F(r[2])*10**8)<500000
ds=dates[DZ]
def cap(s,d):return int(F(bars[s][d]['amt'])*10)
def price(s,d,k):return int(F(bars[s][d][k])*100)
overlap=sorted(set(d for s in log if s!=DZ for d in dates[s]))
gap=sum(cap(DZ,d) for d in ds)-gross[DZ]
print('overlap',overlap,'first 8 cap',sum(cap(DZ,d) for d in overlap)/100,'late cap',sum(cap(DZ,d) for d in ds if d not in overlap)/100,'gap',gap/100,flush=True)
def solve(days,slack=False):
 model=z.Solver();model.set(timeout=7000)
 amounts={};shares={}
 for s in log:
    a={};q={}
    for j,d in enumerate(dates[s]):
        x=z.Real(s+d+'cash');y=z.Real(s+d+'qty')
        a[d]=x;q[d]=y
        model.add(y>=100,x>=(10000000 if s==DZ else 100000000),x<=cap(s,d)-(10000 if s!=DZ else 0))
        model.add(x>=price(s,d,'low')*y+(40000 if s==CAM else 330000),x<=price(s,d,'high')*y-(40000 if s==CAM else 330000))
        if s==CAM:model.add(x>=price(s,d,'low')*hold[s]/10,x<=price(s,d,'high')*hold[s]/10,y==round(hold[s]*(j+1)/10)-round(hold[s]*j/10))
        if s==DZ:
            if slack:model.add(x==reference[s][d][0])
            elif d in days:model.add(x==cap(s,d)-gap/len(days))
            else:model.add(x==cap(s,d))
    model.add(sum(q.values())==qty[s])
    model.add(absZ(sum(a.values())-gross[s])<half-10000)
    model.add(sum(a.values())==gross[s]+(0 if s in (DZ,CAM) else 20000000))
    amounts[s]=a;shares[s]=q
 model.add(sum(sum(a.values()) for a in amounts.values())==T)
 for d in ds:
    total=sum(a.get(d,0) for a in amounts.values())
    model.add(total==K if d in days else total<=K-(200000000 if slack else 50000000))
 res=model.check()
 if res==z.unknown:raise ValueError(model.reason_unknown())
 if res!=z.sat:return None
 m=model.model()
 return {s:{d:[m.eval(amounts[s][d]).as_fraction(),m.eval(shares[s][d]).as_fraction()] for d in dates[s]} for s in log}
def absZ(x):return z.If(x<0,-x,x)
def roundcheck(m):
 # Allocate only rounding residuals. Keep daily totals exact and final lots for liquidated positions.
 for s in log:
    c=0;prev=0
    for j,d in enumerate(dates[s]):
        c+=m[s][d][1]
        cum=round(c/100)*100 if s!=CAM and j+1<len(dates[s]) else round(c)
        m[s][d][1]=cum-prev;prev=cum
 carry=0
 for d in ds:
    active=[s for s in log if d in dates[s]]
    ordered=[DZ]+[s for s in active if s!=DZ]
    daily=sum(m[s][d][0] for s in active)
    carry+=daily;target=round(carry);carry-=target
    for s in ordered[:-1]:
        m[s][d][0]=round(m[s][d][0]);target-=m[s][d][0]
    m[ordered[-1]][d][0]=target
 return m
def test(m):
 for s in log:
    assert sum(y for x,y in m[s].values())==qty[s]
    assert abs(sum(x for x,y in m[s].values())-gross[s])<half
    for j,(d,(x,y)) in enumerate(m[s].items()):
        assert isinstance(x,int) and isinstance(y,int) and y>0
        assert y*price(s,d,'low')<=x<=y*price(s,d,'high') and x<=cap(s,d),(s,d,x,y)
        if s==CAM:assert abs(y-F(hold[s],10))<1 and price(s,d,'low')*hold[s]<=10*x<=price(s,d,'high')*hold[s]
 totals={d:sum(m[s].get(d,[0])[0] for s in log) for d in ds}
 assert sum(totals.values())==T and max(totals.values())<=K
 assert sum(x for x,y in m[DZ].values())==gross[DZ]
 return totals
def run():
 for pair in itertools.chain.from_iterable(itertools.combinations(overlap,n) for n in (2,3,4,5,6,7)):
    m=solve(pair)
    if m:
        print('sat',pair,flush=True);break
 else:print("slack",bool(solve((),True)));raise ValueError("none")
 a=roundcheck(m);t=test(a)
 assert all(a[DZ][d][0]==min(cap(DZ,d),K-t[d]+a[DZ][d][0]) for d in ds)
 global reference
 reference=a
 # Keep the same Dazu sales, allow the other stocks to sell with ample unused capacity.
 b=solve((),True)
 print('nonbinding',bool(b),flush=True)
 if b:
    b=roundcheck(b);u=test(b);assert max(u.values())<K
 for d in overlap:print(d,t[d]/100,a[DZ][d][0]/100,(cap(DZ,d)-a[DZ][d][0])/100)
 print('totals',[(s,sum(x for x,y in a[s].values())/100) for s in log])
 assert b and all(a[DZ][d][0]==b[DZ][d][0] for d in ds)
 print('B max',max(u.values())/100)
 for s in log:print(s,'first two days', [a[s].get(d,[0])[0]/100 for d in ds[:2]])
 for m,totals,name in [(a,t,'A'),(b,u,'B')]:
    with open('case-'+name+'.csv','w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(['约束可行解，非真实流水','日期',*log.keys(),'合计（元）','大族单票上限','扣除其他六股后组合剩余额度','大族少卖金额'])
        for d in ds:
            writer.writerow([name,d,*[m[s].get(d,[0])[0]/100 for s in log],totals[d]/100,cap(DZ,d)/100,(K-totals[d]+m[DZ][d][0])/100,(cap(DZ,d)-m[DZ][d][0])/100])
        writer.writerow(['合计','',*[sum(x for x,y in m[s].values())/100 for s in log],T/100,sum(cap(DZ,d) for d in ds)/100,'',gap/100])
    with open('bounds-'+name+'.csv','w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f);wr.writerow(['非真实流水','日期','标的','期初推算股数','期末股数','日成交额上限（元）','最低价','最高价','可行金额（元）','可行股数','对应均价'])
        for s in log:
            for d,(x,y) in m[s].items():wr.writerow([name,d,s,hold[s],endqty[s],cap(s,d)/100,price(s,d,'low')/100,price(s,d,'high')/100,x/100,y,x/(100*y)])
 json.dump([a,b],open('witness.json','w'),ensure_ascii=False,indent=2)
run()
