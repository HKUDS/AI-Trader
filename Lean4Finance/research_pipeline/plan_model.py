"""Agent-authored questions and evidence DAG. No default thesis, stages, or valuation recipe."""
import json,re
from datetime import date
from fractions import Fraction as F
from .c4_document import key
from .ontology import arithmetic,ensure,operator,result_type

def parse(text):
    def unique(pairs):
        obj=dict(pairs)
        ensure(len(obj)==len(pairs),'重复的 JSON 键，请为证据设置不同 ID')
        return obj
    return json.loads(text,object_pairs_hook=unique)

def required(s,label):
    ensure(isinstance(s,str) and s.strip(),label)
    return s

def anchor(doc,span):
    ensure(isinstance(span,list) and len(span) in (2,3),'引用格式为 [块号,原词,可选出现次序]')
    i,q=span[:2]
    ensure(type(i)==int and 0<=i<len(doc['blocks']),'无此原文块')
    b=doc['blocks'][i]
    ensure(not b.get('hidden') and not b.get('chrome'),'页外或隐藏字段')
    required(q,'空引文')
    hits=[m.start() for m in re.finditer(re.escape(q),b['text'])]
    ensure(hits,f'块 {i} 未逐字命中，请重读')
    n=span[2] if len(span)==3 else 1 if len(hits)==1 else None
    ensure(type(n)==int and 1<=n<=len(hits),f'块 {i} 有 {len(hits)} 处匹配，需注明出现次序')
    return dict(block=i,quote=q,span=[hits[n-1],hits[n-1]+len(q)])

def dated(doc,i):
    ensure(type(i)==int and 0<=i<len(doc['blocks']),'日期锚点无效')
    b=doc['blocks'][i]
    ensure(not b.get('hidden') and not b.get('chrome') and len(set(b['dates']))==1,'日期不唯一或未命中')
    return b['dates'][0]

def observation(doc,cat,plan,h,x,published,cutoff):
    ensure(isinstance(x,dict) and isinstance(x.get('spans'),list) and x['spans'],'必须引用原文')
    spans=[anchor(doc,z) for z in x['spans']]
    c=required(x.get('concept'),'需填写概念');role=required(x.get('role'),'需填写角色')
    unit=cat['concepts'].get(c,{}).get('unit')
    raw=x.get('unit') or unit or 'text'
    precision=x.get('precision','printed');token=x.get('token')
    v=None
    if token is not None:
        token=str(token)
        ensure(re.fullmatch(r'[+\-−]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?',token) and len(token)<=48,'数字格式')
        match=None
        for b in spans:
            t=doc['blocks'][b['block']]['text']
            for m in re.finditer(r'(?<![\d.,+\-−])'+re.escape(token)+r'(?!\d|[,.]\d)',t):
                if b['span'][0]<=m.start() and b['span'][1]>=m.end():
                    match=(t[:m.start()],t[m.end():]);break
            if match:break
        ensure(match,'数字不在原文引文内、符号不一致或只截取了部分数字')
        before,after=match
        if re.search(r'(?:~|≈|about|approximately|nearly|almost|c\.)\s*(?:US[D$])?\s*$',before,re.I):precision='approximate'
        if re.match(r'\s*%',after):ensure(raw=='pct','原文为百分数')
        if re.match(r'\s*bps\b',after,re.I):ensure(raw=='bps','原文为基点')
        if re.match(r'\s*(?:bn|billion)\b',after,re.I):ensure(raw=='USDbn','原文为十亿')
        if re.match(r'\s*x\b',after,re.I):ensure(raw=='multiple','原文为倍数')
        if before.endswith('(') and after.startswith(')') and re.fullmatch(r'\([\d.,]+\)',before[-1:]+token+after[:1]):
            precision='parenthesized'
        norm={'USDbn':'USDm','USDtrn':'USDm','bps':'pp' if unit=='pp' else 'bps'}.get(raw,raw)
        ensure(norm==unit or unit is None,f'{c} 需要 {unit}，当前 {raw}。请核实指标或保留局部概念')
        ensure(norm not in ('text','date','status','prop'),'文本概念不能用作数字')
        v=str(F(token.replace('−','-').replace(',',''))*{'USDbn':1000,'USDtrn':1000000}.get(raw,F(1,100) if raw=='bps' and norm=='pp' else 1))
        unit=norm
    asof=dated(doc,x['asOfBlock']) if 'asOfBlock' in x else published
    if c=='market.price' and 'asOfBlock' not in x and any(re.search('closing price as of|quote date',b['text'],re.I) and b['dates'] for b in doc['blocks']):
        raise ValueError('请用 asOfBlock 绑定价格日期')
    if c=='market.peer_pe' and 'entity' not in x:x=dict(x,entity='peers')
    n=dict(id=h,concept=c,registered=c in cat['concepts'],role=role,period=x.get('period','?'),entity=x.get('entity','NVDA'),
       value=v,rawUnit=raw,unit=unit or raw,precision=precision,qualifier=x.get('qualifier','current'),shareBasis='unknown',
       basis='unknown',source=doc['source'],asOf=asof,available=not cutoff or (published!='unknown' and max(asof,published)<=cutoff),
       origin='agent',tainted=role.lower().startswith('goal') or c in ('valuation.target_price','rating.label','valuation.implied_pe'),
       anchors=spans,refs=[s['block'] for s in spans[1:]],**spans[0])
    return n

