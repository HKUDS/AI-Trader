"""P0.2. Reviewed interpretation plus mechanically minimized missing-premise sets.
Each clause contains sufficient conditions. Unknown does not mean false."""
from .november_policy import policy
from .store import Store
from .november_global import need
from itertools import product

# Six different questions about "growth" deliberately do not share a single yes/no tag.
# Slice the exact quote where a sentence also contains a conclusion.
EVIDENCE={
 'industry':('行业云积压订单',[58],'USD2.5trn','2.5 万亿美元是行业云服务积压金额，未披露公司可确认的采购额。'),
 'adoption':('结构性需求',[26,30,31],'Structural AI demand','支持训练、推理及智能体投入的方向，缺少采购预算。'),
 'execution':('资金与部署',[60,61],'funding and deployment readiness','明确提出两个条件，没有说明已经满足。'),
 'supply':('存储与封装',[56,58],'Secured memory','供应有保障的定性表述，未披露两项独立上限。'),
 'executionRisk':('执行及客户关系',[67,68,69],'product execution','原文将其视为维持信心的条件，无法量化折价。'),
 'competition':('竞争与关税',[71,72,74],'Rising competition','竞争可能影响份额，关税可能影响成本，未给冲击幅度。'),
 'rollout':('产品放量',[31,34,37],'nearly USD20bn','首季接近 200 亿美元，不能年化四倍或与同一批订单重复计算。'),
 'roadmap':('产品与 CPU',[40,41,44],'more than double','没有说明 CPU 指标单位，不能推导公司整体销售增长。'),
 'util':('利用率',[58],'full GPU utilisation','GPU 满载不等于所有新增订单均可按期交付。'),
 'guidance':('管理层指引',[50,53,56],'c.75%','约数与季度指引不构成分析师年度预测下限。'),
 'premium':('估值溢价风险',[67,68],'valuation premium','并未给出由风险或可比公司推算 13 倍的定价方程。'),
 'method':('估值方法披露',[366],'primary analyst','报告只指明可联系分析师。'),
 'pricing':('定价与毛利率',[65,66,67],'pricing','价格应支持毛利率回升是方向判断。'),
 'gm':('FY28 毛利率预期',[66,67],'72–73%','作为条件预测采用 72% 下界，不据此认定毛利率一定实现。'),
 'base':('FY27 收入基准',[84,86,90],'424,153','作为重建 FY28 增量时的比较基数，不等于可保留的其余收入。'),
 'peg':('原文倍数',[64],'13x CY27F P/E','仅提取倍数及适用期间。'),
 'quote':('参考价',[22,57],'125.53','只在留存快照中复核，不作标题日交易信号。'),
 'policy':('评级规则',[324,328],'>15%','12 个月含息回报，大盘严格超过 10%，小盘严格超过 15%。'),
 'forward':('首页远期倍数',[47,48],'8.19','未标明盈利期间。'),
 'capital':('市值与成交量',[32,33,35,36],'3031.17','现价市值推算的股数不能自动替代未来加权稀释股数。'),
 'period':('财年及日历年',[80,85,64],'FY Jan','FY28 与 CY27 的一月差异需要分配与同口径桥接。'),
 'cash':('现金流预测',[134,139,146,151],'342,345','记录预测供比较。没有经营现金流和本金偿付底稿。')}
# Status of the quantified lower bound, not of the existence of the text.
H={
 'scope':('收入范围可加总','rollout roadmap industry','按客户、产品和期间拆分，余额排除该渠道，不能重复确认。'),
 'other':('其余收入可维持基期','base roadmap rollout','核对存量流失和非本渠道业务，至少 424,153 百万美元。'),
 'realize':('积压订单按期转化','industry guidance','核对履约期、撤单和预付款，各系数的乘积须覆盖收入缺口。'),
 'procure':('云服务转为新增采购','adoption util','剔除存量算力、自研芯片和人工服务，核对新增硬件预算。'),
 'capture':('英伟达可获得份额','adoption competition','需订单分配与客户采购清单，不假设市场份额恒定。'),
 'fund':('客户具备融资能力','execution executionRisk','核对可用资金，不能将融资依赖直接当成资金已落实。'),
 'ready':('按期部署并确认收入','execution guidance','对齐机房通电、部署、验收和财务确认时点。'),
 'paid':('直接核实可兑现订单','execution','替代证据路径。若有独立的可执行、已融资且可部署订单下界，就无需由行业积压反推。'),
 'memory':('存储足量','supply','统一到参考价格下的可交付量，核实供应上限是否涵盖所需量。'),
 'pack':('封装足量','supply','独立核对先进封装及良率，不能与存储保障合并。'),
 'price':('售价及产品组合下界','pricing competition','核实成交价相对参考价的比例。折价会抬高所需交付量。'),
 'deduct':('毛利以下扣减受限','gm competition','费用、税项、其他损益和归属调整的净扣减不超过 130,840.76 百万美元。'),
 'timing':('同口径跨年利润下界','period method','核对普通股利润口径及两个一月的分配。与股数上界合用后须越过严格门槛。'),
 'shares':('加权稀释股数上界','capital','核对发行与回购计划，以及按期加权后的分母。'),
 'ratio':('两种 EPS 之间存在下界','forward period','替代证据路径。CY27F EPS 严格超过隐含远期 EPS 的 69.30% 或 72.45%。'),
 'pricingRule':('估值倍数有独立依据','premium method executionRisk','需要明确的同业、增长和风险到估值的映射。计算评级时 13 倍是原文给定条件。'),
 'cost':('单位成本及产品组合','pricing competition','需核实成本和组合是否允许毛利率达到 72%。'),
 'cfo':('经营现金流与再投资桥','cash','需同一现金流定义、现金转化与资本性支出及本金偿付。')}
