"""Source-preserving audit. Only the six frozen readings are imported, never stress inputs."""
from fractions import Fraction as F
from collections import Counter
import json,re
from .store import Store, PROJECT
from .revision_readings import sha
from .investment_chain_reading import build as read_nov
from .generate_company_revisions import generate_one, rat, save, emit

CORE='ResearchCore/SourceAudit.lean'
DIR='ReportModels/SourceAudit'
BATCH='ReportModels/SourceAuditBatch.lean'
LEDGER='source_audit.json'
NAMES={'dbs-nov':'November','dbs-may':'May','ai-guidance':'Guidance',
       'blackwell':'Blackwell','inventory':'Inventory','roll-forward':'Roll'}
KIND={'conflict':'条件冲突','compatible':'局部相容','forced':'条件成立','open':'两种结果均可','missing':'披露不足','review':'需核口径','repair':'补充模型'}
ROW_LABELS={'Sales':'收入','Gross Profit':'毛利润','EBITDA':'EBITDA','Net Profit':'净利润','FCF':'自由现金流','CAPEX':'资本开支'}
def show(x,precision=4):
    return f'{float(x):,.{precision}f}'.rstrip('0').rstrip('.') if precision else f'{float(x):,.0f}'

def solve(a,b,c,da,db,dc):
    """Exact witness search for y = x*k on a positive box, including touching boundaries."""
    x0,x1=a-da,a+da
    y0,y1=b-db,b+db
    k0,k1=c-dc,c+dc
    if min(x0,y0,k0)<=0 or min(da,db,dc)<0:raise ValueError('Invalid positive box')
    left=max(y0,x0*k0);right=min(y1,x1*k1)
    if left>right:
        return dict(gap=str(left-right),side='above' if y0>x1*k1 else 'below',
                    removed=dict(base=str(b/c),output=str(a*c),factor=str(b/a)),restored=str(b/a))
    # Prefer an interior witness so a tie convention is not needed.
    y=(left+right)/2
    x=(max(x0,y/k1)+min(x1,y/k0))/2
    return dict(witness=list(map(str,(x,y,y/x))),touch=left==right)

def table_sources(s,doc):
    sid=doc['source_id']
    src=s.registry['sources'][sid]
    blocks=json.loads((s.root/src['logical']['file']).read_text())['blocks']
    bb=[x for x in blocks if x['source_anchor']['page']==2]
    n=5 if sid!='DBS26' else 4
    fy='FY Jan' if n==5 else 'FY Apr'
    years=[f'FY{y}('+('A' if y<=2026 else 'F')+')' for y in range(2024,2024+n)]
    if [x['text'] for x in bb[2:3+n]]!=[fy]+years:raise ValueError('Fiscal header changed')
    ev=doc['claims']; start=3+n;rows={}
    def loc(x,role):
        return dict(page=2,role=role,rects=[x['source_anchor']['bbox']],block=x['id'],label=x['text'])
    # Each y/y row belongs to the immediately preceding measure, never the closest number.
    for row,kind in [(r,k) for r in ROW_LABELS for k in ('amount','growth')]+[('EBITDA','margin'),('Net Profit','margin')]:
        head=bb[start];header={'amount':row,'growth':'% y/y','margin':row.replace(' Profit','')+' Margin (%)'}[kind]
        if head['text']!=header:raise ValueError('Row mismatch '+header)
        if kind=='amount':base=head
        keys=[]
        for j,year in enumerate(years):
            v=bb[start+1+j];quote=v['text']
            if not re.fullmatch(r'[\d,]+' if kind=='amount' else r'(?:\d+\.\d|\(\d+\.\d\))',quote):
                raise ValueError('Unexpected display precision '+quote)
            value=F(quote.replace(',','').replace('(','-').replace(')',''))
            key=f'cell{start}_{j}';keys.append(key)
            context=[head,bb[3+j],bb[2]]+([base] if kind=='growth' else [])
            label=year+' '+ROW_LABELS[row]+{'amount':'','growth':'同比','margin':'率'}[kind]
            ev[key]=dict(label=label,quote=quote,value=str(value),period=fy+' '+year,source='S1',
                         unit='USD_million' if kind=='amount' else 'percent',block=v['id'],
                         locations=[loc(v,'value')]+[loc(x,'context') for x in context])
        rows[row,kind]=keys;start+=n+1
    return rows,years,fy

