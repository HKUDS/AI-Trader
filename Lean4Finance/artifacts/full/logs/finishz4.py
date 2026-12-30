import sys
sys.path.insert(0,'.')
from native import *
k=next(d.parent.name for d in D.glob('nbc*l*fb/Proof3.lean'))
d=D/k
text=(d/'Proof3.lean').read_text()
body=text.splitlines(True)
s=next(x for x in body if x.startswith('def fy24RevenueMatchesTable '))
prompt="""Fix the proof step in this actual Lean financial audit. Only output its one replacement tactic line, no heading, no commentary, no tools. Unfold the named definition before decide, preserving the original Lean statement and use of Nat. \n"""+s+''.join(body[269:273])+diag(receipt(k,'Proof3')['result'])
tactic=lean(send(k,'patch4',prompt))
body[272]='  '+tactic.lstrip()
code=''.join(body)
assert code.startswith((d/'Spec.lean').read_text())
r=inspect_code(k,'Proof4',code)
print(r['compiled'],str(r['messages'])[:370],flush=True)
if r['compiled']:finish(k,'Proof4');note(k,'done')
