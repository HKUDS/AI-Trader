"""Render the verified joint model and link to the existing embedded original PDF."""
import json
from .store import Store,PROJECT
from .november_global import generate,MODEL,TABLE,CORE,need,sha
from .verify_november_global import current

UI=PROJECT/'research_pipeline/november_ui'

def provenance(name):
    groups=[
     ('necessaryRatio guaranteed ratio_iff zeroLarge zeroSmall zeroCase zero_ok ratio_edge sharp_repair repair_feasible',
      '最弱 EPS 比例条件','固定 13 倍与印刷报价，在任意非负同期股息下保证收益门槛。百分比是严格下界，未将两种 EPS 假定为相等。',[22,47,48,64,324,328]),
     ('original system anchor no_original no_original_counterexample original_not_certified',
      '全量前提的一致性','这里高亮 FY28 净利润同比这个足以排除全量解的最小冲突。其余规则见约束表。',[80,84,85,122,126,127,128,133]),
     ('reconciled maximal_reconciliation kept rule mustKeep centerJoint withinPrint nearYear center_ok amounts Test',
      '共享金额与同比、利润率','固定 30 项金额的显示区间。只在 34 条比例关系中选择保留项。高亮展示表头和代表性列。',[80,81,82,83,84,85,86,90,91,92,96,97,122,126,127,128,133]),
     ('baseNeeded changedBasis conditional_denominators restated restated_pair',
      '补充假设 · 替代基数','敏感性诊断。冲突行各自反算基数，并不能证明原文采用了重述。',[80,84,85,122,126,127,128,133]),
     ('operatingPlan sales_vs_guidance','管理层指引与分析师预测','保留管理层指引的近似语义。1300 亿美元的季度指引只在条件模型中使用。',[49,50,53,56,66,67,90,91,102,103]),
     ('actual_margin_and_cash operating_bridge costOfSales belowGross impliedCFO exact_cashflow_irrelevance',
      '毛利、净利润与现金流','经营现金流只按 FCF + CAPEX 反推。报告采用 P/E，现金流不直接进入目标价公式。',[85,91,103,115,127,139,151]),
     ('delivery_necessary deliveryBridge delivery demand_gate','需求与交付','交付公式是补充机制，原文只给出资金、部署及供给方面的条件。',[49,56,58,60,61,65,90,91]),
     ('aligned aligned_price aligned_buy aligned_not_target aligned_rounded aligned_no_joint_target common_price commonEPS matching forwardPE',
      '补充假设 · 盈利口径一致','原文没有说明首页远期 P/E 与 CY27F 的盈利口径相同。以下结论以二者一致为前提。',[22,47,48,64,324,328]),
     ('history historical_rule','历史推荐','4 月数据仅用于历史复核。',[315,316,317,318,324,328]),
     ('strongBuy hold12 fullyValuedLiteral sellLiteral literal_overlap catalyst_independent',
      '评级政策的其他分支','保留原文负数不等号。定理中的回报和催化剂示例是逻辑见证。',[322,323,324,325,326,327,328]),
     ('quotation_after_header','报价时点','版本与行情日期需要核实，禁止当作标题日已知价格。',[2,57]),
     ('givenTarget accepting_target statedTarget exact_target_iff target_possible target_not_necessary atPublished peg_identification',
      '核对目标价','把已发布目标价用于评级复核或逆向可达性检查。没有让 200 美元参与正向见证搜索。',[22,27,28,64,324,328]),
     ('large_cut small_cut buy threshold allBuy neitherBuy Clears','评级门槛','需满足严格大于，收益含 12 个月股息。',[22,324,328]),
     ('readings Role','文本归属和依赖','这里登记原文陈述与角色，不把预测当成已发生的事实。',[23,26,49,64,70,347,348,366]),
     ('printed all_cells','第 2 页原始数据','33 行，每行 5 个财年。未披露值 nm 单独保留。',[80,81,82,83,84,85,190,228]),
     ('market Market multipleDomain snapshotYield','市场快照与估值约束','股息率、参考价和远期 P/E 各自保留。股息率的期间未注明。',[22,42,43,47,48,57,64,324,328]),
     ('fiscalShares fiscal_bridge_checked calendarShares fyPE27 fyPE28','补充假设 · 财年股数','以同一参考价和财年 P/E 反推两期分母。它们只用于构造可检验的补充情景。',[22,80,84,85,126,127,196,200,201]),
     ('positive_model boundary_model smooth edge smallEdge controlled_pair complete_ok complete extended two_joint_models for_either_cap preserved_evidence visible same_observables',
      '联合见证 · 限定模型','高亮为原文输入，月份拆分、股数桥、股息和交付参数是构造值。见证仅属于隔离冲突比率后的模型。',[22,43,48,64,84,85,126,127,200,201,324,328]),
     ('continuous_boundary below_boundary repair_iff calendarBridge january_cut',
      '跨年利润与评级边界','FY Jan 到 CY27 的转换使用 FY28 减 2028 年 1 月，再加 2027 年 1 月。临界值依赖列明的补充假设。',[22,43,64,80,84,85,126,127,200,201,324,328])]
    for names,title,msg,ix in groups:
        if name in names.split():return title,msg,ix
    return '统一模型','原文只提供输入和业务语境，定义和证明来自模型。',[22,64,80,84,85,126,127,324,328]

