"""Compile a typed partial investment argument. Numeric derivations are distinct from hypotheses."""
from fractions import Fraction as F
from collections import defaultdict
import re
from .c4_document import key
from .c4_claims import facts
from .ontology import result_type,arithmetic,ensure

def half(token):
    s=token.strip('()')
    return F(1,2*10**(len(s.split('.')[1]) if '.' in s else 0))

def interval(a,b,out,growth):
    x,y,z=[F(t['value']) for t in (a,b,out)]
    dx,dy,dz=[half(t['quote']) for t in (a,b,out)]
    z=z/100+int(growth);dz/=100
    if min(x-dx,y-dy,z-dz)<=0:return None
    lo=max(y-dy,(x-dx)*(z-dz));hi=min(y+dy,(x+dx)*(z+dz))
    witness=[]
    if lo<=hi:
        value=(lo+hi)/2
        u=(max(x-dx,value/(z+dz))+min(x+dx,value/(z-dz)))/2
        witness=list(map(str,[u,value,value/u]))
    return dict(box=list(map(str,[x,y,z,dx,dy,dz])),witness=witness,status='compatible' if witness else 'conflict')

def compile_report(doc,reply,cat,cutoff=None):
    f=facts(doc,reply,cat);nodes=f['nodes'];claims=list(nodes.values())
    date=f['date'];B=doc['blocks'];ops=cat['operators']
    calls={};edges=set();controls=[];gaps=[];rules=[];goals=[]
    def gap(stage,why,*ids,**kw):
        gaps.append(dict(stage=stage,why=why,inputs=list(ids),**kw))
    def edge(a,b,r):edges.add((a,b,r))
    def eligible(x):
        return not cutoff or ('unknown' not in [date,x['asOf']] and max(date,x['asOf'])<=cutoff)
    def select(c,**kw):
        return sorted([x['id'] for x in claims if x['concept']==c and eligible(x)
                       and all(x.get(k)==v for k,v in kw.items())],key=lambda z:(nodes[z]['block'],z))
    def exact(c,**kw):
        return [i for i in select(c,**kw) if nodes[i]['value']!=None and nodes[i]['precision']=='printed' and nodes[i]['origin']!='host']
    def one(ids):
        return ids[0] if ids and len({nodes[i]['value'] for i in ids})==1 else None
    def emit(target,ids,*,purpose='arithmetic',rule=None,period=None):
        if any(not i for i in ids):return None
        args=[nodes[i] for i in ids]
        if not all(eligible(x) and x['value'] is not None and x['precision']=='printed' and x['role'] not in ['conflict','unknown'] for x in args):return None
        if any(x['tainted'] for x in args) and purpose!='disclosure_change':
            gap('typed','conclusion_leakage',*ids);return None
        if len(set(x['entity'] for x in args))>1 and not (rule=='discount' and [x['entity'] for x in args]==['NVDA','peer']):
            gap('typed','issuer',*ids);return None
        types=[x['concept'] for x in args];choices=[]
        for op in ops.values():
            if rule and op['rule']!=rule or len(op['inputs'])!=len(ids) or op['mode']!='numeric':continue
            try:typ=result_type(cat,op['id'],types)
            except (ValueError,KeyError):continue
            if typ==target:choices.append(op)
        if len(choices)!=1:
            gap('typed','missing_or_ambiguous_operator',*ids,output=target,candidates=[x['id'] for x in choices]);return None
        op=choices[0];name=op['id'];vals=[F(x['value']) for x in args]
        if name=='market.proxy_shares':vals[0]/=1000
        if name=='accounting.growth':
            ensure(args[0]['year']+1==args[1]['year'] and args[0]['grid']==args[1]['grid'],'growth alignment')
        elif name in ['market.target_change','valuation.wacc_change']:
            ensure([x['qualifier'] for x in args]==['previous','current'] and args[0]['block']==args[1]['block'],'not an explicit local pair')
        elif name=='rating.barrier':
            ensure(args[1]['role']=='policy' and args[1]['qualifier'] in ['large','small'] and args[1]['refs'],'no rating policy')
        elif name=='forecast.margin_factor':
            ensure([x['qualifier'] for x in args]==['revenue','patmi'] and args[0]['period']!='?','incorrect revision base')
        elif name in ('valuation.pe','valuation.pb'):
            ensure(args[1]['role']=='assumption' and args[0]['period']!='?' and args[0]['shareBasis']!='unknown','independent base required')
        elif name=='valuation.spread':
            ensure(all(x['qualifier']=='current' for x in args),'model vintage')
        if name not in ('accounting.growth','rating.barrier') and len({x['period'] for x in args})!=1:
            gap('typed','period_mismatch',*ids);return None
        try:v=100*(vals[1]-vals[0]) if op['rule']=='wacc_bps' else arithmetic(op,vals)
        except (ValueError,ZeroDivisionError) as ex:
            gap('typed','domain',*ids,detail=str(ex));return None
        body=dict(op=name,inputs=ids,output=target,version=op['version'],purpose=purpose)
        h='v'+key(body)[:20]
        calls[h]=dict(id=h,**body,lean=op['lean'],value=str(v),args=list(map(str,vals)))
        nodes[h]=dict(id=h,concept=target,value=str(v),role='derived',unit=cat['concepts'][target]['unit'],
            entity=args[0]['entity'],period=period or args[-1]['period'],asOf=max(x['asOf'] for x in args),origin='calculation',
            precision='printed',tainted=any(x['tainted'] for x in args),source=doc['source'])
        for i in ids:edge(i,h,'argument')
        return h
    for x in claims:
        x['tainted']=x['role']=='goal' or x['concept'] in ['rating.label','valuation.target_price','valuation.implied_pe']
        if not eligible(x):gap('cutoff','excluded',x['id'])
        if x['role']=='goal' and eligible(x):goals.append(x['id'])
    grid={(r['grid'],r['concept']):r for r in f['rows'] if r['concept']!='change.yoy'}
    def relate(a,b,out,growth):
        x,y,t=[nodes[i] for i in (a,b,out)]
        z=emit(t['concept'],[a,b] if growth else [b,a],rule='growth' if growth else 'margin')
        if not z or not t['value']:return
        box=interval(x,y,t,growth)
        if box:
            controls.append(dict(derived=z,published=out,**box));edge(z,out,'conflicts' if not box['witness'] else 'consistent')
        else:gap('table','unsupported_interval',a,b,out)
    for row in f['rows']:
        cid=row['concept'];g=row['grid']
        if cid=='change.yoy':
            base=next(r for r in f['rows'] if r['row']==row['base'])
            byyear={nodes[k]['year']:k for k in base['data']}
            for z in row['data']:
                y=nodes[z]['year']
                if y in byyear and y-1 in byyear:relate(byyear[y-1],byyear[y],z,True)
        elif cid in ['ratio.net_margin','ratio.ebitda_margin','ratio.gross_margin','ratio.patmi_margin']:
            profit={'ratio.net_margin':'finance.net_profit','ratio.ebitda_margin':'finance.ebitda','ratio.gross_margin':'finance.gross_profit','ratio.patmi_margin':'finance.patmi'}[cid]
            for z in row['data']:
                p=nodes[z]['period']
                a=one(exact('finance.revenue',period=p,grid=g));b=one(exact(profit,period=p,grid=g))
                if a and b:relate(a,b,z,False)
                if a and cid=='ratio.net_margin':
                    rate=emit('model.factor',[z],rule='fraction')
                    earnings=emit(profit,[a,rate],rule='mul',purpose='conditional_profit')
                    if b and earnings:edge(earnings,b,'compare_only')
    for cid,output,rule in [('valuation.target_price','change.target_revision','growth'),('valuation.wacc','change.wacc_bps','wacc_bps')]:
        for old in exact(cid,qualifier='previous'):
            cur=one(exact(cid,qualifier='current',block=nodes[old]['block']))
            if cur:emit(output,[old,cur],rule=rule,purpose='disclosure_change')
    w=one(exact('valuation.wacc',qualifier='current'));growth=one(exact('valuation.terminal_growth',qualifier='current'))
    spread=emit('change.points',[w,growth],rule='sub')
    for pe in exact('market.pe',origin='corroborated'):
        peer=one(exact('market.peer_pe',origin='corroborated',block=nodes[pe]['block']))
        disc=emit('market.discount',[pe,peer],rule='discount')
        for printed in exact('market.discount',block=nodes[pe]['block']):
            if disc:edge(disc,printed,'compare_only')
    for rev in exact('change.revision',qualifier='revenue'):
        profit=one(exact('change.revision',qualifier='patmi',block=nodes[rev]['block'],period=nodes[rev]['period']))
        emit('model.factor',[rev,profit],rule='mfactor',purpose='relative_margin')
    current=exact('valuation.target_price',qualifier='current',role='goal')
    target=one(current)
    for other in exact('valuation.target_price',qualifier='sidebar'):
        if target and nodes[target]['value']!=nodes[other]['value']:
            edge(other,target,'conflicts');gap('goal','sidebar_conflict',other,target)
    if current and not target:gap('goal','target_conflict',*current)
    spot=one(exact('market.price',role='market'))
    cap=one(exact('market.cap',role='market'))
    if spot and cap and nodes[spot]['asOf']==nodes[cap]['asOf'] and any('usdb' in B[j]['text'].lower() for j in nodes[cap]['refs']):
        emit('market.share_proxy',[cap,spot],rule='proxy')
    cuts=exact('rating.buy_cut',role='policy')
    if not cuts:gap('rating','missing_issuer_policy')
    if not spot:gap('rating','missing_admissible_quote')
    if not target:gap('goal','missing_unambiguous_target')
    for cut in cuts:
        barrier=emit('model.price',[spot,cut],rule='hurdle',purpose='threshold')
        if barrier and target:
            g=F(nodes[barrier]['value'])-F(nodes[target]['value'])
            rules.append(dict(type='dividend_iff',inputs=[spot,target,cut],barrier=barrier,gap=str(g),branch=nodes[cut]['qualifier'],
                afterTitle=nodes[spot]['asOf']>date,conditionalOn='published target, 12-month total return, size branch'))
    # A proof about the published target never supplies that target as an assumption to valuation.
    routes=[]
    for mult,base,route in [('valuation.pe_multiple','finance.eps','valuation.pe'),('valuation.pb_multiple','finance.bvps','valuation.pb')]:
        for peg in exact(mult,role='assumption'):
            p=nodes[peg]['period'];routes.append(route)
            if F(nodes[peg]['value'])>0:
                for condition in rules:
                    if 'peg' in condition:condition['peg']=None
                    else:condition.update(peg=peg,required=base,basePeriod=p)
            independent=one([i for i in exact(base,period=p) if nodes[i]['shareBasis']!='unknown' and nodes[i]['role']=='forecast'])
            if not independent:gap('valuation','need_independent_per_share_base',peg,required=base,period=p)
            else:
                val=emit('valuation.target_price',[independent,peg],rule='mul')
                if val and target:edge(val,target,'compare_only')
    if w or select('valuation.dcf'):
        routes.append('valuation.dcf')
        missing=[a['name'] for a in ops['valuation.dcf']['inputs'] if a['name'] not in ([k for k,v in [('w',w),('g',growth)] if v])]
        gap('valuation','missing_discounted_cashflow_inputs',*[i for i in [w,growth,spread] if i],required=missing)
    if not routes:gap('valuation','no_attested_method')
    # Stage edges encode support/qualification and proof obligations, never numeric entailment.
    stages=['business','revenue','profit','cash','valuation','target','rating']
    for stage in stages:nodes['@'+stage]=dict(id='@'+stage,origin='obligation',stage=stage)
    for left,right in zip(stages,stages[1:]):
        if right=='cash' and 'valuation.dcf' not in routes:continue
        if left=='cash' and 'valuation.dcf' not in routes:edge('@profit','@valuation','requires');continue
        edge('@'+left,'@'+right,'requires')
    for i,x in nodes.items():
        if x['origin']=='obligation' or not eligible(x):continue
        c=x['concept'];stage=None
        if c.startswith('business.') or c=='finance.inventory_charge':stage='business'
        elif c in ['finance.revenue','change.yoy','change.revision'] and x.get('base') in (None,'finance.revenue'):stage='profit' if x.get('qualifier') in ('patmi','adjusted_patmi') else 'revenue'
        elif c in ['finance.net_profit','finance.patmi','finance.adjusted_patmi','ratio.net_margin','finance.eps']:stage='profit'
        elif c in ['finance.fcf','finance.cfo','finance.capex']:stage='cash'
        elif c=='valuation.target_price':stage='target'
        elif c.startswith(('market.','valuation.')):stage='valuation'
        elif c.startswith('rating.'):stage='rating'
        if stage:
            rel={'risk':'risk','condition':'condition','goal':'reported_goal','comparison':'comparison','policy':'policy','derived':'calculation','support':'support_candidate'}.get(x['role'],'evidence')
            edge(i,'@'+stage,rel)
    for stage in stages:
        if stage=='cash' and 'valuation.dcf' not in routes:continue
        if not any(y=='@'+stage and not x.startswith('@') for x,y,_ in edges):gap(stage,'no_disclosure')
    gap('business','qualitative_drivers_do_not_identify_amounts')
    derived_targets=[h for h,c in calls.items() if c['output']=='valuation.target_price' and not nodes[h]['tainted']]
    if not derived_targets:gap('rating','independent_target_not_established')
    if len(routes)>1:gap('valuation','competing_methods')
    for rule in rules:
        if rule['afterTitle']:gap('rating','post_title_only',*rule['inputs'])
    # Check combined dependency graph. Agreement / disagreement are comparisons only.
    deps=defaultdict(list)
    for a,b,rel in edges:
        ensure(a in nodes and b in nodes,'unknown endpoint')
        if rel not in ('consistent','conflicts','compare_only'):deps[b].append(a)
    seen=set();stack=set()
    def visit(v):
        if v in stack:raise ValueError('cycle '+v)
        if v not in seen:
            stack.add(v)
            for u in deps[v]:visit(u)
            stack.remove(v);seen.add(v)
    for v in nodes:visit(v)
    properties=[]
    for a in claims:
        metric=a.get('comparison')
        if not metric or a['role'] not in ('historical','market') or not eligible(a):continue
        matches=[b for b in claims if b.get('comparison')==metric and b['block']==a['block'] and b['role'] in ('consensus','comparison') and b['unit']==a['unit'] and b['period']==a['period'] and eligible(b)]
        if len(matches)!=1:gap('comparison','ambiguous_comparator',a['id']);continue
        b=matches[0];higher=F(a['value'])>F(b['value'])
        if metric=='reported_beat':
            ensure(a['concept']==b['concept'] and a['entity']==b['entity'],'consensus mismatch')
            note='按正文披露数值比较实际值和一致预期，未独立核定分析师样本。'
        else:
            ensure(a['entity']!=b['entity'] and a['unit']=='multiple','benchmark mismatch')
            note='仅比较原文同期列出的交易市盈率，不假设盈利口径相同，不能据此判断高估或低估。'
        properties.append(dict(kind=metric,inputs=[a['id'],b['id']],higher=higher,condition=note))
        edge(a['id'],b['id'],'conflicts' if metric=='reported_beat' and not higher else 'compare_only')
    for call in calls.values():
        if call['op']=='forecast.margin_factor':
            properties.append(dict(kind='margin_ratio',inputs=call['inputs'],output=call['id'],
                condition='同一预测期、相同归属口径、原收入为正。可推出利润率的相对变化，无法推出利润绝对额。'))
    drivers=[x['id'] for x in claims if x['concept']=='business.ai_demand' and x['role']=='support' and eligible(x)]
    capacities=[x['id'] for x in claims if x['concept']=='business.capacity' and eligible(x)]
    if drivers and capacities:
        properties.append(dict(kind='fulfillment',inputs=sorted(drivers+capacities),
          condition='附加模型。仅在订单和产能按同一期间及固定价格计量、交付取两者较小时适用。研报未给出的定量前提保持未决。'))
    f.update(properties=properties,edges=sorted(map(list,edges)),calls=[calls[k] for k in sorted(calls)],routes=sorted(set(routes)),gaps=gaps,
        rules=rules,goals=sorted(goals),controls=controls,cutoff=cutoff,version=cat['version'],registry=key(cat),
        document=key(doc),status='insufficient_evidence' if gaps else 'needs_review',stages=stages)
    f['fingerprint']=key({k:v for k,v in f.items() if k not in ['pending','host']})
    return f
