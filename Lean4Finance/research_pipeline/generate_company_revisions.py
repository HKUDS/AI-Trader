"""Five independently anchored reports. Inputs, assumptions, calculations and comparisons stay separate."""
from fractions import Fraction as F
import json,re,hashlib
from .store import Store,PROJECT,write_json
from .revision_readings import CASES,read,sha

PROTOCOL=PROJECT/'research_v2/company_revisions_protocol.json'
CORE='ResearchCore/CompanyRevisions.lean'
def rat(v):
    v=F(v)
    return f'({v.numerator} : ℚ)' if v.denominator==1 else f'({v.numerator} / {v.denominator} : ℚ)'
def q(v):
    return dict(numerator=v.numerator,denominator=v.denominator)
def save(path,obj,check):
    if check:
        if json.loads(path.read_text())!=obj:raise ValueError('Record changed: '+str(path))
    else:write_json(path,obj)
def emit(path,body,check):
    if check:
        if path.read_text()!=body:raise ValueError('Generated code differs: '+str(path))
    else:
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_text(body)

class Model:
    def __init__(self,record):
        self.d=record
        self.ns=record['module']
        self.lines=['module','public import ResearchCore.CompanyRevisions','@[expose] public section',
                    'set_option autoImplicit false','namespace '+self.ns,
                    'open ResearchCore.CompanyRevisions ResearchCore.InvestmentChain ResearchCore.Finance',
                    '-- Reading SHA-256 '+record['reading_sha256']]
        self.items={}
        self.outputs=[]
        self.notes={}
        self.val={}
        for key,x in record['inputs'].items():
            name='src_'+key
            if x['value'] is not None:
                v=F(x['value'])
                self.val[key]=v
                expr='ℚ := '+rat(v)
            else:expr='String := '+json.dumps(x['quote'],ensure_ascii=False)
            self.lines.append('def '+name+' : '+expr)
            self.items[name]=dict(label=x['label'],sources=[key],assumptions=[],parents=[],kind='data',
                note={'approximate_nominal':'保留约数标记，按下调方向编码为 −3%。','explicit_unchanged':'原文 unchanged 在修订模型中表示 0%。','signed_decline':'原文 dropped 表示负向变化。','qualitative':'原文中的解释或限定，未当作因果系数。'}.get(x['role'],'按报告原文定位。预测和报价只在这份快照的口径下使用。'))
    def calc(self,name,label,expr,value,unit,notes=(),explanation=''):
        boolean=type(value) is bool
        deps=list(dict.fromkeys(w for w in re.findall(r'\b[A-Za-z_][A-Za-z0-9_]*\b',expr) if w in self.items))
        if not deps:raise ValueError('Unbound expression '+expr)
        keys=list(dict.fromkeys(k for a in deps for k in self.items[a]['sources']))
        ass=list(dict.fromkeys([k for a in deps for k in self.items[a]['assumptions']]+list(notes)))
        if not set(ass)<=self.notes.keys():raise ValueError('Missing assumption')
        if not boolean:value=F(value)
        rhs=str(value).lower() if boolean else rat(value)
        unfold = [name] + [v if v.startswith('src_') else v+'_checked' for v in deps]
        unfold += ['factor','growthPercent','profit','eps','totalReturn','rolledBook','strictPB','tvFactor','reprice']
        self.lines+=[f'def {name} : '+('Bool' if boolean else 'ℚ')+' := '+expr,
            f'theorem {name}_checked : {name} = {rhs} := by norm_num ['+', '.join(unfold)+']']
        self.items[name]=dict(label=label,sources=keys,parents=deps,assumptions=ass,kind='derived',
            note=explanation or '高亮列出计算所用的公开输入。',result=value if boolean else q(value),unit=unit)
        self.outputs.append(dict(id=self.d['module'].split('.')[-1]+'_'+name,expression=self.ns+'.'+name,
            type='bool' if boolean else 'rat',expected=value if boolean else q(value),basis='conditional' if ass else 'printed_input_comparison'))
    def proof(self,name,label,body,parents,note):
        self.lines.append(f'theorem {name} '+body)
        self.items[name]=dict(label=label,parents=parents,sources=sorted({k for x in parents for k in self.items[x]['sources']}),
             assumptions=sorted({k for x in parents for k in self.items[x]['assumptions']}),kind='proof',note=note)

