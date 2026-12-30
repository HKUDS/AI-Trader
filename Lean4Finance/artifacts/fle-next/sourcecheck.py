from collect import *
import csv
def prepare():
 url='https://www.moutaichina.com/mtgf/attachDir/2025/01/2025010321315956569.pdf'
 it=fetch(dict(key='mt_early.pdf',url=url))
 from pypdf import PdfReader
 (R/'mt_early.txt').write_text('\f'.join(p.extract_text() for p in PdfReader(S/it['key']).pages))
 print(pages('mt_early')[0][:570])
 seal(R/'early.json',it)
 for k in ('w_old','w_new','w_revised','w_notice','w_annual','mt24','mt25','mt_2025','mt_2026'):
    print(k,[(i+1,s[:47]) for i,p in enumerate(pages(k)) for s in p.splitlines() if re.search('归属于母公司股东的净|营业收入（元）|现金流量净额（元）|股份总数 1,|174,144,069,958|董事会批准报送日期|公司总股本为1,|季度主要财务指标|审计意见类型',s)][:6])
 m=read(MA/'evidence/2499a519c.graph.json')['cells']
 for n in range(1,17):print(n,[m.get('五粮液!'+c+str(n),{}).get('raw') for c in 'AEFG'])
 print('Annual and new statement summary',pages('w_revised')[5][-200:])
 from PIL import Image
 sys.path.insert(0,str(Path('../fleLogs/solver').resolve()))
 import pymupdf
 for k,ns in [('w_exchange',[2,3,4,5]),('w_old',[6,7]),('w_new',[6,7]),('mt_2025',[3]),('mt_2026',[3]),('fiber',[1]),('fii',[1]),('w_annual',[7,8])]:
    with pymupdf.open(S/(k+'.pdf')) as pdf:
        for n in ns:
            pm=pdf[n-1].get_pixmap(matrix=pymupdf.Matrix(.92,.92))
            pm.save(str(R/f'{k}-{n}.png'))


def dense(k):
 return re.sub(r'\s+','',(R/(k+'.txt')).read_text())
def page(k,part):
 return next(i+1 for i,s in enumerate(pages(k)) if part in re.sub(r'\s+','',s))
def dec(n):return D(n.replace(',',''))
def num(n):return f'{n:,.2f}'
def row(k,pattern):
 m=re.search(pattern,dense(k));assert m,(k,pattern)
 return m
def revisions():
 amount=r'(-?\d{1,3}(?:,\d{3})+\.\d\d)'
 def table(k):
    out=[]
    for i,p in enumerate(pages(k)):
        for j,line in enumerate(p.splitlines()):
            a=re.findall(amount,line)
            if len(a)==3:
                v=list(map(dec,a))
                out.append(dict(page=i+1,line=j+1,text=line.strip(),values=v,residual=v[0]+v[1]-v[2]))
    return out
 ledger=table('w_exchange');fle=table('w_notice')
 assert [a['values'] for a in ledger]==[a['values'] for a in fle] and len(ledger)>=80
 assert '不影响现金流量表列示' in dense('w_exchange')
 print('monetary rows',len(ledger),'issues',[(r['text'],r['residual']) for r in ledger if r['residual']])
 def half(k):
    out={}
    for key,name in [('R','营业收入'),('N','归属于上市公司股东的净利润'),('C','经营活动产生的现金流量净额')]:
        m=row(k,name+'（元）'+amount+amount+r'(-?\d+\.\d+)%')
        v,prev=map(dec,m.groups()[:2]);yoy=D(m[3])
        assert abs(100*(v/prev-1)-yoy)<D('0.005')
        out[key]=dict(value=v,prior=prev,yoy=yoy,page=page(k,m[1]),source=k,metric=name)
    return out
 old,new,auth=map(half,['w_old','w_new','w_revised'])
 assert all(new[f]['value']==auth[f]['value'] and new[f]['prior']==old[f]['prior']==auth[f]['prior'] for f in new)
 assert new['C']['value']==old['C']['value']
 print('old and new',[(f,old[f]['value'],new[f]['value']) for f in new])
 labels={'R':'其中：营业收入','N':'归属于母公司股东的净利润'}
 info=read(R/'external.json')[-1]
 text=''.join(html.fromstring((S/'expert.htm').read_bytes().decode(info['encoding'])).text_content().split())
 assert '招商证券股份有限公司' in text and '陈书慧/刘成' in text
 arr=re.search(r'单季度营收分别调减([0-9./]+)亿元至([0-9./]+)亿元，归母净利润分别调减([0-9./]+)亿元至([0-9./]+)亿',text)
 assert arr
 exp=[list(map(D,s.split('/'))) for s in arr.groups()]
 comparisons=[];quarterly={};export=read(MA/'evidence/2499a519c.graph.json')['cells']
 for f,name in labels.items():
    records=re.findall(name+amount*3,dense('w_exchange'))
    assert len(records)==3,records
    parts=list(map(dec,re.search(('营业收入' if f=='R' else '归属于上市公司股东的净利润')+amount*4,dense('w_annual').split('分季度主要财务指标')[1]).groups()))
    annual=dec(row('w_annual',('营业收入' if f=='R' else '归属于上市公司股东的净利润')+'（元）'+amount)[1])
    assert sum(parts)==annual
    loc='五粮液!F'+('5' if f=='R' else '10')
    assert export['五粮液!F3']['raw']=='2025' or str(export['五粮液!F3']['raw'])=='2025'
    excel=D(str(export[loc]['raw']))
    assert abs(annual/1000000-excel)<=D('.05')
    prior=[D(0)]*3;qs=[]
    for j,chunk in enumerate(records):
        current=list(map(dec,chunk));orig,adjusted,corrected=[u-v for u,v in zip(current,prior)]
        assert orig+adjusted==corrected==parts[j]
        assert any(z['values']==current for z in ledger)
        if j==1:assert current[0]==old[f]['value'] and current[2]==new[f]['value']
        qs.append(dict(period=j+1,old=orig,change=adjusted,new=corrected,cumulative=current,page=page('w_exchange',chunk[0])))
        for a,(key,actual) in enumerate([('reduction',-adjusted),('revised',corrected)]):
            expert_value=exp[(0 if f=='R' else 2)+a][j]
            comparisons.append(dict(metric=f,quarter=j+1,kind=key,exact=actual,expertYi=expert_value,within=abs(actual-expert_value*10**8)<5000000))
        prior=current
    quarterly[f]=dict(quarters=qs,annual=annual,annualPage=page('w_annual',num(annual)),q4=parts[-1],export=excel,address=loc)
 print('expert',len(comparisons),[x for x in comparisons if not x['within']])
 assert len(comparisons)==12
 return dict(versions=[old,new,auth],ledger=ledger,quarterly=quarterly,expert=comparisons,expertUrl=info['url'],independent='招商证券 陈书慧、刘成，转述季度调整额及调整后数。没有委托其审阅本项目。',annualOpinion='标准的无保留意见' if '审计意见类型标准的无保留意见' in dense('w_annual') else None)
