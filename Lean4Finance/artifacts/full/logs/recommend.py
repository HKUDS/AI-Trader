import sys
sys.path.insert(0,'.')
from native import *
import library as lib
key=next(d.parent.name for d in D.glob('ned*l*/frozen.json'))
d=D/key;lock=read(d/'frozen.json')
spec=(d/'Spec.lean').read_text()
assert digest(spec)==lock['spec']
candidates=lib.theorem_candidates(key)
assert candidates
print('Suggested',[(row['name'],row['links']) for row in candidates],flush=True)
out=lib.home/'reuse-trial';out.mkdir(exist_ok=True)
intro=lib.proof_context(key)+"""This is an independent reuse experiment using a real report's already compiled, frozen specification. Choose a material existing claim in the frozen specification that can be established by applying an existing shared THEOREM. Provide ONE concise Lean proof using that shared theorem and discharge all its assumptions, preserving the exact original financial claim with no new assumptions or data. Use the existing namespace, realize the original definition directly by its name. If no lemma applies say so in a Lean comment. Output only the Lean suffix, no imports or repeated specification. No tool calls, sorry, axiom, native_decide or placeholders.\n"""+spec
prev=''
for i in range(3):
 suffix=lean(send('libtrial'+lock['spec'][:18],'try'+str(i),intro+prev))
 code=spec+'\n'+suffix
 seal(out/f'Attempt{i}.lean',code)
 r=remote(code,library_key=lock['library'])
 seal(out/f'Attempt{i}.json',r)
 st=report_status(r['result']);u=lib.usage(key,r)
 if st['compiled'] and not st['untrusted'] and u['theorems'] and any(x['proves'] or x['disproves'] for x in r['result']['declarations'] if x['name'] in st['theorems']):
    seal(out/'success.json',dict(key=key,version=lock['library'],spec=lock['spec'],candidates=candidates,theorems=u['theorems'],uses=u['uses'],attempt=i,sha=r['sha']))
    print('real reuse',u['theorems']);break
 prev='\nPlease repair the proof. The last attempt and compiler diagnostics follow.\n'+suffix+'\n'+diag(r)
else:raise ValueError('unproved')
