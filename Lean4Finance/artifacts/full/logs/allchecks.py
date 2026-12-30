import sys
sys.path.insert(0,'.')
import library as lib
from native import *
d,src=lib.get()
lines=['import ResearchCore']+['import '+n for n in src if n.startswith('ResearchExtensions.')]
lines+=['#check '+a['name'] for a in d['entries']]
r=remote('\n'.join(lines)+'\n',library_key=d['key'])
msgs=r['result']['messages'];errors=[s for s in msgs if 'error' in s]
print(r['result']['compiled'],len(msgs),len(errors),str(errors[:6])[:1110])
lib.save(lib.home/'check-all.json',r)
assert r['result']['compiled'] and len(msgs)>=len(d['entries'])
