from audit import *
from sem import call
from concurrent.futures import ThreadPoolExecutor
def bind(k):
 d=D/k
 g=read(d/'replay/global.json');b=doc(k)['blocks'];reg=g['catalog']
 if g['all'][0]['status']!='unsat':return
 lines=set();tests={}
 for j,c in enumerate(g['all']):
    tests['K'+str(j+1)]={n:reg[n] for n in c['core']}
    for n in c['core']:
        for i in reg[n]['ids']:lines.update(range(max(0,i-6),min(i+7,len(b))))
 for r in g['queries'].values():
    if r.get('subject') and r['subject'] in read(d/'ir.json')['vars'] and read(d/'ir.json')['vars'][r['subject']]['role']=='target':lines.update(r['ids'])
 text='\n'.join(f'{i}|{b[i][0]}|{b[i][2]}' for i in sorted(lines))
 emit(k,'adjudicate',guide+"""Review EACH K independently using exact sources shown and conflict conditions. The evidence is an excerpt. Conditions have already been mathematically checked for inconsistency. Is this due to a model problem, or definitely a report defect, ambiguity or lack of evidence? Consider scales, floating point caches, basis, times and rounded rates. Do not add facts. Return one short answer per KEY, JSON keyed exactly by K1 etc, no other keys. Each value is [single cause (FormalizationError Ambiguity Unsupported CalculationError Inconsistency VerificationLimitation), brief precise reason, integer source line ID array, impact on downstream conclusion]. Focus on distinguishing the source from the model. Under 1500 tokens.\n"""+js(tests)+'\n'+text)
 call(k+'-adjudicate')
if __name__=='__main__':
 with ThreadPoolExecutor(3) as p:list(p.map(bind,sys.argv[1:]))
