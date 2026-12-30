"""Compile the model and obligations once, without accepting proof bodies."""
from .e4_shadow_language import *
from .c4_document import key
from .plan_model import anchor,dated
from datetime import date
import unicodedata
HEADER='import Std\nset_option autoImplicit false\nset_option maxHeartbeats 1500000\nlocal notation "ℚ" => Rat\nnamespace Frozen\ndef abs (r : ℚ) : ℚ := max r (-r)\n'
def rat(v):
    v=F(v)
    return f'({v.numerator} / {v.denominator} : ℚ)'
def bind(d,n,r,published,cutoff):
    keys(r,['block','quote','token','period','role','unit'],['occurrence','asOfBlock','references'])
    need(r['role'] in ['input','goal'],'输入角色错误')
    text(r['period'])
    a=anchor(d,[r['block'],r['quote']]+([r['occurrence']] if 'occurrence' in r else []))
    b=d['blocks'][a['block']];token=text(r['token'])
    need(re.fullmatch(r'[+\-−]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?',token) and len(token)<=42,'请输入原文中的精确数字')
    hits=[v for v in re.finditer(r'(?<![\d.,+\-−])'+re.escape(token)+r'(?!\d|[,.]\d)',b['text']) if a['span'][0]<=v.start() and v.end()<=a['span'][1]]
    need(len(hits)==1,n+' 数值未唯一命中','evidence_error')
    hit=hits[0];before=b['text'][:hit.start()];after=b['text'][hit.end():]
    need(not re.search(r'(?:~|≈|almost|about|nearly|approximately|c\.)\s*(?:US[D$])?\s*$',before,re.I),'近似量不作为精确事实','evidence_error')
    need(not(before.endswith('(') and after.startswith(')')),'括号金额需先消歧','evidence_error')
    raw=text(r['unit'])
    u={'%':'pct','USDmn':'USDm','USDb':'USDbn','x':'multiple','percentage points':'pp'}.get(raw,raw)
    need(re.fullmatch('[a-zA-Z][a-zA-Z0-9/_-]{0,31}',u) and u!='scalar','单位不合法')
    for pat,unit in [(r'\s*%','pct'),(r'\s*x\b','multiple'),(r'\s*bps\b','bps'),(r'\s*(bn|billion)\b','USDbn'),(r'\s*(mn|million)\b','USDm')]:
        if re.match(pat,after,re.I):need(u==unit,n+' 原始单位应为 '+unit)
    asof=dated(d,r['asOfBlock']) if 'asOfBlock' in r else published
    if cutoff:need(max(asof,published)<=cutoff,n+' 晚于信息截止日','cutoff_error')
    refs=[anchor(d,x) for x in r.get('references',[])]
    return dict(**a,unit=u,rawUnit=raw,role=r['role'],period=r['period'],value=str(F(token.replace(',','').replace('−','-'))),
       references=refs,location=b['loc'],context=b['text'],asOf=asof,token=token,tokenSpan=[hit.start(),hit.end()])
def conj(v):
    return '('+' ∧ '.join(v)+')'