# Generic arithmetic requires like units, not a broker-specific recipe. Code is never interpolated from a plan.
BUILTIN={'add':'+','subtract':'-','ratio':'/','percent_of':'*'}
def evaluate(cat,s,xs):
    name=required(s.get('op'),'缺算子')
    vals=[F(x['value']) for x in xs if x.get('value') is not None]
    ensure(xs and len(xs)==len(vals) and all(x['precision']=='printed' and x['available'] and x['role']!='conflict' for x in xs),'输入未精确定位、存在冲突、近似或超出时点')
    diag=s.get('mode')=='diagnostic'
    taint=any(x['tainted'] for x in xs)
    ensure(not taint or diag,'结论只能用于明确的条件诊断')
    if len({x['period'] for x in xs})>1:
        required(s.get('bridge'),'跨期运算需说明对齐条件')
    if len({x['entity'] for x in xs})>1:
        ensure(diag and s.get('bridge'),'跨主体比较须明确为条件诊断并说明可比性')
    if name in ('math.delta','math.ratio') and len({x['concept'] for x in xs})>1:
        raise ValueError('同指标计算需同一概念。若只比较同单位原始数字，明确说明可比性并用 subtract 或 ratio')
    if name in BUILTIN:
        ensure(len(xs)==2,'二元运算需要两项')
        x,y=xs;a,b=vals
        ensure(x['unit']==y['unit'] if name!='percent_of' else y['unit']=='pct','量纲不相容')
        ensure(name!='ratio' or b!=0,'分母为零')
        unit='ratio' if name=='ratio' else x['unit']
        out='local.'+name
        symbol='(fun a b : ℚ => a '+BUILTIN[name]+' b'+(' / 100' if name=='percent_of' else '')+')'
        v={'add':lambda:a+b,'subtract':lambda:a-b,'ratio':lambda:a/b,'percent_of':lambda:a*b/100}[name]()
    else:
        op=operator(cat,name);name=op['id'];symbol=op['lean']
        ensure(op['mode']=='numeric' and op['rule'] not in ('buy','pv','prior'),'该算子需要独立形式化')
        out=result_type(cat,name,[x['concept'] for x in xs]);unit=cat['concepts'][out]['unit']
        if name in ('market.target_change','valuation.wacc_change'):
            ensure([x['qualifier'] for x in xs]==['previous','current'],'需依次给出前值、现值')
        if name=='valuation.spread':ensure(xs[0]['qualifier']==xs[1]['qualifier'],'模型版本不一致')
        if name in ('valuation.pe','valuation.pb','valuation.dcf'):
            ensure(not taint and all(x['period']!='?' for x in xs),'独立估值禁止目标回流，需明确期间')
            required(s.get('bridge'),'估值需说明期间、会计与股本口径的独立依据')
        if name in ('market.proxy_shares','unit.usdb_to_usdm'):
            ensure(xs[0].get('rawUnit')=='USDbn','要求原始十亿美元单位')
            vals[0]/=1000
        if name=='accounting.growth':
            years=[re.search(r'(?i)\b(FY|CY)\s*(?:20)?(\d{2})\b',x['period']) for x in xs]
            ensure(all(years) and years[0][1].upper()==years[1][1].upper() and int(years[0][2])+1==int(years[1][2]),'同比参数须为上年、当年，且同一财年序列')
            ensure(not any(re.search(r'(?i)\dQ|H[12]|[12]H',x['period']) for x in xs),'季度或半年度需要额外期间核验')
        if name=='accounting.margin':
            ensure(xs[0]['period']==xs[1]['period']!='?' and xs[0]['entity']==xs[1]['entity'],'利润与收入必须同期间、同主体')
        if name in ['valuation.implied_book','market.proxy_shares']:taint=True
        if name=='forecast.margin_factor':ensure([x['qualifier'] for x in xs]==['revenue','patmi'],'请按收入、归母利润的顺序注明修订项')
        v=100*(vals[1]-vals[0]) if op['rule']=='wacc_bps' else arithmetic(op,vals)
    return name,symbol,out,unit,vals,v,taint or diag