def load_report(s,slug):
    if slug=='dbs-nov':
        i,d=read_nov(s,True)
        claims={x['key']:dict(label=x['key'],quote=str(F(x['value']['numerator'],x['value']['denominator'])),
            value=str(F(x['value']['numerator'],x['value']['denominator'])),source='S1',period=x['period'],
            unit=x['unit'],anchor=x['anchor'],role=x.get('role')) for x in d['inputs']}
        for x in d['source_claims']:
            k='claim:'+x['id'].split(':claim:')[-1]
            claims[k]=dict(label=k,quote=x['anchor']['source_quote'],anchor=x['anchor'],source='S1',value=None)
        date='2026-11-18';theme='市盈率与评级';period='FY Jan / CY27F';file=i['file']
    else:
        d,_=generate_one(s,slug,True)
        claims={k:dict(v,source='S1') for k,v in d['inputs'].items()}
        date=d['date'];theme=d['theme'];period=d['period'];file='revisions/'+slug+'.json'
    sid=d['source_id'];src=s.registry['sources'][sid]
    if src['language']!='en' or src['subject_scope']!='nvidia_company':raise ValueError(sid)
    for key,claim in claims.items():
        if slug=='dbs-nov':
            claim['quote']=claim['anchor'].get('raw_excerpt') or claim['anchor'].get('source_quote') or claim['quote']
        if claim.get('value') is None:claim['role']='reported_text'
    return dict(slug=slug,source_id=sid,source_sha256=d['source_sha256'],reading=file,
        date=date,theme=theme,period=period,claims=claims,nodes=[],publisher='DBS' if slug.startswith('dbs') else 'Phillip',
        file=DIR+'/'+NAMES[slug]+'.lean',module='ReportModels.SourceAudit.'+NAMES[slug])

class Builder:
    def __init__(self,d):
        self.d=d
        self.x={k:F(v['value']) for k,v in d['claims'].items() if v.get('value') is not None}
        self.lines=['module','public import ResearchCore.SourceAudit','','@[expose] public section',
                    'set_option autoImplicit false','set_option maxHeartbeats 700000',
                    'namespace '+d['module'],'open ResearchCore.SourceAudit','']
    def add(self,key,title,stage,status,inputs,rule,result,code='',*,uses=(),context=(),proofs=(),data=None,origin='S3',goal=None):
        if code:self.lines.extend([code.strip(),''])
        names=re.findall(r'^theorem (\w+)',code,re.M)
        if not names and status not in ('review','missing'):raise ValueError('No proof '+key)
        self.d['nodes'].append(dict(id=key,title=title,stage=stage,status=status,inputs=list(inputs),uses=list(uses),
            context=list(context),rule=rule,result=result,proofs=names,shared=list(proofs),origin=origin,data=data or {},goal=goal))
    def close(self):
        self.lines+=['end '+self.d['module'],'']
        return '\n'.join(self.lines)