def dbs(m):
    x=m.val
    m.notes.update(
        growth='采用表内 FY Apr 标签，先按印刷的增长率和净利率作条件推演。假设业务增长实现，采用合并收入及归属于普通股的利润口径。',
        shares='用 5 月 21 日参考价与同页市值估算股数。假设股数固定，且每股指标的股本口径相同。',
        book='假定表内 P/B 均以该参考价为分子。滚动法假设期初账面价值加每股盈利、减股息，其他权益变化为零。回购、发行及其他综合收益会改变结果。',
        returns='采用大盘或小盘对应的严格 12 个月 BUY 规则。将 FY27 每股股息作为同期股息代理，日期匹配尚待确认。',
        stress='构造压力情景，每股其他权益变动为 −3 美元。该参数并非报告预测。',
        inverse='由目标价反解出的账面价值仅作诊断，禁止作为正向独立输入。')
    c=m.calc
    c('salesPath','按印刷增速推算收入','src_salesBase * factor src_growth',x['salesBase']*(1+x['growth']/100),'百万美元',['growth'])
    r=x['salesBase']*(1+x['growth']/100)
    c('salesGap','推算收入与表内预测之差','salesPath - src_salesPlan',r-x['salesPlan'],'百万美元',explanation='原表增长率与收入的名义差异保留，财年、口径与精度尚需复核。')
    n=r*x['margin']/100
    c('incomePath','按净利率推算净利润','profit salesPath (src_margin / 100)',n,'百万美元')
    c('incomeGap','推算净利润与原表之差','incomePath - src_netPlan',n-x['netPlan'],'百万美元')
    s=x['marketCap']*1000/x['quote']
    c('shareProxy','市值折算股数','src_marketCap * 1000 / src_quote',s,'百万股',['shares'])
    c('earningsPS','每股盈利情景','eps incomePath shareProxy',n/s,'美元 / 股')
    b=x['quote']/x['openingPB']
    c('openingBook','期初每股净资产代理','src_quote / src_openingPB',b,'美元 / 股',['book'])
    book=b+n/s-x['dps']
    c('bookPath','期末每股净资产情景','rolledBook openingBook earningsPS src_dps 0',book,'美元 / 股',['book'])
    t=book*x['peg']
    c('pathTarget','滚动法目标价','bookPath * src_peg',t,'美元 / 股',explanation='按利润滚动账面价值，再应用正文的目标倍数。没有将报告目标价作为输入。')
    c('multipleProxy','表内市净率交叉检查','src_quote / src_forwardPB * src_peg',x['quote']/x['forwardPB']*x['peg'],'美元 / 股',['book'], '另一路径使用表内 FY27 的 18 倍 P/B 与正文 20 倍目标 P/B。两者用途不同。')
    c('targetGap','滚动法与报告目标价之差','pathTarget - src_target',t-x['target'],'美元 / 股')
    c('impliedBook','目标价隐含的每股净资产','src_target / src_peg',x['target']/x['peg'],'美元 / 股',['inverse'])
    c('sourceOnlyAvailable','独立 BVPS 是否足够','(strictPB (period:="FY27F") none src_peg).isSome',False,'',explanation='报告缺少独立预测 BVPS，严格模式不输出目标价。')
    for label,key,old,price in [('滚动法','path','pathTarget',t),('报告目标价','reported','src_target',x['target']),('压力情景','stress','stressTarget',t-3*x['peg'])]:
        if key=='stress':
            c('stressTarget','其他权益变化的反例','(bookPath - 3) * src_peg',price,'美元 / 股',['stress'])
        ret=100*((price+x['dps'])/x['quote']-1)
        c(key+'Return',label+' · 总回报','totalReturn '+old+' src_quote src_dps',ret,'%',['returns'])
        for cat in (['large','small'] if key=='reported' else ['large']):
            c(key+cat.title()+'Buy',label+' · '+('大盘' if cat=='large' else '小盘')+' BUY 条件',
              'decide (src_'+cat+' < '+key+'Return)',ret>x[cat],'',explanation='只判断是否严格超过对应的回报门槛，不自动映射其他评级。')
    c('bookCutoff','满足大盘 BUY 的账面价值临界点','(src_quote * factor src_large - src_dps) / src_peg',
      (x['quote']*(1+x['large']/100)-x['dps'])/x['peg'],'美元 / 股',['returns'])
    m.proof('bookBoundary','任意账面价值下的评级边界',
        '(b : ℚ) : src_large < totalReturn (b*src_peg) src_quote src_dps ↔ bookCutoff < b :=\n  book_hurdle_iff b src_peg src_quote src_dps src_large (by norm_num [src_peg]) (by norm_num [src_quote])',
        ['bookCutoff'],'固定价格、倍数与股息前提后，对所有账面价值成立，临界值本身不达标。')
    m.proof('turnsUnderStress','同一利润路径可有不同评级',
        ': pathLargeBuy = true ∧ stressLargeBuy = false := by rw [pathLargeBuy_checked,stressLargeBuy_checked]; decide',
        ['pathLargeBuy','stressLargeBuy'],'固定利润，改变其他权益项目即可改变 BUY 门槛判断。')
    m.d.update(initial='pathTarget',support='salesPath',limit='报告未单列独立 FY27F BVPS。表头 FY Apr 原样保留，滚动法与倍数法均为假设下的交叉检查。',headline='20 倍目标市净率能否推出 250 美元？')

