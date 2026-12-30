"""Source-only audit. No trades are simulated. All amounts in CNY unless stated."""
from pathlib import Path
from decimal import Decimal as N
import hashlib,json,csv,sys,re
from datetime import date
root=Path('source')
def lines(p):return p.read_text(encoding='utf-8-sig').splitlines()
def pick(p):
    f,=root.glob(p);return f
def rows(p):return list(csv.DictReader(t for t in lines(p) if t.strip() and not t.startswith('#')))
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def save(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2,default=str)+'\n')
yi=N(10)**8;M=yi/100
def main():
    files={p.relative_to(root).as_posix():hashfile(p) for p in sorted(root.rglob('*')) if p.is_file()}
    assert len(files)==35
    save('sources.json',files)
    f0=pick('03*/*.csv');f1=pick('05_第二*/持*.csv');record=pick('05_第二*/7*.md')
    orig={r['标的']:r for r in rows(f0)};end={r['标的']:r for r in rows(f1)}
    log=[x.split('|')[1:-1] for x in lines(record) if x.startswith('| ') and '07/' in x]
    log={x[0].strip():[v.strip() for v in x] for x in log}
    assert len(log)==7 and len(orig)==20 and len(end)==15
    stocks=[];executions=[];prices=[];daily={}
    for name,x in orig.items():
        p=pick('05_日线*/'+name+'_*.csv')
        assert x['代码'] in lines(p)[1]
        data=rows(p);days={z['date']:z for z in data}
        assert len(days)==len(data) and sorted(days)==list(days) and max(days)=='2024-08-16'
        daily[name]=days
        for dt,t in days.items():
            a=N(t['amt']);v=N(t['vol'])
            assert N(t['low'])<=min(N(t['open']),N(t['close']))<=max(N(t['open']),N(t['close']))<=N(t['high'])
            if not N(t['low'])<=a/v<=N(t['high']) or abs(a/v-N(t['avg_price']))>N('.005'):
                prices.append([name,dt,str(a/v),t['avg_price']])
        pr=N(x['收盘价_0712']); assert pr==N(days['2024-07-12']['close'])
        amt=N(x['持仓亿元'])*yi
        q=amt/pr;z=end.get(name);q1=N(z['持股数']) if z else N(0)
        def avg(start,finish):
            a=[N(t['amt']) for d,t in days.items() if start<=d<=finish]
            return sum(a)/len(a)/yi
        a0=avg('2024-06-12','2024-07-12');a1=avg('2024-08-01','2024-08-16')
        now=N(days['2024-08-16']['close'])*q1
        if z:
            assert z['代码']==x['代码'] and N(z['收盘价_0816'])==N(days['2024-08-16']['close'])
        stocks.append(dict(name=name,code=x['代码'],start=amt,startPrice=pr,startQty=q,endQty=q1,movement=q1-q,status=log.get(name,['未交易'])[-1],end=now,shown=N(z['持仓亿元'])*yi if z else None,weight=N(z['占净值']) if z else None,advJuly=a0,reportedJuly=N(x['近一月日均成交亿元']),advAug=a1,reportedAug=N(z['8月上半月日均成交亿元']) if z else None))
        if name not in log:continue
        _,tier,initial,window,sale,status=log[name]
        assert N(initial)*yi==amt
        start,finish=['2024-'+s.replace('/','-') for s in window.split('–')]
        period=[v for d,v in days.items() if start<=d<=finish]
        sold=q-q1
        volume=sum(N(v['amt']) for v in period)
        ceiling=volume/10;gross=N(sale)*yi
        minPrice=min(N(v['low']) for v in period);maxPrice=max(N(v['high']) for v in period)
        executions.append(dict(name=name,window=window,days=len(period),gross=gross,ceiling=ceiling,diff=ceiling-gross,sold=sold,
          impliedPrice=gross/sold,low=minPrice,high=maxPrice,capQtyLow=sum(N(v['amt'])/10/N(v['high']) for v in period),
          capQtyHigh=sum(N(v['amt'])/10/N(v['low']) for v in period),minSoldValue=sold*minPrice,maxSoldValue=sold*maxPrice,
          equalDailyLow=sold/len(period)*sum(N(v['low']) for v in period),equalDailyHigh=sold/len(period)*sum(N(v['high']) for v in period)))
    save('positions.json',stocks);save('transactions.json',executions)
    print('Files',len(files),'rows',sum(len(d) for d in daily.values()),'daily cases',len(prices),prices[:2])
    print('Trade: CNY mn proceeds / max at daily cap / expected price / min / max / qty / full cap qty range / equal day proceeds range')
    for t in executions:print(t['name'],*[round(t[k]/scale,3) for k,scale in zip(['gross','ceiling','impliedPrice','low','high','sold','capQtyLow','capQtyHigh','equalDailyLow','equalDailyHigh'],[M,M,1,1,1,1,1,1,M,M])])
    print('nominal unchanged, max share deviation',max(abs(t['movement']) for t in stocks if t['status']=='未交易'))
    print('other row discrepancies',[(t['name'],why) for t in stocks for why,diff,limit in [('JulyADV',abs(t['advJuly']-t['reportedJuly']),N('.005')),('AugADV',abs(t['advAug']-(t['reportedAug'] or t['advAug'])),N('.005')),('market value',abs(t['end']-(t['shown'] or 0)),N(50000)),('wt',abs(t['end']/(N('12.96')*yi)-(t['weight'] or 0)),N('.00005'))] if diff>limit])
    detailed(stocks,executions,prices,daily,log,orig,end,record,f0,f1)

