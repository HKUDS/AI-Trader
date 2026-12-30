"""Reader and P0 dashboard. Only the checked grid is exposed as scenario results."""
from pathlib import Path
from fractions import Fraction as F
import json
from .store import PROJECT
from .coverage import certificate
from .generate_thesis import generate,sha,PROTOCOL,CORE
from .thesis_search import STAGES

UI=PROJECT/'research_pipeline/thesis_ui'
LABELS={
 'ratingFlipIff':'同业绩情景下评级翻转的充要条件','changes_band_iff':'区间评级的反转条件','changes_floor_iff':'单侧收益门槛的反转条件','invalid_route_blocked':'拒绝无效估值参数','make':'业务驱动与估值路径','refPoint':'基准参数','baseline':'基准模型','scenarios':'六维参数网格',
 'preserves':'保留收入与净利润方向','reversals':'筛选有效反例','searchSpecification':'反例筛选的充分性与必要性',
 'conditions':'完整判断的充要条件','profitTest':'利润增长的充要条件','deliveryTest':'需求与产能须同时过线',
 'sourceBuyIff':'DBS 的 BUY 条件与业务边界','noPublishedPolicy':'评级规则缺失时返回未知',
 'conditionalBuyIff':'给定收益门槛时的充要条件','conditionalBandIff':'给定评级区间时的充要条件',
 'noncashBridge':'非现金减记与当期税盾','chargeNotTwice':'减记加回的金额',
 'baseValid':'基准有效且保留方向','sliceCase':'只改变一个业务参数','critical':'单参数临界值','sliceEquation':'参数对判断差额的影响',
 'thresholdIff':'严格阈值的充要条件','guardedThreshold':'输入合法且超过阈值的充要条件','exactBoundary':'恰好相等时不通过',
 'reportBarrier':'原文目标价比较线','meetsReport':'是否达到原文比较线','reportIff':'达到原文比较线的充要条件',
 'reportWitness':'目标价比较的反例参数','reportComparisonReverses':'目标价比较的反转证明',
 'nearestPoint':'网格优先反例参数','nearestReverses':'优先反例证明','jointPoint':'联合冲击参数',
 'jointReverses':'联合冲击翻转证明','matchedPoint':'同收入同利润的反例参数','matchedReverses':'同业绩判断翻转',
 'sameSalesAndProfit':'反例中收入和净利润完全相同','separateShocks':'联合冲击的各个真子集',
 'properSubsetsDoNotReverse':'任一非空真子集均未翻转',
 'decision_iff':'正斜率、零斜率与负斜率的完整判据','working_capital_iff':'营运资金占用的充要条件',
 'search_exact':'网格搜索的正确性与完整性','constrained_exact':'有前提约束的搜索充要条件',
 'charge_effect':'库存减记如何影响利润','noncash_effect':'非现金减记的现金影响','cash_gain_iff':'现金流改善的充要条件',
 'bottlenecks_iff':'需求和产能的联合必要充分条件','discounted_iff':'折现估值的充要条件','flip_iff':'反转的充要条件',
 'guarded_iff':'有效判断与边界的等价性','earnings_gain_iff':'利润改善的充要条件',
 'assess':'可选评级政策','interval_rating_iff':'评级区间的充要条件','buy_rating_iff':'单侧评级的充要条件',
 'Ops':'经营参数','Route':'估值口径','Case':'情景对象','valid':'参数合法性','boundary':'分情况判据',
 'delivered':'新增交付','sales':'收入','costChange':'销售成本增量','grossChange':'毛利增量','net':'净利润',
 'fcf':'自由现金流','cfo':'经营现金流','taxChange':'税额变化','pretaxChange':'税前利润增量',
 'discountedValue':'显式期与终值折现','cashFor':'非现金加回及再投资','target_affine':'估值与交付量之间的线性关系'}

def conditions(d):
    c=d['summary']['cutoff']
    key=d['spec']['axes'][c['axis']][1]
    unit={'working':d['spec']['unit'],'other':'美元 / 股'}.get(c['driver'],'')
    return f"{key} {c['operator']} {float(F(c['root'])):.6g} {unit}"

