from audit import *
from sem import call
from batch import batch
def build(k):
 d=D/k;f=d/'replay';g=read(f/'global.json');r=read(d/'replay.json');ir=read(f/'ir.json');b=doc(k)['blocks']
 if g['all'][0]['status']!='unsat':return
 keys=sorted({x for c in g['all'] for x in c['core']})
 atoms={n:g['catalog'][n] for n in keys}
 ns={n for v in atoms.values() for n in v['names']}
 facts={n:ir['vars'][n] for n in ns}
 ids=sorted({i for v in atoms.values() for j in v['ids'] for i in range(max(0,j-3),min(len(b),j+4))})
 if r.get('outcomes'):
    ids=sorted(set(ids)|{i for q in r['outcomes'].values() for i in q['ids']})
 targeted='\n'.join(f'{i}|{b[i][0]}|{b[i][2]}' for i in ids)
 if len(source(k))<95000:targeted=source(k)
 emit(k,'scope',guide+"""Fresh independent final scope check only. Below are original records (for longer documents selected context only), applied scale corrections, and minimal conflicting sets of encoded disclosures and rules. For each conflict explicitly check the contested identity, basis, rounding and timing against original evidence. Do NOT believe the formalization, infer unreported facts or predict a new price. State if conflict arises from scope, missing assumptions, model error, precision, or unavoidable error under EXACTLY the text, and if this affects the conclusion. Re-evaluate key numbers as needed. Use strictly traceable evidence. Reply within 1800 tokens, valid JSON Chinese {"issues":[[oneBasedCoreIndex,"FormalizationError|Ambiguity|Unsupported|CalculationError|Inconsistency|VerificationLimitation",short precise explanation,sourceIDarray,impact]],"summary":"most important limitation"}.\n"""+js(dict(cores=[c['core'] for c in g['all']],atoms=atoms,obs=facts,corrections=r['changes']))+'\n'+targeted)
def inspect(k):
 build(k)
 if (A/(k+'-scope.txt')).exists():call(k+'-scope')
if __name__=='__main__':
 import concurrent.futures as cf
 with cf.ThreadPoolExecutor(3) as pool:list(pool.map(inspect,sys.argv[1:]))
