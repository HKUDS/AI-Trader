"""Evidence-bound rational IR. Dimension vector is (currency, shares), values in base units."""
from audit import *
import ast,operator
from fractions import Fraction as F
import z3 as Z
units={'USDm':(1,0,6),'USDbn':(1,0,9),'USDk':(1,0,3),'USDtotal':(1,0,0),'USD':(1,-1,0),'sharesM':(0,1,6),'sharesBn':(0,1,9),'shares':(0,1,0),'pct':(0,0,-2),'bps':(0,0,-4),'multiple':(0,0,0),'ratio':(0,0,0),'count':(0,0,0)}
def check(x,m):
 if not x:raise ValueError(m)
def rat(x):
 v=F(x);return f'({v.numerator} / {v.denominator} : Rat)'
def bind(d,name,row):
 check(re.fullmatch('[a-zA-Z][a-zA-Z0-9_]{0,60}',name),'invalid name')
 metric,period,u,basis,state,split,version,role,obs=row
 u={'USD (per share)':'USD','USD/share':'USD'}.get(u,u)
 check(u in units and role in ('input','assumption','latent','target','output','return') and all(isinstance(s,str) and s.strip() for s in row[:7]),'metadata')
 check((role=='latent')== (not obs),'latent vs observed')
 dim=units[u];scale=F(10)**dim[2];e=[]
 for i,t,refs in obs:
    check(type(i)==int and 0<=i<len(d) and all(type(j)==int and 0<=j<len(d) for j in refs),'line missing')
    t=str(t)
    check(re.fullmatch(r'[+−-]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.\d+)?',t),'invalid number '+t)
    line=d[i][2].replace('−','-');t=t.replace('−','-')
    hits=list(re.finditer(r'(?<![0-9.])'+re.escape(t)+r'(?![0-9]|[.,][0-9])',line))
    check(len(hits)==1,'not unique or missing token '+t+' @'+str(i))
    a,b=hits[0].span();left=line[:a];right=line[b:]
    check(not (re.search(r'(?:^|\s)-\$?$',left) or left.endswith(('(','($')) and right.startswith(')')),'ambiguous sign')
    for p,opts in [(r'^%',{'pct'}),(r'^[xX]\b',{'multiple'}),(r'^\s*bps\b',{'bps'}),(r'^\s*(?:bn|billion)\b',{'USDbn','sharesBn'}),(r'^\s*(?:mn|million)\b',{'USDm','sharesM'})]:
        check(not re.match(p,right,re.I) or u in opts,'unit suffix mismatch')
    val=F(t.replace(',',''))*scale;eps=scale/(2*10**len(t.partition('.')[2]))
    e.append(dict(block=i,token=t,support=refs,span=[a,b],value=str(val),radius=str(eps)))
 return dict(entity='NVDA',metric=metric,period=period,unit=u,currency='USD' if dim[0] else None,dimension=dim[:2],basis=basis,state=state,split=split,version=version,role=role,obs=e,identity=['NVDA',metric,period,dim[:2],basis,state,split,version])
def env(k,m):
 d=doc(k)['blocks'];vs={};blocked=[];aliases={};seen={};used={}
 for name,v in m['vars'].items():
    try:
        r=bind(d,name,v);key=js(r['identity']).casefold()
        unique=seen.get(key,name)
        for x in r['obs']:
            hit=(x['block'],*x['span'])
            check(used.get(hit,unique)==unique,'recycled token '+str(hit)+' with '+str(used.get(hit)))
        if unique!=name:
            check(vs[unique]['role']==r['role'],'alias has inconsistent role')
            aliases[name]=unique;vs[unique]['obs']+=r['obs']
        else:vs[name]=r;seen[key]=name
        for x in r['obs']:used[x['block'],*x['span']]=unique
    except Exception as e:blocked.append(['variable',name,str(e)[:160],v])
 return vs,aliases,blocked
def refs(d,ids):
 check(isinstance(ids,list) and ids and all(type(i)==int and 0<=i<len(d) for i in ids),'missing citation')
