import sys
sys.path.insert(0,'.')
from native import *
k=next(d.parent.name for d in D.glob('nbc*l*fb/Proof2.lean'))
d=D/k
base=(d/'Proof2.lean').read_text()
lines=base.splitlines(keepends=True)
regions=[(270,274),(327,329),(396,406),(428,434)]
prompt="""No tools. This is a focused transport-recovery pass after a truncated stream. You have the full immutable specification, attempted proof suffix and actual Lean 4.36 diagnostics. Output only the replacements for the following proof line ranges, each introduced by a Lean line comment -- Lstart-end (e.g. -- L270-274). Keep original indentation. No code fences or explanatory prose outside Lean comments. Never change specification text, definitions, or hypotheses. You may prove a negation instead of a false proposition. Do not leave placeholders. Check what type Lean actually inferred; several unannotated divisions in the frozen Prop are Nat.div. For those use decide +kernel to prove the REAL truth value and warn in a comment if this is a poor financial model. For standalone rational inequalities annotate with ℚ explicitly, use norm_num. Ensure lower bound decimal scale is correct. No synthetic facts. Use the previous proof steps wherever possible. Reply under 1000 tokens.
Ranges: """+str(regions)+'\n'+'\n'.join(str(i+1)+'|'+x.rstrip('\n') for i,x in enumerate(lines))+'\nDiagnostics\n'+diag(receipt(k,'Proof2')['result'])
res=lean(send(k,'patch3',prompt))
matches=list(re.finditer(r'(?m)^--\s*L(\d+)\s*[-–]\s*(\d+)\s*\n',res))
assert [(int(m[1]),int(m[2])) for m in matches]==regions
for i in reversed(range(len(regions))):
 a,b=regions[i];frag=res[matches[i].end():matches[i+1].start() if i+1<len(matches) else None]
 lines[a-1:b]=[frag.rstrip()+'\n']
text=''.join(lines)
assert text.startswith((d/'Spec.lean').read_text())
c=inspect_code(k,'Proof3',text)
print('COMPILED',c['compiled'],str(c['messages'])[:850],flush=True)
if c['compiled']:finish(k,'Proof3');note(k,'done')

