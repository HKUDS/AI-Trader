from listing import *
from decimal import Decimal as D
files=read('external.json')
v=read('official.json')
r={x['id']:x['rows'] for x in v}
f='1219833278'
s=pymupdf.open(f+'.pdf')
t='\n'.join(s[i].get_text() for i in [54,55])
def prev(label):
 m=re.search(label+r'\s*([\d,]+\.\d{2})\s*([\d,]+\.\d{2})',t)
 assert m,label
 return D(m[2].replace(',',''))
l=prev('(?<!流动)负债合计')
minr=prev('少数股东权益')
a=D(r[f]['资产总计']['values'][1]);eq=D(r[f]['归母权益']['values'][1])
assert a==eq+l+minr and f'{a:,.2f}' in t and f'{eq:,.2f}' in t
print('official BS',l,minr,a,eq)
note=next(d for d in files if d['code']=='600809' and '2024年年' in d['n'])
fy=pymupdf.open(note['announcementId']+'.pdf')
summary=pymupdf.open('summary.pdf')
rows={}
for name,d,pg in [('annual',fy,4),('summary',summary,2)]:
   words=d[pg].get_text('words')
   x=[w[:5] for w in words if w[4] in ('8,095,872,133.44','26,213,860,718.30')]
   rows[name]=x
   print(name,len(x),[w[4] for w in x])
   assert len(x)>=4
docs=[]
for rec in files:
   if rec['code']=='600809' and rec['day']>='2024-01-01':
      d=pymupdf.open(rec['announcementId']+'.pdf')
      hits=[]
      for i,pg in enumerate(d):
         txt=pg.get_text()
         if any(f'{num:,.2f}' in txt for num in [a,eq]):
             hits.append(i+1)
      if hits:docs.append([rec['n'],hits])
print('follow up',docs)
save('fen.json',dict(liabilities=l,minority=minr,assets=a,equity=eq,positions=rows,later=docs))
