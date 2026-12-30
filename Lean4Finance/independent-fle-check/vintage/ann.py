from direct import *
from collections import Counter
def catalogue():
 stocks={r['code']:r['orgId'] for r in read('stocks.json')['stockList'] if r['code'] in codes}
 def task(c):
    out=[]
    for search in ['periodic','更正','修订']:
        for pg in range(1,5):
            args=dict(pageNum=pg,stock=c+','+stocks[c])
            if search=='periodic':args['category']='category_ndbg_szsh;category_bndbg_szsh;category_yjdbg_szsh;category_sjdbg_szsh;'
            else:args['searchkey']=search
            path=f'pub{c}-{search}-{pg}.json'
            r=read(get('https://www.cninfo.com.cn/new/hisAnnouncement/query?'+urllib.parse.urlencode(args),path,dict(column='sse' if c.startswith('6') else 'szse',tabName='fulltext',seDate='2020-01-01~2026-12-20',pageSize=30)))
            resp=r.get('announcements') or []
            if not resp:break
            if search=='periodic':assert len({t['announcementId'] for t in out+resp})==len(out+resp),path
            for t in resp:
                if t['secCode']!=c:continue
                out.append(dict(code=c,day=t['adjunctUrl'].split('/')[1],title=re.sub('<[^>]+>','',t['announcementTitle']),url='https://static.cninfo.com.cn/'+t['adjunctUrl'],announcementId=t['announcementId']))
            if pg*30>=r['totalAnnouncement']:break
    return out
 with concurrent.futures.ThreadPoolExecutor(3) as pool: rows=sum(pool.map(task,codes),[])
 rows=list({x['announcementId']:x for x in rows}.values());save('ann.json',rows)
 print(Counter(x['code'] for x in rows))
 for x in rows:
    if '更正' in x['title'] or ('修订' in x['title'] and '报告' in x['title']) or (x['code']=='600809' and '2024年年度' in x['title']):print(x)
if __name__=='__main__':catalogue()

