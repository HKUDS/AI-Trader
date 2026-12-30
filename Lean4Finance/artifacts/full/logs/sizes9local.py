import json,hashlib,re,collections
from pathlib import Path as P
base=P.cwd();root=base.parents[1]
pattern=r'(?m)^[ \t]*(?:@\[[^\n]*?\]\s*)?(?:(?:private|protected|public|noncomputable|partial|unsafe|nonrec|scoped|local)\s+)*(theorem|lemma|def|structure|inductive|abbrev|class|opaque|axiom|example)\s'
def stats(label,files):
 files=[f for f in files if not f.name.startswith("._")]
 size=lines=0; c=collections.Counter();hist=set()
 for p in files:
    if p.name.startswith('._'):continue
    b=p.read_bytes();s=b.decode(errors='replace');lines+=len(s.splitlines());size+=len(b);hist.add(hashlib.sha256(b).hexdigest())
    s=re.sub(r'/-[\s\S]*?-/|--[^\n]*','',s)
    c.update(re.findall(pattern,s))
 print(label,len(files),'unique',len(hist),size,'bytes',round(size/1024,1),'KiB',lines,'lines',dict(c))
groups=[]
for name in ['ResearchCore','ReportModels','ReportCorpus','FinLean']:
 g=[root/(name+'.lean'),*(root/name).rglob('*.lean')];groups+=g
 stats(name,g)
stats('four Lake libraries',groups)
stats('core + models',[x for x in groups if x.relative_to(root).parts[0].split('.')[0] in ['ResearchCore','ReportModels']])
stats('all lean files',[f for f in root.rglob('*.lean') if not {'vendor','.lake','node_modules'}.intersection(f.parts)])
stats('all previous artifact dir',root.joinpath('artifacts').rglob('*.lean'))
acc=json.load(open('native-acceptance.json'))['reports']
fresh=[base/'cases'/a['key']/'Audit.lean' for n,a in acc.items() if n!='submitted']
stats('native',fresh)
for p in fresh:
 print(p.parent.name[:9],re.findall(r'(?m)^import (.+)$',p.read_text()),len(p.read_text().splitlines()),len(p.read_bytes()))
print('real cases theorem count',sum(a['theorems'] for k,a in acc.items() if k!='submitted'))
names={f.relative_to(root).with_suffix('').as_posix().replace('/','.'):f for f in groups}
def closure(mods):
 used=set()
 while mods:
    n=mods.pop()
    if n not in names or n in used:continue
    used.add(n);mods+=re.findall(r'(?m)^(?:public )?import ([^\s]+)',names[n].read_text())
 return [names[n] for n in used]
stats('Reachable from ResearchCore',closure(['ResearchCore']))
stats('Reachable from default Lake targets',closure(['FinLean','ResearchCore','ReportModels']))
print('Under ResearchCore but not direct import',len(list((root/'ResearchCore').glob('*.lean'))))