def ordered(steps,edges,ids):
    deps={i:set() for i in ids}
    for s in steps:
        ensure(isinstance(s.get('args'),list) and all(i in deps for i in s['args']),'步骤依赖不存在')
        deps[s['id']].update(s['args'])
    for row in edges:
        ensure(isinstance(row,list) and len(row)==3,'依赖边应包含起点、关系、终点')
        a,r,b=row
        ensure(a in deps and b in deps and required(r,'关系为空'),f'未定义的依赖端点 {a} → {b}，请核对证据 ID')
        deps[b].add(a)
    order=[]
    while deps:
        now=sorted(k for k,v in deps.items() if not v)
        if not now:
            chain=[];cursor=next(iter(deps))
            while cursor not in chain:
                chain.append(cursor);cursor=sorted(deps[cursor])[0]
            raise ValueError('存在循环依赖，须分开观察与待证结论 '+ ' ← '.join(chain[chain.index(cursor):]+[cursor]))
        for k in now:del deps[k]
        for v in deps.values():v.difference_update(now)
        order+=now
    return order

def selected_checks(f,doc,cat,tools,cutoff):
    """Only project the requested evidence and proof obligations. Never inherit legacy gaps."""
    if not tools:return
    from .c4_graph import compile_report
    legacy=compile_report(doc,'',cat,cutoff)
    calls={c['id']:c for c in legacy['calls']}
    def copy(i):
        if i in f['nodes']:
            ensure(i not in f['userIds'],'identifier reserved by deterministic checks')
            return
        f['nodes'][i]=legacy['nodes'][i]
        if i in calls:
            for a in calls[i]['inputs']:
                copy(a);f['edges'].append([a,'argument',i])
            f['calls'].append(calls[i])
    for tool,why in tools.items():
        required(why,'请说明工具用途')
        if tool=='table_intervals':
            for c in legacy['controls']:
                copy(c['derived']);copy(c['published']);f['controls'].append(c)
                f['edges'].append([c['derived'],c['status'],c['published']])
            count=len(f['controls'])
        elif tool=='rating_conditions':
            for r in legacy['rules']:
                for i in r['inputs']+[r['barrier']]+([r['peg']] if r.get('peg') else []):copy(i)
                f['rules'].append(r)
            for i,n in legacy['nodes'].items():
                if n.get('concept')=='meta.date' and n['origin']=='pattern':copy(i)
            count=len(f['rules'])
            if any(r['afterTitle'] for r in f['rules']):
                f['pending'].append(dict(reason='post_title_price',phrase='收盘价晚于标题日，仅事后条件检验。'))
        else:count=0
        if not count:f['pending'].append(dict(reason='tool_unavailable',phrase=tool+' 未返回可核验项目，不能判定原文遗漏。'))
        f['toolResults'][tool]=dict(why=why,count=count)