def identity(m,key,title,keys,kind,da=F(1,2),db=F(1,2),dc=F(1,2000),stage='财务勾稽'):
    a,b,z=[m.x[k] for k in keys]
    off={'growth':1,'margin':0,'discount':1}[kind]
    sign=-1 if kind=='discount' else 1
    c=off+sign*z/100
    vals=[a,b,c,da,db,dc]; cell='⟨'+', '.join(map(rat,vals))+'⟩'
    cert=solve(*vals)
    label='同比' if kind=='growth' else '利润率' if kind=='margin' else '折价'
    implied=(b/a-off)*100*sign
    unit=' 倍' if kind=='discount' else ' 百万美元'
    rule={'growth':'本期 = 上期 × (1 + 同比率)','margin':'利润 = 收入 × 利润率',
          'discount':'公司 P/E = 同业 P/E × (1 − 折价率)'}[kind]
    rule+=f'。同一口径，金额或倍数 ±{show(da)}，百分比 ±{show(dc*100)} 个百分点，端点均包含。'
    result=f'印刷值 {show(z)}%，按展示点值反算 {show(implied)}%。'
    cert.update(box=list(map(str,vals)),implied=str(implied),identity=kind)
    if 'witness' in cert:
        x,y,k=map(F,cert['witness'])
        code=f"""theorem {key} : Feasible {cell} := by
  exact ⟨{rat(x)}, {rat(y)}, {rat(k)}, by unfold InBox inside; decide +kernel, by decide +kernel⟩"""
        status='compatible'
        result+='存在满足三个显示区间的组合。'+('只在端点相交，需核对舍入规则。' if cert['touch'] else '')
    else:
        code=f"""theorem {key} : MinimalConflict {cell} := by
  apply separated <;> decide +kernel

theorem {key}Restore : CorrectedFactor {cell} ({rat(b)} / {rat(a)}) := by
  apply restore <;> decide +kernel"""
        status='conflict'
        result+=f'即使放宽显示精度，两个区间仍至少相差 {show(F(cert["gap"]),6)}{unit}。请核实原表口径。'
    m.add(key,title,stage,status,keys,rule,result,code,proofs=['separated','restore'] if status=='conflict' else ['Feasible'],data=cert)

def dbs_table(s,d):
    rows,years,fy=table_sources(s,d)
    return [(f"yoy{row.replace(' ','')}{2024+j}",f'{year} · {ROW_LABELS[row]}同比',
             [rows[row,'amount'][j-1],rows[row,'amount'][j],rows[row,'growth'][j]],'growth')
            for j,year in reversed(list(enumerate(years))) if j>0 for row in ROW_LABELS]+[
           (f"rate{row.replace(' ','')}{2024+j}",f'{year} · {ROW_LABELS[row]}率',
             [rows['Sales','amount'][j],rows[row,'amount'][j],rows[row,'margin'][j]],'margin')
            for j,year in reversed(list(enumerate(years))) for row in ('EBITDA','Net Profit')]


