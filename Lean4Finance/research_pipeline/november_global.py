"""DBS 18 Nov 2026. Reproduce a fixed, reviewed layout; never guess a new PDF layout."""
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
import json,re
from .store import PROJECT,Store
from .source_audit import generate as audit, sha
from .generate_company_revisions import rat,save,emit

PDF='aa61c7e85ce6e2a5b1aa539f9c33b4b82b0eebe9f42f3543436f79bf65974f81'
LOGICAL='fab31367b916eda06f9dcb8e34858b4813c9a6421b1657ae57caf80907165776'
CORE='ResearchCore/GlobalThesis.lean'
TABLE='ReportModels/NovemberTable.lean'
MODEL='ReportModels/NovemberGlobal.lean'
OUT='november_global.json'
SCHEME='research_v2/november_global.lean.in'
ROLES={'fact':'报告陈述','plan':'计划或指引','support':'定性支持','risk':'风险','link':'约束或定义',
       'gap':'口径待核','goal':'待证结论','history':'历史记录','notice':'说明或披露'}
def span(a,b):return list(range(a,b+1))
def need(ok,why):
    if not ok:raise ValueError('November global model: '+why)

def catalogue():
    # IDs are indices in the hash-locked logical page stream, with split columns reassembled.
    rows=[]
    def claim(key,role,label,ix,note,parents=()):
        rows.append(dict(id=key,role=role,label=label,blocks=ix,note=note,parents=list(parents)))
    claim('issuer','fact','公司、行业与分析师',[0,1,5,6,8,13,14,17,18,20],'NVDA US。仅作为本报告的身份与行业标签。')
    claim('date','gap','版本与收盘时点',[2,57],'标题日 11 月 18 日，参考价截至 11 月 20 日。当前快照可做内部验证，不能直接作为 18 日已知信息。')
    claim('headline','plan','万亿美元 AI 收入目标',[3],'愿景未给出本期确认范围与期间，不等同于 FY28 全公司收入。')
    claim('segments','fact','业务范围与分部',[4,7,9,10,12,15,16,19],'计算与网络、图形等业务。未给出可分别加总的分部预测。')
    claim('quote','fact','参考价与来源',[11,21,22,57,59],'每股 125.53 美元。所有回报仅按当前快照计算。',['date'])
    claim('publishedBuy','goal','维持 BUY',[24,25,64],'评级只在最后核对，未写入经营、估值或评级前提。',['publishedTP','buyRule'])
    claim('publishedTP','goal','12 个月目标价',[27,28,29,64],'200 美元。只用于复核评级或检验目标价是否可达，禁止直接代入正向模型。',['peg'])
    claim('capital','fact','市值、成交量与流通比例',span(32,33)+[35,36,38,39],'市值与成交量不能替代未来的加权稀释股数。na 保留为空。')
    claim('yield','gap','股息率',[42,43],'首页 0.03% 未说明匹配的预测期间。正反见证都用同一金额作为可能取值，通用证明仅要求非负。')
    claim('snapshot','fact','净债务、P/B 与 ROE',[45,46,51,52,54,55],'保留为报价页指标，未声明与第 2 页同一基准。')
    claim('forward','gap','首页远期市盈率',[47,48,59],'只标 Fwd. P/E 8.19，未标 CY27F。分别检查独立与同口径两种解释。')
    claim('demand','support','训练、推理与智能体需求',[23,26,30,31],'平台定位支持需求判断，未披露定量转化率。',['segments'])
    claim('ramp','support','Vera Rubin 与 Blackwell',[31,34,37],'首季出货接近 200 亿美元，保留近似措辞及放量速度判断，不将其外推四倍。')
    claim('roadmap','plan','产品路线图',[37,40],'Rubin Ultra 计划 2027 年，Feynman 计划 2028 年。未给出可验证的销售额。')
    claim('cpu','plan','FY28 CPU 超过翻倍',[40,41,44],'原文未说明是数量还是金额。保留管理层对原指标的预期，不转写为公司收入下限。')
    claim('guidance','plan','4QFY27 与 FY28 管理层指引',[49,50,53,56],'季度指引 1300 亿美元。FY28 从 70% 提高至约 75%，不将约数锁成分析师预测。')
    claim('supply','support','存储与先进封装保障',[49,56,58],'供给支持出货，原文未给可交付上限。',['roadmap','ramp'])
    claim('backlog','support','GPU 利用率与行业云积压订单',[58,60],'2.5 万亿美元是行业指标，不直接记为英伟达订单或收入。',['demand'])
    claim('conversion','link','资金与部署是转化条件',[60,61],'只保留依赖关系。额外的 min 交付公式单列为补充模型。',['backlog'])
    claim('growth','support','经营增长判断',[65],'放量、采用和供给支持增长。量化预测来自第 2 页，缺少由业务证据唯一确定金额的方程。',['ramp','supply','demand','conversion','cpu'])
    claim('margin','plan','定价与毛利率恢复',[65,66,67],'4QFY27 为 71% 至 72%，FY28 为 72% 至 73%。条件模型按闭区间检验，不把它当净利率。')
    claim('premium','risk','估值溢价与执行条件',[67,68,69],'新云厂商、领导层交接、客户参与和产品执行风险。未给倍数折扣。')
    claim('risks','risk','竞争、地缘、增速与关税风险',[70,71,72,74],'保留市场预期、竞争、地缘、AI/DC 放缓和关税风险，不擅自指定冲击大小。')
    claim('peg','link','13 倍 CY27F P/E',[64],'仅使用 13 倍和 CY27F 的子句。与同一句中的目标价和评级隔离。',['growth','margin','premium','risks'])
    claim('chart','history','历史价格图与来源',[62,63,73],'图形仅作历史背景，不推测曲线上未标注的逐日价格。')
    claim('finance','fact','财务摘要与来源',span(78,85)+[188],'FY Jan，FY24–FY26 为实际列，FY27–FY28 为预测列。百万美元。')
    claim('multiples','fact','市场估值指标与来源',span(189,195)+[226],'财年表内 P/E、P/B、股息率等与目标倍数分开保存。')
    claim('credit','fact','信用及现金流指标',span(227,233)+[300],'仅登记披露值，nm 不按零处理。')
    claim('history','history','4 月历史推荐与图表',span(304,320),'历史报价 208.30，目标 250，评级 BUY。只检查历史门槛，不与 11 月现价混用。')
    claim('buyRule','link','BUY 的 12 个月规则',[321,322,324,328],'总回报含股息，大盘严格超过 10%，小盘严格超过 15%。未指定市值分档。',['quote','yield'])
    claim('others','gap','其余四档的适用范围',[323,325,326,327,328],'强买和卖出需 3 个月回报与催化剂。照录负数不等号，不补充优先级，因此不承诺 BUY 标签唯一。')
    claim('disclosure','notice','信息、来源及用途限制',span(329,346),'原文陈述不自动视为独立验证的事实。')
    claim('uncertain','notice','预测非保证及估值方法',span(347,357)+span(361,369),'估值依赖未披露假设，原文建议联系分析师。预期总回报不等于未来实现回报。')
    claim('interest','notice','分析师认证与利益披露',span(370,404),'原文披露 10 月 31 日相关持仓等信息。保留证据来源，不在模型中假设偏差幅度。')
    claim('distribution','notice','分发限制',span(408,512),'第 5 至 6 页合规条款，不进入收益或估值推导。')
    claim('office','notice','研究办公室',span(513,557),'第 7 页联系信息，不进入财务推理。')
    claim('footer','notice','页脚与使用声明',span(75,77)+span(301,303)+span(358,360)+span(405,407),'不作为投资前提。')
    return rows

