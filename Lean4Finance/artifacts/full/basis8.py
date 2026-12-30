"""Source-based conditions for ratios, quoted targets, dated transitions and margins."""
from audit import *
from model import F,rat
import datetime,math,ast
V=BASE/'v8'
def date(s):
 for pattern in ('%B %d, %Y','%b %d, %Y','%m/%d/%Y'):
    try:return datetime.datetime.strptime(s.replace('.','').strip(),pattern).date().isoformat()
    except ValueError:pass
def issuer():
 from lxml import html
 rows=[]
 for i,url in enumerate(read(V/'sources.json')):
    f=V/f'issuer{i}.html';raw=f.read_text()
    page=html.fromstring(f.read_bytes())
    published=date(re.search(r"'PublishDate','View','([^']+)'",raw)[1])
    assert 'NVIDIA' in raw
    end=re.search(r'quarter ended\s+([A-Za-z]+ \d{1,2}, 20\d{2})',raw,re.I)
    assert end and published and date(end[1])<published,url
    candidates=[]
    for t in page.xpath('//table'):
        text=' '.join(t.text_content().split()).lower()
        if 'weighted average shares used in per share computation' not in text or 'three months ended' not in text:continue
        lines=[[' '.join(td.text_content().split()) for td in tr.xpath('./td|./th') if td.text_content().strip()] for tr in t.xpath('.//tr')]
        def nums(r):return [int(x.replace(',','')) for x in r if re.fullmatch(r'[\d,]+',x)]
        shares=[nums(r)[0] for r in lines if r and r[0]=='Diluted' and nums(r) and nums(r)[0]>0]
        sales=[nums(r)[0] for r in lines if r and r[0]=='Revenue' and nums(r)]
        if shares and sales:candidates.append((shares[0],sales[0]))
    assert len(set(candidates))==1,(url,candidates)
    shares,sales=candidates[0];rows.append(dict(quarter=date(end[1]),published=published,url=url,sha=sha(f),sharesM=shares,salesM=sales))
 seal(V/'issuer.json',rows)
 print(rows)
def eps(t):
 return F(1,2*10**len(t.partition('.')[2]))
def number(t):return F(t.replace(',',''))
def band(t):return number(t)-eps(t),number(t)+eps(t)
def scaled(t):
 m=re.fullmatch(r'\$?([\d,]+(?:\.\d+)?)([KMBT]?)',t)
 if not m:return None
 unit=10**{'':0,'K':3,'M':6,'B':9,'T':12}[m[2]]
 return number(m[1])*unit,eps(m[1])*unit