def dbs(m):
    d=m.d;nov=d['slug']=='dbs-nov';x=m.x
    pk,tk,mk,lk,sk,div,rating=('price','reportedTarget','multiple','largeThreshold','smallThreshold','claim:total_return','claim:buy') if nov else ('quote','target','peg','large','small','divRule','rating')
    q,t,mul,h,hs=[x[k] for k in [pk,tk,mk,lk,sk]]
    if any(d['claims'][k]['unit']!=unit for k,unit in [(pk,'USD_per_share'),(tk,'USD_per_share'),(mk,'multiple'),(lk,'percent'),(sk,'percent')]):
        raise ValueError('Wrong rating units')
    if nov and d['claims'][mk]['period']!='CY27F': raise ValueError('Wrong EPS basis')
    Q,T,M,H,S=map(rat,[q,t,mul,h,hs])
    basis='CY27F EPS' if nov else 'FY27F BVPS'
    context=['claim:structural_demand','claim:capacity','claim:backlog','claim:conversion_condition','claim:execution_condition'] if nov else ['driver','risk']
    m.add('businessEvidence','业务证据能否确定收入增量？','业务证据','missing',[],
          '原文提到的行业积压订单、融资、部署与产能仅作支持关系。' if nov else '原文将客户资本开支承诺列为增长动力，并提及竞争风险。',
          '缺少公司可得份额、转化节奏、实际交付和单价。不能把行业金额直接记作公司收入。',context=context,origin='S1')
    m.add('deliveryBridge','补充交付约束后，何时能增长？','业务证据','repair',[],
          '仅在补充模型中假定同价、同口径，交付 = min(可兑现订单, 产能)。订单高于基期，产能至少维持基期。',
          '产能等于基期可使交付持平，产能等于订单可使交付增长。给定订单增长，产能超过基期是交付增长的充要条件。原文没有给出这些量。',
          """theorem deliveryBridge (base orders : ℚ) (ho : base < orders) :
    OpenQuestion (fun c => base ≤ c) (fun c => base < fulfill orders c) ∧
    (∀ c, base < fulfill orders c ↔ base < c) :=
  ⟨orders_alone base orders ho, delivery_repair base orders ho⟩""",
          context=context,proofs=['orders_alone','delivery_repair'],origin='S5')
    rows=[n for n in d['nodes'] if n['id'] in ('yoySales2028','yoyNetProfit2028')] if nov else [
        n for n in d['nodes'] if n['id'] in ('yoySales2027','yoyNetProfit2027')]
    sa,sb,na,nb=[k for n in rows for k in n['inputs'][:2]]
    a,b,u,v=[x[k] for k in (sa,sb,na,nb)]
    A,B,U,V=map(rat,(a,b,u,v))
    op='<' if u/a<v/b else '>'
    m.add('growthBridge','收入和净利润增长，净利率也提高吗？','财务推论','forced',[sa,sb,na,nb],
          '在相同会计口径下只取最近两列金额。利润率提高当且仅当利润增长倍数大于收入增长倍数。表中印刷增速、利润率另行核对。',
          f'两项金额均增长，净利率从 {show(100*u/a)}% 变为 {show(100*v/b)}%，'+('有所提高。' if op=='<' else '反而下降。')+'这里只比较两列预测或基期金额，不作因果归因。',
          f"""theorem growthBridge :
    {A} < {B} ∧ {U} < {V} ∧ {U}/{A} {op} {V}/{B} := by
  decide +kernel

theorem growthTest :
    {U}/{A} < {V}/{B} ↔ {B}/{A} < {V}/{U} := by
  apply margin_growth_iff <;> decide +kernel""",proofs=['margin_growth_iff'])
    link=['revenue27','revenue28','profit27','profit28'] if nov else ['salesPlan','netPlan']
    m.add('valuationGap','财务预测能否独立复现目标价？','估值','missing',[mk],
          '目标价 = '+show(mul)+' × '+basis+'。锁定倍数。原文目标价只作比较，禁止倒算值回流。',
          ('未取得独立 CY27F EPS、逐季利润与加权稀释股数。EPS 是否调整或稀释也待确认。财年数据不能直接当作自然年每股盈利。' if nov else
           '缺少可核对的独立 FY27F 每股账面值、权益变动及股数。表内市场 P/B 与目标倍数用途不同。'),
          context=link,goal=tk,origin='S1')
    r=q*(1+h/100)
    lo=q/mul;hi=q*(1+2*h/100)/mul
    m.add('valueGap','仅给倍数和参考价，能保证大盘 BUY 吗？','估值','open',[pk,mk,lk,div],
          '只检验倍数到评级这一步。保持估值倍数、参考价和大盘规则，允许缺失的每股指标为正、同期间股息非负。没有把目标价作为前提。',
          f'两个见证均取零股息。每股指标分别对应参考价本身及两倍门槛涨幅。只能证明该组输入不足，不能推翻整份报告。',
          f"""theorem valueGap :
    OpenQuestion (fun p : ℚ × ℚ => 0 < p.1 ∧ 0 ≤ p.2)
      (fun p => Clears {Q} ({M} * p.1) {H} p.2) := by
  exact ⟨⟨({rat(hi)},0),by decide +kernel,by unfold Clears; decide +kernel⟩,
         ⟨({rat(lo)},0),by decide +kernel,by unfold Clears; decide +kernel⟩⟩""",
          data=dict(axis=basis,yes=str(hi),no=str(lo),fixed='股息均为 0，倍数不变。'),proofs=['OpenQuestion'],goal=rating)
    m.add('valueCut','缺失的每股指标需要达到多少？','估值','forced',[pk,mk,lk,div],
          '按报告的大盘股严格门槛和 12 个月总回报定义，D 表示同期每股股息。等号不通过。',
          f'充要条件为 {show(mul)} × {basis} + D > {show(r,6)} 美元。若 D = 0，临界值约为 {show(r/mul,6)} 美元。',
          f"""theorem valueCut (v d : ℚ) :
    Clears {Q} ({M} * v) {H} d ↔ ({rat(r)} - d) / {M} < v := by
  have eq : {Q} * (1 + {H} / 100) = {rat(r)} := by decide +kernel
  rw [← eq]
  exact value_iff _ _ _ _ _ (by decide +kernel)""",
          proofs=['value_iff','return_iff'],data=dict(cut=str(r),zero_dividend=str(r/mul)))
    for lk2,threshold,branch,lab in [(lk,h,'largeBuy','大盘'),(sk,hs,'smallBuy','小盘')]:
        K=rat(threshold);gap=q*(1+threshold/100)-t
        code=f"""theorem {branch}Iff (d : ℚ) : Clears {Q} {T} {K} d ↔ {rat(gap)} < d := by
  unfold Clears
  constructor <;> intro a <;> linarith"""
        if gap<0:
            code+=f"""

theorem {branch} : Forced (fun d => 0 ≤ d) (Clears {Q} {T} {K}) := by
  apply dividend_floor; decide +kernel"""
            result=f'目标价隐含涨幅 {show(100*(t/q-1),2)}%，非负股息下均超过 {show(threshold)}% 门槛。'
            dq=F(1,200);dt=F(1,2)
            buffer=t-dt-(q+dq)*(1+threshold/100)
            if buffer<=0:raise ValueError('Rounding robustness must be audited separately')
            code+=f"""

theorem {branch}Minimal : MinimalBuyPair {Q} {T} {K} {rat(dq)} {rat(dt)} := by
  apply robust_pair <;> decide +kernel"""
            status='forced';data=dict(buffer=str(buffer))
        else:
            code+=f"""

theorem {branch} : OpenQuestion (fun d => 0 ≤ d) (Clears {Q} {T} {K}) := by
  exact ⟨⟨{rat(2*gap)},by decide +kernel,by unfold Clears; decide +kernel⟩,⟨0,by decide +kernel,by unfold Clears; decide +kernel⟩⟩"""
            result=f'仅凭非负股息无法确定。同期股息须严格超过 {show(gap,6)} 美元。这里不指定公司的市值归类。'+('表中 FY27 DPS 未确认对应这 12 个月。' if not nov else '')
            status='open';data=dict(axis='同期股息',no='0',yes=str(2*gap),fixed='见证用 0 和两倍临界值，不代表股息预测。')
        m.add(branch,lab+'股分支 · 给定目标价能否推出 BUY？','评级',status,[tk,pk,lk2,div],
              '按报告展示点值，同一报价时点及 12 个月口径。总回报 = (目标价 + 股息) / 参考价 − 1，股息非负。',
              result,code,context=['dps'] if not nov and gap>=0 else [],goal=rating,proofs=['Clears','return_iff']+(['MinimalBuyPair','robust_pair'] if gap<0 else []),data=data)
    m.add('mandate','能否从经营前提一路推出报告的评级？','评级','missing',[],
          '目标价作为评级输入时可检验收益规则，但作为待证结论时需要独立的每股指标。',
          '估值输入尚缺。大盘和小盘分别检查，未用市值猜测券商分档。不能从评级算术直接推出真实回报。',
          uses=['businessEvidence','growthBridge','valuationGap','largeBuy','smallBuy'],goal=rating,origin='S1')
    if nov:
        m.add('timing','股价是否在标题日已经可知？','业务证据','review',[],
              '标题标注 11 月 18 日，收盘价标注 11 月 20 日。',
              '只作留存快照的内部审计。未确认版本、更新时点或发布时点前，禁止按标题日回测。',
              context=['claim:header_date','claim:price_date'],origin='S1')


