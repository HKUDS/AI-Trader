from listing import *
from decimal import Decimal as D
def num(v):return D(v.replace(',',''))
def pdf(n):return Path(str(n)+'.txt').read_text().split('\f')
def compact(s):
 s=re.sub(r'(\.\d\d)(?=\s*[-\d])',r'\1@',s)
 return re.sub(r'\s','',s)
def collect(n,marker):
 pages=pdf(n)
 for j,p in enumerate(pages):
    txt=compact(p)
    key=re.search(marker,txt)
    if not key:continue
    tail=txt[key.end():key.end()+183]
    vals=re.findall(r'-?\d{1,3}(?:,\d{3})+\.\d\d',tail)
    if not vals:continue
    return [j+1,list(map(num,vals)),txt[max(0,key.start()-90):key.end()]]
 raise ValueError((n,marker))
def summary(x):
 annual='年年度报告' in x['n'];aid=x['announcementId']
 markers={'营业收入':r'营业收入(?:（元）)?(?=\d+,)','归母净利润':r'归属于上市公司股东的净利润(?:（元）)?(?=\d+,)','扣非归母净利润':r'归属于上市公司股东的扣除非经常性损益后?的?净利润(?:（元）)?(?=\d+,)','经营现金流净额':r'经营活动产生的现金流量净额(?:（元）)?(?=-?\d+,)','资产总计':r'总资产(?:（元）)?(?=\d+,)','归母权益':r'归属于上市公司股东的净资(?:产(?:（元）)?)?(?=\d+,)'}
 rows={}
 for label,pattern in markers.items():
    page,vals,head=collect(aid,pattern)
    rows[label]=dict(page=page,values=vals,head=head)
 h=rows['营业收入']['head']
 labels=re.findall('调整前|调整后',h)
 if not labels:typ=['当前','同期']+(['同期'] if annual else [])
 elif len(labels)==2 and annual:typ=['当前','同期']+labels
 elif len(labels)==5:typ=['当前',labels[0],labels[1],labels[-2],labels[-1]]
 elif len(labels)==4:typ=['当前']+labels
 elif not annual:typ=['当前']+labels[:2]
 else:raise ValueError(h)
 for k,t in rows.items():
    t.pop('head');t['values']=t['values'][:len(typ)]
    assert len(t['values'])==len(typ),(aid,k,h,t)
 return dict(n=x['n'],code=x['code'],day=x['day'],id=aid,annual=annual,columns=typ,rows=rows)
def inspect():
 sets=read('external.json');register=[]
 for r in sets:
    if '年年度报告' not in r['n'] and '半年度报告' not in r['n']:continue
    try:s=summary(r)
    except Exception as exc:print('bad',r['n'],exc);continue
    if '调整前' in s['columns']:print('adjusted',s['n'],s['columns'])
    register.append(s)
 save('official.json',register)
 print('reviewed',len(register))
 if len(register)!=54:raise ValueError('incomplete')
def image():
 doc=pymupdf.open('1223414537.pdf')
 for i in [4]:
    page=doc[i]
    page.get_pixmap(matrix=pymupdf.Matrix(1.6,1.6),clip=pymupdf.Rect(20,172,page.rect.width-20,610)).save('fen.png')
 get('https://static.cninfo.com.cn/finalpage/2025-04-30/1223414564.PDF','summary.pdf')
 doc2=pymupdf.open('summary.pdf')
 for p in doc2:
    if '8,095,872' in p.get_text():
        p.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save('abstract.png')
        print('摘要',p.number+1)
if __name__=='__main__':image();inspect()

