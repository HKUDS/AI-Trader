"""Restricted declarative financial language. Parse, bind, check, lower to Lean.
No Python eval, custom imports or Lean interpolation from source snippets."""
import ast,json,re
from fractions import Fraction as F
from .store import Store,PROJECT,write_json
from .november_global import need,sha
from .source_audit import generate as source_docs
from .portfolio_p0 import current as portfolio
from .november_p0 import current as november
from .generate_thesis import generate
from .generate_company_revisions import emit,save,rat

RECIPE='research_v2/finlean_recipes.json'
OUT='finlean_ir.json'
GEN='ReportModels/FinPrograms.lean'
BLOCKS={'PE':('earnings',['money','ratio','shares','multiple']),
        'PB':('book',['price','price','price','shares','multiple']),
        'DCF':('discounted',['ratio','ratio','ratio','ratio','money','money','shares'])}
UNITS=['money','money','money','money','ratio','ratio','ratio','ratio','money','money','money','ratio']
OPS='sales0 net0 demand capacity funding deployment price unitCost ramp saving charge tax'.split()
LABELS={'PE':'previous priorWeight shares multiple','PB':'opening distribution otherEquity shares multiple',
        'DCF':'wacc growth roll tail shield debt shares'}
BLOCKED={'target','reportedTarget','oldTarget','rating','priorRating','claim:buy'}
AXIS={'ramp':'money','saving':'money','working':'money','capex':'money','other':'price','multiple':'multiple'}
FACT={'USD_million':'money','USD_billion':'money','USD_per_share':'price','percent':'percent','multiple':'multiple'}
CONTRACT={
 'dbs-nov':('FY Jan → CY27F','USD_million','2026-11-20','price','largeThreshold'),
 'dbs-may':('FY Apr 2027F','USD_million','2026-05-25','quote','large'),
 'ai-guidance':('FY24e','sales_index','2023-05-29','',''),
 'blackwell':('FY26e','sales_index','2025-03-04','',''),
 'inventory':('FY26e','USD_billion','2025-06-02','',''),
 'roll-forward':('FY27e','sales_index','2026-03-02','','')}
class CheckError(ValueError):pass
def guard(ok,msg):
    if not ok:raise CheckError(msg)

def policy_gate(slug,r):
    fiscal,scale,day,quote,cut=CONTRACT[slug]
    guard((r['basis'],r['scale'])==(fiscal,scale),'period/scale')
    guard(r['asOf']==day,'snapshot date')
    guard(r['valuation']=={'dbs-nov':'PE','dbs-may':'PB'}.get(slug,'DCF'),'route')
    if not quote:guard(r['policy'] is None,'missing or foreign mandate')
    else:guard(r['policy']==[quote,0 if slug=='dbs-nov' else 'dps',cut],'unbound policy')
    guard(r['assumed'] and len(set(r['assumed']))==len(r['assumed']),'scenario disclosure')

