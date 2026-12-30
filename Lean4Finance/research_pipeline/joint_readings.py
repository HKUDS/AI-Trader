"""Six primary audits, thirteen dated linking notes, and seven issuer controls.
Only extract from the frozen English single-company records. No live price lookups."""
import json,re
from datetime import date
from fractions import Fraction as F
from itertools import combinations
from .portfolio_p0 import current as portfolio
from .november_global import generate as november,need,sha
from .store import PROJECT

OFFICIAL='research_v2/joint_official.json'
# Prefer body over a conflicting sidebar but keep both for audit. No implicit
# last-observation-carried-forward when WACC or g is not explicitly disclosed.
# Date, source suffix, digest prefix, body block, USD TP, previous TP, WACC, g, previous WACC.
SERIES=[
 ('2023-03-21','9f3c11be892d','47e93b50d205',5,315,None,'6.8','4.5',None),
 ('2023-05-29','51bd260a8b2e','d1673cba5571',6,440,315,'6.8','4.5',None),
 ('2023-08-28','ef67454c35cd','f4ef23244ba0',6,645,440,'6.8','4.5',None),
 ('2023-11-27','a62f0a57fc24','b29f59c82bca',6,685,645,'6.8','4.5',None),
 ('2024-02-23','833ec09ca83b','e398c45d8635',5,970,685,'6.8','4.5',None),
 ('2024-05-30','9ed0841615d9','d947cf588aa1',5,1400,970,'6.8','4.5',None),
 ('2024-08-30','42f13d8c52a6','d7bb41e56057',5,155,140,'6.8','4.5',None),
 ('2024-11-22','0ce9c438973e','786eaf727891',5,160,155,'6.8','4.5',None),
 ('2025-01-08','6bca51b9ae4c','8f6812377797',5,160,160,None,None,None),
 ('2025-03-04','a6414dbbc2d6','a49ca9f3f362',5,130,160,'7.9',None,'6.8'),
 ('2025-06-02','4efd12b8a7ff','3c30ebc12ad8',5,145,130,'7.5',None,'7.9'),
 ('2025-09-04','a403d3c6e067','d3205294aa18',5,185,145,None,None,None),
 ('2025-11-24','97a098b2da17','8c93486c8bc6',5,200,185,None,None,None),
 ('2026-03-02','22e09fd66e9b','ff4c39f445b7',5,220,200,'7.5','4.2',None),
 ('2026-05-25','a678231475c6','5bf23970e9d4',5,285,220,'7.9',None,'7.5'),
 ('2026-08-31','2738337cf82a','cc76857885d2',5,300,285,'8.4',None,'7.9'),
 ('2026-11-23','66e204c2ef4c','a1899cb9a7b1',5,225,300,'10',None,'8.4')]
RATES={10:(21,'21%/18%'),11:(44,'44%/45%'),12:(72,'72%/77%'),13:(101,'101%/107%'),
       14:(24,'24%/26%'),15:(46,'46%/48%'),16:(70,'70%/71%')}
TOKENS={1:['30%/52%'],2:['35%/69%'],3:['13%/27%'],5:['14%/38%'],7:['5%/7%'],
        9:['5%/-3%'],10:['~3%','unchanged'],11:['24%/31%','maintain our FY26e forecasts'],
        12:['4%/10%'],13:['12%/4%','roll forward'],14:['11%/17%'],15:['PATMI by 11%'],16:['13.6x','unchanged']}
def split_record(s):
    m=json.loads((s.root/'official/split_2024_reading.json').read_text())
    need(sha(s.root/s.active_snapshot(m['source_id'])['file'])==m['source_sha256'] and
         m['ratio_new_shares_per_old_share']==10 and m['announced_split_adjusted_trading_date']=='2024-06-10','split')
    return dict(ratio=10,day=m['announced_split_adjusted_trading_date'],source=m['source_url'],digest=m['source_sha256'])

def source(s,sid):
    r=s.registry['sources'][sid];p=s.root/r['logical']['file']
    need(r['language']=='en' and r['subject_scope']=='nvidia_company' and r['active_sha256']==sha(s.root/s.active_snapshot(sid)['file']),'frozen report')
    need(sha(p)==r['logical']['sha256'],'logical text')
    return r,json.loads(p.read_text())['blocks']

