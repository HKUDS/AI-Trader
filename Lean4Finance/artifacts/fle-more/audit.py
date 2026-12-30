from pathlib import Path
import hashlib,re,sys,json,os,subprocess,csv,urllib.parse,zipfile,concurrent.futures
from lxml import etree as E
from decimal import Decimal as D
from collections import Counter,defaultdict
import openpyxl as xl
S=Path('inputs');S.mkdir(exist_ok=True)
R=Path('results');R.mkdir(exist_ok=True)
def read(p):return json.loads(Path(p).read_text())
def save(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,default=str,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
tree=read('../maotai/tree.json');pin=tree['sha'];assert pin=='d00e01870df20522841be5210b47d502f4e9642c'
items={x['path']:x for x in tree['tree'] if x['type']=='blob' and ('-long/environment/' in x['path'] or x['path'].endswith('instruction.md'))}
def get(n):
 x=items[n];key=(n.split('/')[-3] if 'maotai-valuation' in n else n.split('/')[1].split('-')[0])+'__'+n.split('/')[-1]
 if 'instruction.md' in n:key=n.split('/')[1]+'_'+n.split('/')[-2]+'.md'
 p=S/key
 url='https://raw.githubusercontent.com/MiniMax-AI/Finance-Last-Exam/'+pin+'/'+urllib.parse.quote(n)
 if not p.exists():
    tmp=p.with_suffix(p.suffix+'.part')
    subprocess.run(['curl','--retry','3','--max-time','210','-fsSL',url,'-o',str(tmp)],check=True)
    tmp.rename(p)
 b=p.read_bytes()
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==x['sha'],p
 return dict(key=key,source=n,sha=sha(p),blob=x['sha'],link='https://github.com/MiniMax-AI/Finance-Last-Exam/blob/'+pin+'/'+n)
def batch(name,pick):
 with concurrent.futures.ThreadPoolExecutor(5) as pool:res=list(pool.map(get,[n for n in items if pick(n)]))
 save(R/(name+'.json'),res);print(name,len(res),sum((S/z['key']).stat().st_size for z in res))
def dump(p):
 if p.suffix=='.docx':
    with zipfile.ZipFile(p) as z:r=E.fromstring(z.read('word/document.xml'))
    txt='\n'.join(''.join(t.itertext()) for t in r.findall('.//{*}p'))
 elif p.suffix=='.xlsx':
    txt=''
    for t in xl.load_workbook(p):
        txt+='####'+t.title+'\n'
        for j,row in enumerate(t.values):
            if any(v!=None for v in row):txt+=str(j+1)+'|'+ '|'.join(str(v) if v!=None else '' for v in row)+'\n'
 elif p.suffix=='.pdf':
    import pypdf
    txt='\f'.join(x.extract_text() for x in pypdf.PdfReader(p).pages)
 else:return
 (R/(p.name+'.txt')).write_text(txt)
def intro():
 batch('intro',lambda p: (any(x in p for x in ['canada-','samsonite-','us-megacap-']) and ((p.endswith('instruction.md') and '-long/' in p) or ('-long/environment/' in p and p.endswith(('.docx','.eml','.md','schema.json','.xlsx','neodata.csv')) and '合成' not in p))))
 for p in S.iterdir():
    dump(p)
 for p in S.glob('*'):
    if p.suffix in ['.md','.json']:print(p.name,re.findall('.{0,22}(?:模拟|合成|synthetic|anonymized|simulated|fictional|desensitized).{0,52}',p.read_text(),re.I)[:3])
def main():globals()[sys.argv[1]]()
def sources():
 batch('peers',lambda p:'/maotai-valuation-long/environment/' in p and p.endswith(('分产品收入.md','估值快照_20260930.md')))
 for p in Path('../maotai/source').glob('*.xlsx'):
    if not any(x in p.name for x in ['模板','前任','副本','同事']):dump(p)
 url='https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0313/2025031300065.pdf'
 p=S/'SamsoniteHK.pdf'
 if not p.exists():subprocess.run(['curl','-fsSL','--max-time','60',url,'-o',str(p)],check=True)
 dump(p);save(R/'issuer.json',dict(url=url,sha=sha(p)))
 print('HKEX',sha(p))
def archive():
 batch('reports',lambda p:'/maotai-valuation-long/environment/' in p and any(code+'_' in p for code in ['000568','000858','002304','600809']) and p.endswith('.pdf') and ('年年度报告' in p or '半年度报告' in p) and ('年年度报告' in p or '2026年半年度报告' in p or '2025年半年度报告' in p))
 for p in list(S.glob('*报告*.pdf'))+list(Path('../maotai/source').glob('*年年度报告*.pdf')):
    if not (R/(p.name+'.txt')).exists():dump(p)
 print('annual extracted')
MA=Path('../maotai')
def book(pt):
 p,=list((MA/'source').glob(pt+'.xlsx'))
 assert sha(p)==read(MA/'replay.json')['inputs']['source/'+p.name]
 return xl.load_workbook(p)
def DD(x):return D(str(x))
def arithmetic():
 mt=book('600519_贵州茅台_财务*20260930')
 ind=book('白酒行业数据_汇编')
 tbl=book('白酒可比公司*')
 allchecks=[]
 def record(key,v,limit,source):
    allchecks.append(dict(key=key,delta=v,limit=limit,source=source,ok=abs(v)<=limit))
 for i in range(4,14):
    y,b=ind['茅台基酒产量'][i][0:2]
    r=mt['产销量与基酒'][i]
    assert str(y.value)==str(r[0].value)
    record('tonnes',DD(b.value)*10000-DD(r[1].value),D('50.005'),[y.value,b.value,r[1].value,b.number_format])
 for sh in [mt['营业收入构成']]+[t for t in tbl if '分产品' in t.title]:
    sums=defaultdict(list)
    for i,row in enumerate(list(sh.values)[3:],4):
        y,*fields=row
        if not y:continue
        if len(fields)==5:dim,item,rev,cost,margin=fields
        else:dim='产品';item,rev,cost,margin=fields
        sums[str(y),dim].append((rev,cost))
        if cost is None or margin is None:continue
        a,b,m=map(DD,(rev,cost,margin))
        bound=D('5') if '万元' in sh['A1'].value and '百万' not in sh['A1'].value else D('.05')
        low=100-100*(b+bound)/(a-bound);hi=100-100*(b-bound)/(a+bound)
        record('margin',max(D(0),low-m,m-hi),D('.005'),[sh.title,i,y,item,a,b,m,low,hi])
    if sh.title=='营业收入构成':
        for y in sorted(set(k[0] for k in sums)):
            for n in [0,1]:
                if not all(t[n]!=None for k,l in sums.items() if k[0]==y for t in l):continue
                vals={k[1]:sum(DD(t[n]) for t in l) for k,l in sums.items() if k[0]==y}
                record('dimensions',max(vals.values())-min(vals.values()),D('.2'),[y,n,vals])
    if sh.title.startswith(('泸州','山西')):
        t=tbl[sh.title.split('_')[0]]
        for (y,dim),l in sums.items():
            for n,row in enumerate([5,6]):
                if any(v[n]==None for v in l):continue
                j=next(c.column for c in t[3] if str(c.value)==y)
                total=DD(t.cell(row,j).value)
                record('components',sum(DD(v[n]) for v in l)-total,(len(l)+1)*(D('5') if '山西' in sh.title else D('.05')),[sh.title,y,n,total])
 price=book('行情估值*')
 for i,row in enumerate(list(price['估值对比_20260930'].values)[3:],4):
    code,company,cls,mc,ttm,fw,_,earn,count,pb,*rest=row
    cls,mc,ttm,fw,earn,pb=map(DD,[cls,mc,ttm,fw,earn,pb])
    record('PE',mc-fw*earn,D('.05')+D('.05')*fw+(D('.0005') if fw.as_tuple().exponent==-3 else D('.00005'))*(earn+D('.05')),[company,i,mc,fw,earn])
    if company=='贵州茅台':continue
    sh=tbl[company];adj=D('0.01') if '单位：人民币万元' in sh['A1'].value else D(1)
    equity=DD(sh['G15'].value)*adj;shares=DD(sh['G16'].value)*{'总股本_万股':D('.01'),'总股本_百万股':D(1)}[sh['A16'].value]
    record('PB',mc-equity*pb,D('.05')+D('.05')*pb+D('.00005')*(equity+D('.05')),[company,i,mc,equity,pb])
    record('cap',mc-shares*cls,D('.05')+cls*D('.005'),[company,i,shares,mc,cls])
    for date in ['20250430','20260930']:
        peer=book(str(code)[:6]+'*'+date).active
        for j in range(4,17):
            assert peer.cell(j,1).value==sh.cell(j,1).value
            for c in range(2,peer.max_column+1):
                assert peer.cell(3,c).value==sh.cell(3,c).value
                u=DD(peer.cell(j,c).value)*(D('.01') if '单位：人民币万元' in peer['A1'].value and j!=16 else D(1))
                v=DD(sh.cell(j,c).value)*(adj if j!=16 else D(1))
                record('peer',u-v,0,[company,date,j,c,u,v])
 fresh={str(v[0])[:7]:v[2] for v in list(price['茅台月末收盘价'].values)[1:]}
 for d,v in list(book('茅台行情*').active.values)[3:]:
    record('close',DD(v)-DD(fresh[d]),0,[d,v,fresh[d]])
 save(R/'arithmetic.json',allchecks)
 print('checks',Counter(v['key'] for v in allchecks),'flags',Counter(v['key'] for v in allchecks if not v['ok']))
 for v in [r for r in allchecks if not r['ok']][:16]:print(v['key'],str(v['source'])[:115],v['delta'])

def chase():
 arithmetic()
 import bisect
 matches=[];mt=book('600519_贵州茅台_财务*20260930')
 for p in sorted(R.glob('*报告_*.pdf.txt')):
    ma=p.name.startswith('600519')
    year=re.search(r'_(20\d\d)年(半?)年度报告',p.name)
    if not year:continue
    y=year[1]+('H1' if year[2] else '')
    if y.endswith('H1') and y!='2026H1':continue
    a=p.read_text()
    nums=sorted(set(DD(x.replace(',','')) for x in re.findall(r'(?<![\d,])-?\d{1,3}(?:,\d{3})+\.\d\d',a)))
    if not nums:print('no numbers',p.name);continue
    if ma:tables=list(mt)[:3]
    else:tables=[book(p.name.split('_')[1]+'*20260930').active]
    for sh in tables:
        col=next(c.column for c in sh[3] if str(c.value).replace('年报','').replace('半年报','H1')==y)
        for i in range(4,sh.max_row+1):
            c=sh.cell(i,col);val=c.value;label=sh.cell(i,1).value
            if val is None or not isinstance(val,(int,float)):continue
            v=DD(val)*(D('.01') if '汾酒' in sh.title else 1)*10**6
            b=bisect.bisect_left(nums,v)
            near=min(nums[max(0,b-1):b+1],key=lambda z:abs(z-v))
            matches.append(dict(doc=p.name,sheet=sh.title,y=y,cell=c.coordinate,label=label,amount=v,nearest=near,hit=abs(v-near)<=50000))
 save(R/'retrieval.json',matches)
 print('raw numeric hit screening only',len(matches),Counter(m['sheet'] for m in matches if not m['hit']))
 print('miss peer',[(m['sheet'],m['y'],m['label'],m['amount']/1000000) for m in matches if not m['hit'] and '600519' not in m['doc']][:14])
 for p in R.glob('*2021年年度报告*.txt'):
    if '茅台' in p.name:print('2021 references',[(j+1,line) for j,pg in enumerate(p.read_text().split('\f')) for line in pg.splitlines() if '56,472.25' in line])

def releases():
 from lxml import html
 reg=read('../fle-next/results/registered.json')
 for item in sorted(reg,key=lambda x:x['key']):
    if 'exhibit991' not in item['key']:continue
    p=Path('../fle-next/raw')/item['key'];assert sha(p)==item['sha256']
    text=' '.join(html.fromstring(p.read_bytes(),parser=html.HTMLParser(encoding='utf-8')).text_content().split())
    (R/(p.name+'.txt')).write_text(text)
    print(p.name[:10],re.findall(r'.{0,15}(?:total revenue|revenue to be|revenues to be|revenue will be).{0,84}',text,re.I)[-2:])
def follow():
 for key,year in [('mt',2021),('mt',2022),('mt',2023)]:
    p=next(R.glob('600519*_'+str(year)+'年年度报告*.txt'))
    for i,t in enumerate(p.read_text().split('\f')):
        for line in t.splitlines():
            if any(x in line for x in ['52,556,464','52,581,102','52,460,144','52,435,506','-24,637,756','5.65万吨','56,472.25','5.2万吨']):print(year,i+1,line[:120])
 for m in ['2022年年度报告','2024年年度报告']:
    p=next(R.glob('600519*_'+m+'*.txt'))
    print(m,[(i+1,l[:82]) for i,t in enumerate(p.read_text().split('\f')) for l in t.splitlines() if '应收票据 ' in l or '应收账款 ' in l][:4])

def payouts():
 batch('div',lambda p:'/maotai-valuation-long/environment/' in p and ('实施公告' in p or '关键公告索引' in p))
 for d in read(R/'div.json'):
    p=S/d['key'];dump(p)
    if p.suffix=='.pdf':
        t=re.sub(r'\s','',(R/(p.name+'.txt')).read_text())
        print(p.name[-14:],re.findall(r'(?:股为基数|现金红利|共计派发|共派发|合计派发|现金分红)[^。]{0,43}',t)[:3],re.findall(r'[\d,]{12,}\.\d+元',t)[:1])

def bind():
 import core
 core.bind()
def lock():
 import proof
 proof.lock()
def kernel():
 import proof
 proof.verify()
def finish():
 import finish as pack
 pack.run()
if __name__=='__main__':main()