class Lower:
    def __init__(self,slug,r,claims,axes):
        policy_gate(slug,r)
        self.slug=slug;self.r=r;self.claims=claims;self.used=set();self.parameters=set()
        self.axes={}
        for i,(k,_,_) in enumerate(axes):
            key=r.get('axisAlias',{}).get(k,k)
            guard(key not in claims and key not in self.axes and key not in BLOCKED,'shadowed input')
            self.axes[key]=(AXIS.get(k,'ratio'),'p.x'+str(i+1))
        guard(not (set(r['bindings'])&(set(self.axes)|set(claims)|BLOCKED)),'binding shadow')
    def parse(self,text,expect=None,stack=()):
        if isinstance(text,bool) or not isinstance(text,(str,int)):raise CheckError('invalid expression')
        if re.fullmatch(r'-?\d+(/\d+)?',str(text)):
            value=F(str(text))
            return expect or 'ratio','('+str(text)+' : ℚ)'
        return self.walk(ast.parse(str(text),mode='eval').body,expect,stack)
    def walk(self,n,expect,stack):
        if isinstance(n,ast.Constant):return self.parse(n.value,expect,stack)
        if isinstance(n,ast.Name):
            k=n.id
            guard(k not in stack,'cycle')
            guard(k not in BLOCKED,'goal leakage')
            if k in self.axes:
                self.parameters.add(k);return self.axes[k]
            if k in self.r['bindings']:return self.parse(self.r['bindings'][k],expect,stack+(k,))
            guard(k in self.claims and k.isascii(),'unknown source '+k)
            c=self.claims[k];u=c.get('unit')
            guard(c.get('value') is not None and u in FACT,'non-numeric source')
            guard(c.get('precision') not in ['nearly','range','approximate'] or k=='managementGrowth' and k in self.r['assumed'],'uncertain point')
            guard(k=='marketCap' or u not in ('USD_million','USD_billion') or u==self.r['scale'],'monetary scale')
            self.used.add(k)
            return ('capital' if k=='marketCap' else FACT[u]),'src_'+k
        guard(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and not n.keywords,'restricted syntax')
        op=n.func.id
        signatures={
          'base':(['ratio'],'money','{0}'),
          'delta':(['money','money'],'money','{0}-{1}'),
          'forecast':(['money','percent'],'money','{0}*{1}/100'),
          'complement':(['ratio'],'ratio','1-{0}'),
          'fraction':(['percent'],'ratio','{0}/100'),
          'bookBase':(['price','multiple'],'price','{0}/{1}'),
          'ratio':(['money','money'],'ratio','{0}/{1}'),
          'spotShares':(['capital','price'],'shares','{0}*1000/{1}'),
          'barrier':(['price','percent'],'price','{0}*(1+{1}/100)'),
          'priorPV':(['money','ratio','ratio'],'index','discountedValue ({0}-10) {1} {2} 1 1 0 0 1')}
        if op in ('scale','minus'):
            guard(len(n.args)==2,'arity')
            first=self.walk(n.args[0],expect,stack)[0]
            guard(first in ('money','shares','price','index'),'scale operand')
            signatures[op]=([first,'ratio' if op=='scale' else first],first,'{0}*{1}' if op=='scale' else '{0}-{1}')
        guard(op in signatures,'unregistered operator')
        sig,unit,template=signatures[op]
        guard(len(n.args)==len(sig),'arity')
        args=[]
        for z,t in zip(n.args,sig):
            a,val=self.walk(z,t,stack)
            guard(a==t,'incompatible '+op+' operand')
            args.append(val)
        return unit,'('+template.format(*args)+')'
    def arg(self,text,typ):
        a,res=self.parse(text,typ)
        guard(a==typ,'expected '+typ+', got '+a)
        return res
    def compile(self):
        r=self.r;method=r['valuation'];route,units=BLOCKS[method]
        def many(values,kind):
            return ' '.join(self.arg(x,y) for x,y in zip(values,kind,strict=True))
        for k in r['bindings']:self.parse(k)
        ops=', '.join(self.arg(x,y) for x,y in zip(r['ops'],UNITS,strict=True))
        cash=', '.join(self.arg(x,'money') for x in r['cash'])
        data=many(r['route'],units)
        bench=self.arg(r['comparison'],'index' if method=='DCF' else 'price')
        policy='none'
        if r['policy']:
            policy='some ⟨'+', '.join(self.arg(a,t) for a,t in zip(r['policy'],['price','price','percent'],strict=True))+', none⟩'
        guard(self.parameters==set(self.axes),'unbound lever')
        return f"⟨⟨⟨{ops}⟩, {cash}, .{route} {data}, {bench}⟩, {policy}, .{'comparison' if method=='DCF' else 'scenario'}, {r['asOf'].replace('-','')}⟩"

def validate_graph(e):
    rules=e['rules'];leaves=set(e['facts'])|set(e['missing'])
    guard(not (set(e['facts']) & set(e['missing'])),'conflicting source roles')
    guard(not (set(rules)&leaves or (set(rules)|leaves)&BLOCKED),'graph leakage')
    def visit(k,path):
        guard(k not in path,'graph cycle')
        if k in leaves:return
        guard(k in rules and rules[k],'unknown graph node '+k)
        for branch in rules[k]:
            guard(branch,'empty support')
            for x in branch:visit(x,path|{k})
    for key in rules:visit(key,set())

def fold(items,op):
    out=items[-1]
    for item in reversed(items[:-1]):out='(.'+op+' '+item+' '+out+')'
    return out

def formulas(e):
    validate_graph(e)
    ids={k:i for i,k in enumerate(e['facts']+list(e['missing']))}
    def expr(k):
        if k in ids:return '(.fact '+str(ids[k])+')'
        return fold([fold([expr(x) for x in branch],'require') for branch in e['rules'][k]],'alternative')
    return {k:expr(k) for k in e['rules']}

def compile_document(d):
    slug=d['slug'];r=d['program'];claims=d['observations'];sig=d['version']
    guard(sig=='finlean/1' and d['issuer']=='NVDA','issuer or DSL version')
    guard(d['source']['broker']==('DBS' if slug.startswith('dbs-') else 'Phillip'),'broker')
    for k,v in claims.items():
        guard(v['version']==d['source']['hash'] and v['issuer']=='NVDA' and v['available']<=r['asOf'],'foreign or future input')
        guard(v['role']!='goal' or k in BLOCKED,'aliased conclusion')
        guard(v['source'] and v['basis'] and v['period'],'unlocated input')
    lower=Lower(slug,r,claims,d['axes'])
    code=lower.compile();graph=formulas(d['evidence'])
    return code,graph,sorted(lower.used)