def entries(doc,cert,declarations):
    for file in [MODEL,TABLE,CORE]:
        mod=file[:-5].replace('/','.')
        for e in declarations(PROJECT/file,mod):
            proof=e['declaration_kind']=='theorem'
            if proof:need(e['id'] in cert['proofs'],'unverified '+e['id'])
            title,note,ix=provenance(e['name'])
            e.update(file=file,label=title+' · '+e['name'],note=note,category='proof' if proof else 'model',
                     scenario='global',curated=True,mapping='context',source_keys=['ng'+str(i) for i in ix],assumption_ids=[],
                     source_pages=sorted({doc['blocks'][i]['page'] for i in ix}),novKey='ng_'+e['name'])
            yield e

def attach(payload,s,declarations):
    doc=generate(s);cert=current(s,doc);data=payload['data']
    need(data['source_id']==doc['source'] and data['pdf_sha256']==doc['pdf'],'reader snapshot')
    need(len(data['modules'])==6,'reader module order')
    data['novSymbols']={};data['novCount']=len(cert['proofs'])
    for i,t in enumerate(doc['blocks']):
        k='ng'+str(i)
        data['evidence'][k]=dict(id=k,quote=t['text'],label=t['text'][:35],source_kind='source_input',
                    locations=[dict(page=t['page'],rects=[t['bbox']],role='value',label=t['text'])])
    for f in [MODEL,TABLE,CORE]:
        data['modules'].append(dict(id=f[:-5].replace('/','.'),file=f,source=(PROJECT/f).read_text(),sha256=sha(PROJECT/f)))
    for e in entries(doc,cert,declarations):
        need(e['novKey'] not in data['novSymbols'],'duplicate symbol')
        data['entries'].append(e);data['novSymbols'][e['novKey']]=e['id']
    for c in doc['claims']:
        key='ngref_'+c['id']
        data['audit_ref'][key]=dict(name=key,label=c['label'],source_keys=['ng'+str(i) for i in c['blocks']],
              note=c['note'],mapping='context',assumption_ids=[])
    for row in doc['rows']:
        h=row['head'];fy=80 if h<188 else 190 if h<226 else 228
        for j in range(5):
            key='ngcell_'+str(h+1+j)
            data['audit_ref'][key]=dict(name=key,label=row['label']+' · FY'+str(2024+j),source_keys=['ng'+str(h+1+j),'ng'+str(h),'ng'+str(fy+1+j),'ng'+str(fy)],
                 note='印刷数据与原始行列标题。'+row['use'],mapping='direct',assumption_ids=[])

def build(s):
    from .build_source_lean_view import declarations
    doc=generate(s);cert=current(s,doc)
    doc['outputs']=cert['outputs'];doc['at']=cert['at'];doc['proofs']=cert['proofs']
    doc['decls']=list(entries(doc,cert,declarations))
    raw=json.dumps(doc,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')
    html=(UI/'index.html').read_text().replace('__CSS__',(UI/'style.css').read_text()).replace('__JS__',(UI/'app.js').read_text()).replace('__DOC__',raw)
    (s.root/'november_global.html').write_text(html)
    print('Global verification page built',len(cert['proofs']),'theorems')

if __name__=='__main__':
    s=Store()
    try:build(s)
    finally:s.close()