def phillip(m):
    d=m.d;x=m.x;slug=d['slug'];inv=slug=='inventory'
    o,t=x['oldTarget'],x['target'];O,T=rat(o),rat(t)
    if any(d['claims'][k]['unit']!='percent' for k in ['salesDelta','profitDelta']) or any(
        d['claims'][k]['unit']!='USD_per_share' for k in ['oldTarget','target']):raise ValueError('Units')
    notes={
        'ai-guidance':'数据中心增长和费用节省各贡献多少？缺分部利润及费用桥。',
        'blackwell':'Blackwell 放量影响毛利，但缺销量、售价与增量成本。不能从净利率反推唯一原因。',
        'inventory':'减记为 45 亿美元。未披露完整税务影响、其他修订及现金加回，不能令减记直接等于 PATMI 或现金流变动。',
        'roll-forward':'展期、收入修订和长期增长率调整同时发生，缺各项对目标价的独立贡献。'}
    m.add('drivers','经营原因能否单独解释修订？','业务证据','missing',[],
          '保留券商对业务驱动因素和风险的陈述，因果归因需要独立的数量关系。',notes[slug],
          context=['driver','risk']+(['charge'] if inv else []),origin='S1')
    if inv:
        if x['salesDelta']!=0 or x['profitDelta']>=0 or '~' not in d['claims']['profitDelta']['quote']:raise ValueError('Approximation changed')
        m.add('marginEffect','收入不变，PATMI 利润率是否下降？','财务推论','forced',['salesDelta','profitDelta'],
              '同一期、同一口径、收入为正。只使用原文下调的方向，不给约 3% 设定人为区间。',
              '任意幅度的下调均使 PATMI / 收入下降。没有将约数当成精确修订率。',
              """theorem marginEffect (sales old new : ℚ) (hs : 0 < sales) (hc : new < old) :
    new / sales < old / sales := flat_sales_lower_margin _ _ _ hs hc""",
              proofs=['flat_sales_lower_margin'])
    else:
        ds,dp=x['salesDelta'],x['profitDelta'];k=(100+dp)/(100+ds)
        rel='<' if k>1 else '>'
        m.add('marginEffect','修订后 PATMI 利润率如何变化？','财务推论','forced',['salesDelta','profitDelta'],
              '同一预测期、同一口径，原收入及 PATMI 为正。按印刷点值比较新旧预测，区别于同比。',
              f'新利润率是旧值的 {k} 倍，相对变化 {show((k-1)*100)}%，无需假设原收入或原利润的绝对值。',
              f"""theorem marginEffect (s p : ℚ) (hs : 0 < s) :
    revised p {rat(dp)} / revised s {rat(ds)} = p / s * {rat(k)} := by
  rw [margin_ratio _ _ _ _ hs (by decide +kernel)]
  have e : (1 + {rat(dp)}/100)/(1 + {rat(ds)}/100) = {rat(k)} := by decide +kernel
  rw [e]

theorem marginDirection (s p : ℚ) (hs : 0 < s) (hp : 0 < p) :
    p / s {rel} revised p {rat(dp)} / revised s {rat(ds)} := by
  rw [marginEffect s p hs]
  linarith [div_pos hp hs]""",proofs=['margin_ratio'],data=dict(ratio=str(k)))
    if slug=='ai-guidance':
        g,tol,cons=[x[k] for k in ('guidance','tolerance','consensus')]
        low=g*(1-tol/100);high=g*(1+tol/100)
        m.add('guidanceRange','整段 2Q24 指引都高于一致预期吗？','业务证据','forced',['guidance','tolerance','consensus'],
              '使用原文 ±2% 的相对区间，只比较指引与一致预期。',
              f'区间 [{show(low)}, {show(high)}] 十亿美元，最低值仍高于 {show(cons)} 十亿美元。不能推出实际收入。',
              f"""theorem guidanceRange : Forced (fun v : ℚ =>
    {rat(g)}*(1-{rat(tol)}/100) ≤ v ∧ v ≤ {rat(g)}*(1+{rat(tol)}/100))
    (fun v => {rat(cons)} < v) := by
  refine ⟨⟨{rat(g)},by decide +kernel⟩,?_⟩
  intro v h
  exact lt_of_lt_of_le (by decide +kernel : {rat(cons)} < {rat(g)}*(1-{rat(tol)}/100)) h.1""")
    if inv:
        a,b=x['revAttain'],x['patAttain'];k=b/a
        m.add('attainment','首季利润率与全年预测的关系','财务推论','forced',['revAttain','patAttain'],
              '假定两项达成率对应同一版全年预测，按展示点值计算。',
              f'首季 PATMI 利润率是全年预测的 {k} 倍。不能据此独立归因给库存减记。',
              f"""theorem attainment (s p : ℚ) (hs : 0 < s) :
    (p * {rat(b)}/100) / (s * {rat(a)}/100) = p/s * {rat(k)} := by
  field_simp
  ring""")
    if slug=='blackwell':
        m.add('rampCost','收入上修，什么情况下利润仍会下降？','财务推论','repair',[],
              '补充模型将同一期间新增税后贡献记作 A，全部增量负担记作 B，利润变化为 A − B。',
              '利润下降当且仅当 B > A。该条件无法确定 Blackwell 的具体放量成本。',
              """theorem rampCost (a b : ℚ) : a - b < 0 ↔ a < b := sub_neg""",
              context=['driver','profitDelta'],origin='S5')
    if slug=='roll-forward':
        identity(m,'peerDiscount','同业折价与两项市盈率能否相容？',['peers','pe','discount'],'discount',
                 dc=F(1,200),stage='估值')
        w,g,g0=x['wacc'],x['growth'],x['oldGrowth']
        m.add('spread','长期增长假设对折现差的影响','估值','forced',['wacc','growth','oldGrowth'],
              'WACC 不变，比较 WACC − g 的百分点差。',
              f'折现差从 {show(w-g0)} 扩大到 {show(w-g)} 个百分点。展期与现金流仍会影响估值。',
              f"""theorem spread : 0 < {rat(w)} - {rat(g0)} ∧ {rat(w)} - {rat(g0)} < {rat(w)} - {rat(g)} := by
  decide +kernel""")
    if 'oldWacc' in x:
        w,u=x['wacc'],x['oldWacc'];a,b=sorted([w,u])
        m.add('discountChange','资本成本变化能否确定折现方向？','估值','forced',['wacc','oldWacc'],
              '只检验相同正现金流的一期折现，不假定完整 DCF 只含一期。',
              'WACC 从 '+show(u)+'% 调到 '+show(w)+'%。相同正现金流的一期现值'+('提高' if w<u else '降低')+'，无法据此锁定目标价。',
              f"""theorem discountChange (cash : ℚ) (h : 0 < cash) :
    cash / (1+{rat(b)}/100) < cash / (1+{rat(a)}/100) := by
  exact div_lt_div_of_pos_left h (by decide +kernel) (by decide +kernel)""")
    m.add('dcfGap','能否独立复现目标价？','估值','missing',[k for k in ['wacc','growth'] if k in x],
          '核对已披露估值参数，不以目标价拟合缺失现金流。',
          '公开正文不含完整逐期现金流、估值时点、权益桥及股数。不能把 PATMI 修订直接当作现金流修订。',
          uses=['marginEffect'],goal='target',origin='S1')
    ratio=t/o
    # One unknown r. Both witnesses even respect a price rise where the note mentions performance.
    lo=(1+ratio)/2 if ratio>1 else ratio/2
    hi=ratio+(abs(1-ratio)/2 if ratio!=1 else 1)
    m.add('upsideGap','目标价变动能确定潜在涨幅改善吗？','评级','open',['oldTarget','target'],
          '同一拆股口径，比较两次的目标价 / 参考价 − 1，不含股息。令 r 为新旧参考价之比，正文未给出可比的价格对。',
          f'改善当且仅当 r < {ratio}（约 {show(ratio,6)}）。两个见证只改变未披露的 r，保留两个目标价。该问题不等同于券商评级。',
          f"""theorem upsideGap : OpenQuestion (fun r => 0 < r) (Improves {O} {T}) := by
  apply relative_gap _ _ {rat(lo)} {rat(hi)} <;> decide +kernel

theorem upsideCut (r : ℚ) : Improves {O} {T} r ↔ r < {rat(ratio)} := by
  rw [upside_iff _ _ _ (by decide +kernel : 0 < {O})]
  have h : {T} / {O} = {rat(ratio)} := by decide +kernel
  rw [h]""",proofs=['relative_gap','upside_iff','comparable_prices'],data=dict(axis='参考价比 r',yes=str(lo),no=str(hi),cut=str(ratio),
          fixed='逻辑见证围绕临界值构造，无市场概率含义。'))
    m.add('mandate','能否推出 '+d['claims']['rating']['quote']+' 评级？','评级','missing',[],
          '评级文字只作为待核对结论。禁止借用 DBS 的 10% 或 15% 门槛。',
          '缺同期参考价格与完整评级标准。记录发布的评级，保留无法独立验证的状态。',
          context=['target']+(['priorRating'] if 'priorRating' in x else []),uses=['drivers','dcfGap','upsideGap'],goal='rating',origin='S1')


