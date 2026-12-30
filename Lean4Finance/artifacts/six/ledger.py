"""Evidence-bound DSL. Interpret only a restricted numeric tree; no model-supplied Lean code."""
from audit import *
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
def candidates(t,b):
 if not isinstance(t,str) or not re.fullmatch(r'[−+-]?[0-9.,]+',t):return []
 pat=re.compile(r'(?<![0-9.,+−-])'+re.escape(t)+r'(?![0-9]|[.,][0-9])')
 return [j for j,text in b.items() if len(list(pat.finditer(text)))==1]
def autofind(n,v,b):
 # A relocated token is always recorded and requires semantic review.
 if len(v)==6:v=[None]+v
 i,t,u,p,l,r,extra=v
 if str(i).isdigit():i=int(i)
 if isinstance(extra,str) and extra.startswith('['):extra=json.loads(extra)
 if isinstance(extra,list):extra=[int(a) if str(a).isdigit() else a for a in extra]
 # Single-cell inter-glyph whitespace only; no joining multi-value columns.
 if i in b and isinstance(t,str) and all(x in b for x in extra) and u in units and p and l and r in ('target','return','quote','input','reported') and re.fullmatch('[a-zA-Z][a-zA-Z0-9_]{0,60}',n):
    raw=b[i];tight=re.sub(r'\s','',raw)
    bare=t.strip('()').lstrip('−-')
    if re.fullmatch(r'(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?',bare):
        par=tight=='('+bare+')'
        neg=t.startswith(('−','-')) or (t.startswith('(') and t.endswith(')'))
        if (tight==t==bare and raw!=tight) or (par and neg):
            return dict(name=n,block=i,token=raw,span=[0,len(raw)],unit=u,period=p,label=l,role=r,context=[[j,b[j]] for j in dict.fromkeys([i]+extra)],value=str(F(bare.replace(',',''))*(-1 if par else 1)),digits=len(bare.partition('.')[2]),normalization='parentheses read as negative in signed context' if par else 'single numeric block, internal glyph spaces removed',requested=t)
 cites=candidates(t,b)
 options=[a for a in cites if a in extra]
 if i not in cites and (len(cites)==1 or len(options)==1):
    found=(options or cites)[0]
    inp=bind(n,[found,t,u,p,l,r,extra],b)
    inp.update(relocatedFrom=i,match='unique among cited tokens' if len(cites)>1 else 'unique in document')
    return inp
 return bind(n,[i,t,u,p,l,r,extra],b)
def compile_model(k,model):
 b=blocks(k);bound={};errors={};goals={}
 ins=model['inputs']
 if isinstance(ins,list):
    kv=[(x['shortName'],x['tokenInfo']) if isinstance(x,dict) else (x[0],x[1] if len(x)==2 else x[1:]) for x in ins]
    ins=dict(kv);need(len(ins)==len(kv),'duplicate input')
 for n,v in ins.items():
    try:bound[n]=autofind(n,v,b)
    except Exception as e:
        token=str(v[0 if len(v)==6 else 1]);hits=[[i,b[i][:120]] for i in candidates(token,b)][:8]
        errors['input '+n]=str(e)+'; possible exact source lines '+str(hits)
 for x in model['tests']:
    try:
        z=test(x,bound);need(z['id'] not in goals,'duplicate')
        goals[z['id']]=z
    except Exception as e:errors['test '+str(x[0])]=str(e)
 return dict(inputs=bound,goals=goals,blocked=errors,gaps=model['gaps'])
def reviewrows(k,r):
 b=blocks(k);issues=[];topicsSeen=set()
 for j,x in enumerate(r['rows'],1):
    try:
        i,t,kind,claim,refs,prior,limit=x
        need(i==j and t in range(1,13) and kind in ('fact','assumption','forecast','method','mechanism','inference','conclusion','risk') and claim,'schema')
        need(refs and all(type(z)==int and z in b for z in refs),'missing block')
        need(isinstance(prior,list) and all(type(z)==int and 0<z<i for z in prior),'dependency cycle')
        topicsSeen.add(t)
    except Exception as e:issues.append([j,str(e)])
 if len(r['rows'])!=20:issues.append(['size',len(r['rows'])])
 if len(topicsSeen)<12:issues.append(['missing',sorted(set(range(1,13))-topicsSeen)])
 return issues

