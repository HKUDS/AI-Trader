from audit import *
from core import blob,locate,clean,dec
def annual():
 t=book('600519_贵州茅台_财务*20260930')['利润表'];out=[];repeats=[]
 for year in range(2019,2026):
    p=next((MA/'source').glob(f'*_{year}年年度报告*.pdf'))
    b=blob(p);text=(R/(p.name+'.txt')).read_text()
    pg,line=locate(text,r'^\s*合计\s+-?\d{1,3},\d{3},\d{3}\.\d{2}\s+-?[\d,]+\.\d{2}\s+-?[\d,]+\.\d{2}')[0]
    assert pg<14 and '非经常性损益' in clean(text[:text.index(line)])
    row=[dec(x) for x in line.split()[1:4]]
    j=year-2017
    assert str(t.cell(3,j).value)==str(year)+'年报'
    d=(DD(t.cell(30,j).value)-DD(t.cell(32,j).value))*10**6
    if year in (2021,2022,2023):
        assert row[year-2021]==D('-120958278.08')
        repeats.append([year,pg,line])
    out.append(dict(year=year,filing=b,page=pg,line=line,original=row[0],implied=d,delta=d-row[0],compatible=abs(d-row[0])<=100000))
 print('Direct comparisons',[(o['year'],o['page'],str(o['delta'])) for o in out],repeats)
 return out
def dividends():
 p=next(S.glob('*__关键公告索引.md'));raw=p.read_text().splitlines();d=[]
 for j,line in enumerate(raw,1):
    k=re.match(r'\| (\d+)-(\d+)-(\d+) \| 分红 \| .*每股派现([\d.]+)元，合计([\d.]+)百万元',line)
    if not k:continue
    y,m,day,per,total=k.groups();stamp=line.split('/finalpage/')[1][:10]
    file=next(R.glob('*实施公告_'+stamp+'.pdf.txt'));s=clean(file.read_text())
    values=[dec(t) for t in re.findall(r'\d{2},\d{3},\d{3},\d{3}(?:\.\d+)?',s)]
    actual=next(a for a in values if abs(a-DD(total)*10**6)<=50000)
    assert '每股现金红利'+per+'元' in s and f'{y}/{int(m)}/{int(day)}'*2 in s
    d.append(dict(line=j,per=per,day=f'{y}-{m}-{day}',total=total,closestPublished=actual))
 print('dividends',len(d))
 return d
def screens():
 a=annual();d=dividends();assert len(d)==11
 raw=read(R/'retrieval.json');miss=[x for x in raw if not x['hit']];peer=[x for x in miss if not x['doc'].startswith('600519')]
 for x in peer:
    delta=abs(DD(x['amount'])-DD(x['nearest']))
    assert 50000<delta<=55000
    x['lines']=locate((R/x['doc']).read_text(),re.escape(f"{DD(x['nearest']):,.2f}"))[:2]
 assert len(peer)==13
 dest=[v for v in miss if v['doc'].startswith('600519')];disp=[]
 for x in dest:
    if x['label']=='应收票据及应收账款':
        year=x['y'];first,second={'2022':('105,453,212.00','20,937,144.00'),'2024':('1,984,407,967.50','18,974,192.75')}[year]
        original=(R/x['doc']).read_text()
        assert first in original and second in original and abs(dec(first)+dec(second)-DD(x['amount']))<=50000
        disp.append([x['cell'],'two subitems',first,second]);continue
    later=next(R.glob('600519*2023年年度报告*.txt')).read_text()
    matches=[v for v in re.findall(r'(?<![\d,])-?\d{1,3}(?:,\d{3})+\.\d\d',later) if abs(dec(v)-DD(x['amount']))<=50000]
    disp.append([x['cell'],x['label'],matches[:1]])
 print('screen',disp)
 save(R/'additional.json',dict(cross=a,div=d,peerRounding=peer,mtOther=disp))
if __name__=='__main__':screens()