def make(k,m):
 d=doc(k)['blocks'];vs,aliases,err=env(k,m);claims=[]
 for j,c in enumerate(m['claims'],1):
    try:
        area,text,kind,ids,parents,limit=c
        if isinstance(parents,str):parents=json.loads(parents)
        if str(area).isdigit():area=int(area)
        refs(d,ids);check(area in range(1,13) and all(0<i<=len(m['claims']) and i!=j for i in parents),'claim edges')
        claims.append(dict(id=j,area=area,text=text,kind=kind,ids=ids,parents=parents,limit=limit))
    except Exception as e:err.append(['claim',j,str(e),c])
 ir=dict(source=doc(k)['source'],identity=m['identity'],vars=vs,aliases=aliases,claims=claims,gaps=m.get('gaps',[]),errors=err,rules=[],tests=[])
 for typ in ('rules','tests'):
    for i,raw in enumerate(m[typ],1):
        key=typ[0]+str(i)
        try:
            if typ=='rules':
                a,op,b,ids,title=raw;area=None;limit=''
                check(a in vs or a in aliases,'rule lhs')
            else:
                area,title,a,op,b,ids,limit=raw
                if str(area).isdigit():area=int(area)
                check(area in range(1,13),'topic')
            refs(d,ids)
            r=dict(id=key,area=area,title=title,a=str(a),op=op,b=str(b),ids=ids,limit=limit)
            ctx=Context(ir);p=ctx.relation(r)
            r.update(names=sorted(ctx.names),inputs=sorted(ctx.left),outputs=sorted(ctx.right))
            check(ctx.names,'no variables')
            if typ=='tests':
                check(not ctx.left&ctx.right or op in ('=>','iff'),'overlapping input/output')
                check(all(vs[n]['role']!='return' and (vs[n]['role']!='target' or area==10) for n in ctx.left),'conclusion reused')
            else:
                check(not ctx.left&ctx.right,'recursive model rule')
                check(all(vs[n]['role']!='return' and (vs[n]['role']!='target' or vs[next(iter(ctx.left))]['role']=='return') for n in ctx.right),'backsolving')
            ir[typ].append(r)
        except Exception as e:err.append([typ,key,str(e)[:160],raw])
 return ir
OPS={'=':operator.eq,'>=':operator.ge,'<=':operator.le,'>':operator.gt,'<':operator.lt}
class Context:
 def __init__(self,ir,vals=None):
    self.ir=ir;self.vals=vals;self.names=set();self.guards=[]
 def expr(self,s):
    check(len(s)<700,'size')
    def rec(x):
        if isinstance(x,ast.Name):
            n=self.ir['aliases'].get(x.id,x.id)
            dim=tuple(self.ir['vars'][n]['dimension']);self.names.add(n)
            if self.vals is None:return Z.Real(n),dim,'w.v_'+n
            f=F(self.vals[n]);return f,dim,rat(f)
        if isinstance(x,ast.Constant):
            check(type(x.value)==int and x.value in (0,1),'constant must be sourced')
            return Z.RealVal(x.value) if self.vals is None else F(x.value),(0,0),rat(x.value)
        if isinstance(x,ast.UnaryOp) and type(x.op)==ast.USub:
            a,u,l=rec(x.operand);return -a,u,'(-'+l+')'
        check(isinstance(x,ast.BinOp),'unsafe expression')
        a,u,l=rec(x.left);b,v,r=rec(x.right)
        op,func={ast.Add:('+',operator.add),ast.Sub:('-',operator.sub),ast.Mult:('*',operator.mul),ast.Div:('/',operator.truediv)}[type(x.op)]
        if op in '+-':check(u==v,'unit mismatch');dim=u
        else:
            if op=='/':self.guards.append((b!=0,r+' ≠ 0'))
            dim=tuple(i+j*(1 if op=='*' else -1) for i,j in zip(u,v))
        return func(a,b),dim,'('+l+' '+op+' '+r+')'
    return rec(ast.parse(s.strip(),mode='eval').body)
 def relation(self,r):
    a,o,b=r['a'].strip(),r['op'],r['b'].strip()
    if o in ('=>','iff'):
        def sub(x):
            l,cmp,y=re.split(r'(>=|<=|=|>|<)',x)
            c=Context(self.ir,self.vals);res=c.relation(dict(a=l,op=cmp,b=y))
            self.guards+=c.guards;return res,c.names
        (x,l),self.left=sub(a);(y,h),self.right=sub(b);self.names=self.left|self.right
        if o=='iff':return (x==y),'('+l+' ↔ '+h+')'
        return (Z.Implies(x,y) if self.vals is None else (not x or y)),'('+l+' → '+h+')'
    x,u,l=self.expr(a);self.left=self.names;self.names=set()
    y,v,h=self.expr(b);self.right=self.names;self.names=self.left|self.right
    check(u==v or '0' in (a,b),'dimension mismatch')
    self.xy=(x,y)
    return OPS[o](x,y),'('+l+' '+{'>=':'≥','<=':'≤'}.get(o,o)+' '+h+')'
def local(ir):
 out={};vals={n:r['obs'][0]['value'] for n,r in ir['vars'].items() if r['obs']}
 for r in ir['rules']+ir['tests']:
    try:
        c=Context(ir,vals);truth,l=c.relation(r)
        record=dict(value=truth,lean=l,guards=[g for _,g in c.guards])
        if hasattr(c,'xy'):
            x,y=c.xy;record.update(left=str(x),right=str(y),delta=str(x-y))
            if r['op']=='=':
                n=(r['a'] if r['id'][0]=='r' else r['b']).strip()
                if n in vals:record['displayFit']=abs(x-y)<=F(ir['vars'][n]['obs'][0]['radius'])
        out[r['id']]=record
    except Exception as e:out[r['id']]=dict(blocked=str(e) or type(e).__name__)
 return out