def phillip(m,protocol):
    slug=m.d['slug'];x=m.val;c=m.calc
    m.notes.update(
      same='仅比较同一报告中同一财年的新旧预测。旧收入和旧归母利润均为正，口径不变。利润率变化是相对百分比。',
      price='只比较同份报告中按相同拆股基准列出的目标价，未计算持仓收益。',
      terminal='仅隔离终值部分。假设估值日相同，下一期自由现金流与归母利润等比例修订，原现金流归一为 1。没有显式期现金流、净债务与未来股数，因此无法复现每股目标价。',
      unknown='公开正文未列长期增长率。0% 与 4% 是两个新旧相同的假设值，未借用其他报告的参数。',
      growth='将所述增长率解释为终值增长率，原文的估值展期、显式期现金流及股本变化没有计入。',
      ratio='只比较股价涨幅，不计股息。实际评级还需要两期参考价格、期限和券商口径。',
      round='假设倍数按最近整数、折价按最近整数百分比显示。示例仅证明存在性，不确定真实未舍入输入。',
      approximate='将约下调 3% 当作名义 −3%，没有推断其真实精度或误差带。')
    approx=['approximate'] if slug=='inventory' else []
    a,b=x['salesDelta'],x['profitDelta']
    c('salesIndex','收入预测指数','100 + src_salesDelta',100+a,'旧预测 = 100',['same'])
    c('profitIndex','归母利润预测指数','100 + src_profitDelta',100+b,'旧预测 = 100',['same']+approx)
    c('marginChange','归母净利率相对变化','100 * (profitIndex / salesIndex - 1)',100*((100+b)/(100+a)-1),'%',explanation='用两项预测的修订系数相除。两个指数各自以旧值为 100，不能据此还原利润率绝对值。')
    c('targetChange','目标价调整幅度','growthPercent src_oldTarget src_target',100*(x['target']/x['oldTarget']-1),'%',['price'])
    m.proof('direction','利润率方向的判据',
       ': 1 < marginFactor src_salesDelta src_profitDelta ↔ src_salesDelta < src_profitDelta :=\n  margin_rises_iff _ _ (by norm_num [factor,src_salesDelta])',
       ['marginChange'],'正基期下，归母利润预测上调幅度超过收入修订幅度，净利率才会上升。')
    if slug=='ai-guidance':
        c('lowerGuide','次季收入指引下界','src_guidance * factor (-src_tolerance)',x['guidance']*(1-x['tolerance']/100),'十亿美元')
        c('upperGuide','次季收入指引上界','src_guidance * factor src_tolerance',x['guidance']*(1+x['tolerance']/100),'十亿美元')
        c('floorPremium','指引下界高于一致预期的幅度','growthPercent src_consensus lowerGuide',100*(x['guidance']*(1-x['tolerance']/100)/x['consensus']-1),'%')
        c('perCash','每单位下一期现金流的终值','100 / (src_wacc - src_growth)',100/(x['wacc']-x['growth']),'倍',['terminal'])
        c('priceHurdle','潜在涨幅下降的股价倍率临界点','src_target / src_oldTarget',x['target']/x['oldTarget'],'倍',['ratio'])
        m.proof('priceHurdleIff','上调目标价后，潜在涨幅何时反而下降？',
          '(p₀ p₁ : ℚ) (h₀ : 0<p₀) (h₁ : 0<p₁) :\n    totalReturn src_target p₁ 0 < totalReturn src_oldTarget p₀ 0 ↔ priceHurdle*p₀ < p₁ := by\n  rw [higher_target_lower_upside_iff _ _ _ _ h₀ h₁]\n  unfold priceHurdle\n  rw [div_mul_eq_mul_div, div_lt_iff₀ (by norm_num [src_oldTarget] : 0 < src_oldTarget), mul_comm p₁]',
          ['priceHurdle'],'对任意正股价成立。报告记录由 BUY 降到 ACCUMULATE，未披露的两个参考股价仍留空。')
        m.d.update(initial='priceHurdle',headline='目标价上调，为什么评级可以下调？')
    elif slug in ['blackwell','inventory']:
        c('waccChange','WACC 变化','src_wacc - src_oldWacc',x['wacc']-x['oldWacc'],'个百分点')
        c('sourceOnlyAvailable','终值变化可否由正文独立计算','(reprice src_profitDelta src_oldWacc src_wacc none none).isSome',False,'',approx,'公开正文缺少长期增长率，直接计算返回未知。')
        for j,rate in enumerate(protocol['growth_scenarios']):
            g=F(rate)
            if not -100<g<min(x['oldWacc'],x['wacc']):raise ValueError('Invalid growth scenario')
            c('terminalCase'+str(j),f'长期增长率 {rate}% 时的终值变化',
              f'100 * (tvFactor src_profitDelta src_oldWacc src_wacc {rat(g)} {rat(g)} - 1)',
              100*((1+b/100)*(x['oldWacc']-g)/(x['wacc']-g)-1),'%',['terminal','unknown']+approx)
        if slug=='blackwell':
            c('gamePriorShare','上年游戏收入相对本年总收入','src_gameShare / factor src_gameDrop',x['gameShare']/(1+x['gameDrop']/100),'%',['same'],'分母仍是 FY25 总收入。缺少 FY24 总收入时不能称为 FY24 业务占比。')
            m.d.update(initial='marginChange',headline='收入上调 5%，归母利润为何反向变化？')
        else:
            c('attainmentGap','首季收入与利润完成比例之差','src_revAttain - src_patAttain',x['revAttain']-x['patAttain'],'个百分点',explanation='这是两项相对于各自年度预测的完成比例之差，不能当作净利率变化。')
            m.d.update(initial='terminalCase1',headline='利润下调时，折现率下降能否抬高终值？')
        sign='<' if slug=='blackwell' else '>'
        m.proof('allGrowthDirection','增长率在 0% 至 4% 时的终值方向',
           f'(g : ℚ) (lo : 0 ≤ g) (hi : g ≤ 4) :\n    tvFactor src_profitDelta src_oldWacc src_wacc g g {sign} 1 := by\n  unfold tvFactor factor src_wacc src_oldWacc src_profitDelta\n  have hp : 0 < {rat(x["wacc"])} - g := by linarith\n  '+('rw [div_lt_iff₀ hp]' if sign=='<' else 'change (1:ℚ) < _ / _\n  rw [lt_div_iff₀ hp]')+'\n  linarith',
           ['terminalCase0','terminalCase1'],'在固定现金转换关系、其余条件相同的情景下，对区间内所有共同增长率均成立。')
    else:
        c('gChange','增长率假设变化','src_growth - src_oldGrowth',x['growth']-x['oldGrowth'],'个百分点')
        change=100*((1+b/100)*(x['wacc']-x['oldGrowth'])/(x['wacc']-x['growth'])-1)
        c('rollEffect','隔离终值部分的变化','100 * (tvFactor src_profitDelta src_wacc src_wacc src_oldGrowth src_growth - 1)',change,'%',['terminal','growth'],'仅隔离现金流与增长率变化。完整 DCF 还包括估值展期等项目，不能用这一项判断目标价是否错误。')
        c('pointDiscount','展示倍数对应的同业折价','100 * (1 - src_pe / src_peers)',100*(1-x['pe']/x['peers']),'%')
        c('discountGap','展示点值与原文折价差','pointDiscount - src_discount',100*(1-x['pe']/x['peers'])-x['discount'],'个百分点')
        m.notes['witness']='构造未舍入倍数 24.36 与 28。它们可分别显示为 24 和 28，折价恰好为 13%。'
        c('roundingWitness','舍入相容性见证','decide (src_pe-1/2 < (609/25 : ℚ) ∧ (609/25 : ℚ) < src_pe+1/2 ∧ 100*(1-609/25/src_peers) = src_discount)',True,'',['round','witness'])
        m.d.update(initial='rollEffect',headline='目标价上调，终值部分也一定上升吗？')
    m.d.update(support='salesIndex' if slug!='inventory' else 'profitIndex',
        limit='仅覆盖已取得的英文公开正文。评级按原文记录，缺少独立评级口径和完整估值底稿，不套用 DBS 门槛。')
    m.proof('unidentifiedRating','同一目标价无法唯一决定涨幅方向',
        ': 0 < totalReturn src_target (src_target/2) 0 ∧ totalReturn src_target (2*src_target) 0 < 0 := by norm_num [src_target,totalReturn]',
        ['src_target'],'分别用目标价的一半和两倍作构造参考价，两者的潜在涨幅方向相反。原文评级仍需独立口径。')

