from pathlib import Path
import re,json,subprocess,urllib.parse,hashlib,time,concurrent.futures,os
def get(url,p,args=None):
 p=Path(p)
 if not p.exists():
    tmp=p.with_suffix(p.suffix+'.part')
    subprocess.run(['curl','-fsSL','--retry','2','--max-time','50',url,'-o',str(tmp)]+(['--data',urllib.parse.urlencode(args),'-H','Referer: https://www.cninfo.com.cn/'] if args else []),check=True)
    tmp.rename(p)
 return p
def read(p):return json.loads(Path(p).read_text())
def save(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2,default=str))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
pin='d00e01870df20522841be5210b47d502f4e9642c'
codes=['600519','000858','000568','002304','600809']
def listings():
 stocks={r['code']:r['orgId'] for r in read('stocks.json')['stockList'] if r['code'] in codes}
 print(stocks)
 def task(c):
    out=[]
    for pg in range(1,55):
        m='sse' if c.startswith('6') else 'szse'
        args=dict(column=m,pageNum=pg,pageSize=50,tabName='fulltext',stock=c+','+stocks[c],seDate='2020-01-01~2026-12-20',category=';'.join('category_'+x+'_'+m for x in ['ndbg','bndbg','yjdbg','sjdbg'])+';')
        r=read(get('https://www.cninfo.com.cn/new/hisAnnouncement/query',f'cn{c}-{pg}.json',args))
        out.extend(r.get('announcements') or [])
        time.sleep(.15)
        if not r['hasMore']:break
    print(c,len(out),[x['announcementTitle'] for x in out[:3]])
    return out
 with concurrent.futures.ThreadPoolExecutor(3) as pool: rows=sum(pool.map(task,codes),[])
 save('listing.json',rows)
if __name__=='__main__':listings()
