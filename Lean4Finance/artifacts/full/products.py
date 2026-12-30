"""Independent sound interval contradiction certificates over actual admitted product/ratio links."""
from audit import *
from model import *
from cert import remote
pre="""import Init
namespace Bounds
set_option maxHeartbeats 3000000
theorem mulBounds {a b l r u v : Rat} (ha : l ≤ a ∧ a ≤ r) (hb : u ≤ b ∧ b ≤ v)
  (p : 0 ≤ l) (q : 0 ≤ u) : l * u ≤ a * b ∧ a * b ≤ r * v := by
  exact ⟨Rat.le_trans (Rat.mul_le_mul_of_nonneg_right ha.1 q)
          (Rat.mul_le_mul_of_nonneg_left hb.1 (Rat.le_trans p ha.1)),
         Rat.le_trans (Rat.mul_le_mul_of_nonneg_right ha.2 (Rat.le_trans q hb.1))
          (Rat.mul_le_mul_of_nonneg_left hb.2 (Rat.le_trans (Rat.le_trans p ha.1) ha.2))⟩
"""
def run(k):
 d=D/k/'replay';ir=read(d/'ir.json');g=read(d/'global.json')
 out=[];reg=g['catalog'];lines=[pre]
 for core in g['all']:
    ids=core.get('core',[])
    if not core.get('minimal'):continue
    rings={};rules=[]
    for i in ids:
        if i.startswith('o_'):
            n=reg[i]['names'][0];obs=ir['vars'][n]['obs'][int(i.split('_')[-1])];v=F(obs['value']);e=F(obs['radius'])
            rings[n]=(v-e,v+e)
        else:
            r=next(r for r in ir['rules'] if r['id']==i)
            m=re.fullmatch(r'\s*(\w+)\s*([*/])\s*(\w+)\s*',r['b'])
            if m and r['op']=='=':
                f=lambda x:ir['aliases'].get(x,x)
                rules.append((r['inputs'][0],f(m[1]),m[2],f(m[3]),i))
    if any(l<0 for l,h in rings.values()):continue
    if len(ids)!=len(rings)+len(rules):continue
    if len(rules)==1:
        a,b,op,c,i=rules[0]
        if set(rings)!={a,b,c}:continue
        left=[a] if op=='*' else [b];right=[b,c] if op=='*' else [a,c]
        proof='h'+i if op=='*' else 'by rw [h'+i+'.2, Rat.div_mul_cancel h'+i+'.1]'
    elif len(rules)==2:
        (a,p,div,e,i),(t,m,mul,z,j)=sorted(rules,key=lambda x:x[2],reverse=True)
        if (div,mul)!=('/','*') or e!=z or set(rings)!={a,p,t,m}:continue
        left=[a,t];right=[m,p]
        proof='by\n    have he : v_'+a+' * v_'+e+' = v_'+p+' := by rw [h'+i+'.2, Rat.div_mul_cancel h'+i+'.1]\n    rw [h'+j+', ← Rat.mul_assoc, Rat.mul_comm v_'+a+' v_'+m+', Rat.mul_assoc, he]'
    else:continue
    def bounds(names):
        import math
        return [math.prod(rings[n][j] for n in names) for j in [0,1]]
    l,h=bounds(left);u,v=bounds(right)
    if not (h<u or v<l):continue
    def expr(names):return ' * '.join('v_'+n for n in names)
    def term(names):
        if len(names)==1:return hs[names[0]]
        return 'mulBounds '+' '.join(hs[n] for n in names)+' (by decide +kernel) (by decide +kernel)'
    hs={};ident='conflict'+str(len(out))
    names=sorted(set(n for i in ids for n in reg[i]['names']))
    b='theorem '+ident+' ('+' '.join('v_'+n for n in names)+' : Rat)\n'
    for num,i in enumerate(ids):
        hname='hob'+str(num) if i.startswith('o_') else 'h'+i
        if i.startswith('o_'):hs[reg[i]['names'][0]]=hname
        b+='    ('+hname+' : '+reg[i]['lean'].replace('w.','')+')\n'
    b+='    : False := by\n  have heq : '+expr(left)+' = '+expr(right)+' := '+proof
    b+='\n  have L := '+term(left)+'\n  have R := '+term(right)+'\n  rw [heq] at L\n'
    def lim(ns,j):return ' * '.join(rat(rings[n][j]) for n in ns)
    b+='  have impossible := Rat.le_trans '+('R.1 L.2' if h<u else 'L.1 R.2')+'\n  exact (by decide +kernel : ¬ '+(lim(right,0)+' ≤ '+lim(left,1) if h<u else lim(left,0)+' ≤ '+lim(right,1))+') impossible'
    lines.extend([b,'#print axioms Bounds.'+ident]);out.append(dict(id=ident,core=ids,statement=b,links=[left,right],ranges=[[str(l),str(h)],[str(u),str(v)]]))
 receipt={}
 if out:
    src='\n'.join(lines)+'\nend Bounds\n';f=d/'Bounds.lean';lf=d/'Bounds.log'
    logs=lf.read_text() if lf.exists() else remote(src)
    hits=re.findall(r"'Bounds\.(conflict[0-9]+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",logs)
    assert [n for n,v in hits]==[r['id'] for r in out] and 'sha256 '+hashlib.sha256(src.encode()).hexdigest() in logs and all(not v or set(v.split(', '))<={'propext','Quot.sound','Classical.choice'} for n,v in hits)
    seal(f,src);seal(lf,logs);receipt.update(sha=sha(f),log=sha(lf))
 seal(d/'products.json',dict(certificates=out,receipt=receipt));print(k,'proofs',len(out))