def compile_spec(d,s,cutoff):
    keys(s,['dateBlock','question','scope','inputs','definitions','premises','claims'])
    need(not d['review'],'请核实公司、语言或原文范围','evidence_error')
    if cutoff:date.fromisoformat(cutoff)
    originalDocument=key(d)
    d=dict(d,blocks=[dict(row) for row in d['blocks']])
    from datetime import datetime
    for b in d['blocks']:
        if b.get('dates'):continue
        for match in re.findall(r'\b\d{1,2}-[A-Za-z]{3}-\d{2}\b',b['text']):
            try:b['dates']=[datetime.strptime(match,'%d-%b-%y').date().isoformat()]
            except ValueError:continue
    pub=dated(d,s['dateBlock'])
    text(s['question']);text(s['scope'])
    need(isinstance(s['inputs'],dict) and 0<len(s['inputs'])<=64,'输入数量')
    for t in ['definitions','claims','premises']:
        need(isinstance(s[t],list) and (t=='premises' or s[t]) and len(s[t])<=24,t+' 数量超限或为空')
    observed={};env={};lines=[];g=Grammar()
    for n,r in s['inputs'].items():
        ident(n)
        try:v=bind(d,n,r,pub,cutoff)
        except ValueError as e:raise Invalid(n+' · '+str(e),getattr(e,'kind','evidence_error')) from e
        observed[n]=v;env[n]=atomic(n,v['unit'],v['value'])
        lines.append('def '+n+' : ℚ := '+rat(v['value']))
    for line in s['definitions']:lines.append(g.define(line))
    need(not (set(env)&set(g.defs)),'输入和函数不能同名')
    goals={n for n,x in observed.items() if x['role']=='goal'}
    premises=[g.expr(t,env) for t in s['premises']]
    for a in premises:need(a.ids and not a.ids&goals,'披露目标不得作为前提。可把目标保留为条件诊断的比较项。','premise_error')
    prefix=HEADER+'\n'.join(lines)+'\n'
    obligations={};checks=[];failures=[];dates=[];used=set()
    for n,r in observed.items():
        if r['asOf']>pub:dates.append(n)
    def certify(ps,label,symbolic=False):
        if not ps:return
        compiled=conj([p.lean for p in ps]);ok=all(p.val for p in ps)
        if not ok:failures.append(dict(at=label,kind='witness_invalid' if symbolic else 'inconsistent',
                                        terms=[p.lean for p in ps if not p.val]))
        checks.append(dict(label=label,statement=('' if ok else '¬ ')+compiled,holds=ok))
    certify(premises,'premises')
    for c in s['claims']:
        keys(c,['id','meaning','mode','statement'],['parameters','conditions'])
        k=ident(c['id']);text(c['meaning']);need(k not in obligations,'重复命题 ID')
        params=c.get('parameters',{});conditions=c.get('conditions',[])
        need(isinstance(params,dict) and len(params)<=12 and isinstance(conditions,list) and len(conditions)<=16,'条件或参数格式')
        local=dict(env)
        for name,w in params.items():
            need(ident(name) not in local and name not in g.defs and w in env and w not in goals,'符号参数需独立来源见证')
            local[name]=atomic(name,env[w].unit,env[w].val)
        cond=[g.expr(t,local,params=params) for t in conditions]
        need(all(x.ids and not x.ids&goals for x in cond),'禁止目标回流到条件')
        e=g.expr(c['statement'],local,params=params)
        need(e.ids and set(params)<=e.ids,'结论须引用原文输入或有原文见证的参数')
        need(c['mode'] in ['diagnostic','independent'],'命题模式')
        need(c['mode']=='diagnostic' or not goals&e.ids,'披露目标只能用于 diagnostic','premise_error')
        assumptions=[a.lean for a in premises+cond]
        need(e.lean not in assumptions,'禁止把待证结论当作前提')
        sub=lambda formula:re.sub(r'\b[A-Za-z][A-Za-z0-9_]*\b',lambda m:params.get(m[0],m[0]),formula)
        truth=[Expr(sub(a.lean),a.unit,a.val,a.ids,a.used) for a in cond]
        certify(truth,k,bool(params))
        body=' → '.join(assumptions+[e.lean])
        stmt=('∀ '+' '.join('('+a+' : ℚ)' for a in params)+', ' if params else '')+body
        witness=' → '.join([sub(x) for x in assumptions]+['¬ '+sub(e.lean)])
        uses=sorted((e.ids-set(params))|set(params.values())|set().union(*(a.ids-set(params) for a in premises+cond)))
        rec=dict(id=k,meaning=c['meaning'],mode=c['mode'],statement=stmt,refutation=witness,
            parameters=params,uses=uses,functions=sorted(e.used))
        rec['digest']=key(rec);obligations[k]=rec;used.update(e.used)
    need(set(g.defs)<=used,'存在未进入结论的模型定义 '+','.join(sorted(set(g.defs)-used)))
    body=prefix
    for i,x in enumerate(checks):
        body+='theorem preflight'+str(i)+' : '+x['statement']+' := by decide +kernel\n#print axioms preflight'+str(i)+'\n'
    for o in obligations.values():body+='#check ('+o['statement']+' : Prop)\n'
    return dict(source=d['source'],document=originalDocument,published=pub,cutoff=cutoff,lateInputs=dates,model=s,observed=observed,
       prefix=prefix,obligations=obligations,checks=checks,failures=failures,preflight=body+'end Frozen\n',
       symbols=sorted(set(g.defs)|set(env)))
