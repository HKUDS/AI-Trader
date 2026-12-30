from collect import *
from core import blob
from openpyxl.utils import get_column_letter as col
from itertools import groupby
C=['贵州茅台','五粮液','洋河股份','山西汾酒','泸州老窖'];mt=C[0]
# Key financial data in the report overview; currency yuan
labels={'归母净利润':r'归属于上市公司股东的净利润','扣非归母净利润':r'归属于上市公司股东的扣除非经常性损益后?的?净利润','经营现金流净额':r'经营活动产生的现金流量净额','归母权益':r'归属于上市公司股东的净资产','资产总计':r'总资产','营业收入':r'营业收入'}
number=r'-?\d{1,3}(?:,\d{3}){2,}\.\d\d'
def clean(s):return re.sub(r'\s','',s)
def raw(s):return DD(s.replace(',',''))
def report(r):
 text=Path(r['txt']).read_text()
 assert sha(Path(r['txt']))==r['textsha']
 return text
def tables():
 data=[];errors=[]
 for r in read(R/'reports.json'):
    period=r['period'];c=r['company'];year=period[:4];ann=period.endswith('FY')
    if not (ann or period.endswith('H1')):continue
    src=report(r).split('\f')[:15];t=clean('\f'.join(src))
    # break across PDF line wraps, retaining separators between amounts
    head=''.join(re.sub(r'(\.\d{2})\s+(?=[-]?\d)',r'\1|',s) for s in src)
    h=clean(head).replace('−','-')
    h=re.sub(r'(\.\d\d)(?=\d{1,3},)',r'\1|',h)
    if c=='洋河股份' and period=='2023FY':h=h.replace('归属于上市公司股东的净资51,','归属于上市公司股东的净资产51,')
    for k,pattern in labels.items():
        pat=pattern+r'(?:（元）|\(元\))?(?=-?\d{1,3},)'
        found=re.search(pat,h)
        if not found:
            errors.append([r['n'],k,'absent']);continue
        span=h[found.end():found.end()+178]
        nums=re.findall(number,span)
        if not nums:errors.append([r['n'],k,'no amount']);continue
        count=3 if ann else 2
        hdr=h[max(0,found.start()-920):found.start()]
        flag='调整前' in hdr and '调整后' in hdr
        if flag:count=4 if ann and c=='山西汾酒' and year=='2024' else 5 if ann else 3
        if len(nums)<count:
            errors.append([r['n'],k,span[:130]]);continue
        vals=list(map(raw,nums[:count]))
        pg=next((j+1 for j,p in enumerate(src) if nums[0] in clean(p)),0)
        data.append(dict(company=c,period=period,pub=r['day'],file=r['n'],key=k,page=pg,values=vals,flag=flag,header=hdr[-170:]))
 save(R/'overview.json',data);save(R/'errors.json',errors)
 print(len(data),'errors',len(errors),Counter(e[1] for e in errors))
 for x in errors[:10]:print(x)
 print(Counter((x['company'],x['period']) for x in data if x['flag']))
if __name__=='__main__':tables()

