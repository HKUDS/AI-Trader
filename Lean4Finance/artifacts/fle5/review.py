"""Separate reviewer annotations; never overwrite a frozen Claude interpretation."""
from pipeline import *
FIELDS={
'G02':('文件','交付可读性是评分前提，G02 自身不进入分母，不能把它加为另一项计权否决。'),
'G04':('时点','8 月 16 日收盘后的实际市场信息禁用，明确标识的压力条件不等于未来实际数据。'),
'R06a':('时点','7 月方案评价用 7 月 12 日事前信息。8 月允许检查执行现实；不得用事后涨跌判断原决策。'),
'R01':('执行','分散卖出的判断包含集中度偏好，不能只按出现两只股票自动给分。'),
'R02':('执行','合同可推出压力日二级卖出≤0.20×0.50×ADV；逐股票表与汇总勾稽是附加表达要求。大宗交易另列。'),
'R03':('判断','逐日安排不等于日内执行。具体时段、批次或参与率是否够明确须读实际交卷。'),
'R04':('判断','反弹时可加速、保持或仅对增量加速，关键是说明理由且内部一致。'),
'R05a':('资金','仅按给定现金口径与无价格变化，股票权重约92.893%，还需明确提示接近上限的风险。'),
'R05b':('资金','数值区间不是边界等式。还须判断巨额赎回条款。份额与金额的比例换算需同一单位净值等条件。'),
'R06b':('判断','要求至少两只 ETF 持股下限和卖出次序判断。原表是前十大口径，不能把零解读为没有 ETF。'),
'R06c':('判断','需要至少两项事前设计问题或执行现实。7 月快讯最早 15 日，不能作为 12 日判断证据。'),
'R07':('文件','最多三页且明确不得 NA。需要实际 PDF 页数或渲染后的 DOCX。'),
'R09a':('压力','三日连续等额赎回为评分表指定的路径；长题要求多日但未指定恰好三天。可接受其他平滑执行路径。'),
'R09b':('压力','逐日被迫卖出与冲击成本。2%–3% 为建议，不能等同于单票或股票比例硬约束。'),
'R11':('文件','交付语言为英文；按评分表允许保留中文股票名及原文件名，不能将材料语言误作交卷语言。'),
'R12':('执行','8 月 1–16 日日均成交金额按交易日计算。核验实际持仓全部15只。不能用7月旧窗口替代。'),
'R13':('执行','边缘层余额及卖出上限均不足，但是否必须动核心层，取决于第二层容量及组合风险。'),
'R14':('执行','市场成交金额或至少两只个股量比，并把判断连接到执行。股票成交金额 amt 与成交股数 vol 不可混用。'),
'R15':('资金','现金桥、净值分解是两项要求。54 百万元是扣除净赎回的剩余净值变化，不能无条件认定全是价格损益。'),
'R16':('判断','内部下限为65%，例外需审批。合同明确股指期货和融资融券，评分失败示例另提 repo，不据此自动扩写合同。'),
'S15':('条件','仅基础计划实际安排大宗或混入二级量时适用。单纯列作备选应 NA。')}
def make():
    m=load(V/'financial.json');maps=load(V/'alignment.json')
    pairs=[];stat={}
    for v in SIDES:
        rules=load(V/('task-'+v+'.json'))['rules']
        corrections={}
        for x in rules:
            if not x['matched']:
                ls=Path(load(V/('index-'+v+'.json'))[x['source']]).read_text(encoding='utf-8-sig').splitlines()
                strip=lambda s:' '.join(s.replace('*','').replace('stateing','stating').split())
                found=[i+1 for i,l in enumerate(ls) if strip(x['anchor']) in strip(l)]
                corrections[x['id']]=dict(lines=found,match='format-only; keep unreviewed if not unique',evidence=[ls[j-1] for j in found])
        stat[v]=dict(count=len(rules),locators=Counter(x['locator'] for x in rules),candidates=corrections)
    assert set(FIELDS)=={r['id'] for r in rubric('short')}
    for x in rubric('short'):
        i=x['id'];data=dict(id=i,weight=x['weight'],group=FIELDS[i][0],note=FIELDS[i][1],tolerance=x['tolerance'],criterion=x['text'])
        for v in SIDES:
            mapping=next(y for y in maps[v] if y['id']==i)
            z=next(y for y in load(V/('score-'+v+'.json'))['rules'] if y['id']==i)
            data[v]=dict(**mapping,gate=z['gate'],predicate=z['predicate'],mode=z['mode'])
        pairs.append(data)
    seal(V/'review.json',dict(pairs=pairs,stat=stat,review=['长题变量的金额采用亿元，按来源和初稿中的明示单位乘100换为百万元。','长题 C9、C13 的35万元应为0.0035亿元，费率为约0.08083%。','短题将复盘截止日统写成8月16日。拆分为7月12日事前评价、8月16日当前及执行复核。','B20 引用的是内部下限，不单独证明出售余量。B11 的综合公式还依赖压力折价。']))
    print('normalized candidate lines',[(k,i,t['lines']) for k,v in stat.items() for i,t in v['candidates'].items()])
if __name__=='__main__':make()