def validate(d):
    byid={n['id']:n for n in d['nodes']};ev=d['claims']
    if len(byid)!=len(d['nodes']):raise ValueError('Duplicate node')
    def walk(key,path):
        if key in path:raise ValueError('Cycle in inference graph')
        n=byid[key]
        if n['status'] not in KIND or n['origin'] not in ['S1','S3','S5']:raise ValueError('Unknown judgment')
        if (n['origin']=='S5')!=(n['status']=='repair'):raise ValueError('Supplement mixed into source checks')
        if n['status']=='missing' and n['proofs']:raise ValueError('Missing is not a proof')
        if n['status']=='open' and not all(k in n['data'] for k in ('yes','no')):raise ValueError('Need both witnesses')
        used=set(n['inputs'])
        for x in n['context']+n['inputs']+([n['goal']] if n['goal'] else []):
            if x not in ev or ev[x]['source']!='S1' or not (ev[x].get('anchor') or ev[x].get('locations')):
                raise ValueError('Unanchored or synthetic input '+x)
        for parent in n['uses']:
            p=byid[parent]
            if p['origin']=='S5' or p['status']=='conflict' or (n['status']!='missing' and p['status']!='forced'):
                raise ValueError('Unproved or supplemental upstream')
            used.update(walk(parent,path|{key}))
        if n['goal'] in used:raise ValueError('Circular target')
        if (n['goal'] in ['target','reportedTarget'] or key in ['valueGap','valueCut']) and used.intersection(
             {'target','reportedTarget','claim:buy','rating','oldTarget'}):raise ValueError('Target leakage')
        return used
    if not all(k in byid for label,k in d['path']):raise ValueError('Broken report path')
    edges=[]
    for n in d['nodes']:
        n['footprint']=sorted(walk(n['id'],set()))
        for kind in ('inputs','uses','context'):
            for k in n[kind]:
                edges.append(dict(src=('node:' if kind=='uses' else 'claim:')+k,dst='node:'+n['id'],role=kind))
        if n['goal']:
            edges.append(dict(src='node:'+n['id'],dst='claim:'+n['goal'],role='compares_only'))
    d['edges']=edges

