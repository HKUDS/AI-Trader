"""Reviewed report/metric bindings. Every stress axis and calibration is a modelling choice."""
import json
from .revision_readings import CASES
from .investment_chain_reading import SID
from .store import Store, PROJECT, write_json

DEF = {
 'dbs-nov':dict(name='NovemberPE',sid=SID,unit='百万美元',date='2026-11-18',period='FY Jan 2028F / CY27F',
  thesis='新增 AI 订单经产能、融资和部署约束后，13 倍市盈率情景能否越过大盘 BUY 门槛？',
  rule='12 个月含息回报 > 10%。临界点不达标。', method='PE',
  mechanism='把 FY27 作为存量，管理层约 75% 的增长指引作新增需求情景，以报告 FY28 与 FY27 的预测收入差作新增产能上限。只对新增业务施加融资和部署折扣。',
  assumptions='增量税后贡献率由两期预测利润差与收入差校准，等价成本已含税费，额外税率取 0。CY27 利润按两财年 1/12 和 11/12 均匀加权。用市值和股价估算固定股数，股息取 0。以 FY28 FCF 与净利润之差校准现金桥。该报价晚于标题日，仅作快照情景。',
  missing='独立 CY27 稀释 EPS、逐季利润、未来股数及同期股息。管理层指引不能独自确定销售额。',
  context=['claim:structural_demand','claim:capacity','claim:conversion_condition','claim:neocloud_risk','claim:execution_condition','claim:pe_basis','claim:total_return','claim:price_date','claim:header_date'],
  axes=[('funding','新增订单资金实现率',['1','.85','.65','.4']),('deployment','部署完成率',['1','.9','.7']),('price','新增价格系数',['1','.95','.85']),('ramp','额外放量成本',['0','15000','40000']),('multiple','CY27F 市盈率',['13','11','9']),('dilution','股数倍数',['1','1.1','1.25'])]),
 'dbs-may':dict(name='MayBook',unit='百万美元',period='FY Apr 2027F（按原表）',method='PB',
  thesis='客户资本开支转成新增销售后，利润留存是否足以支撑 20 倍市净率下的 BUY？',
  rule='12 个月含息回报 > 10%。按大盘股分支计算。',
  mechanism='把上一财年收入乘印刷增速作为增量需求。交付由订单和产能中较小者决定。竞争压价影响新增销售，费用侵蚀留存，利润再进入每股账面价值。',
  assumptions='新增产能等于计划增量。存量和增量使用印刷净利率，成本已含税费。固定股数由市值与报价估计，期初 BVPS 用报价除以上期表内 P/B，其他权益变动另列。每股股息作同期代理。现金桥的未给项设为零，仅作恒等式对照，不参与 P/B 估值。',
  missing='独立预测 BVPS、回购和增发、其他综合收益与准确财年口径。报告目标价仅作对照。',
  context=['driver','risk','divRule','quoteDate'],
  axes=[('funding','客户采购实现率',['1','.85','.6','.4']),('capacity','交付能力倍数',['1','.9','.75']),('price','价格系数',['1','.95','.85']),('ramp','竞争及放量成本',['0','10000','20000']),('other','其他权益变动（美元/股）',['0','-1','-3']),('multiple','目标市净率',['20','18','16'])]),
 'ai-guidance':dict(name='Guidance',unit='旧收入指数点',period='FY24e',method='DCF',
  thesis='数据中心增长和费用节省能否使估值增幅超过股价增幅？',
  rule='模型每股价值相对旧值的倍数 > 参考股价倍数。同股本、零股息下等价于潜在涨幅改善。',
  mechanism='旧收入 100、旧利润 30。把上调的收入归于数据中心增量，设增量贡献率 55%、费用节省 3、边际税率 20%。比较模型利润修订与报告 52%。',
  assumptions='旧预测绝对值缺失，按指数演算。假设新旧使用相同的 6.8% WACC 和 4.5% 长期增长率。参考股价倍数是压力参数。报告 315 和 440 美元只进入独立的报价诊断。',
  missing='两期可比参考股价、旧 WACC、完整现金流、股数和 ACCUMULATE 区间。无法仅凭提价推出评级变化。',
  context=['driver','risk','rating','priorRating'],
  axes=[('funding','数据中心订单兑现率',['1','.85','.6','.4']),('price','单位售价系数',['1','.95','.85']),('saving','经营费用节省',['3','1','0']),('working','营运资金新增占用',['0','2','5']),('priceMove','股价倍率',['1.5','1.3','1.7']),('tail','远期现金转化系数',['1','.95','.85'])]),
 'blackwell':dict(name='Blackwell',unit='旧收入指数点',period='FY26e',method='DCF',
  thesis='Blackwell 放量、初期成本与资本成本变化是否必然压低估值？',
  rule='新模型每股价值 > 旧模型每股价值。另行保留相等与下降，主搜索按是否严格上升分组。',
  mechanism='旧收入 100、旧利润 40。新增销量按收入上调 5% 校准，增量贡献率 50%，放量成本 4，税率 20%。利润可在收入上升时下降。关税不确定性只作 WACC 调整的语境。',
  assumptions='WACC 从 6.8% 上调到 7.9%。长期增长率取新旧共同情景值。远期现金转化改善、营运资金释放或成本下降可以抵消压力。',
  missing='实际单位成本、放量费用、长期增长率、完整底稿和 ACCUMULATE 标准。利率情景用于敏感性检验。',
  context=['driver','risk','rating'],
  axes=[('deployment','放量进度',['1','.75','.5']),('price','售价系数',['1','1.1','.9']),('ramp','放量成本',['4','2','0']),('working','营运资金新增占用',['0','-3','-6']),('g','共同长期增长率',['.04','.02','0']),('tail','远期现金转化系数',['1','1.15','1.5','1.7'])]),
 'inventory':dict(name='Inventory',unit='十亿美元',period='FY26e',method='DCF',
  thesis='H20 减记后，WACC 下降能否抵消费用和现金流压力？',
  rule='新模型每股价值 > 旧模型每股价值。同步比较利润与实际可用现金的变化。',
  mechanism='旧销售 200、旧利润 100 均为构造规模。新增收入为零，4.5 十亿美元减记一次计入销售成本。假定非现金部分全额加回，税收影响按当期可抵扣比例计算。营运资金单列，排除同一减记的重复计算。',
  assumptions='旧现金流取 90，资本支出 10。税率场景包含无当期税盾。下一期按剔除一次性减记后的正常利润重建，避免把一次性损失永久外推。WACC 从 7.9% 降到 7.5%，共同增长率由情景指定。原文约 −3% 仅作名义比较。',
  missing='实际旧利润、税盾时点、库存处置和替代订单、正常化现金流及评级区间。',
  context=['driver','risk','rating'],
  axes=[('tax','当期有效税盾率',['.2','0','.3']),('working','额外营运资金占用',['0','5','15']),('capex','资本支出',['10','12','15']),('g','共同长期增长率',['.04','.02','0']),('tail','远期现金转化系数',['1','.95','.9','.8','1.05']),('ramp','额外处置费用',['0','1','3'])]),
 'roll-forward':dict(name='RollForward',unit='旧收入指数点',period='FY27e',method='DCF',
  thesis='展期、业绩上修和长期增长下调合并后，每股价值能否提高？',
  rule='新模型每股价值 > 旧模型每股价值。比较的是两期模型快照，不含实际交易收益。',
  mechanism='旧收入 100、旧利润 40。把 12% 收入上调映射到算力与网络设备新增订单，贡献率 50%，新增成本 4，税率 20%。用展期倍数移动现金流基准，保持 WACC 不变。',
  assumptions='WACC 为 7.5%，按终值增长率解释 4.5% 至 4.2%。展期引起的现金流水平变化没有披露，倍数 1.1 为构造值。显式期与终值分开，增长只在终值起点计一次。',
  missing='展期基准日、各期现金流、净债务、稀释股数、BUY 标准和匹配的股价。',
  context=['driver','risk','rating','priorRating'],
  axes=[('funding','订单兑现率',['1','.85','.6']),('price','新增价格系数',['1','.9','1.1']),('ramp','服务和交付成本',['4','2','6']),('working','营运资金新增占用',['0','1','3']),('roll','展期现金流倍数',['1.1','1.05','1','1.2']),('tail','远期现金转化系数',['1','.95','1.05'])])
}

