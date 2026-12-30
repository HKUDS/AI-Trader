"""AND/OR evidence analysis for the five remaining frozen English NVDA reports.
A link to the text documents context, not satisfaction of the hidden condition."""
from itertools import product
from dataclasses import asdict
from .november_policy import Observation
from .november_evidence import minimize
from .november_global import need

# The following templates describe sufficient evidence routes, not unique economic causes.
SPECS={
 'dbs-may':dict(title='资本开支如何进入每股净资产？',focus='留存利润与市净率',
    narrative='云厂商投入与产能能否支持 FY27 收入？利润还须经过留存、回购和其他权益变动，才会影响每股净资产。',
    driver='客户资本开支中有多少能在 FY27 转化为公司订单？',conversion='竞争、产品周期和交付能力允许订单按期确认吗？',
    execution='售价与组合能覆盖销售预测吗？表内增速和金额互不相容。',
    adjustment='净利率、费用与税项能支持独立的归属净利润吗？',
    transfer='期初权益、派息、回购、其他权益变动和期末股数是否齐备？',
    extra='会计期间',limit='表头为 FY Apr，正文为 FY27F。先确认两者的财年及每股账面值定义。表内 18 倍并未声明与目标 20 倍使用同一分母。',
    proof='may_all_iff',ops='may_growth_misses',metric='净利润',ref='forwardPB',
    result='同一 BVPS 口径下，219.51 ÷ 18 × 20 = 243.90 美元。即使放宽报价和表内 P/B 的显示精度，仍不足 249.50 美元。该读法通过大盘 BUY 门槛，未通过小盘门槛。'),
 'ai-guidance':dict(title='收入上修能解释利润上修吗？',focus='数据中心与节省费用',
    narrative='FY24e 的收入和 PATMI 分别上修 30% 与 52%。报告将其归因于数据中心与费用节省。2Q 指引和全年修订分开记录。',
    driver='数据中心的单季超预期能延续到剩余季度吗？',conversion='数据中心贡献是否增量且与其他业务互不重复？',
    execution='交付量、售价和单位成本能支持全年增量毛利吗？',adjustment='旧利润基数、节省的费用与税率能共同解释 52% 上调吗？',
    transfer='各期再投资、营运资金、折旧能将经营收益转为可折现现金吗？',
    extra='旧估值参数',limit='未披露旧 WACC 和长期增长率。终值试验先假设与新值相同。报告给出目标价提高而评级下调，缺两期参考价格与分档规则。',
    proof='guidance_margin',ops='guidance_savings',metric='PATMI',ref='guidance',
    result='同口径正基数下，PATMI 利润率变为旧值的 76/65。按旧收入 100、旧利润 30、增量贡献率 55% 和税率 20% 的示例，费用须至少节省 3 个指数点才达到上调 52% 的目标。'),
 'blackwell':dict(title='Blackwell 放量为何可能增收减利？',focus='产品放量与早期成本',
    narrative='FY26e 收入上调 5%，PATMI 下调 3%。Blackwell 放量叙述支持一个成本机制，不能独自确定单位成本和毛利率。',
    driver='Blackwell 的实际增量订单能否覆盖旧产品替代？',conversion='放量速度、供给与交付能兑现预期增量吗？',
    execution='新增产品价格、单位制造成本与产品组合是否可核实？',adjustment='启动负担与税项能否解释利润下修？需要隔离关税风险和其他费用。',
    transfer='放量产生的营运资金占用和资本开支如何影响可分配现金？',
    extra='长期增长率',limit='WACC 从 6.8% 升至 7.9%。未披露长期增长率。以共同增长率为条件测试，不能从 PATMI 利润率下降推出毛利率的唯一变化。',
    proof='blackwell_terminal',ops='blackwell_ramp',metric='PATMI',ref='oldWacc',
    result='PATMI 利润率变为旧值的 97/105。在旧利润 40、增量销售 5、贡献率 50%、税率 20% 的示例中，放量费用达到 4 个指数点时，利润下调达到 3%。'),
 'inventory':dict(title='H20 减记会等额压低现金流吗？',focus='一次性损失与现金加回',
    narrative='FY26e 收入不变，PATMI 下调约 3%，一次性库存减记 45 亿美元。原文没有将利润跌幅表述为精确等式。',
    driver='减记是否一次性且全部计入本期销售成本？',conversion='此前是否已计入预计损失，是否有库存回收抵销？',
    execution='出口变化是否还影响收入、其他产品和后续处理费用？',adjustment='实际税盾、旧 PATMI 与其他修订能否解释近似降幅？',
    transfer='需要区分非现金加回、税收时点、后续处置和资本开支，不能重复扣除减记。',
    extra='长期增长率',limit='WACC 从 7.9% 降到 7.5%。增长率未披露。终值试验区分一次性损失剔除与按名义跌幅长期外推，后者只作压力情景。',
    proof='inventory_terminal',ops='inventory_charge',metric='PATMI',ref='charge',
    result='若 4.5 十亿美元减记全部非现金、当期税盾率为 t，净利润减少 4.5 × (1−t)，全额加回后 FCF 仅增加税盾 4.5 × t。若无即期税盾则现金流不变，其他因素固定。'),
 'roll-forward':dict(title='展期是否足以解释目标价上调？',focus='DCF 展期与终值',
    narrative='FY27e 收入与 PATMI 分别上修 12% 和 4%。WACC 保持 7.5%，长期增长率从 4.5% 降至 4.2%，同时把估值时点向前滚动。',
    driver='算力与网络需求能否按预测期形成新增订单？',conversion='交付路径是否允许收入上修，且没有重复确认？',
    execution='量价组合、增量成本能否同时支持销售与利润修订？',adjustment='费用、税及股东归属调整是否能解释 PATMI 仅上调 4%？',
    transfer='新增资本开支与现金转换率变化能支撑终值现金流增长吗？',
    extra='折现期间与基准',limit='新旧折现差已披露，仍缺展期后新增年度现金流及折现起点。同行折价只作比较，不替代 DCF。',
    proof='roll_required',ops='roll_margin',metric='PATMI',ref='oldGrowth',
    result='只看同一估值时点的永续终值，折现差从 3.0 升至 3.3 个百分点。下一期现金须增长超过 10% 才能提高终值。若终值也要增加 10%，所需增幅恰为 21%。这不要求整份 DCF 也遵守该倍数。')}

