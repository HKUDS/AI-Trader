"""Render only frozen HTML passages and PDF regions, never execute publisher markup."""
import base64
from .store import PROJECT
from .coverage import certificate
from .generate_company_revisions import generate, CORE, sha

CORE_LABELS={
    'factor':'修订系数','marginFactor':'净利率修订系数','margin_rises_iff':'净利率提高的充要条件',
    'margin_bridge':'从收入与利润的修订推导净利率','perpetuity':'下一期现金流的永续价值',
    'reprice':'检查增长率后重估终值','missing_growth_blocks':'缺失增长率时停止计算',
    'nonpositive_spread_rejected':'拒绝非正折现差','tvFactor':'终值变化倍数',
    'repricing_formula':'安全计算与闭式公式的一致性','terminal_rises_iff':'终值上升的充要条件',
    'cost_increase_reduces_value':'资本成本上升对终值的影响',
    'target_raise_can_reduce_upside':'目标价与潜在涨幅反向变化的反例',
    'higher_target_lower_upside_iff':'目标价上涨、潜在涨幅下降的条件',
    'Basis':'每股净资产的来源','Book':'按期间和来源标记每股净资产',
    'strictPB':'只接受独立提供的每股净资产','absent_book_blocks':'缺失账面价值时停止估值',
    'rolledBook':'账面价值滚动公式','clean_surplus_bridge':'权益与分配的勾稽关系',
    'other_equity_changes_matter':'其他权益项目对目标价的影响','book_hurdle_iff':'评级对应的账面价值门槛',
    'inversion_cannot_identify_book':'反算的账面价值不能验证目标价'}
def present(value,unit):
    if isinstance(value,bool):return '是' if value else '否'
    v=value['numerator']/value['denominator']
    return f'{v:,.4f}'.rstrip('0').rstrip('.')+('' if unit=='%' else ' ')+unit

def build_cases(s,declarations):
    cert=certificate(s,'company_revisions')
    if cert['status']!='current':raise ValueError('Stale revision suite')
    result=cert['result']
    datasets={}
    for d in generate(s,True)[1]:
        ev={}
        for key,item in d['inputs'].items():
            a=item['anchor']
            if d['kind']=='html':
                locations=[dict(page=1,block=a['block_id'],span=a['span'],role='value',label=item['label'])]
                if a['span']!=a['context_span']:
                    locations.append(dict(page=1,block=a['block_id'],span=a['context_span'],role='context',label='原文语境'))
            else:
                locations=[dict(page=a['page'],rects=[a['bbox']],label=item['label'],role='value')]
                for ctx in a['context']:
                    if ctx['bbox']!=a['bbox']:
                        locations.append(dict(page=a['page'],rects=[ctx['bbox']],role='context',label=ctx['text']))
            ev[key]=dict(id=key,label=item['label'],quote=item['quote'],locations=locations,source_kind='source_input')
        modules=[];entries=[]
        for mod,path in [(d['module'],d['lean_file']),('ResearchCore.CompanyRevisions',CORE)]:
            shared=path==CORE
            modules.append(dict(id=mod,file=path,sha256=sha(PROJECT/path),source=(PROJECT/path).read_text()))
            for e in declarations(PROJECT/path,mod):
                name=e['name'];isproof=e['declaration_kind']=='theorem'
                if isproof and e['id'] not in result['proof_axioms']:raise ValueError(e['id'])
                if shared:
                    label=CORE_LABELS[name]
                    note='共享规则与证明由项目定义。没有将数学表达式当作报告原句。'
                    keys=[];ass=[];mapping='none';cat='proof' if isproof else 'model'
                    if name=='target_raise_can_reduce_upside':cat='constructed'
                    preview=''
                else:
                    base=name.removesuffix('_checked')
                    x=d['items'][base];keys=x['sources'];ass=x['assumptions']
                    cat='proof' if isproof else x['kind']
                    label=x['label']+(' · 证明' if name.endswith('_checked') else '')
                    mapping='direct' if cat=='data' else 'inputs' if keys else 'none'
                    note=x['note']
                    preview=present(x['result'],x['unit']) if 'result' in x else ''
                    if base=='unidentifiedRating':note+=' 原文只提供目标价，两个参考价是构造值。'
                    if base=='stressTarget':note='每股其他权益变动 −3 美元是压力测试参数。高亮只标示计算中用到的报告输入。'
                    if base=='roundingWitness':note='24.36 是构造的未舍入倍数。当前仅验证一种可行解释。'
                e.update(file=path,label=label,note=note,category=cat,source_keys=keys,assumption_ids=ass,
                         mapping=mapping,scenario='global',curated=not name.endswith('_checked'),preview=preview,
                         source_pages=sorted({a['page'] for k in keys for a in ev[k]['locations']}))
                entries.append(e)
        dataset=dict(source_id=d['source_id'],title=d['title'],publisher=d['publisher'],source_date=d['date'],
                     kind=d['kind'],initial=d['initial'],headline=d['headline'],limit=d['limit'],url=d['url'],
                     entries=entries,modules=modules,passages=d['passages'],evidence=ev,scenario_labels={},
                     assumptions={k:dict(text=v) for k,v in d['assumptions'].items()},pages=d.get('pages',[]),
                     proof_count=result['counts'][d['slug']]['theorems'],source_sha256=d['source_sha256'],
                     theme=d['theme'],input_count=len(ev),shared_count=result['core_theorems'])
        payload={'data':dataset}
        if d['kind']=='pdf':payload['pdf']=base64.b64encode((s.root/d['snapshot']).read_bytes()).decode()
        datasets[d['slug']]=payload
    return datasets

