"""Evidence-bound DSL. Interpret only a restricted numeric tree; no model-supplied Lean code."""
import re
import ast,operator
from fractions import Fraction as F
units={'USDm':(1,0,6),'USDbn':(1,0,9),'USD':(1,-1,0),'pct':(0,0,-2),'multiple':(0,0,0),'sharesM':(0,1,6),'sharesBn':(0,1,9),'ratio':(0,0,0),'bps':(0,0,-4),'units':(0,0,0)}
def need(ok,what):
 if not ok:raise ValueError(what)
def rat(x):
 x=F(x);return f'({x.numerator} / {x.denominator} : Rat)'
def bind(n,v,b):
 need(re.fullmatch('[a-zA-Z][a-zA-Z0-9_]{0,60}',n),'identifier')
 i,t,u,period,label,role,support=v
 need(i in b and isinstance(t,str),'bad source block or token')
 need(u in units and period and label and role in ('target','return','quote','input','reported'),'bad unit/role/period')
 need(re.fullmatch(r'[−+-]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?',t),'numeric syntax')
 hits=list(re.finditer(r'(?<![0-9.,+−-])'+re.escape(t)+r'(?![0-9]|[.,][0-9])',b[i]))
 need(len(hits)==1,'token not unique in block '+str(i))
 left,right=b[i][:hits[0].start()],b[i][hits[0].end():]
 need(not(left.endswith('(') and right.startswith(')')),'parenthesized amount needs sign')
 need(not re.search(r'(?:~|≈|almost|about|nearly|approximately|c\.)\s*(?:US[D$])?\s*$',left,re.I),'approximate input')
 for pat,unit in [(r'^\s*%','pct'),(r'^\s*x\b','multiple'),(r'^\s*bps\b','bps'),(r'^\s*(?:bn|billion)\b','USDbn'),(r'^\s*(?:mn|million)\b','USDm')]:
    if re.match(pat,right,re.I):need(unit==u,'literal suffix requires '+unit)
 need(isinstance(support,list) and all(x in b for x in support),'missing heading or label')
 return dict(name=n,block=i,token=t,span=list(hits[0].span()),unit=u,period=period,label=label,role=role,context=[[j,b[j]] for j in dict.fromkeys([i]+support)],value=str(F(t.replace(',','').replace('−','-'))),digits=len(t.partition('.')[2]))
ops={ast.Add:('+',operator.add),ast.Sub:('-',operator.sub),ast.Mult:('*',operator.mul),ast.Div:('/',operator.truediv)}
def expr(s,env):
 need(isinstance(s,str) and len(s)<550,'length')
 root=ast.parse(s.strip(),mode='eval').body
 need(len(list(ast.walk(root)))<180,'complexity')
 def rec(x):
    if isinstance(x,ast.Name):
        a=env[x.id];return F(a['value']),units[a['unit']],'v_'+x.id,{x.id}
    if isinstance(x,ast.Constant):
        need(type(x.value)==int and x.value in [1,100,1000,10000],'unsupported/unsourced constant')
        return F(x.value),(0,0,1-len(str(x.value))),rat(x.value),set()
    if isinstance(x,ast.UnaryOp) and isinstance(x.op,ast.USub):
        a,u,l,ids=rec(x.operand);return -a,u,'(-'+l+')',ids
    need(isinstance(x,ast.BinOp) and type(x.op) in ops,'unsupported syntax')
    a,u,l,one=rec(x.left);b,v,r,two=rec(x.right);op,fn=ops[type(x.op)]
    if op in '+-':
        need(u==v,f'cannot add {u} and {v}');w=u
    else:
        if op=='/':need(b!=0,'zero denominator')
        w=tuple(a+(1 if op=='*' else -1)*b for a,b in zip(u,v))
    return fn(a,b),w,'('+l+' '+op+' '+r+')',one|two
 return rec(root)
def test(x,env):
 name,topic,ask,left,op,right,scope=x
 if str(topic).isdigit():topic=int(topic)
 need(re.fullmatch('[a-zA-Z][a-zA-Z0-9_]{0,65}',name) and topic in range(1,13) and ask and scope,'bad test shape')
 a,u,s,src=expr(left,env);b,v,t,dst=expr(right,env)
 need(src and dst and not src&dst,'missing input or outcome reused on left')
 need(u==v,f'unit or scale mismatch {u} vs {v}')
 roles={env[k]['role'] for k in src};need('return' not in roles and ('target' not in roles or topic==10 and 'quote' in roles),'published result leakage')
 need(not {(env[k]['block'],tuple(env[k]['span'])) for k in src}&{(env[k]['block'],tuple(env[k]['span'])) for k in dst},'same token recycled')
 eps=F(0)
 if op=='~':
    need(right in env,'rounded rhs must be a single name')
    eps=F(1,2*10**env[right]['digits']);ok=abs(a-b)<=eps
    prop=f'({t} - {rat(eps)} ≤ {s} ∧ {s} ≤ {t} + {rat(eps)})'
 else:
    cmp={'=':operator.eq,'>':operator.gt,'<':operator.lt,'<=':operator.le,'>=':operator.ge}
    ok=cmp[op](a,b);prop=s+' '+{'<=':'≤','>=':'≥'}.get(op,op)+' '+t
 return dict(id=name,topic=topic,meaning=ask,statement=prop,expr=left+' '+op+' '+right,limits=scope,depends=sorted(src),against=sorted(dst),lhs=str(a),rhs=str(b),tolerance=str(eps),direction='prove' if ok else 'refute',reportedInputs=[k for k in sorted(src) if env[k]['role'] in ['target','reported']])
