from account import *
from decimal import Decimal as D
from collections import defaultdict
def audit():
 paths=read('external.json');book=read('sheets.json');reports=read('official.json')
 status=[];history={};choices=[];qflags=[]
 for f in sorted(reports,key=lambda a:a['day']):
    p=int(f['n'].split('_')[2][:4])
    for name,row in f['rows'].items():
        a=row['values']
        for i,tag in enumerate(f['columns']):
            offset=0 if i==0 else 1 if not f['annual'] else ([0,1,1,2,2] if len(a)==5 else [0,1,2,2])[i]
            year=p-offset;typ='FY' if f['annual'] or offset and name in ['资产总计','归母权益'] else 'H1'
            key=f['code'],str(year)+typ,name
            orig=history.setdefault(key,D(a[i]))
            if tag=='调整前':assert orig==D(a[i]),(key,orig,a[i])
            if tag=='调整后' and D(a[i])!=orig or i==0 and orig!=D(a[i]):
                choices.append(dict(id=f['id'],date=f['day'],year=year,period=typ,code=key[0],title=name,initial=orig,later=a[i],page=row['page']))
            status.append([f['n'],name,i,a[i]])
 print('official table values',len(status),'changes',len(choices))
 save('changes.json',choices)
 f23=next(f for f in reports if f['id']=='1219833278')['rows']
 f24=next(f for f in reports if f['id']=='1223414537')['rows']
 e23=D(f23['归母权益']['values'][1]);a23=D(f23['资产总计']['values'][1])
 e24=D(f24['归母权益']['values'][2]);a24=D(f24['资产总计']['values'][2])
 assert D(f24['营业收入']['values'][2])==e24 and D(f24['归母净利润']['values'][2])==a24
 pdf=pymupdf.open('1219833278.pdf')
 notes=[]
 for j in range(47,64):
    text=pdf[j].get_text()
    if f'{a23:,.2f}' in text or f'{e23:,.2f}' in text:
        notes.append((j+1,text))
 Path('fen_bs.txt').write_text('\n'.join(str(j)+'\n'+s for j,s in notes))
 print('fen',a23,e23,a24,e24,'balance sheet pages',[j for j,t in notes])
 for d in book:
    if '利润表_按报告期' in d['name']:
        t=d['tabs']['利润表']
        for idx in range(1,23):
            col=chr(65+idx);end=t[col+'3'];qtype={'03':'第一季度','06':'半年度','09':'第三季度','12':'年度'}[end[5:7]]
            row,=[x for x in paths if x['code']=='600519' and end[:4]+'年'+qtype+'报告' in x['n']]
            assert row['day']==t[col+'9']
            doc=pymupdf.open(row['announcementId']+'.pdf')
            txt=' '.join(pg.get_text() for pg in doc)
            nums=set(num(v) for v in re.findall(r'(?<![\d,])\d{1,3}(?:,\d{3})+\.\d\d',txt))
            for r in range(4,9):
                v=D(t[col+str(r)])*10**6
                close=min(nums,key=lambda x:abs(x-v))
                if abs(close-v)>50000:qflags.append((col+str(r),row['day'],v,close))
    if d['name'].startswith('600519_财务数据_导出_20250115'):
        print('early count',[(k,len([r for r,z in vals.items() if r.startswith('G') and r!='G3' and z])) for k,vals in d['tabs'].items()])
 print('22 quarterly announcement dates compared; amounts flagged',qflags)
 for c in codes:
    b=next(t for t in book if t['name'].startswith(c) and '财务数据' in t['name'] and t['name'].endswith('20260930.xlsx') and '副本' not in t['name'])
    for v in choices:
        if v['code']!=c or v['period']!='FY':continue
        if c=='600519':
            t,i={'归母净利润':('利润表','30'),'扣非归母净利润':('利润表','32'),'资产总计':('资产负债表','27'),'归母权益':('资产负债表','46')}[v['title']]
            tab=b['tabs'][t];addr=chr(v['year']-2019+66)+i
        elif v['title'] in ['归母净利润','归母权益']:
            tab=next(iter(b['tabs'].values()))
            addr=chr(v['year']-2021+66)+('10' if v['title']=='归母净利润' else '15')
        else:continue
        amount=(D(tab[addr])*(10000 if '人民币万元' in tab['A1'] else 10**6)).quantize(D('0.01'))
        errors=[abs(amount-D(val)) for val in [v['initial'],v['later']]]
        v.update(address=addr,amount=amount,distances=errors,strict=[x<=50000 for x in errors],allowExtraRounding=[x<=55000 for x in errors])
 print('crosscheck with XML:',[(v['code'],v['year'],v['address'],v['strict']) for v in choices if 'address' in v])
 save('direct-check.json',dict(changes=choices,count=len(status),qflags=qflags))
if __name__=='__main__':audit()

