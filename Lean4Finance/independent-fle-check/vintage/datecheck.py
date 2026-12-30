from listing import *
from decimal import Decimal as D
direct=read('external.json')
by=read('changes.json')
refs=defaultdict(list) if False else {}
for o in by:
  key=o['code'],str(o['year'])+o['period'],o['title'],o['later']
  refs.setdefault(key,[])
for x in direct:
  c=x['code']
  if c=='000568':continue
  matches=[(f'{D(k[3]):,.2f}',k) for k in refs if k[0]==c and x['day']>str(k[1][:4])+'-01-01']
  if not matches:continue
  d=pymupdf.open(x['announcementId']+'.pdf')
  for i,p in enumerate(d):
    s=re.sub(r'\s+','',p.get_text())
    for val,k in matches:
        if val in s:
            idx=s.index(val);refs[k].append([x['day'],x['announcementId'],i+1,s[max(0,idx-35):idx+len(val)+24]])
for k,l in refs.items():
 l.sort()
 if not l or l[0][0] < min(o['date'] for o in by if o['code']==k[0] and o['later']==k[3] and o['title']==k[2]): print(k,l[:1])
save('dates.json',[{'key':list(k),'locations':v} for k,v in refs.items()])
p=pymupdf.open('1223414537.pdf')[61]
s=re.sub(r'\s+','',p.get_text())
assert all(key in s for key in ['21,320,842,517.33','131,016.89','21,320,973,534.22','2023年度'])
print('page 62',s[s.index('21,320,842,517.33')-23:s.index('21,320,973,534.22')+22])