HEADS=['Sales','% y/y','Gross Profit','% y/y','EBITDA','% y/y','Net Profit','% y/y','FCF','% y/y','CAPEX','% y/y',
       'EBITDA Margin (%)','Net Margin (%)','ROA (%)','ROE (%)','Tax Rate (%)','P/E (x)','P/B (x)','Dividend Yield (%)',
       'EV/EBITDA (x)','FCF Yield (%)','Debt / Equity (%)','Net Debt / Equity (x)','Debt / Assets (%)','Net Debt / Assets (x)',
       'EBITDA / Int Exp (%)','ST Debt / Total Debt (x)','Debt / EBITDA (x)','[Cash + CFO] / ST Debt (%)',
       'Receivables Days','Days Payable','Inventory Days']
NAMES=['sales','gross','ebitda','profit','fcf','capex']
def number(st):
    if st=='nm':return None
    return F(st.replace(',','').replace('(','-').replace(')',''))

def sources(s):
    d=audit(s)['reports'][0];src=s.registry['sources'][d['source_id']]
    need(d['slug']=='dbs-nov' and d['source_sha256']==PDF and sha(s.root/s.active_snapshot(d['source_id'])['file'])==PDF,'snapshot')
    f=s.root/src['logical']['file'];need(sha(f)==LOGICAL,'layout')
    b=json.loads(f.read_text())['blocks'];need(len(b)==558,'page stream')
    claims=catalogue();covered=set(i for c in claims for i in c['blocks'])
    rows=[];fields={};index={x['id']:j for j,x in enumerate(b)}
    for row,start in enumerate([*range(86,188,6),*range(196,226,6),*range(234,300,6)]):
        need(b[start]['text']==HEADS[row],'table header')
        nums=[b[j]['text'] for j in span(start+1,start+5)]
        label=HEADS[row] if HEADS[row]!='% y/y' else HEADS[row-1]+' % y/y'
        rows.append(dict(row=row,head=start,label=label,raw=nums,values=[str(number(n)) if n!='nm' else None for n in nums],
             use='共同金额' if row<12 and row%2==0 else '比例检查' if row<14 else '报告记录'))
        if row<12 and row%2==0:
            for yr in range(5):fields[start+1+yr]='fy'+str(24+yr)+'.'+NAMES[row//2]
        covered.update(span(start,start+5))
    need(covered==set(range(len(b))),'unassigned blocks '+str(set(range(len(b)))-covered))
    rules=[]
    for n in d['nodes']:
        if 'box' not in n['data']:continue
        ix=[index[d['claims'][k]['block']] for k in n['inputs']]
        rules.append(dict(key=n['id'],title=n['title'],blocks=ix,x=fields[ix[0]],y=fields[ix[1]],
                    box=n['data']['box'],keep=n['status']=='compatible',result=n['result']))
    need(len(rules)==34 and sum(r['keep'] for r in rules)==18,'changed accounting set')
    blocks=[dict(id=x['id'],text=x['text'],page=x['source_anchor']['page'],bbox=x['source_anchor']['bbox']) for x in b]
    for ix,sub in [(64,'13x CY27F P/E'),(66,'72–73%'),(66,'71–72%'),(324,'>15%'),(324,'>10%'),(50,'USD130bn'),(53,'c.75%')]:
        need(sub in blocks[ix]['text'],'source binding')
    return dict(pdf=PDF,logical=LOGICAL,source=d['source_id'],blocks=blocks,claims=claims,roles=ROLES,
                rows=rows,rules=rules,statement_count=sum(len(x['statement_candidates']) for x in b))


def lean_table(doc):
    rules=doc['rules'];rows=doc['rows'];b=doc['blocks']
    def lit(i):return rat(number(b[i]['text']))
    lines=['module','public import ResearchCore.GlobalThesis','public import ReportModels.SourceAudit.November',
           '','@[expose] public section','set_option autoImplicit false','set_option maxHeartbeats 1500000',
           'namespace ReportModels.NovemberTable','open ResearchCore.GlobalThesis ResearchCore.SourceAudit','']
    lines+=['inductive Role where']+['  | '+x for x in ROLES]
    lines+=['','/-- Attribution and evidence adjacency, without asserting future events. -/',
            'def readings : List (String × Role × List Nat × List String) := [']
    for c in doc['claims']:
        lines+=['  ("'+c['id']+'", .'+c['role']+', '+str(c['blocks'])+', '+json.dumps(c['parents'])+'),']
    lines[-1]=lines[-1][:-1]+']'
    lines+=['','/-- Displayed values as reported. nm is not zero. -/','def printed : List (String × List (Option ℚ)) := [']
    for r in rows:
        lines+=['  ("'+r['label']+'", ['+', '.join('some '+rat(v) if v is not None else 'none' for v in r['values'])+']),']
    lines[-1]=lines[-1][:-1]+']'
    lines+=['','theorem all_cells : printed.length = 33 ∧ (printed.all (fun r => r.2.length == 5)) = true := by decide +kernel',
            '',f'def market : Market := ⟨{lit(22)}, {lit(48)}, 13, 10, 15⟩',
            f'def statedTarget := {lit(28)}',
            f'def snapshotYield := {lit(43)}',
            f'def fyPE27 := {lit(200)}',f'def fyPE28 := {lit(201)}','',
            'def amounts : Books := ⟨']
    for j in range(5):
        lines+=['  ⟨'+', '.join(rat(rows[2*i]['values'][j]) for i in range(6))+'⟩,']
    lines[-1]=lines[-1][:-1]+'⟩'
    lines+=['','def nearYear (v printedYear : Annual) : Prop :=']
    lines+=['  inside printedYear.'+k+' (1/2) v.'+k+(' ∧' if k!='capex' else '') for k in NAMES]
    lines+=['','def withinPrint (v : Books) : Prop :=']
    lines+=['  nearYear v.fy'+str(i)+' amounts.fy'+str(i)+(' ∧' if i!=28 else '') for i in range(24,29)]
    lines+=['','theorem center_ok : withinPrint amounts := by','  unfold withinPrint nearYear inside','  decide +kernel',
          '','inductive Test where']+['  | '+r['key'] for r in rules]
    lines+=['','def kept : Test → Bool']+['  | .'+r['key']+' => '+str(r['keep']).lower() for r in rules]
    lines+=['','def rule : Test → Books → Prop']
    for r in rules:
        cell='⟨'+', '.join(map(rat,r['box']))+'⟩'
        lines+=['  | .'+r['key']+', v => Linked '+cell+' v.'+r['x']+' v.'+r['y']]
    lines+=['','/-- One and the same set of 30 amounts satisfies all retained links, simultaneously. -/',
            'theorem centerJoint (k : Test) (hk : kept k = true) : rule k amounts := by',
            '  cases k <;> first | contradiction | (unfold rule Linked InBox inside; decide +kernel)',
            '','/-- Each rejected link is impossible on its own, even allowing all rounding slack. -/',
            'theorem mustKeep (k : Test) (v : Books) (h : rule k v) : kept k = true := by',
            '  cases k with']
    for r in rules:
        line='  | '+r['key']+' => '
        if r['keep']:line+='rfl'
        else:line+='exact False.elim (clash _ ReportModels.SourceAudit.November.'+r['key']+' _ _ h)'
        lines+=[line]
    # A separate sensitivity reading. Isolate the denominator each failed ratio
    # would require. This does not attribute any restatement to the analyst.
    lines+=['','def baseNeeded : Test → Books → ℚ']
    for r in rules:
        rhs='v.'+r['x'] if r['keep'] else 'v.'+r['y']+' / '+rat(r['box'][2])
        lines+=['  | .'+r['key']+', v => '+rhs]
    lines+=['','def changedBasis : Test → Books → ℚ → Prop']
    for r in rules:
        if r['keep']:
            rhs='b = v.'+r['x']+' ∧ rule .'+r['key']+' v'
        else:
            rhs='0 < b ∧ v.'+r['y']+' = b * '+rat(r['box'][2])
        lines+=['  | .'+r['key']+', v, b => '+rhs]
    lines+=['','theorem conditional_denominators (k : Test) :',
            '    changedBasis k amounts (baseNeeded k amounts) := by',
            '  cases k <;> first | (exact ⟨rfl, centerJoint _ (by rfl)⟩) | (unfold changedBasis; decide +kernel)',
            '','end ReportModels.NovemberTable','']
    return '\n'.join(lines)

def search(doc):
    """One free coordinate after declaring a fiscal allocation. Solve the exact crossing,
    rather than choosing a percentage shock or using the target for witness search."""
    rows=doc['rows']
    value=lambda k: number(doc['blocks'][k]['text'])
    q=value(22);multiple=F(13);d=q*value(43)/100
    n27,n28=map(F,rows[6]['values'][-2:])
    s27=n27*value(200)/q;s28=n28*value(201)/q;shares=(s27+11*s28)/12
    j27=n27/12
    def at_eps(e):return n28+j27-shares*e
    def case(j28):
        income=n28+j27-j28;eps=income/shares;t=multiple*eps;r=100*((t+d)/q-1)
        need(0<=j28<=n28 and 0<=j27<=n27 and income>0,'unreachable distribution')
        return dict(**{k:str(v) for k,v in zip(['jan27','jan28','income','shares','eps','target','dividend','pct'],
                  [j27,j28,income,shares,eps,t,d,r])},large=r>10,small=r>15)
    # No reference to the published target for the paired countermodels.
    cut=lambda h:at_eps((q*(1+F(h,100))-d)/multiple)
    profiles=dict(smooth=case(n28/12),edge=case(cut(10)),smallEdge=case(cut(15)),forward=case(at_eps(q/value(48))))
    for k,h in [('zeroLarge',10),('zeroSmall',15)]:
        j=at_eps(q*(1+F(h,100))/multiple)
        z=case(j)
        z.update(dividend='0',pct=str(h),large=h>10,small=h>15)
        profiles[k]=z
    profiles['published']=case(at_eps(value(28)/multiple))
    return profiles

def generate(s,check=True):
    doc=sources(s)
    emit(PROJECT/TABLE,lean_table(doc),check)
    doc['worlds']=search(doc)
    code=(PROJECT/SCHEME).read_text()
    for k,w in doc['worlds'].items():
        for name,x in w.items():
            code=code.replace('@'+k+'.'+name+'@',str(x).lower() if type(x) is bool else rat(x))
    need(not re.search(r'@[a-z]+\.',code),'leftover placeholder')
    emit(PROJECT/MODEL,code,check)
    doc['hashes']={f:sha(PROJECT/f) for f in [CORE,TABLE,MODEL,SCHEME,'ReportModels/SourceAudit/November.lean','ResearchCore/SourceAudit.lean']}
    save(s.root/OUT,doc,check)
    return doc

if __name__=='__main__':
    s=Store()
    try:print(generate(s,False)['worlds'])
    finally:s.close()