def capital(b):
 # Identify table rows by label + spatially aligned TTM heading, independent of document or row ID.
 quotes=[];caps=[];data={}
 for i,(p,bb,t) in enumerate(b):
    m=re.fullmatch(r'(?:Share |Stock )?Price\s*[-:]\s*([a-zA-Z]+\.? \d+, \d{4})\s+\$?([\d,.]+)',t,re.I)
    if m and date(m[1]):quotes.append((p,i,number(m[2]),date(m[1])))
    m=re.fullmatch(r'Market Cap(?:italization)?\s+\$?([\d,.]+[KMBT])',t,re.I)
    if m:caps.append((p,i,scaled(m[1].upper())))
    if not bb:continue
    tag={'revenue':'sales','sales':'sales','free cash flow':'fcf','ps ratio':'ps','price/fcf':'pfcf','p/s':'ps','p/fcf':'pfcf'}.get(t.lower())
    if not tag:continue
    for j in range(i+1,min(i+26,len(b))):
        pg,box,v=b[j]
        if not box or pg!=p or abs(box[1]-bb[1])>3:break
        n=scaled(v)
        if not n:continue
        heads=[h for h in range(max(0,i-100),i) if b[h][0]==p and re.fullmatch(r'(TTM|LTM|20\d\d|Q[1-4] 20\d\d|[1-9]Y|LAST QTR\.?)',b[h][2].upper()) and b[h][1][1]<box[1] and abs(b[h][1][2]-box[2])<5]
        if heads and b[heads[-1]][2].upper() in ('TTM','LTM'):data.setdefault((p,tag),[]).append((i,j,heads[-1],*n))
 results=[]
 for p,j,price,cutoff in quotes:
    same=[v for v in caps if v[0]==p]
    if len(same)!=1 or len(quotes)!=1:continue
    _,c,(cap,rad)=same[0]
    if not any('USD' in row[2] for row in b if row[0]==p):continue
    available=read(V/'issuer.json') if (V/'issuer.json').exists() else []
    q=sorted([a for a in available if a['published']<=cutoff],key=lambda a:a['quarter'])[-4:]
    days=lambda t:datetime.date.fromisoformat(t).toordinal()
    complete=len(q)==4 and all(80<=days(y['quarter'])-days(x['quarter'])<=100 for x,y in zip(q,q[1:])) and 0<=days(cutoff)-days(q[-1]['published'])<100
    revenue=data.get((p,'sales'),[])
    tie=complete and len(revenue)==1 and abs(sum(x['salesM'] for x in q)*10**6-revenue[0][3])<=revenue[0][4]+2*10**6
    shares=F(sum(x['sharesM'] for x in q)*10**6,4) if tie else None
    for typ,den in [('ps','sales'),('pfcf','fcf')]:
        if any(len(data.get((p,x),[]))!=1 for x in [typ,den]):continue
        u,v,h,total,e=data[p,den][0];l,n,th,mult,z=data[p,typ][0]
        if total<=e or price<=0 or mult<=z:continue
        wrong=(cap+rad)/(total-e)<mult-z or (cap-rad)/(total+e)>mult+z
        fits=bool(shares and abs(price*shares/total-mult)<=z)
        state='alternative' if fits and wrong else 'unresolved' if wrong else 'compatible'
        record=dict(kind='shareBasis',metric=typ,ids=[j,c,u,v,h,l,n,th],valueLine=n,guard='市值与每股指标必须采用同一股数、币种和时点，才能约去股数',cutoff=cutoff,quoted=float(mult),aggregate=float(cap/total),spotShares=float(cap/price),status=state,issuerTie=tie)
        if shares:
            record.update(equivalentNumerator=str(price*shares),dilutedShares=float(shares),perShare=float(price*shares/total),filings=q)
            if fits:
                expr='('+rat(price)+' * (('+' + '.join(rat(a['sharesM']*1000000) for a in q)+') / 4) / '+rat(total)+')'
                record['prop']=rat(mult-z)+' ≤ '+expr+' ∧ '+expr+' ≤ '+rat(mult+z)
        results.append(record)
 return results
def forward(b):
 current=[];target=[];prices=[];values=[];body=[];foot=[]
 for i,(_,_,t) in enumerate(b):
    for m in re.finditer(r'(\d+\.\d+)[Xx]\s+forward\s+12.month earnings',t,re.I):
        if 'currently' in t.lower():current.append((i,m[1]))
        if 'target' in t.lower():target.append((i,m[1]))
    if m:=re.search(r'\$([\d.]+)\s*\(Stock Price as of ([\d/]+)',t):prices.append((i,m[1],date(m[2])))
    if m:=re.search(r'Price Target[^$]{0,35}\$([\d.]+)',t):values.append((i,m[1]))
    if m:=re.search(r'\$([\d.]+)\s+price target',t,re.I):body.append((i,m[1]))
    if 'price target' in t.lower() and (m:=re.search(r'as of ([\d/]+)',t)):foot.append((i,date(m[1])))
 if not all(len(x)==1 for x in [current,target,prices,values]):return []
 (i,c),(j,t),(h,p,dt),(q,a)=current[0],target[0],prices[0],values[0]
 if min(number(c),number(t))<=max(eps(c),eps(t)):return []
 l,u=band(p);y,z=band(c);targetLo,targetHi=band(t)
 lo,hi=l*targetLo/z,u*targetHi/y
 v=number(p)*number(t)/number(c)
 strict=hi<band(a)[0] or lo>band(a)[1]
 other=next(((n,tok) for n,tok in body if number(tok)==number(a) and eps(tok)>eps(a)),None)
 fits=bool(other and abs(v-number(a))<=eps(other[1]))
 r=dict(kind='forwardBasis',ids=[i,j,h,q]+[x for x,y in foot]+([other[0]] if other else []),valueLine=q,guard='同一前瞻盈利、同一估值时点及目标价发布精度',priceDate=dt,targetDates=[y for x,y in foot],recalculation=float(v),fine=a,coarse=other[1] if other else None,displayCompatible=fits,interval=[float(lo),float(hi)],status='ambiguous' if strict else 'compatible')
 if fits:
    r['prop']=' ∧ '.join([rat(number(a)-eps(other[1]))+' ≤ '+rat(number(p))+' * '+rat(number(t))+' / '+rat(number(c)), rat(number(p))+' * '+rat(number(t))+' / '+rat(number(c))+' ≤ '+rat(number(a)+eps(other[1]))])
 return [r]