# An alternative is a conjunction of parent nodes. The two lower bounds
# (orders, capacity) are measured at the price-adjusted required volume.
RULES={
 'orders':[['industry','realize','procure','capture','fund','ready'],['paid']],
 'supplyGate':[['memory','pack']],
 'delivery':[['orders','supplyGate']],
 'sales':[['scope','base','other','delivery','price']],
 'marginFromCosts':[['price','cost']],
 'profit':[['sales','gm','deduct']],
 'freeCash':[['profit','cfo']],
 'cy':[['profit','timing','shares']],
 'sustainPE':[['pricingRule']],
 'operatingBuy':[['cy','peg','quote','policy']],
 'buy':[['operatingBuy'],['ratio','forward','peg','quote','policy']]}
LABELS=dict(zip(RULES,['可兑现采购','可交付能力','足量交付','FY28 收入达到预测','从成本推导毛利率下界','净利润达到预测','独立推导自由现金流','跨年 EPS 越过门槛','独立支持 13 倍','经营路径支持 BUY','任一路径支持 BUY']))
CONTEXT={'orders':'adoption execution rollout guidance util competition','supplyGate':'supply','sales':'roadmap guidance','profit':'pricing','marginFromCosts':'pricing','freeCash':'cash','cy':'capital period','sustainPE':'premium method executionRisk','buy':'forward'}
def minimize(sets):
    distinct=set(sets)
    return sorted([sorted(s) for s in distinct if not any(t<s for t in distinct)],key=lambda s:(len(s),s))

def solve(goal,rules=RULES,seen=()):
    if goal in seen:raise ValueError('Circular support')
    if goal in H:return [[goal]]
    if goal in EVIDENCE:return [[]]
    if goal not in rules:raise ValueError('Unknown or forbidden leaf '+goal)
    candidates=[]
    for branch in rules[goal]:
        if not branch:raise ValueError('Empty rule')
        for paths in product(*(solve(x,rules,seen+(goal,)) for x in branch)):
            candidates.append(frozenset().union(*paths))
    return minimize(candidates)

def derive(active,rules=RULES):
    reached=set(EVIDENCE)|set(active)
    for k,branches in rules.items():
        if any(all(p in reached for p in branch) for branch in branches):reached.add(k)
    return reached

def evidence(d):
    b=d['blocks'];facts={}
    for k,(label,ix,needle,limit) in EVIDENCE.items():
        literal=' '.join(b[i]['text'] for i in ix)
        need(needle in literal,'changed text '+k)
        if k=='peg':literal='Our TP is pegged to 13x CY27F P/E.'
        if k=='period':literal='FY Jan · FY2028(F) · CY27F P/E'
        need('USD200' not in literal and 'Maintain BUY' not in literal,'goal leaked')
        facts[k]=dict(label=label,blocks=ix,quote=literal,limit=limit)
    hidden={k:dict(label=v[0],refs=v[1].split(),check=v[2]) for k,v in H.items()}
    nodes={}
    for k,r in RULES.items():
        paths=solve(k);must=set.intersection(*map(set,paths));union=set.union(*map(set,paths))
        nodes[k]=dict(label=LABELS[k],rules=r,context=CONTEXT.get(k,'').split(),minimal=paths,necessary=sorted(must),
                      alternatives=sorted(union-must),unused=sorted(set(H)-union),
                      deletion=[{x: k in derive(set(p)-{x}) for x in p} for p in paths])
        need(all(k in derive(p) for p in paths) and not any(any(z.values()) for z in nodes[k]['deletion']),'non-minimal')
    for k,h in hidden.items():
        need(set(h['refs'])<=facts.keys(),'unbound evidence')
        h['relation']='仅有定性或相关证据' if k not in ('ratio','paid','timing','shares','deduct','pricingRule','cost','cfo','other','scope') else '缺少关键数值或口径'
        h['necessaryFor']=[g for g,v in nodes.items() if k in v['necessary']]
        h['alternativeFor']=[g for g,v in nodes.items() if k in v['alternatives']]
    return dict(facts=facts,hidden=hidden,nodes=nodes)

if __name__=='__main__':
    s=Store()
    try:
        d,_=policy(s);e=evidence(d);print(e['nodes']['buy']['minimal'])
    finally:s.close()
