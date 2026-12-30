from audit import *
from fractions import Fraction as F
from lxml import html
def clean(t):return re.sub(r'\s+','',t)
def dec(x):return D(x.replace(',',''))
def locate(txt,pattern):
 return [(i+1,l.strip()) for i,t in enumerate(txt.split('\f')) for l in t.splitlines() if re.search(pattern,l)]
def blob(p):
 b=p.read_bytes();val=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
 n,=[k for k,d in items.items() if d['sha']==val and k.endswith('/'+p.name)]
 return dict(file=p.name,sha=sha(p),blob=val,link='https://github.com/MiniMax-AI/Finance-Last-Exam/blob/'+pin+'/'+n)
def mt():
 t=book('600519_贵州茅台_财务*20260930');sh=t['利润表'];origin=sh['A1'].value
 assert '各年为次年年报中的上年同期数' in origin and sh['D3'].value=='2021年报'
 assert sh['A30'].value=='归母净利润' and sh['A32'].value=='扣非归母净利润'
 cells=[DD(sh[i].value)*10**6 for i in ('D30','D32')]
 obs={};evidence={}
 for y in [2021,2022,2023]:
    p=next((MA/'source').glob(f'*_{y}年年度报告*.pdf'))
    txt=(R/(p.name+'.txt')).read_text()
    pair=[]
    for pattern in ['52,460,144,378','52,581,102,656']:
        num,l=locate(txt,pattern)[0]
        vals=re.findall(r'\d{2},\d{3},\d{3},\d{3}\.\d\d',l)
        pair.append(list(map(dec,vals)))
        assert num in (5,6) and '2021' in txt.split('\f')[num-1]
    obs[y]=dict(page=num,table=pair)
    if y==2023:assert '调整后调整前' in clean(txt.split('\f')[num-1])
    if y==2021:
        prod=locate(txt,r'茅台酒\s+56,472\.25')[0];factory=locate(txt,r'茅台酒制酒车间\s+42,742\.50')[0]
        assert '56,472.25' in factory[1] and '产量（吨）' in clean(txt.split('\f')[prod[0]-1])
        evidence.update(prod=prod,factory=factory)
    evidence[str(y)]=blob(p)
 print('annual',obs)
 before=[x[1] for x in obs[2022]['table']];after=[x[-2] for x in obs[2023]['table']]
 assert [x[0] for x in obs[2021]['table']]==before==[x[-1] for x in obs[2023]['table']]
 assert before[0]-after[0]==before[1]-after[1]
 compare=[[abs(a-b)<=50000 for a,b in zip(cells,z)] for z in (before,after)]
 assert compare==[[True,False],[False,True]]
 p=next((MA/'source').glob('600519_贵州茅台_财务*20260930.xlsx'))
 evidence['export']=blob(p)
 c=t['产销量与基酒'];assert '茅台酒基酒产量（吨）' in c['B3'].value and str(c['A9'].value)=='2021'
 value=DD(c['B9'].value);assert f'{value:,.2f}' in evidence['prod'][1]
 series=[]
 for p in (MA/'source').glob('白酒行业数据*'):
    sh=book(p.stem)['茅台基酒产量']
    assert '万吨' in sh['B3'].value and str(sh['A9'].value)=='2021'
    series.append([blob(p),sh['B9'].value])
 assert len(series)==2 and all(str(z[1])=='5.2' for z in series)
 return dict(books=series,tons=value,share=D(1)-52000/value,origin=origin,reported=cells,before=before,after=after,matches=compare,nonrecurring=before[0]-before[1],mixed=cells[0]-cells[1],annual=obs,refs=evidence)
