from audit import *
from longdoc import scope
from sem import call
import concurrent.futures as cf
def read_final(k):
 d=D/k;ir=read(d/'replay/ir.json');g=read(d/'replay/global.json')
 items={t['id']:[t['a'],t['op'],t['b'],t['ids'],t['title']] for t in ir['rules']+ir['tests']}
 for n,q in g['queries'].items():
    if q.get('subject'):items[n]=[q['subject'],q['desc'],q['ids'],'test a disclosed output against other premises' if not n.startswith('leave_') else 'compatibility with all other nondownstream observations']
 if not items:return
 v={n:[x['metric'],x['period'],x['basis'],x['role'],x['unit'],[[y['block'],y['token'],y['value']] for y in x['obs']]] for n,x in ir['vars'].items()}
 emit(k,'faith',guide+"""Fresh final fidelity pass. Are these exact encoded relations faithful tests of the cited text, including definitions, units and basis? Ignore truth and solution, assess semantic alignment only. No need for a verdict on the stock. All numeric values are normalized to base dollars, shares and fractions after the raw token. o_ are observation checks, leave_ are compatibility checks only. Incompatible premise interpretations must not be accepted. No invented assumptions. Return compact JSON only {"F":["matching id",...],"P":["ambiguous or partial id",...],"X":["wrong id",...],"note":"main remaining concern in Chinese"}. Classify every item once. No long reasoning, no repetition of text.\n"""+js(dict(items=items,variables=v))+'\n'+scope(k))
 call(k+'-faith')
def task(k):
 try:read_final(k)
 except Exception as e:print('FAILED',k,str(e)[:132])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as pool:list(pool.map(task,sys.argv[1:] or [p.parent.name for p in D.glob('*/replay.json')]))
