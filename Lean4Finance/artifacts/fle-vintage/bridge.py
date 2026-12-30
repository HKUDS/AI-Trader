from stage import *
from decimal import ROUND_HALF_UP
ALT=Path('../../../independent-fle-check/vintage')
def bridge():
 ex=read(ALT/'external.json')
 exmap={f['n']:f for f in ex}
 docs=read(R/'reports.json')
 assert len(docs)==len(ex)==len(exmap)==66
 for d in docs:
    x=exmap[d['n']]
    assert d['day']==x['day']==x['filenameDay'] and d['sha']==sha(Path(d['pdf'])) and x['sha']==sha(ALT/(x['announcementId']+'.pdf'))
 ind=read(ALT/'official.json');table={(r['n'],k):tuple(D(v) for v in z['values']) for r in ind for k,z in r['rows'].items()}
 a=read(R/'overview.json');dis=[]
 for r in a:
    o=tuple(map(D,r['values']));e=table[r['file'],r['key']]
    if o!=e:dis.append((r['file'],r['key'],o,e))
 b=read(ALT/'sheets.json');smap={f['name']:f['tabs'] for f in b}
 cells=read(R/'export.json')
 for x in cells:
    amt=D(smap[x['file']][x['sheet']][x['cell']])*x['factor']
    assert abs(amt-D(x['amount']))<D('0.1')
 print('raw',len(docs),Counter(x['sha']==exmap[x['n']]['sha'] for x in docs),'cell totals',len(cells),len(b),len(set(z['sha'] for z in b)),'pair diff',len(dis))
 for x in dis[:8]:print(x)
 save(R/'reconcile.json',dis)
 groups=defaultdict(list)
 for x in cells:
    if x['before']!=None and x['co']!=mt and x['key']!='股本':
        groups[(x['co'],x['key'],x['period'])].append(x)
 summary=[]
 for key,v in groups.items():
    z=v[0]
    assert len(set(x['amount'] for x in v))==1
    rawamt=D(z['before'])/1000000
    value=D(z['amount'])/1000000
    summary.append(dict(company=z['co'],period=z['period'],metric=z['key'],address=z['cell'],value=value,raw=rawamt,direct=abs(rawamt-value)<=D('.05'),via=float(value)==round(round(float(rawamt),2),1),intermediate=abs(value-rawamt.quantize(D('.01'),rounding=ROUND_HALF_UP))<=D('.05')))
 print('peer original versus single rounded/2-step float/2step interval',len(summary),sum(x['direct'] for x in summary),sum(x['via'] for x in summary),sum(x['intermediate'] for x in summary))
 save(R/'sensitivity.json',summary)
 print('summary pages',[(d['company'],d['period'],d['page']) for d in a if d['key']=='归母净利润' and d['period']=='2023FY'])
if __name__=='__main__':bridge()

