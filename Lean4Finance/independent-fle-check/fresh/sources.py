import subprocess,zipfile,urllib.parse,sys,re,json,os
from pathlib import Path
from xml.etree import ElementTree as ET
from decimal import Decimal as D
sys.path.append(str(Path('../../lean_server/artifacts/fleLogs/solver').resolve()))
import pymupdf
U='https://www.moutaichina.com/mtgf/'
links={'q3':U+'articleFileDir/2022-10/17/544575.pdf','fy':U+'articleFileDir/2023-03/31/555219.pdf','next':U+'attachDir/2024/05/2024050717014512450.pdf','lz':'https://disc.static.szse.cn/download/disc/disk03/finalpage/2024-04-26/6e9523c0-5b34-473a-96d3-e3fa5e3752ed.PDF'}
root='https://raw.githubusercontent.com/MiniMax-AI/Finance-Last-Exam/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/'
def get(url,file):
 if not Path(file).exists():
    subprocess.run(['curl','-fsSL','--retry','2','--max-time','40',url,'-o',file+'.tmp'],check=True)
    Path(file+'.tmp').rename(file)
 return file
get(root+urllib.parse.quote('茅台_任务环境/食品饮料行业组/贵州茅台_600519/02_历史财务数据/600519_贵州茅台_利润表_按报告期_数据商导出_20260930.xlsx'),'income.xlsx')
with zipfile.ZipFile('income.xlsx') as z:
 t=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
 cells={c.get('r'):''.join(c.itertext()) for c in t.iter() if c.tag.endswith('}c')}
 print(cells['A1'],cells['A8'],[(k,cells[k+'3'],cells[k+'8'],cells[k+'9']) for k in 'FGHI'])
for name,url in links.items():
 p=get(url,name+'.pdf')
 doc=pymupdf.open(p)
 txt=[]
 for i,page in enumerate(doc):
    if i>=20:break
    part=page.get_text()
    txt.append(part)
    lines=[s.strip() for s in part.splitlines() if re.match(r'^(?:[1-9]\d?,\d{3},\d{3},\d{3}\.\d\d|\d{3},\d{3},\d{3}\.\d\d)$',s.strip())]
    if (name in ['fy','next'] and i in (4,5,6)) or (name=='q3' and i==0) or (name=='lz' and i==16):
        page.get_pixmap(matrix=pymupdf.Matrix(1.2,1.2)).save(f'{name}{i+1}.png')
 Path(name+'.txt').write_text('\f'.join(txt))
def fromrow(n,pg,pattern,count):
 page=Path(n+'.txt').read_text().split('\f')[pg-1]
 s=re.search(pattern,page,flags=re.S).end()
 return [D(x.replace(',','')) for x in re.findall(r'[0-9]{1,3}(?:,[0-9]{3})+\.\d{2}',page[s:])[:count]]
def toC(x):return D(x.replace(',',''))
a=fromrow('fy',6,r'归属于上市公司股\s*东的净利润',4)
annual=fromrow('fy',5,r'归属于上市公司股\s*东的净利润',1)[0]
nine=fromrow('q3',1,r'归属于上市公司股东的净\s*利润',2)[1]
prior=fromrow('next',5,r'归属于上市公\s*司股东的净利\s*润',3)
adj=prior[1]
assert sum(a)==annual==prior[2] and sum(a[:3])==nine
h,i=[D(cells[t])*10**6 for t in ('H8','I8')]
assert abs(i-adj)<50000 and abs(h-nine)<50000 and abs(i-annual)>50000
pm='https://static.cninfo.com.cn/finalpage/2023-10-21/1218110141.PDF'
d=pymupdf.open(get(pm,'q323.pdf'))
pr=[j+1 for j,page in enumerate(d) if '44,399,815,583.54' in page.get_text()]
print('prior comparator',pr)
notes={'quarters':a,'9m':nine,'original':annual,'restated':adj,'shift':adj-annual,'implied':i-h,'gap':i-h-a[-1],'residual':i-h-a[-1]-(adj-annual),'column':[cells[k] for k in ('H3','H8','H9','I3','I8','I9')],'prior9':pr}
lz=Path('lz.txt').read_text()
total=fromrow('lz',lz.split('营业收入（元）')[0].count(chr(12))+1,'营业收入（元）',1)[0]
q=lz.split('\f')[16]
other=[toC(s) for s in re.findall('其他收入\\s+([\\d,.]+)',q)[:3]]
assert len(set(other))==1
ch=fromrow('lz',11,'分销售模式',4)
assert ch[0]+ch[2]+other[0]==total
print(notes, 'Luzhou',total,ch,other)
pct=[s*100/total for s in (ch[0],ch[2],other[0])]
notes.update(exactPercent=pct,roundedSum=sum(z.quantize(D('.01')) for z in pct),residualPct=100-sum(z.quantize(D('.01')) for z in pct[:2]))
print('independent results',notes)
Path('independent.json').write_text(json.dumps(notes,indent=2,default=str))