def generate(s,check=True):
    docs=[];batch=['module']
    for slug in NAMES:
        d=load_report(s,slug)
        table=dbs_table(s,d) if slug.startswith('dbs') else []
        m=Builder(d)
        if table:
            for args in table:identity(m,*args)
            dbs(m)
        else:phillip(m)
        d['path']=([['业务证据','businessEvidence'],['收入与利润','growthBridge'],['目标价','valuationGap'],
                    ['大盘规则','largeBuy'],['全链评级','mandate']] if table else [
                    ['业务证据','drivers'],['利润率修订','marginEffect'],['目标价','dcfGap'],
                    ['潜在涨幅','upsideGap'],['全链评级','mandate']])
        validate(d)
        emit(PROJECT/d['file'],m.close(),check)
        d['sha256']=sha(PROJECT/d['file']);batch.append('public import '+d['module'])
        docs.append(d)
    emit(PROJECT/BATCH,'\n'.join(batch)+'\n',check)
    out=dict(version=1,scope='local inference slices only',statuses=KIND,reports=docs,
             totals=dict(Counter(n['status'] for d in docs for n in d['nodes'])),
             core_sha256=sha(PROJECT/CORE),batch_sha256=sha(PROJECT/BATCH))
    save(s.root/LEDGER,out,check)
    return out

if __name__=='__main__':
    s=Store()
    try: print(generate(s,False)['totals'])
    finally:s.close()
