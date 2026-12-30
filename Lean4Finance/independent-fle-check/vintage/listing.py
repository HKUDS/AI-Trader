from direct import *
from collections import Counter
import sys,zipfile
from xml.etree import ElementTree as ET
sys.path.append(str(Path('../../lean_server/artifacts/fleLogs/solver').resolve()))
import pymupdf
def meta():
    t=read(get('https://api.github.com/repos/MiniMax-AI/Finance-Last-Exam/git/trees/'+pin+'?recursive=1','gh.json'))
    assert t['sha']==pin and not t.get('truncated')
    return [x for x in t['tree'] if x['type']=='blob' and '/maotai-valuation-long/environment/' in x['path']]
def getbook(row):
    path=row['path'];url='https://raw.githubusercontent.com/MiniMax-AI/Finance-Last-Exam/'+pin+'/'+urllib.parse.quote(path)
    p=get(url,path.split('/')[-1])
    b=p.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['sha']
    z=zipfile.ZipFile(p);wb=ET.fromstring(z.read('xl/workbook.xml'))
    look=[]
    if 'xl/sharedStrings.xml' in z.namelist():look=[''.join(c.itertext()) for c in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    sheets={}
    for j,s in enumerate(wb.findall('.//{*}sheet'),1):
        t=ET.fromstring(z.read(f'xl/worksheets/sheet{j}.xml'));d={}
        for c in t.iter():
            if not c.tag.endswith('}c'):continue
            x=''.join(c.itertext());d[c.get('r')]=look[int(x)] if c.get('t')=='s' else x
        sheets[s.get('name')]=d
    return dict(name=p.name,sha=sha(p),tabs=sheets)
def catalogue():
    ann=read('ann.json')
    pending=[];found=[];xls=[]
    for o in meta():
        n=o['path'].split('/')[-1]
        if n.endswith('.xlsx') and ('财务数据' in n or '利润表_按报告期' in n):xls.append(o)
        if not n.endswith('.pdf') or not ('定期报告/' in o['path'] or '差错更正' in n) or n[:6] not in codes:continue
        token=n.split('_')[2]
        matches=[]
        for x in ann:
            title=x['title'].replace('贵州茅台','').replace('山西汾酒','').replace(' ','').replace('第一季度','一季度').replace('第三季度','三季度').replace('年年度','年度').replace('全文','').replace('（','(').replace('）',')')
            if title==token.replace('第一季度','一季度').replace('第三季度','三季度').replace('年年度','年度').replace('（','(').replace('）',')') and x['code']==n[:6]:matches.append(x)
        if len(matches)!=1:pending.append(n);continue
        m=matches[0];found.append(dict(**m,n=n,filenameDay=n[-14:-4],same=n[-14:-4]==m['day'],path=o['path']))
    save('confirmed.json',found)
    print('pending',pending,'different',[x['n'] for x in found if not x['same']],Counter(x['code'] for x in found),flush=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:save('sheets.json',list(pool.map(getbook,xls)))
def files():
    def download(x):
        try:
            p=get(x['url'],x['announcementId']+'.pdf')
            with pymupdf.open(p) as doc:
                pages=[page.get_text() for page in doc[:16]] if False else [doc[j].get_text() for j in range(min(len(doc),16))]
                Path(x['announcementId']+'.txt').write_text('\f'.join(pages))
                return dict(x,sha=sha(p),pages=len(doc))
        except Exception as e:
            print(x['n'],str(e)[:110]);return dict(x,error=str(e))
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        records=list(pool.map(download,read('confirmed.json')))
    save('external.json',records);print('downloaded',len(records),sum('error' in r for r in records))
if __name__=='__main__':catalogue();files()