def disclosure(b):
 results=[]
 # Join columns on spatial table headers and the row's economics, never on a fixed page or issuer template.
 books=collections.defaultdict(dict)
 for i,(pg,box,t) in enumerate(b):
    if not box:continue
    match=re.fullmatch(r'(EBITDA|NET (?:PROFIT|INCOME)|REVENUES?|SALES|EBITDA MARGIN|NET (?:PROFIT )?MARGIN)\s*(?:\(%\)|%)?',t.strip(),re.I)
    if not match:continue
    txt=match[1].upper()
    name=('ebitda' if txt.startswith('EBITDA') else 'net' if txt.startswith('NET') else 'sales')+('Margin' if 'MARGIN' in txt else '')
    for j in range(i+1,min(i+24,len(b))):
        p,r,v=b[j]
        if not r or p!=pg or abs(r[1]-box[1])>3:break
        if not re.fullmatch(r'\d[\d,]*(?:\.\d+)?%?',v):continue
        # Select just one nearby annual period heading and require identical unit block.
        heads=[k for k in range(max(0,i-450),i) if b[k][0]==pg and b[k][1] and abs(b[k][1][2]-r[2])<=10 and re.fullmatch(r'(?:FY|CY)\s?20\d\d(?:\s*\([AFE]\)|[AFE])?',b[k][2],re.I)]
        if not heads:continue
        h=heads[-1];books[pg,h][name]=(i,j,v.rstrip('%'))
 for (pg,h),rows in books.items():
    if 'sales' not in rows:continue
    for tag in ('net','ebitda'):
        if tag not in rows or tag+'Margin' not in rows:continue
        a,u,x=rows[tag];c,v,y=rows['sales'];e,w,z=rows[tag+'Margin']
        if min(number(x),number(y))<=1 or not ('%' in b[e][2] or '%' in b[w][2]):continue
        low,high=band(x);sl,sh=band(y);ml,mh=band(z)
        left=low*100/sh;right=high*100/sl
        if right>=ml and left<=mh:continue
        value=number(x)*100/number(y)
        step=eps(z)*2
        rnd=lambda a,d:int(a/d+F(1,2))*d
        double=rnd(rnd(value,step/10),step)==number(z)
        expr=(rat(high)+' * 100 < '+rat(ml)+' * '+rat(sl)) if right<ml else (rat(low)+' * 100 > '+rat(mh)+' * '+rat(sh))
        results.append(dict(kind='margin',metric=tag,period=b[h][2],ids=[h,a,u,c,v,e,w],valueLine=w,denominator=v,numerator=u,computed=float(value),reported=float(number(z)),range=[float(left),float(right)],doubleRounding=double,status='roundingBoundary' if double else 'sourceCandidate',guard='同一财年、销售范围和利润定义；按一次末位舍入核对',prop=expr))
 return results
