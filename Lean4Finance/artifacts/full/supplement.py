"""Small, targeted pass for missing reviewer fields. Preserves every earlier result."""
from audit import *
from sem import call
import concurrent.futures as cf
def supplement(k):
 d=D/k;r=read(d/'final.json');m=r['metrics']
 items={};ids=set()
 for n in m['unreviewedInputs']:
    item=r['ir']['vars'][n];items[n]=item
    for a in item['obs']:ids.update([a['block']]+a['support'])
 for n in m['unclassified']+m['reviewMissing']:
    item=r['solver']['queries'][n];items[n]=[item['goal'],item['desc'],item['ids']];ids.update(item['ids'])
    for v in item['names']:
        for a in r['ir']['vars'][v]['obs']:ids.update([a['block']]+a['support'])
 if not items:return
 b=r['input']['blocks']
 s='\n'.join(f'{i}|{b[i][0]}|{b[i][2]}' for i in sorted({i for j in ids for i in range(max(0,j-4),min(len(b),j+5))}))
 emit(k,'omissions',guide+"""Independent source review restricted to these excerpts and requested inputs or formula IDs. Return a compact JSON object mapping every requested ID directly to ["F" or "P" or "X",short reason]. F is fully grounded including cited lines, unit and timing, P partial, X wrong. Do not assume context outside excerpts. Fraction values in base units. No other keys. Keep reasons under 20 Chinese characters.\n"""+js(items)+'\n'+s)
 call(k+'-omissions')
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as p:list(p.map(supplement,[f.parent.name for f in D.glob('*/final.json')]))