def moutai():
 early=dense('mt_early')
 assert '未经会计师事务所审计' in early
 estimate=dec(row('mt_early',r'预计实现营业总收入约([\d,]+)亿元')[1])*10**8
 revenue=dec(row('mt24',r'一、营业总收入([\d,]+\.\d\d)')[1])
 approval=row('mt24',r'董事会批准报送日期：(\d{4}年\d+月\d+日)')[1]
 old=read(MA/'evidence/fb98970c9.graph.json')['cells']
 export=D(str(old['利润表!G4']['raw']))
 assert abs(export*10**6-revenue)<50000 and abs(export*10**6-estimate)>50000
 earlyCells={}
 for sh in ('利润表','资产负债表','现金流量表'):
    assert '2024年报列为空' in old[sh+'!A1']['raw'] and old[sh+'!G3']['raw']=='2024年报'
    earlyCells[sh]={k:v['raw'] for k,v in old.items() if k.startswith(sh+'!G') and v['kind']=='n'}
 assert sum(len(i) for i in earlyCells.values())==90
 buybacks=[]
 for k in ('mt_2025','mt_2026'):
    line=next(s for s in pages(k)[2].splitlines() if '股份总数' in s and '1,2' in s)
    start,count,end=[int(n.replace(',','')) for n in re.findall(r'\d{1,3}(?:,\d{3}){2,}',line)]
    assert start-count==end
    buybacks.append(dict(file=k,page=3,start=start,cancel=count,end=end))
 assert buybacks[0]['end']==buybacks[1]['start']
 end=buybacks[0]['end'];last=row('mt25',r'截至2026年3月31日，公司总股本为([\d,]+)股，回购专用证券账户中的股份数为([\d,]+)股')
 assert int(dec(last[1]))==end
 held=int(dec(last[2]))
 assert f'{end-held:,}股' in dense('mt25')
 graph=read(MA/'evidence/f1e959807.graph.json')['cells']
 shares=D(str(graph['模型!B29']['raw']))*1000000
 assert abs(shares-buybacks[0]['start'])<=50000 and abs(shares-end)>50000
 assert '总股本仍用注销前数' in (MA/'source/模型说明_前任.md').read_text()
 assert not any('东方财富导出_旧版.xlsx' in x['path'] for x in read(MA/'tree.json')['tree'] if '/maotai-valuation-long/environment/' in x['path'])
 assert '净现金' in graph['模型!A27']['raw'] and graph['模型!B27']['raw']=='=#REF!'
 print('Moutai',estimate,revenue,approval,shares,buybacks,held)
 return dict(earlyEstimate=estimate,reported=revenue,approved=approval,reportPage=page('mt24',num(revenue)),exportM=export,oldCells=earlyCells,shares=shares,buybacks=buybacks,treasuryAtMar31=held,registeredAtMar31=end,dividendBase=end-held)