def solve_graph(rules,hidden,supplied):
    """Return prime sufficient sets; independently compare full monotone truth tables."""
    def visit(k,path):
        need(k not in path,'cycle')
        if k in hidden:return [[k]]
        if k in supplied:return [[]]
        need(k in rules and bool(rules[k]),'unbound or circular input '+k)
        paths=[]
        for clause in rules[k]:
            need(bool(clause),'empty route')
            for parts in product(*(visit(x,path|{k}) for x in clause)):
                paths.append(frozenset().union(*parts))
        return minimize(paths)
    def closure(chosen):
        live=set(chosen)|set(supplied)
        for k,clauses in rules.items():
            if any(live.issuperset(x) for x in clauses):live.add(k)
        return live
    need(not (set(hidden)&set(supplied)) and not (set(rules)&(set(hidden)|set(supplied))),'repeated identifier')
    result={}
    for k in rules:
        paths=visit(k,set())
        for a in paths:
            need(k in closure(a) and all(k not in closure(set(a)-{x}) for x in a),'not minimal')
        result[k]=dict(minimal=paths,common=sorted(set.intersection(*(set(a) for a in paths))))
    total=1<<len(hidden)
    for i in range(total):
        chosen={k for j,k in enumerate(hidden) if (i>>j)&1}
        actual=closure(chosen)
        for k,node in result.items():
            need((k in actual)==any(chosen.issuperset(b) for b in node['minimal']),'path coverage')
    return result,total

