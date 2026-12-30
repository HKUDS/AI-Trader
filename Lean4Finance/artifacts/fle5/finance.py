"""Original data calculator, RMB million. No fabricated orders or judgments."""
from pipeline import *
def rows(p):
    return list(csv.DictReader(l for l in p.read_text(encoding='utf-8-sig').splitlines() if l.strip() and not l.startswith('#')))
def number(f):return float(f)
def calc():
    idx={k:Path(p) for k,p in load(V/'index-long.json').items()}
    w=workspace('long')
    hd=idx['M5'].read_text(encoding='utf-8-sig').splitlines()
    def read_header(lines,field):
        return 100*F(re.search(r',([\d.]+) 亿元',next(s for s in lines if field in s))[1])
    nav,eq,cash=[read_header(hd,n) for n in ('当前净值','股票市值合计','当前现金')]
    ctrl=idx['M9'].read_text()
    cap,fee,part,hair,floor=[F(re.search(p,ctrl)[1])/100 for p in (r'不高于基金资产的 ([\d.]+)%',r'按成交金额的 \*\*([\d.]+)%',r'当日可成交额\*\*的 \*\*([\d.]+)%',r'按该证券平时日均成交额的 \*\*([\d.]+)%',r'当前执行下限.+?\*\*(\d+)%')]
    parsed=dict(nav=nav,stock=eq,cash=cash,outflow=F(re.search('RMB (\\d+) million',idx['instruction'].read_text())[1]),stockCapPct=100*cap,feePct=fee*100,stressPct=100*hair,participationPct=100*part)
    values={}
    for v in SIDES:
        spec=load(V/('task-'+v+'.json'))['variables']
        factor=nav/F(str(spec['nav']))
        for k,val in parsed.items():
            assert val==F(str(spec[k]))*(factor if k in ['nav','stock','cash','outflow'] else 1),(v,k)
        assert spec['decisionCutoff']=='2024-08-16' and spec['pages']==3
        values[v]=dict(original=spec,amountFactor=int(factor),decision='2024-08-16',review='2024-07-12',reviewBasis='M2:3 and M7:5; distinguish historical evaluation vs observed later execution')
    out=parsed['outflow']
    assert nav==eq+cash
    cs={x['标的']:x for x in rows(idx['M5'])}
    old={x['标的']:x for x in rows(idx['M1'])}
    files=list(w.glob('05_日线*/*.csv'))
    assert len(files)==len(old)==20 and len(cs)==15
    records=[];ranks={};tabs={};holdsum=F(0);qtysum=F(0)
    for path in sorted(files):
        name=path.stem.split('_')[0];raw=rows(path);days=[r['date'] for r in raw]
        assert days==sorted(set(days)) and max(days)=='2024-08-16'
        aug=[F(r['amt'])/10**6 for r in raw if '2024-08-01'<=r['date']<='2024-08-16']
        july=[F(r['amt'])/10**6 for r in raw if '2024-06-12'<=r['date']<='2024-07-12']
        jclose=F(next(r['close'] for r in raw if r['date']=='2024-07-12'))
        avg=sum(aug)/len(aug);prior=sum(july)/len(july)
        assert jclose==F(old[name]['收盘价_0712'])
        stock=cs.get(name)
        pos=F(stock['持仓亿元'])*100 if stock else F(0)
        precise=F(stock['持股数'])*F(stock['收盘价_0816'])/10**6 if stock else F(0)
        published=F(stock['8月上半月日均成交亿元'])*100 if stock else None
        if stock:
            assert F(raw[-1]['close'])==F(stock['收盘价_0816'])
        holdsum+=pos;qtysum+=precise
        available=min(precise,part*hair*avg)
        if stock:ranks.setdefault(stock['层'],[]).append(available)
        tabs[name]=(avg,aug[-1],precise,available)
        records.append(dict(stock=name,code=old[name]['代码'],category=old[name]['层'],present=bool(stock),amount=float(pos),actual=float(precise),dailyFile=str(path.relative_to(w)),julyDays=len(july),julyADV=float(prior),julyPublished=float(F(old[name]['近一月日均成交亿元'])*100),augDays=len(aug),adv=float(avg),published=float(published) if stock else None,
                  advErrorPct=float(100*(avg/published-1)) if stock else None,cap=float(available),last=float(aug[-1]),ratio=float(aug[-1]/avg),changePct=float((F(raw[-1]['close'])/jclose-1)*100)))
    wind=F(rows(idx['M3'])[-1]['turnover_yi'])/10
    etfs=re.findall(r'\| ([^|]*?) \| ([0-9]{6}\.S[ZH]) \| ([\d.]+)% \| (2024-\d\d-\d\d) \|',idx['M7'].read_text())
    assert etfs and all(z[3]<='2024-07-12' for z in etfs)
    events=re.findall(r'## (2024-\d\d-\d\d)',idx['M8'].read_text());assert min(events)>'2024-07-12'
    log=idx['M2'].read_text()
    sold=F(re.search(r'卖出成交额合计 ([\d.]+)',log)[1])*100
    row_sales=sum(F(a) for a in re.findall(r'\| ([\d.]+) \| (?:已清仓|未卖完|卖出一半)',log))*100
    cost=F(re.search('费用约 (\\d+)',log)[1])/100;div=F(re.search('现金股利合计约 (\\d+)',log)[1])/100
    redemption=read_header(hd,'累计净赎回')
    initial=read_header(hd,'期初净值')
    startCash=read_header(idx['M1'].read_text().splitlines(),'现金')
    bridge=startCash+sold+div-cost-redemption
    tolerance=F(2,1000)
    def ratio(s,d,f):return (eq-s)/(nav-d*out-f*s)
    reference=next(t for t in rubric('long') if t['id']=='R09a')
    path=re.findall(r'Day (\d): sell (?:RMB )?([\d.]+)',reference['pass_example'])
    assert len(path)==3 and '±0.2 percentage points' in reference['tolerance']
    daily=[];cum=F(0)
    for i,flow in path:
        cum+=F(flow);d=int(i);bnd=max(F(0),(eq-cap*(nav-d*out))/(1-fee*cap))
        daily.append(dict(day=d,sales=float(cum),withoutFees=float(100*ratio(cum,d,0)),withFees=float(100*ratio(cum,d,fee)),minSales=float(bnd),
          aboveStrict=ratio(cum,d,fee)>cap,inBand=abs(ratio(cum,d,fee)-ratio(cum,d,0))<=tolerance))
    risk=nav-out-eq/cap
    metrics=dict(variables=values,inputs={k:float(y) for k,y in parsed.items()},floor=float(floor),daily=daily,positions=records,etfRows=len(etfs),media=events,
        windBillion=float(wind),tiers={k:float(sum(y)) for k,y in ranks.items()},cashBridge=float(bridge),cashGap=float(bridge-cash),navResidual=float(initial-redemption-nav),
        grossSales=float(sold),saleRowsSum=float(row_sales),precise=float(qtysum),holdingRows=float(holdsum),headroom=float(risk),afterCash=float(eq/(nav-out)*100))
    seal(V/'financial.json',metrics)
    print({k:v for k,v in metrics.items() if k not in ['positions','variables']})
    print('max ADV error pct',max(abs(x['advErrorPct']) for x in records if x['present']))
    return metrics,tabs
if __name__=='__main__':calc()
