import sys
sys.path.insert(0,'.')
from native import *
import library
d,src=library.get()
names=[a['name'] for a in d['entries']]
s='\n'.join(['import ResearchCore']+['import '+n for n in src if n.startswith('ResearchExtensions.')]+['#print axioms '+n for n in names])+'\n'
r=remote(s,library_key=d['key']);library.save(library.home/'axiom-audit.json',r)
errors=[a for a in r['result']['messages'] if 'error' in a or 'sorryAx' in a]
extras=[a for a in r['result']['messages'] if 'depends on axioms:' in a and not set(t.strip() for t in a.split('[')[-1].split(']')[0].split(','))<={'propext','Quot.sound','Classical.choice'}]
print(r['result']['compiled'],len(r['result']['messages']),str(errors[:3])[:540],str(extras[:4])[:420],len(extras))
assert r['result']['compiled'] and not errors and not extras and len(r['result']['messages'])==len(names)