def ledger(d,doc):
    slug=d['slug'];s=SPECS[slug];may=slug=='dbs-may'
    metrics={};proofInputs={}
    for k,u in d['claims'].items():
        if may and k.startswith('cell'):
            period=u['period']
        elif k in ['quote','marketCap','quoteDate']:period='2026-05-21'
        elif k in ['salesBase','openingPB']:period='FY Apr 2026(A)'
        elif k in ['divRule','large','small','target','rating'] and may:period='12m'
        elif k in ['oldGrowth','oldWacc','priorRating','oldTarget']:period='previous model'
        elif k in ['wacc','growth','target','rating','pe','peers','discount'] and not may:period='current model'
        elif k in ['guidance','consensus','tolerance']:period='2Q24'
        elif k in ['revAttain','patAttain','charge']:period='1Q26'
        elif k in ['gameShare','gameDrop']:period='FY25 context'
        elif k in ['driver','risk']:period='narrative'
        else:period=('FY Apr ' if may else '')+d['period']
        role='statement' if k in ['driver','risk','quoteDate','divRule'] else 'goal' if k in ['target','rating'] else 'historical' if '(A)' in period else 'forecast'
        basis='same-period revision' if k in ['salesDelta','profitDelta'] else 'printed fiscal year, alignment pending' if may else 'published note'
        prec='approximate' if '~' in u['quote'] else 'text' if u.get('value') is None else 'printed'
        unit=u['unit']
        metrics[k]=asdict(Observation(k,u['label'],period,unit,[k],u.get('value'),role,basis,
                   vintage=d['source_sha256'],precision=prec,currency='USD' if unit.startswith('USD') else 'n/a'))
        metrics[k]['quote']=u['quote']
        if not k.startswith('cell'):proofInputs[k]=u['quote']
    hidden={}
    def add(k,label,description,*refs):
        need(all(x in proofInputs for x in refs),'source fragment')
        hidden[k]=dict(label=label,description=description,ref=list(refs))
    for k,label,keys in [('driver','经营规模',['driver',s['ref']]),('conversion','实现与替代',['driver','risk']),
        ('execution','执行与成本',['driver','salesPlan' if may else 'salesDelta']),
        ('adjustment','利润归因',['margin','netPlan'] if may else ['profitDelta','driver'])]:
        add(k,label,s[k],*keys)
    add('direct','独立盈利底稿','直接取得同口径的盈利底稿，独立复核预测及其基期。不可用目标价倒算。', 'netPlan' if may else 'profitDelta')
    add('transfer','权益滚动' if may else '现金流转换',s['transfer'],*(['openingPB','dps'] if may else ['profitDelta',s['ref']]))
    add('basis',s['extra'],s['limit'],*(['peg','forwardPB'] if may else ['wacc',s['ref']]))
    if not may:
        add('equity','从企业到每股','需显式预测期、终值、净债务、非经营资产与稀释后股数。','wacc')
        add('spot','时点与总回报','需要对应的参考价、股息、拆股可比性及持有期间。','risk')
        add('mandate','券商评级政策','须独立取得 Phillip 本期评级区间和边界，不能使用 DBS 政策。','driver')
    else:add('dividend','同期股息与分档','FY27 DPS 与未来 12 个月不一定重合，需要核实可比分档和派息。','dps','divRule','large','small')
    supplied={'peg','quote','large','small','divRule'} if may else {'wacc'}
    rules={'ops':[['driver','conversion','execution','adjustment']],
           'earnings':[['ops'],['direct']],
           'valuation':[['earnings','transfer','basis','peg']] if may else [['earnings','transfer','basis','wacc','equity']],
           'ratingCheck':[['valuation','quote','large','small','divRule','dividend']] if may else [['valuation','spot','mandate']]}
    need(not (supplied & {'rating','target','oldTarget'}) and supplied<=set(proofInputs),'target leakage')
    if may:
        add('book','独立预测 BVPS','若独立取得匹配期间的预测 BVPS，可绕过权益滚动，仍需核实分母口径。','forwardPB','peg')
        rules['valuation'].append(['basis','book','peg'])
    if slug=='inventory':
        add('shield','税盾与加回','核对减记是否非现金以及抵扣时点，不能假定全部可立即抵税。','charge','profitDelta')
        rules['valuation'][0].append('shield')
    if slug=='roll-forward':
        add('roll','展期增量','需要新进入预测窗口的现金流与估值日调整，增长率变化不能单独解释展期增量。','driver','oldGrowth')
        rules['valuation'][0].append('roll')
    nodes,n=solve_graph(rules,hidden,supplied)
    need(nodes['ratingCheck']['minimal']!=[[]],'missing evidence suppressed')
    return dict(metrics=metrics,evidence=proofInputs,hidden=hidden,nodes=nodes,checked=n,rules=rules,supplied=sorted(supplied))