def attach_reader(payload,s,declarations):
    cert=certificate(s,'thesis')
    if cert['status']!='current':raise ValueError('P0 certificate unavailable')
    proofs=cert['result']['proof_axioms']
    for d in generate(s,True)[1]:
        slug=d['slug'];spec=d['spec'];ev=d['evidence']
        data=(payload if slug=='dbs-nov' else payload['cases'][slug])['data']
        if d['source_id']!=data['source_id']:raise ValueError('P0 viewer source mismatch')
        data['p0_count']=cert['result']['report_theorems'][slug]
        data['p0_note']=spec['thesis']
        axes=' · '.join('x'+str(j+1)+' '+a[1] for j,a in enumerate(spec['axes']))
        assumptions={'mechanism':spec['mechanism'],'assumptions':spec['assumptions'],'rule':spec['rule'],'missing':spec['missing'],'axes':axes}
        if spec['method']=='DCF':assumptions['common']=json.loads(PROTOCOL.read_text())['common']
        for k,v in assumptions.items():data['assumptions']['p0_'+k]={'text':v}
        for module,path in [(d['module'],d['file']),('ResearchCore.Thesis',CORE)]:
            shared=module=='ResearchCore.Thesis'
            data['modules'].append(dict(id=module,file=path,source=(PROJECT/path).read_text(),sha256=sha(PROJECT/path)))
            for e in declarations(PROJECT/path,module):
                name=e['name'];isproof=e['declaration_kind']=='theorem'
                if isproof and e['id'] not in proofs:raise ValueError('Unverified theorem '+e['id'])
                category='proof' if isproof else 'model'
                note='项目共享模型。先检查输入有效性，再读取相应的充要条件。'
                keys=[];ass=[]
                if not shared:
                    stage='reportComparison' if name in ('reportBarrier','meetsReport','reportIff','reportWitness','reportComparisonReverses') else 'net' if name=='profitTest' else 'fcf' if name in ('noncashBridge','chargeNotTwice') else 'decision'
                    keys=ev[stage].copy()
                    if name=='reportBarrier':
                        keys=['reportedTarget' if slug=='dbs-nov' else 'target'] if slug.startswith('dbs') else list(dict.fromkeys(ev['hurdle']+['oldTarget','target']))
                    if name in ['noncashBridge','chargeNotTwice']:keys=['charge']
                    if name=='make':
                        keys=list(dict.fromkeys(keys+ev['fcf']+spec['context']))
                    if name=='ratingFlipIff':
                        note='在相同参考价、股息及假定评级政策下，比较基准与同业绩反例。若券商政策缺失，本式只给出符号条件。'
                    if name in ('conditionalBuyIff','conditionalBandIff','noPublishedPolicy'):
                        keys=['rating']
                    note='高亮为输入及相关语境。参数范围、结构方程和反例由项目设定。'
                    if name in ('critical','thresholdIff','guardedThreshold','exactBoundary','sliceEquation'):
                        note='其余参数固定在基准，且输入有效时，'+conditions(d)+'。此处为近似展示，精确分数见 critical。'
                    if name=='ratingFlipIff':
                        note='在相同参考价、股息及假定评级政策下，比较基准与同业绩反例。若券商政策缺失，本式只给出符号条件。'
                    if name in ('conditionalBuyIff','conditionalBandIff','noPublishedPolicy'):
                        note='评级仅按原文记录。区间、股息和可比参考价若由外部提供，可按声明的条件检验。'
                    if name in ('jointPoint','jointReverses','nearestPoint','nearestReverses','matchedPoint','matchedReverses','reportWitness','reportComparisonReverses','separateShocks','properSubsetsDoNotReverse'):
                        category='constructed'
                        note='构造反例。高亮为研究问题的原始输入，冲击值和参数组合来自项目网格。'
                    if name in ['nearestPoint','matchedPoint','jointPoint','separateShocks','reportWitness','scenarios','refPoint']:
                        keys=list(spec['context'])
                        note='参数按 x1 至 x6 排列。高亮仅提供业务语境，参数取值见项目假设。'
                    ass=['p0_'+k for k in assumptions]
                if not set(keys)<=set(data['evidence']):raise ValueError('Missing P0 anchor '+str(set(keys)-set(data['evidence'])))
                e.update(file=path,category=category,scenario='global',label=LABELS.get(name,name),note=note,
                    mapping='context' if name in ['nearestPoint','matchedPoint','jointPoint','separateShocks','reportWitness','scenarios','refPoint'] else 'inputs' if keys else 'none',
                    source_keys=keys,assumption_ids=ass,curated=True,
                    source_pages=sorted({l['page'] for k in keys for l in data['evidence'][k]['locations']}))
                data['entries'].append(e)

def attach(template,data,s):
    cert=data['coverage']['certificates']['thesis']
    if cert['status']!='current':return template
    _,docs,grids=generate(s,True)
    protocol=json.loads(PROTOCOL.read_text())
    records=[]
    for d in docs:
        spec=d['spec'];slug=d['slug'];st=d['summary']
        selected={k:v for k,v in st.items() if k!='frontier'}
        rows={''.join(map(str,idx)):[str(row[k]) for k in STAGES+['reportHurdle']]+[row['pass'],row['premise'],row['meetsReport']] for idx,row in grids[slug].items()}
        date=next(row['published'] for row in data['coverage']['sources'] if row['id']==d['source_id'])
        if not date:raise ValueError('Missing report date')
        records.append(dict(slug=slug,model={**spec,'date':date},summary=selected,rows=rows,threshold=conditions(d),
                            proof_count=cert['result']['report_theorems'][slug]))
    data['p0']=dict(reports=records,stages=STAGES+['reportHurdle'],common=protocol['common'])
    return template.replace('<button data-tab="investment">','<button data-tab="thesis">六份研报 · 压力测试</button><button data-tab="investment">',1).replace('<section id="investment"',(UI/'section.html').read_text()+'<section id="investment"',1).replace('</style>',(UI/'style.css').read_text()+'</style>',1).replace('function tab(id)',(UI/'dashboard.js').read_text()+'\nfunction tab(id)',1)