def read_series(s,split,main):
    reports=[]
    for i,(day,suffix,prefix,j,tp,old,w,g,w0) in enumerate(SERIES):
        sid='psr-'+suffix;r,blocks=source(s,sid)
        need(r['active_sha256'].startswith(prefix) and r['catalog_metadata']['published_candidate']==day,'version '+day)
        need(date.fromisoformat(day).strftime('%B %d, %Y').replace(' 0',' ') in blocks[0]['text'],'date '+day)
        header=blocks[1]['text'];body=blocks[j]['text']
        rating=re.search('Recommendation: (BUY|ACCUMULATE)Status:',header)[1]
        status=re.search(r'Status: (.+?)Target Price:',header)[1]
        if i:
            previous=reports[-1]['rating']
            need(status==('Maintained' if previous==rating else 'Upgraded' if rating=='BUY' else 'Downgraded'),'rating '+day)
        sidebar=F(re.search(r'Price: [^0-9]*([0-9.]+)',header)[1])
        need(rating in body and re.search(r'US\$'+str(tp)+r'(?!\d)',body),'target '+day)
        if old is not None:
            need((re.search(r'prev\. US\$'+str(old)+r'(?!\d)',body)) or (i==8 and 'unchanged TP of US$160' in body),'predecessor '+day)
        for t in [*TOKENS.get(i,[]),*[x+'%' for x in (w,g,w0) if x]]:need(t in body,day+' '+t)
        slot=10 if day<split['day'] else 1
        entry=dict(id=sid,broker='Phillip',day=day,url=r['url'],sha=r['active_sha256'],logical=r['logical']['sha256'],
                   main=main.get(sid),target=tp,prev=old,basis=slot,adjusted=str(F(tp,slot)),rating=rating,
                   header=str(sidebar),status=status,bodyBlock=blocks[j]['id'],wacc=w,g=g,prevWacc=w0,
                   fragment=body,kind='unchanged' if i==8 else 'initial' if not i else 'cited')
        if i in RATES:
            pct,needle=RATES[i];need(needle in blocks[3]['text'],'attainment '+day)
            end=blocks[3]['text'].index('.',blocks[3]['text'].index(needle))+1
            entry.update(pct=pct,progress=blocks[3]['text'][:end],
                         progressBlock=blocks[3]['id'])
        if i:
            prior=reports[-1];link=F(prior['adjusted'])*slot
            need(link==old,'TP linkage '+day)
            entry.update(link='split' if slot!=prior['basis'] else entry['kind'],
                         prevRating=prior['rating'],waccMatch=(prior['wacc']==w0 if w0 and prior['wacc'] else None))
            need(entry['waccMatch']!=False,'prior WACC')
        reports.append(entry)
    return reports

def official(ps):
    f=json.loads((PROJECT/OFFICIAL).read_text())
    for row,p in zip(f['revenue'],ps[10:],strict=True):
        amounts=[int(x.replace(',','')) for x in re.findall(r'\d+,\d{3}',row['row'])]
        need(row['asOf']<=p['day'] and amounts[row['column']-1]==row['usdMillion'],'actual/time alignment')
        row.update(rate=p['pct'],day=p['day'],id=p['id'])
    need(f['revenue'][1]['column']==3 and f['revenue'][5]['column']==3,'cumulative columns')
    return f

def pairing(a,b):
    same=a['broker']==b['broker']
    return dict(a=a['id'],b=b['id'],days=(date.fromisoformat(b['day'])-date.fromisoformat(a['day'])).days,
          status='broker' if not same else 'method' if a['broker']=='DBS' else 'sameFY' if a['day']=='2025-03-04' and b['day']=='2025-06-02' else 'period',
          delta=str(F(b['adjusted'])-F(a['adjusted'])),commonQuote=False)

def read(s):
    port,c=portfolio(s);p=port['reports'];n=november(s)
    split=split_record(s)
    ids={v['source_id']:k for k,v in p.items()};ps=read_series(s,split,ids)
    for r in ps:
        if r['main']:
            d=p[r['main']]
            need(d['date']==r['day'] and d['source_sha256']==r['sha'] and F(d['metrics']['target']['value'])==r['target']
                and d['evidence']['rating']==r['rating'] and F(d['metrics']['oldTarget']['value'])==r['prev'],'main reading')
    dbs=[]
    for nov in (False,True):
        key='dbs-nov' if nov else 'dbs-may'
        sid=n['source'] if nov else p[key]['source_id']
        r,b=source(s,sid)
        day='2026-11-18' if nov else p[key]['date']
        need(date.fromisoformat(day).strftime('%d %B %Y')==b[2 if nov else 3]['text'],'DBS date')
        tp=int(b[28]['text'].split('.')[0]) if nov else int(p[key]['metrics']['target']['value'])
        need(tp==(200 if nov else 250),'DBS target')
        need(('20 Nov 2026' in b[57]['text'] if nov else '21 May 2026' in p[key]['evidence']['quoteDate']),'DBS quote')
        dbs.append(dict(id=sid,broker='DBS',main=key,day=day,quoteDay='2026-11-20' if nov else '2026-05-21',
            url=r['url'],sha=r['active_sha256'],rating='BUY',target=tp,adjusted=str(tp),basis=1,
            price=b[22]['text'] if nov else p[key]['metrics']['quote']['value'],method='CY27F P/E' if nov else 'FY27F P/B',
            period='FY Jan' if nov else 'FY Apr',sales=b[90]['text'].replace(',','') if nov else p[key]['metrics']['salesPlan']['value'],
            net=b[126]['text'].replace(',','') if nov else p[key]['metrics']['netPlan']['value']))
    need(n['blocks'][315]['text']=='27 Apr 26' and n['blocks'][317]['text']=='250.00','historical date')
    main=sorted([*dbs,*[x for x in ps if x['main']]],key=lambda x:x['day'])
    need(len(main)==6 and len(set(x['sha'] for x in ps+dbs))==19,'scope')
    return dict(phillip=ps,dbs=dbs,pairs=[pairing(a,b) for a,b in combinations(main,2)],
        split=split,official=official(ps),portfolioDigest=c['data'])