def generate_one(s,slug,check=False):
    d=read(s,slug);p=json.loads(PROTOCOL.read_text())
    if p['report_hashes'][slug]!=d['reading_sha256']:raise ValueError('Frozen reading changed')
    model=Model(d)
    if slug=='dbs-may':dbs(model)
    else:phillip(model,p)
    model.lines.append('end '+model.ns)
    body='\n'.join(model.lines)+'\n'
    path=model.ns.replace('.','/')+'.lean'
    emit(PROJECT/path,body,check)
    d.update(lean_file=path,lean_sha256=sha(PROJECT/path),items=model.items,outputs=model.outputs,assumptions=model.notes,protocol_sha256=sha(PROTOCOL))
    loc='revisions/'+slug+'.json'
    save(s.root/loc,d,check)
    root=d['source_id']+':revision:'
    ext=dict(kind='company_revision',slug=slug,source_id=d['source_id'],reading_sha256=d['reading_sha256'],
             input_dependencies={loc:sha(s.root/loc)},scope=d['limit'],cells=[],steps=[],edges=[],scenarios=[])
    used={k for v in model.items.values() for k in v['assumptions']}
    for key in sorted(used):
        ext['scenarios'].append(dict(id=root+'assumption:'+key,role='explicit_assumption',text=model.notes[key]))
    for key,x in d['inputs'].items():
        node=root+'src_'+key
        ext['cells'].append(dict(id=node,role=x['role'],anchor=x['anchor'],unit=x['unit'],raw_value=x['quote'],value=x['value']))
        ext['edges'].append({'kind':'locates','from':x['anchor']['block_id'],'to':node})
    for name,x in model.items.items():
        if x['kind']=='data':continue
        ext['steps'].append(dict(id=root+name,input_ids=[root+k for k in x['parents']],kind=x['kind'],lean=model.ns+'.'+name))
        for k in x['assumptions']:ext['edges'].append({'kind':'assumes','from':root+'assumption:'+k,'to':root+name})
    for name in ['driver','risk']:
        ext['edges'].append({'kind':'supports_candidate' if name=='driver' else 'qualifies_candidate','from':root+'src_'+name,'to':root+d['support']})
    save(s.root/'interpretation_extensions'/('revision_'+slug+'.json'),ext,check)
    return d,ext