def collect(s):
    p,_=portfolio(s);nov,_=november(s)
    raw={v['slug']:v for v in source_docs(s)['reports']}
    _,old,_=generate(s,True)
    conf=json.loads((PROJECT/RECIPE).read_text())
    guard(conf['operations']==OPS and conf['fields']=={k:v.split() for k,v in LABELS.items()},'schema order')
    guard(set(conf['reports'])==set(CONTRACT),'missing programs')
    docs=[]
    for item in old:
        k=item['slug'];r=conf['reports'][k];sr=raw[k];spec=item['spec']
        isNov=k=='dbs-nov';ctx=nov['evidence'] if isNov else p['reports'][k]
        if isNov:
            e=dict(facts=list(ctx['facts']),missing=ctx['hidden'],rules={n:v['rules'] for n,v in ctx['nodes'].items()},
                   references=ctx['facts'],goal='buy')
        else:
            e=dict(facts=ctx['supplied'],missing=ctx['hidden'],rules=ctx['rules'],goal='ratingCheck',
                   references=ctx['evidence'])
        claims={}
        for key,v in sr['claims'].items():
            if key.startswith('cell'):continue
            m={} if isNov else ctx['metrics'][key]
            info=v.get('anchor') or v.get('locations')
            role='goal' if key in BLOCKED else 'guidance' if key=='managementGrowth' else v.get('role') or m.get('role') or 'reported'
            claims[key]=dict(issuer='NVDA',version=sr['source_sha256'],value=v.get('value'),unit=v.get('unit'),quote=v.get('quote'),
              available=r['asOf'] if key in ['price','marketCap'] else sr['date'],role=role,source=info,
              period=v.get('period') or m.get('period') or sr['date'],basis=m.get('basis') or 'as reported / adjustments unknown',
              precision='approximate' if key=='managementGrowth' or '~' in v['quote'] else m.get('precision','printed'))
        d=dict(version=conf['version'],issuer='NVDA',slug=k,source=dict(id=sr['source_id'],broker=sr['publisher'],
               hash=sr['source_sha256'],date=sr['date']),program=r,observations=claims,evidence=e,axes=spec['axes'],
               module=spec['name'],namespace=item['parent_module'],
               conditions=[spec['mechanism'],spec['assumptions'],spec['missing']],comparisonOnly=sorted(BLOCKED&claims.keys()))
        code,graph,used=compile_document(d)
        d['inputs']=used
        d['obligations']=['typed source bindings','legacy refinement','business identity','valuation identity','strict policy','no policy leakage','three-state evidence','no future use']
        docs.append(d)
    return docs

def render(docs):
    lines=['module','public import ResearchCore.FinDSL','public import ReportModels.ThesisBatch',
           '@[expose] public section','set_option autoImplicit false','set_option maxHeartbeats 2000000',
           'namespace ReportModels.FinPrograms','open ResearchCore.Thesis ResearchCore.FinDSL']
    for d in docs:
        code,graph,used=compile_document(d)
        name=d['module'];parent=d['namespace']
        guard(all(re.fullmatch(r'[a-zA-Z][a-zA-Z0-9_]*',z) for z in [name,*parent.split('.'),*graph]),'unsafe Lean symbol')
        lines+=['','-- '+d['source']['hash'],f'open {parent} in',f'def {name} (p : Point) : Report :=', '  '+code]
        for g,body in graph.items():lines+=[f'def {name}_{g} : Rule := {body}']
        checks=' ∧ '.join(f"{parent}.src_{k} = {rat(d['observations'][k]['value'])}" for k in used)
        lines+=[f'theorem {name}_bindings : {checks} := by decide +kernel']
        if d['program']['valuation']!='DCF':
            axis='x5' if name=='NovemberPE' else 'x6'
            k='multiple' if name=='NovemberPE' else 'peg'
            lines+=[f'def {name}_locked (p : Point) := {name} {{p with {axis} := {parent}.src_{k}}}']
        lines+=[f'theorem {name}_refines (p : Point) : ({name} p).model = ReportModels.Thesis.{name}.make p := by rfl']
    return '\n'.join(lines+['end ReportModels.FinPrograms',''])

def build(s,check=True):
    docs=collect(s)
    emit(PROJECT/GEN,render(docs),check)
    data=dict(schema='finlean/1',reports=docs,recipe=sha(PROJECT/RECIPE))
    save(s.root/OUT,data,check)
    return docs
if __name__=='__main__':
    s=Store()
    try: print([(d['slug'],len(d['inputs'])) for d in build(s,False)])
    finally:s.close()