def compile_plan(doc,reply,cat,cutoff=None):
    plan=parse(reply)
    ensure(not doc['review'] and isinstance(plan,dict),'文档范围或计划格式待核')
    scope=required(plan.get('scope'),'请说明审计范围')
    ev=plan.get('evidence');qs=plan.get('questions');steps=plan.get('steps',[])
    tools=plan.get('tools',{});edges=plan.get('edges',[])
    ensure(isinstance(ev,dict) and ev and isinstance(qs,list) and qs,'请提供证据和自定问题')
    ensure(isinstance(steps,list) and isinstance(edges,list) and isinstance(tools,dict),'steps / edges 应为数组，tools 应为对象')
    ensure(len(steps)<=256 and len(ev)<=1024 and len(edges)<=3000,'计划超出单次资源限制')
    ids=list(ev)+[s['id'] for s in steps]
    ensure(len(set(ids))==len(ids) and all(re.fullmatch('[a-zA-Z][a-zA-Z0-9_]{0,63}',i) for i in ids),'证据或算子 ID 重复或非法')
    for q in qs:
        required(q.get('title'),'请填写问题');required(q.get('analysis'),'请说明解读')
        ensure(isinstance(q.get('refs'),list) and q['refs'] and all(i in ids for i in q['refs']),'问题引用无效 '+q['title'][:60])
        for k in ('alternatives','missing'):
            ensure(isinstance(q.get(k,[]),list) and all(isinstance(s,str) and s.strip() for s in q.get(k,[])),k+' 须为字符串列表')
    order=ordered(steps,edges,ids)
    if cutoff:date.fromisoformat(cutoff)
    pending=[];nodes={};calls=[]
    try:published=dated(doc,plan['dateBlock'])
    except (ValueError,KeyError):
        published='unknown';pending.append(dict(reason='date_uncertain',phrase='标题日未唯一定位，不能进行截止日核验。'))
    publisher=required(plan.get('publisher'),'缺署名机构')
    if publisher.lower() not in ' '.join(b['text'] for b in doc['blocks']).lower():
        pending.append(dict(reason='publisher_unconfirmed',phrase=publisher));publisher='unknown'
    stepmap={s['id']:s for s in steps}
    linked={}
    for a,r,b in edges:linked.setdefault(b,set()).add(a)
    weights={}
    for i in order:
        try:
            if i in ev:
                n=observation(doc,cat,plan,i,ev[i],published,cutoff)
                n['broker']=publisher
                if not n['available']:pending.append(dict(reason='as_of_exclusion',phrase=i+' 不满足截止日',block=n['block']))
                nodes[i]=n;weights[i]=1
            else:
                s=stepmap[i];args=s['args']
                ensure(all(x in nodes for x in args),'输入待核 '+','.join(x for x in args if x not in nodes))
                why=required(s.get('why'),'缺少计算依据')
                inputs=[nodes[k] for k in args]
                name,symbol,out,unit,vals,v,taint=evaluate(cat,s,inputs)
                weights[i]=1+sum(weights[k] for k in args)
                ensure(weights[i]<350 and len(str(v))<600,'计算树过大')
                ensure(all(c['id']!=i for c in calls),'运算标识重复')
                node=dict(id=i,concept=out,unit=unit,entity=inputs[0]['entity'],period=inputs[-1]['period'],
                          value=str(v),precision='printed',available=True,origin='calculation',role='derived',
                          asOf=max(n['asOf'] for n in inputs),tainted=taint,source=doc['source'])
                nodes[i]=node
                calls.append(dict(id=i,op=name,lean=symbol,inputs=args,output=out,value=str(v),args=list(map(str,vals)),
                  purpose='diagnostic' if taint else 'conditional',why=why,bridge=s.get('bridge'),version=cat['version']))
            if any(nodes.get(a,{}).get('tainted') for a in linked.get(i,[])):
                nodes[i]['tainted']=True
                if i in stepmap:calls[-1]['purpose']='diagnostic'
        except (ValueError,KeyError,ZeroDivisionError) as e:
            pending.append(dict(reason='anchor_or_type' if i in ev else 'step_unresolved',phrase=i+' · '+str(e),proposal=ev.get(i,stepmap.get(i))))
    ensure(any(i in nodes for i in ev),'没有定位到任何原文证据，请重读原文')
    for a,rel,b in edges:
        if not (a in nodes and b in nodes):pending.append(dict(reason='edge_unresolved',phrase=a+' → '+b))
    issues={}
    questions=[]
    for q in qs:
        usable=[j for j in q['refs'] if j in nodes and nodes[j]['available']]
        excluded=[j for j in q['refs'] if j not in usable]
        questions.append(dict(**q,usable=usable,excluded=excluded))
        for s in q.get('missing',[]):
            if usable:
                g=issues.setdefault(' '.join(s.lower().split()),dict(why='agent_requested',phrase=s,inputs=[],questions=[]))
                g['questions'].append(q['title']);g['inputs']=sorted(set(g['inputs']+usable))
    f=dict(source=doc['source'],date=published,document=key(doc),publisher=publisher,nodes=nodes,host=[dict(id=i) for i in ev if i in nodes],
           calls=calls,controls=[],rules=[],properties=[],rows=[],goals=[i for i,x in nodes.items() if x['role'].lower().startswith('goal')],
           gaps=list(issues.values()),pending=pending,questions=questions,scope=scope,toolResults={},userIds=ids,protocol='agent-plan/1',
           planHash=key(plan),version=cat['version'],registry=key(cat),cutoff=cutoff,stages=[],routes=[],
           edges=[e for e in edges if e[0] in nodes and e[2] in nodes]+[[z,'argument',s['id']] for s in calls for z in s['inputs']])
    selected_checks(f,doc,cat,tools,cutoff)
    f.pop('userIds')
    f['status']='review_requested' if f['pending'] else 'scoped_analysis'
    f['fingerprint']=key({k:v for k,v in f.items() if k not in ('pending','host')})
    return f