def attach(template,data,s):
    c=data['coverage']['certificates']['company_revisions']
    if c['status']!='current':return template
    cards=[]
    for d in generate(s,True)[1]:
        keys={'dbs-may':['multipleProxy','pathTarget','reportedReturn'],
              'ai-guidance':['lowerGuide','upperGuide','priceHurdle'],
              'blackwell':['marginChange','terminalCase0','terminalCase1'],
              'inventory':['marginChange','terminalCase0','terminalCase1'],
              'roll-forward':['rollEffect','pointDiscount','discountGap']}[d['slug']]
        cards.append(dict(slug=d['slug'],title=d['theme'],headline=d['headline'],date=d['date'],
                          source='DBS · PDF' if d['kind']=='pdf' else 'Phillip · 公开正文',limit=d['limit'],
                          items=[dict(key=k,label=d['items'][k]['label'],value=present(d['items'][k]['result'],d['items'][k]['unit'])) for k in keys]))
    data['revisionCards']=cards
    block='''<section id="revisions" hidden><h2>五组英伟达研报拆解</h2>
    <p>点选计算结果可查看来源片段、补充假设与 Lean 证明。日期、股本和估值口径按单份报告保留，跨期目标价不能直接拼成收益序列。</p>
    <p class="note">两份 2025 年案例用 0% 和 4% 作长期增长率情景，假设下一期现金流与归母利润等比例修订。终值变化只涉及估值的一部分。2026 年 3 月案例另假设报告中的增长率指终值增长率。</p>
    <div id="revCases"></div><p><a href="source_lean.html?report=dbs-nov">查看原有 DBS 市盈率案例</a> · <a href="verification/company_revisions_result.json">查看核验结果</a></p></section>'''
    js="""E('revCases').innerHTML=D.revisionCards.map(row=>'<article class="card" style="margin:16px 0"><small>'+esc(row.date)+' · '+esc(row.source)+'</small><h3><a href="source_lean.html?report='+row.slug+'">'+esc(row.title)+'</a></h3><p>'+esc(row.headline)+'</p>'+table(['计算项','结果（近似）'],row.items.map(y=>['<a href="source_lean.html?report='+row.slug+'#'+y.key+'">'+esc(y.label)+'</a>',esc(y.value)]))+'<p class="muted">'+esc(row.limit)+'</p></article>').join('');"""
    return template.replace('<button data-tab="reading">','<button data-tab="revisions">五组研报拆解</button><button data-tab="reading">',1).replace('<section id="reading"',block+'<section id="reading"',1).replace('function tab(id)',js+'\nfunction tab(id)',1)
