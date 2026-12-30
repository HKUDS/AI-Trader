from audit import *
from lxml import html
sources={
 'w_exchange.pdf':'https://disc.static.szse.cn/disc/disk03/finalpage/2026-04-30/fa947a59-9cc8-40c5-aac9-33e1b86f39e3.PDF',
 'w_revised.pdf':'https://disc.static.szse.cn/disc/disk03/finalpage/2026-04-30/3fe80d08-f720-4b86-9f0b-104e6ff9582f.PDF',
 'fii.pdf':'https://static.cninfo.com.cn/finalpage/2024-08-08/1220814897.PDF',
 'fiber.pdf':'https://epaper.stcn.com/pic/202407/05/6e92f3469a72ad3cd376a179fdb30fa0.pdf',
 'cicc.pdf':'https://static.cninfo.com.cn/finalpage/2024-08-08/1220814898.PDF',
 'mt24.pdf':'https://www.moutaichina.com/mtgf/attachDir/2025/04/2025040817542019660.pdf',
 'mt25.pdf':'https://www.moutaichina.com/mtgf/articleFileDir/2026-04/17/07cf01cc11a14ea18cfadf9ebe2a4eb3.pdf'}
expert='https://vip.stock.finance.sina.com.cn/q/go.php/vReport_Show/kind/lastest/rptid/831454980285/index.phtml'
def pages(k):
 return [p for p in (R/(k+'.txt')).read_text().split('\f') if p.strip()]
def pdf():
 def ext(k):
    try:r=fetch(dict(key=k,url=sources[k]));return r
    except Exception as e:print(k,str(e)[0:118]);return None
 with concurrent.futures.ThreadPoolExecutor(6) as pool:reg=list(pool.map(ext,sources))
 for p in sorted(S.glob("*.pdf")):
    if not p.read_bytes().startswith(b'%PDF'):continue
    from pypdf import PdfReader
    (R/(p.stem+'.txt')).write_text('\f'.join((page.extract_text() or ' ') for page in PdfReader(p).pages))
    print(p.name,sha(p)[:10],len(pages(p.stem)))
 p=S/'expert.htm'
 if not p.exists():
    subprocess.run(['curl','--max-time','35','-fsSL',expert,'-o',str(p)],check=True)
 data=p.read_bytes()
 for en in ['utf-8','gb18030','gbk']:
    try:t=html.fromstring(data.decode(en)).text_content()
    except:continue
    if '五粮液' in t:break
 print('expert',[(x.strip()[:120]) for x in t.splitlines() if '机构' in x or '研究员' in x or '差错' in x][:5])
 save(R/'external.json',[v for v in reg if v]+[dict(key=p.name,sha256=sha(p),url=expert,encoding=en)])
def tables(p):
 t=html.fromstring(p.read_bytes(),parser=html.HTMLParser(encoding='utf-8'))
 for i,table in enumerate(t.xpath('//table')):
    out=[]
    for j,r in enumerate(table.xpath('.//tr')):
        items=[' '.join(c.text_content().replace('\u200b','').split()) for c in r.xpath('./td|./th')]
        if any(items):out.append((j,[c for c in items if c]))
    yield i,out
def layout():
 for pattern in ['*2023-04*8-K*','*2023-07*10-Q*','*2024-02*10-K*','*2025-10*10-Q*','*2026-07*8-K*']:
    p=next(S.glob(pattern))
    for n,table in tables(p):
        hits=[(j,r) for j,r in table if r and re.match('^(revenue|income from operations|income before|provision for|net income|operating income|income tax)',r[0],re.I)]
        if len(hits)>=5 or "2026-07" in p.name and len(hits)>=1:
            print(p.name,n,table[:3],hits[:6]);
            if "2026-07" not in p.name:break