def meta():
 snap=next(S.glob('us__公开*.md')).read_text().splitlines()
 blocks=sorted(R.glob('*exhibit991.htm.txt'))
 reg=read('../fle-next/results/registered.json')
 for b in blocks:
    item=next(i for i in reg if i['key']==b.stem)
    p=Path('../fle-next/raw')/b.stem
    assert sha(p)==item['sha256'] and ' '.join(html.fromstring(p.read_bytes(),parser=html.HTMLParser(encoding='utf-8')).text_content().split())==b.read_text()
 q3=next(R.glob('2025-10-29*htm.txt')).read_text()
 assert 'Total revenue$51,242' in q3 and 'Advertising$50,082' in q3 and 'Family of Apps50,772' in q3
 assert '$18.64 billion, compared to the reported net income of $2.71 billion' in q3 and '$15.93 billion' in q3
 assert '17% in net income to $15.44 billion' in snap[22]
 pairs=[]
 for i,(k,b) in enumerate(zip(blocks,blocks[1:])):
    lo,hi=[int(D(x)*1000) for x in re.search(r'total revenue to be in the range of \$([0-9.]+)-([0-9.]+) billion',k.read_text()).groups()]
    actual=int(re.search(r'Total revenue\$([\d,]+)',b.read_text())[1].replace(',',''))
    pairs.append(dict(guide=k.stem,release=b.stem,lo=lo,hi=hi,rev=actual))
 recent=pairs[-10:];mean=sum(F(x['rev']*2,x['hi']+x['lo'])-1 for x in recent)*10
 print('guide 10',float(mean),'min',min(2*x['rev']-x['hi']-x['lo'] for x in recent))
 assert '3.7%' in snap[104] and len(recent)==10
 rows=[]
 for pat,base,usd,pct in [('revenue growth of 23.8%',51242,'63.42','23.8'),('63.24 billion',51242,'63.24','23.42'),('61.808 billion',50082,'61.808','23.41'),('62.866 billion',50772,'62.866','23.82'),('63.35B',51242,'63.35','23.6'),("Estimate for Q3 (Revenue)",51242,'63.4','24.0'),("Estimate for Q4 (Revenue)",59893,'73.6','23')]:
    idx,line=next((j+1,t) for j,t in enumerate(snap) if pat in t)
    assert '$'+usd in line and pct+'%' in line
    if base==59893:assert 'Total revenue$59,893' in next(R.glob('2026-01-28*htm.txt')).read_text()
    u=D(usd);v=D(pct);eu=D(5).scaleb(u.as_tuple().exponent-1);ev=D(5).scaleb(v.as_tuple().exponent-1)
    a,b=(u-eu)*1000,(u+eu)*1000
    l,h=(D(base)-D('.5'))*(1+(v-ev)/100),(D(base)+D('.5'))*(1+(v+ev)/100)
    rows.append(dict(line=idx,base=base,amount=usd,pct=pct,amountInterval=[a,b],impliedByPct=[l,h],compatible=max(l,a)<=min(h,b),central=(u*1000/base-1)*100))
 print('Meta',[(x['line'],x['compatible'],round(x['central'],4)) for x in rows])
 return dict(checks=rows,history=recent,average=float(mean),incomeReportedGrowth=(D('15.44')/D('2.709')-1)*100,incomeAdjustedGrowth=(D('15.44')/D('18.64')-1)*100)
def sam():
 text=(R/'SamsoniteHK.pdf.txt').read_text()
 src=next(R.glob('samsonite__01*txt')).read_text()
 xs=[]
 for name,share,growth,num in [('Samsonite',52,'+3.3','1,866.6'),('TUMI',24,'-0.8','860.2'),('American Tourister',17,'-6.1','597.3')]:
    assert str(share)+'%' in src and growth+'%' in src
    pg,line=locate(text,'^'+name+r'\s+'+re.escape(num)+r'\s+[\d.]+ %')[0]
    assert (growth[1:] if growth[0]=='+' else '('+growth[1:]+')')+'%' in clean(line)
    assert abs(dec(num)*100/D('3588.6')-share)<D('.5')
    xs.append(dict(page=pg,line=line,reportedShare=share,amount=dec(num),growth=growth))
 assert '35.886' in src and '3,588.6' in text and '93%' in src and '3,324.1' in text
 print('brands',xs)
 return xs
def bind():
 m=mt();u=meta();s=sam()
 save(R/'core.json',dict(moutai=m,meta=u,sam=s))