def detailed(stocks,executions,prices,daily,log,orig,end,record,f0,f1):
    def amount(lines_,label):
        return N(re.search(r'([0-9.]+) 亿元',next(s for s in lines_ if label in s))[1])*yi
    h0,h1=map(lines,(f0,f1));recordLines=lines(record)
    v=amount(h1,'当前净值');c=amount(h1,'当前现金');c0=amount(h0,'# 现金');red=amount(h1,'累计净赎回')
    inc=next(s for s in recordLines if '卖出成交额合计' in s)
    total,fees,div=[N(x)*u for x,u in zip(re.findall(r'([0-9.]+) [亿万]元',inc),[yi,N(10000),N(10000)])]
    rowSum=sum(x['gross'] for x in executions);navmax=v+M/2;navmin=v-M/2
    eq=sum(x['end'] for x in stocks)
    interval=[(navmin,navmax,'8月净值'),(eq+c-M/2,eq+c+M/2,'股票明细与现金')]
    weight=[];unmoved=[];events={}
    for x in stocks:
        a=x['end'];name=x['name']
        p=pick('05_日*/'+name+'_*');ev=lines(p)[7]
        if ev.find('2024-')!=-1 and '2024-07-12'<=re.search('2024-..-..',ev)[0]<='2024-08-16':events[name]=ev
        if x['status']=='未交易':
            assert abs(x['movement'])<=N('.5')
            unmoved.append(name)
        if x['shown'] is None:continue
        w=x['weight'];tick=N('.00005')
        low,high=a/(w+tick),a/(w-tick)
        interval.append((low,high,name))
        if not low<=v<=high:weight.append((name,a/v,w,low,high))
        assert abs(a-x['shown'])<=50000 and abs(x['advAug']-x['reportedAug'])<=N('.005')
    a=max(interval,key=lambda t:t[0]);b=min(interval,key=lambda t:t[1])
    assert len(unmoved)==13
    windows=[]
    dates=[d for d in daily['寒武纪'] if d>'2024-07-12']
    for i,s in enumerate(dates):
        for e in dates[i:]:
            subset=[z for z in dates if s<=z<=e];mins={}
            for x in executions:
                nm=x['name'];l,r=['2024-'+d.replace('/','-') for d in x['window'].split('–')]
                outside=[d for d in dates if l<=d<=r and d not in subset]
                other=sum(N(daily[nm][d]['amt'])/10 for d in outside)
                mins[nm]=max(0,x['gross']-M/2-other)
            if sum(mins.values())>len(subset)*60*M:windows.append([s,e,sum(mins.values())/M,len(subset)*60,mins])
    dz=next(x for x in executions if x['name']=='大族数控')
    checkdays=[]
    for d in dates:
        t=daily[dz['name']][d];val=N(t['amt'])/10
        checkdays.append(dict(date=d,amt=t['amt'],limit=val,minShares=val/N(t['high']),maxShares=val/N(t['low'])))
    assert len(checkdays)==25 and sum(x['limit'] for x in checkdays)==dz['ceiling']
    assert '10%' in recordLines[6] and '0.6 亿元' in recordLines[6] and '按单日上限每天' in recordLines[24]
    assert len(prices)==1
    p=prices[0];t=daily[p[0]][p[1]];casherror=N(t['amt'])-N(t['avg_price'])*N(t['vol'])
    assert abs(casherror)<=N('.5')
    assert '10派5.80元' in events['工业富联'] and '10派1.28元' in events['烽火通信']
    dividend=N(end['工业富联']['持股数'])*N('.58')+N(orig['烽火通信']['持仓亿元'])*yi/N(orig['烽火通信']['收盘价_0712'])*N('.128')
    dsum=dict(salesTotal=total,tradeSum=rowSum,tradeRange=[rowSum-len(log)*M/2,rowSum+len(log)*M/2],
              bridge=c0+total+div-fees-red,bridgeByDetails=c0+rowSum+div-fees-red,cash=c,received=div,impliedDiv=dividend,
              ifReceivable=c-div,holdings=eq,impliedNAV=eq+c,commonLower=a,commonUpper=b,offAtNominal=weight,
              eventMetadata=events,priceNoise=[p,casherror],windowFlags=windows,
              avgParticipationPct=100*dz['gross']/dz['ceiling']/10,unexplained=dz['ceiling']-dz['gross']-M/2,
              maxSoldQty=(dz['start'] if 'start' in dz else N(log['大族数控'][2])*yi+M/2)/N(orig['大族数控']['收盘价_0712'])-N(end['大族数控']['持股数']))
    save('liquidity.json',dsum)
    with open('daily.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(checkdays[0]));w.writeheader();w.writerows(checkdays)
    print('Daily:',len(checkdays),'cap sum',dz['ceiling'],'stock lower bound',dz['capQtyLow'],'sales rounded upper',dz['gross']+M/2)
    for k,v in dsum.items():
        if k!='windowFlags':print(k,v)
        else:print(k,len(v),v[:1])
    # Exact interval bounds from the same observations. Conservative: round
    # turnover down by 0.5 CNY and allow one unfilled 100-share lot each day.
    import re as _re
    def rat(x):
        n,d=N(x).as_integer_ratio()
        return f'({n} / {d} : Rat)'
    bounds=[(rat(a['amt']),rat(daily['大族数控'][a['date']]['high'])) for a in checkdays]
    lo=' + '.join('('+a+' - 1/2)' for a,h in bounds)
    shares=' + '.join('((('+a+' - 1/2)/10)/'+h+' - 100)' for a,h in bounds)
    source=['import Init','namespace Reconcile','def soldLower : Rat := ('+lo+') / 10','def sharesLower : Rat := '+shares]
    name='大族数控'
    assert N(log[name][2])*yi==60000000 and dz['gross']==38000000 and N(orig[name]['收盘价_0712'])==N('31.42') and int(end[name]['持股数'])==636153
    assert rowSum==432*M and total==433*M and len(log)==7
    witness=eq+dsum['bridge']
    assert a[0]<witness<b[1] and abs(dsum['bridge']-c)<M/2 and abs(eq-amount(h1,'股票市值合计'))<M/2
    source.append('def navCandidate : Rat := '+rat(witness))
    checks={'amount_disjoint':'soldLower > 38500000',
        'net_sale_disjoint':'soldLower * (1 - 8/10000) > 38500000',
        'quantity_disjoint':'sharesLower > (60500000 : Rat) / (3142/100) - 636153',
        'sum_overlap':'(432 - 7/2 : Rat) ≤ 433 ∧ (433 : Rat) ≤ 432 + 7/2',
        'bridge_and_nav':'(400000000 + 433000000 + 2660000 - 350000 - 650000000 : Rat) + '+rat(eq)+' = navCandidate ∧ (1295500000 : Rat) < navCandidate ∧ navCandidate < 1296500000'}
    for i,t in enumerate(stocks):
        if not t['shown']:continue
        x,w=rat(t['end']),rat(t['weight'])
        checks['weight'+str(i)]=f'{w} - 1/20000 < {x} / navCandidate ∧ {x} / navCandidate < {w} + 1/20000'
    for nm,check in checks.items():source.extend(['theorem '+nm+' : '+check+' := by decide +kernel','#print axioms '+nm])
    source.append('end Reconcile');Path('Reconcile.lean').write_text('\n'.join(source)+'\n')
    print('NAV witness from bridge and share records',witness,'checks',len(checks))
def verify():
    import subprocess
    sys.path.insert(0,str(Path.cwd().parents[1]))
    from research_pipeline.ontology_host import remote
    from research_pipeline.verification_helpers import ALLOWED_AXIOMS
    remote(['artifacts/fle-data/Reconcile.lean','artifacts/fle-data/run_lean.py'],'python -m artifacts.fle-data.run_lean')
    cfg=Path.home()/'.config/finlean';profile=read(cfg/'config.json')
    ssh=['ssh','-oBatchMode=yes','-oConnectTimeout=12']
    if profile.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
    log=subprocess.check_output([*ssh,profile['alias'],'cd '+profile['project']+' && cat artifacts/fle-data/Reconcile.log'],text=True,timeout=60)
    assert log.startswith('sha256 '+hashfile(Path('Reconcile.lean'))) and log.endswith('exit 0\n')
    proof=re.findall(r"'Reconcile\.(\w+)' depends on axioms: \[([^\]]*)\]",log)
    assert len(proof)==20 and all(set(v.split(', '))<=ALLOWED_AXIOMS for n,v in proof)
    Path('Reconcile.log').write_text(log)
    save('verified.json',dict(verificationHost='Claude Code',source=hashfile(Path('sources.json')),lean=hashfile(Path('Reconcile.lean')),proofs=[n for n,v in proof]))
    print('20 verified constraints, not 20 defects')
if __name__=='__main__':
    if sys.argv[1]!='deliver':main()
    if sys.argv[1]=='verify':verify()
if __name__=='__main__' and sys.argv[1]=='deliver':
    import zipfile
    rec=read(Path('verified.json'))
    assert hashfile(Path('sources.json'))==rec['source'] and hashfile(Path('Reconcile.lean'))==rec['lean']
    d=Path('../../research_v2');docs=[d/'FLE_DATA_ONLY.md',d/'FINLEAN_TODO_5.md',d/'FINLEAN_TODO_5_history.md']
    for ref in re.findall(r'\]\(([^)]+)\)',docs[0].read_text()):
        if not ref.startswith('https://'):assert (d/ref).is_file(),ref
    target=Path('../../releases/finlean-fle-data-only.zip')
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for p in Path().rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:z.write(p,'artifacts/fle-data/'+str(p))
        z.write(docs[0],'research_v2/FLE_DATA_ONLY.md')
        z.write(docs[1],'research_v2/FINLEAN_TODO_5.md')
    with zipfile.ZipFile(target) as z:assert z.testzip()==None
    print('Verified 35 sources and 20 checks, sources and workbook links OK',hashfile(target))
