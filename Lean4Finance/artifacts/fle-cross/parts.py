from scan import *
from core import dec
def extract():
 prev=Path('../fle-more/results')
 mt=book('600519_贵州茅台_财务*20260930')
 allsh=[mt['营业收入构成']]+[s for s in book('白酒可比公司*') if s.title.endswith('_分产品')]
 out=[];cache={}
 for sh in allsh:
    for j,r in enumerate(list(sh.values)[3:],4):
        ismt=sh.title=='营业收入构成'
        if ismt:y,dim,prod,rev,cost,mar=r;company='贵州茅台'
        else:y,prod,rev,cost,mar=r;dim='产品';company=sh.title.split('_')[0]
        y=str(y)
        if (company,y) not in cache:
            yr=y[:4]+('年半年度报告' if 'H1' in y else '年年度报告')+('（更新后）' if '更正后' in y else '（更新前）' if '更正前' in y else '')
            paths=[f for f in (R if ismt and 'H1' in y else prev).glob('*'+company+'*_'+yr+'*.pdf.txt')]
            if not paths:print('missing',company,yr);continue
            tx=paths[0].read_text()
            hits=[]
            for i,p in enumerate(tx.split('\f')):
                for m in re.finditer(r'(?<![\d,])(\d{1,3}(?:,\d{3})+\.\d\d)',p):
                    hits.append((dec(m[1]),i+1,p[max(0,m.start()-32):m.end()+54].replace('\n',' ')))
            cache[company,y]=hits
        for metric,val in [('营收',rev),('成本',cost)]:
            if val==None:continue
            x=DD(val)*(10000 if '汾酒' in company else 1000000)
            best=min([(abs(v*f-x),v,f,page,s) for v,page,s in cache[company,y] for f in [1,10000]])
            out.append(dict(company=company,y=y,prod=prod,metric=metric,row=j,value=x,diff=best[0],near=best[1:],match=best[0]<=55000))
 save(R/'parts.json',out)
 print('parts',len(out),'miss',Counter(s['company'] for s in out if not s['match']))
 for s in sorted(out,key=lambda a:-a['diff'])[:16]:
    print(s['company'],s['row'],s['prod'],s['metric'],s['value'],s['diff'],s['near'][2],s['near'][3][:38])
def other():
 b=book('盈利预测汇总*')
 for t in b:print('source',t.title,[x[0] for x in list(t.values)[:3]])
 print('aggregate',len(list(b)))
if __name__=='__main__':extract();other()

