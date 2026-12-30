from maotai import *
from excel_ir import closure
def extra():
 m=read(OUT/'925735adf.graph.json')['cells'];checks={}
 for h in ['fb98970c9','d08c57851']:
    g=read(OUT/(h+'.graph.json'));c=g['cells'];results={}
    for sh in g['meta']['sheets']:
        s=sh['name']+'!';assert '2024年报列为空' in c[s+'A1']['raw'] if h=='fb98970c9' else True
        same=[];diff=[];filled=[]
        for k,x in c.items():
            if not k.startswith(s) or x['kind']!='n':continue
            a=k.split('!')[1];r=a[1:]
            if int(r)<4 or a[0] not in 'BCDEFGHI':continue
            if a[0]=='G':filled.append(k)
            if k not in m or c[s+'A'+r]['raw']!=m[s+'A'+r]['raw']:continue
            if c[s+a[0]+'3']['raw'][:4]!=m[s+a[0]+'3']['raw'][:4]:continue
            if m[k]['raw']==x['raw']:same.append(k)
            else:diff.append([k,x['raw'],m[k]['raw']])
        results[s]=dict(same=same,diff=diff,filled2024=filled)
        print(h,s,len(filled),'overlap',len(same),len(diff),diff[:2])
    checks[h]=results
 a=read(OUT/'audit.json')
 for x in a['versions']:
    other=read(OUT/'a905089af.graph.json')['cells'];q=x['second'];t=other['利润表!'+q.split('!')[1][0]+'3']['raw']
    assert t==x['period'][:4]+'-'+{'年报':'12-31','一季报':'03-31','半年报':'06-30'}[x['period'][4:]]
    assert other['利润表!A'+q.split('!')[1][1:]]['raw']==x['metric'],x['metric']
 for x in a['issuer']:print(x['key'],x['label'],x['amount']) if x['year']==2025 else None
 for h in ['a041eb032','127dc5b6b','f1e959807']:
    z=read(OUT/(h+'.graph.json'));c=z['cells'];ids={n for n,v in c.items() if v.get('blocked')}
    rev=defaultdict(set)
    for n,v in c.items():
        for dep in v.get('direct',[]):rev[dep].add(n)
    roots=['模型!F5','模型!B27'];sets=[closure(rev,x) for x in roots]
    assert ids==set(roots).union(*sets)
    checks[h]={r:sorted(q) for r,q in zip(roots+['模型!H8'],sets+[closure(rev,'模型!H8')])}
    print(h,[len(q) for q in sets],checks[h]['模型!H8'],c['模型!B29']['raw'])
 hf=read(OUT/'hf.json')['books']['dd78fcdb8']['cells']
 x=read(OUT/'dd78fcdb8.graph.json')['cells'];up=a['public']['upstream']['active']
 print('active inputs',len(up),'cycles',a['public']['activeCycles'][0][:6])
 print('B52 active comparison',Counter(hf[k]['status'] for k in up if k in hf))
 print('B52 closures',[(k,k in up,k in a['public']['upstream']['static']) for k in ['Valuation output!M59','Summary Sheet!H28']])
 print('B52 cache',x['Valuation output!B52']['cache'],read(OUT/'bridge.json')['local']['Valuation output!B52'])
 print('blocked caches',Counter(v['cache'] for v in x.values() if v.get('blocked')).most_common(5))
 print('warnings',[(k,x[k]['raw']) for k in ('Valuation output!M59','Valuation output!C28','Valuation output!A28','Input sheet!C4')])
 save(OUT/'supplement.json',checks)
