import sys
from pathlib import Path
sys.path.insert(0,str(Path('../fle-more').resolve()))
from audit import *
def roster():
 files=[]
 for k,x in items.items():
    if '/maotai-valuation-long/environment/' not in k or not k.endswith('.pdf') or not ('定期报告/' in k or '差错更正' in k):continue
    n=k.split('/')[-1]
    if not re.match(r'^(000568|000858|600519|002304|600809)_',n):continue
    a=[p for d in [S,MA/'source',Path('../fle-cross/inputs'),Path('../fle-more/inputs'),Path('../fle-next/raw')] for p in d.glob('*'+n)]
    if not a:
        row=get(k);a=[S/row['key']]
    p=a[0];b=p.read_bytes()
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==x['sha']
    txt=next((d/(p.name+'.txt') for d in (R,Path('../fle-cross/results'),Path('../fle-more/results')) if (d/(p.name+'.txt')).exists()),None)
    if not txt:dump(p);txt=R/(p.name+'.txt')
    m=re.search('_(20[0-9]{2})年(第一季度|半年度|第三季度|年度)报告',n)
    period=m[1]+{'第一季度':'Q1','第三季度':'Q3','年度':'FY','半年度':'H1'}[m[2]] if m else 'notice'
    files.append(dict(n=n,company=n.split('_')[1],code=n[:6],period=period,day=n[-14:-4],url='https://github.com/MiniMax-AI/Finance-Last-Exam/blob/'+pin+'/'+k,sha=sha(p),pdf=str(p),txt=str(txt),textsha=sha(txt)))
 save(R/'reports.json',files)
 print(Counter(i['company'] for i in files),len(files))
if __name__=='__main__':roster()