def generate(s,check=False):
    reports=[generate_one(s,slug,check)[0] for slug in CASES]
    models=['ReportModels/CompanyRevisions.lean','corpus/nvidia/verification/RevisionsEval.lean']
    imports=['public import '+r['module'] for r in reports]
    emit(PROJECT/models[0],'\n'.join(['module']+imports)+'\n',check)
    outputs=[o for d in reports for o in d['outputs']]
    ev=['module','import ReportModels.CompanyRevisions','public meta import ReportModels.CompanyRevisions',
        'public meta import ResearchCore.CompanyRevisions','public meta import ResearchCore.InvestmentChain',
        'public meta import ResearchCore.Finance',
        'def emitRat (k : String) (v : ℚ) : IO Unit := IO.println s!"RAT|{k}|{v.num}|{v.den}"',
        'def emitBool (k : String) (v : Bool) : IO Unit := IO.println s!"BOOL|{k}|{v}"']
    for o in outputs:ev.append('#eval '+('emitRat' if o['type']=='rat' else 'emitBool')+' "'+o['id']+'" ('+o['expression']+')')
    emit(PROJECT/models[1],'\n'.join(ev)+'\n',check)
    files=models+[d['lean_file'] for d in reports]+['corpus/nvidia/revisions/'+k+'.json' for k in CASES]
    m=dict(reports=list(CASES),outputs=outputs,files={k:sha(PROJECT/k) for k in files},protocol_sha256=sha(PROTOCOL),
           heldout=False,independent_semantic_review='pending')
    save(s.root/'company_revisions_manifest.json',m,check)
    return m,reports

if __name__=='__main__':
    s=Store()
    try:
        m,_=generate(s);print(len(m['reports']),'reports',len(m['outputs']),'outputs')
    finally:s.close()