def growth(b):
 # Specific evidence pattern: a dated forecast series and an explicit CAGR span.
 results=[]
 for i,(p,_,text) in enumerate(b):
    m=re.search(r'([\d.]+)%\s+CAGR\s+from (?:fiscal |FY)(\d{4}) to (?:fiscal |FY)(\d{4})',text,re.I)
    if not m:continue
    rate,y1,y2=m[1],int(m[2]),int(m[3]);years=y2-y1
    if not (1<=years<=10):continue
    ids=[j for j in range(max(0,i-10),i+1) if b[j][0]==p]
    sample=' '.join(b[j][2] for j in ids)
    found={}
    for hit in re.finditer(r'\$([\d.,]+) (million|billion) in (?:fiscal |FY)(\d{4})|(?:fiscal |FY)(\d{4}) [^.$]{0,46}?(?:to |of )\$([\d.,]+) (million|billion)',sample,re.I):
        key=int(hit[3] or hit[4]);found[key]=(hit[1] or hit[5],hit[2] or hit[6])
    if y1 not in found or y2 not in found or found[y1][1]!=found[y2][1]:continue
    a=found[y1][0];z=found[y2][0]
    l,u=band(a);f,t=band(z);rl,ru=band(rate);rl=1+rl/100;ru=1+ru/100
    if l<=0 or not (l*rl**years>t or u*ru**years<f):continue
    earlier=found.get(y1-1)
    matches=bool(earlier and earlier[1]==found[y1][1] and number(earlier[0])*rl**(years+1)<=number(z)<=number(earlier[0])*ru**(years+1))
    lower=l*rl**years>t
    results.append(dict(kind='growthPeriod',valueLine=i,ids=ids,reported=float(rate),start=y1,end=y2,years=years,firstGrowthYearFits=matches,computed=100*(float(number(z)/number(a))**(1/years)-1),status='ambiguousBase' if matches else 'sourceCandidate',guard='标注期初至期末与首个增长年度分开',prop=rat(l if lower else u)+' * '+ ' * '.join([rat(rl if lower else ru)]*years)+(' > '+rat(t) if lower else ' < '+rat(f))))
 return results
def probes(blocks):
 return capital(blocks)+forward(blocks)+disclosure(blocks)+growth(blocks)
def qualified(ir,proposal,diagnostics,flags):
 conditional=[];meta={};restricted={x[0] for x in flags}
 specs={str(x[0]).lstrip('r'):x for x in proposal.get('conditions',[]) if isinstance(x,list) and len(x)==4}
 for typ in ('rules','tests'):
    retain=[]
    for r in ir[typ]:
        n=r['id'];names=r['names'];vs=[ir['vars'][x] for x in names]
        links={o['block'] for v in vs for o in v['obs']}
        reasons=[];scope=specs.get(n[1:]) if typ=='rules' else None
        if scope and scope[1]=='conditional':reasons.append('作者未明确给出等价条件')
        if set(names)&restricted:reasons.append('观测精度或来源未核实')
        if any(x['kind']=='shareBasis' and x['valueLine'] in links and any(y['dimension'][0]==1 and y['dimension'][1]==0 for y in vs) for x in diagnostics):
            reasons.append('每股量与总额换算需同股数')
        if any(x['kind']=='forwardBasis' and x['valueLine'] in links for x in diagnostics):
            reasons.append('目标价报价步长及远期盈利时点待确认')
        desc=' '.join([r['title']]+[v['metric'] for v in vs])
        if re.search(r'market cap|市值',desc,re.I) and re.search(r'price.?/|p.?/|市销率|市盈率|市现率|P[ES] ratio',desc,re.I) and not any(tuple(v['dimension'])==(0,1) for v in vs):
            reasons.append('缺少独立股数换算依据')
        if any(re.search(r'FY\d|财年',v['period'],re.I) for v in vs) and any(re.search(r'CY\d|自然年',v['period'],re.I) for v in vs):
            reasons.append('需财年与自然年桥接')
        bases=[proposal.get('basis',{}).get(x) for x in names] if isinstance(proposal.get('basis'),dict) else []
        if len({x[1] for x in bases if isinstance(x,list) and len(x)>1 and isinstance(x[1],str) and x[1].lower() not in ('unknown','n/a','na','无','')})>1:reasons.append('股数基础不同')
        meta[n]=dict(scope=scope,basis=bases,requires=reasons)
        if reasons:conditional.append(r)
        else:retain.append(r)
    ir[typ]=retain
 return meta,conditional