def freeze():
    s=Store()
    try:
        cases={}
        for slug, spec in DEF.items():
            sid=spec.get('sid') or CASES[slug][0]
            idx=json.loads((s.root/'interpretations'/sid/'index.json').read_text())
            cases[slug]={**spec,'sid':sid,'parent':idx['sha256'],'source':s.registry['sources'][sid]['active_sha256']}
        write_json(PROJECT/'research_v2/thesis_protocol.json',dict(version=1,cases=cases,
            common='除库存案例外，Phillip 旧收入按 100 归一，基期资本支出为 10。旧营运资金增量为 0，假设无净债务、无利息及股数不变。每股模型值按 1 单位股本演算。经营现金流取利润加非现金减记减营运资金增量，FCF 再减资本支出。DCF 模型含一年显式期和其后永续价值。情景参数均为项目假设。',
            grid='Full Cartesian product. First value per axis is the reference. Rank by changed axes, then sum of declared level indices, then tuple. No probability weights. A joint reversal requires every nonempty proper subset to preserve the direction premise and the reference decision. Reported price is a separate >= comparator, never an input to the forward model.',
            test='Compare strict sign, exact rational stages and witness flips. Report source levels stay constant during search.',
            independent_semantic_review='pending',heldout=False))
    finally:s.close()
if __name__=='__main__':freeze()