def fund():
 for p,h in read(FUN/'sources.json').items():assert sha(FUN/'source'/p)==h
 ds={}
 for k,name,code in [('fiber','烽火通信','600498'),('fii','工业富联','601138')]:
    raw=dense(k);dates=re.search(r'(2024/\d+/\d+)[－-](2024/\d+/\d+)(2024/\d+/\d+)',raw)
    value=D(re.search(r'每股现金红利(0\.\d+)',raw)[1])
    assert code in raw and dates and dates[2]==dates[3]
    p=next((FUN/'source').glob('05_日线*/'+name+'*.csv'))
    line=p.read_text().splitlines()[7]
    import datetime
    ex=datetime.datetime.strptime(dates[2],'%Y/%m/%d').date().isoformat()
    assert ex in line and D(re.search('10派([0-9.]+)',line)[1])==10*value
    ds[k]=dict(name=name,stock=code,rate=value,record=dates[1],ex=ex,payment=dates[3],line=line)
 assert '5.80元' in dense('cicc') and '经核查，中金公司认为' in dense('cicc')
 pos={x['name']:x for x in read(FUN/'positions.json')}
 fii=D(pos['工业富联']['endQty'])*ds['fii']['rate'];fiber=D(pos['烽火通信']['startQty'])*ds['fiber']['rate']
 bridge=read(FUN/'liquidity.json');lo=D(bridge['commonLower'][0]);hi=D(bridge['commonUpper'][1]);market=D(bridge['holdings'])
 assert ds['fiber']['ex']=='2024-07-12'
 assert abs(fii+fiber-D(bridge['received']))<5000
 center=D(bridge['bridge'])-D(bridge['received'])+fii
 minShift=lo-market-center
 assert 0<minShift<500000
 # The original sale proceeds and all other cash flow displays remain fixed except the rounded gross sales amount.
 # Use a feasible interval, never manufacture a replacement transaction.
 upperRoom=min(D(bridge['tradeRange'][1]),D(bridge['salesTotal'])+500000)-D(bridge['salesTotal'])
 print('dividends',ds,center,minShift,hi-market-center,upperRoom)
 return dict(dividends=ds,fii=fii,fiberApprox=fiber,opening='2024-07-12 close',centralCashIfOpeningIncludesFiber=center,market=market,navFloor=lo,navCeiling=hi,minExtra=minShift,maxExtra=hi-market-center,grossRoundingHeadroom=upperRoom)
def checks():
 for x in read(R/'registered.json')+read(R/'external.json')+[read(R/'early.json')]:assert sha(S/x['key'])==x['sha256']
 out=dict(wuliangye=revisions(),moutai=moutai(),fund=fund())
 save(R/'sources.json',out)


def quarter():
 from pypdf import PdfReader
 from decimal import ROUND_HALF_UP
 urls={'q3_original.pdf':'https://static.cninfo.com.cn/finalpage/2025-10-31/1224774300.PDF','q3_revised.pdf':'https://static.cninfo.com.cn/finalpage/2026-04-30/1225273123.PDF'}
 docs=[];w=read(R/'sources.json')['wuliangye']
 sys.path.insert(0,str(Path('../fleLogs/solver').resolve()))
 import pymupdf
 metrics={}
 for i,(k,u) in enumerate(urls.items()):
    src=fetch(dict(key=k,url=u));docs.append(src)
    p=S/k
    text=PdfReader(p).pages[0].extract_text()
    (R/(p.stem+'.txt')).write_text(text)
    with pymupdf.open(p) as d:d[0].get_pixmap(matrix=pymupdf.Matrix(.95,.95)).save(str(R/(p.stem+'.png')))
    print(k,[(l[:110]) for l in text.splitlines() if ',' in l][:5])
    for metric in ('N','R'):
        exp=w['quarterly'][metric]['quarters'][2]
        v=D(exp['old' if not i else 'new'])
        assert num(v) in text and num(D(exp['cumulative'][i*2])) in text,(k,v)
        metrics.setdefault(metric,[]).append(v)
 def rd(x):return (D(x)/D(10**8)).quantize(D('0.1'),rounding=ROUND_HALF_UP)
 delta=metrics['N'][0]-metrics['N'][1]
 qs=w['quarterly']['N']['quarters']
 assert delta==-D(qs[2]['change'])
 residual=rd(-D(qs[2]['cumulative'][1]))-rd(-D(qs[0]['change']))-rd(-D(qs[1]['change']))
 e=next(z for z in w['expert'] if z['quarter']==3 and z['kind']=='reduction' and z['metric']=='N')
 assert D(e['expertYi'])==residual and rd(delta)!=residual
 eps=[]
 for pno,s in enumerate(pages('w_exchange')):
    for line in s.splitlines():
        if '每股收益' in line:
            a=list(map(D,re.findall(r'-?\d+\.\d+',line)))
            assert len(a)==3
            eps.append(dict(page=pno+1,values=a,diff=a[0]+a[1]-a[2]))
 print('Q3',metrics,delta,rd(delta),residual,'EPS',eps)
 save(R/'quarter.json',dict(docs=docs,actual=metrics,delta=delta,rounded=rd(delta),residual=residual,expert=e['expertYi'],eps=eps))

