"""Source anchors for five individual English NVIDIA reports, frozen by report and period."""
import json, re, hashlib
from fractions import Fraction as F
from .freshness import reading_is_current

CASES = {
    'dbs-may': ('DBS26', 'DBSMayPB', '市净率估值与评级', '2026-05-25', 'FY2027(F)'),
    'ai-guidance': ('psr-51bd260a8b2e', 'PhillipGuidance', '目标价上调与评级下调', '2023-05-29', 'FY24e'),
    'blackwell': ('psr-a6414dbbc2d6', 'PhillipRamp', '收入与利润反向修订', '2025-03-04', 'FY26e'),
    'inventory': ('psr-4efd12b8a7ff', 'PhillipInventory', '库存减记与折现率下调', '2025-06-02', 'FY26e'),
    'roll-forward': ('psr-22e09fd66e9b', 'PhillipRoll', 'DCF 展期与同业折价', '2026-03-02', 'FY27e')
}
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def read(s, slug):
    sid, module, theme, date, period = CASES[slug]
    source = s.registry['sources'][sid]
    idx = json.loads((s.root/'interpretations'/sid/'index.json').read_text())
    if (source.get('language'), source.get('subject_scope')) != ('en','nvidia_company') or not reading_is_current(s,idx):
        raise ValueError('Stale or out-of-scope source '+sid)
    doc = json.loads((s.root/idx['file']).read_text())
    logical = json.loads((s.root/source['logical']['file']).read_text())
    blocks = {b['id']:b for b in logical['blocks']}
    snap = s.active_snapshot(sid)
    if (doc.get('published_candidate') or source.get('published')) != date:
        raise ValueError('Report date mismatch '+sid)
    record = dict(source_id=sid, slug=slug, module='ReportModels.'+module, theme=theme, date=date,
                  period=period, title=doc.get('title_candidate') or source['title'], url=source['url'],
                  publisher=source['publisher'], snapshot=snap['file'], source_sha256=snap['sha256'],
                  reading_sha256=idx['sha256'], kind=snap['kind'], inputs={}, passages=[],
                  full_source_valuation_reproduced=False, independent_semantic_review='pending', heldout=False)
    fields=record['inputs']
    def add(name, label, number, unit, quote, anchor, role='printed', **meta):
        if name in fields:raise ValueError(name)
        fields[name]=dict(label=label, value=str(F(number)) if number is not None else None,
                          unit=unit,quote=quote,anchor=anchor,role=role,**meta)
    if slug=='dbs-may':
        can=json.loads((s.root/source['canonical']['file']).read_text())
        record['pages']=[{k:p[k] for k in ['number','width','height']} for p in can['pages']]
        def row(name,label,metric,year,unit):
            x=next(c for c in doc['cells'] if c['metric']==metric and c['period']['fiscal_label_year']==year)
            hd=x['period']
            if hd['raw_fiscal_header']!='FY Apr' or x['unit']!=unit or hd['raw_column']!=f"FY{year}({'F' if year==2027 else 'A'})":
                raise ValueError('DBS fiscal context mismatch')
            a=x['source_anchor']
            if blocks[a['value_block']]['text']!=x['raw_value']:raise ValueError('Source cell drift')
            ctx=[blocks[a[k]] for k in ['row_label_block','column_header_block','fiscal_header_block']]
            add(name,label,x['raw_value'].replace(',',''),unit,x['raw_value'],dict(block_id=a['value_block'],page=2,bbox=a['bbox'],
                context=[dict(block_id=b['id'],bbox=b['source_anchor']['bbox'],text=b['text']) for b in ctx]),
                x['epistemic_role'],period=hd['raw_column'],fiscal_header='FY Apr')
        for key,label,metric,year,unit in [
          ('salesBase','FY26 原表收入','revenue',2026,'USD_million'),
          ('salesPlan','FY27 收入预测','revenue',2027,'USD_million'),
          ('growth','FY27 收入增速','revenue_growth',2027,'percent'),
          ('margin','FY27 净利率','net_margin',2027,'percent'),
          ('netPlan','FY27 净利润预测','net_profit',2027,'USD_million'),
          ('dps','FY27 每股股息','dividend_per_share',2027,'USD_per_share'),
          ('openingPB','FY26 表内市净率','price_book',2026,'multiple'),
          ('forwardPB','FY27 表内市净率','price_book',2027,'multiple')]:
            row(key,label,metric,year,unit)
        def pdf(key,label,page,part,needle,unit='context',role='printed'):
            matches=[b for b in blocks.values() if b['source_anchor']['page']==page and part in b['text']]
            if len(matches)!=1:raise ValueError('Expected one native PDF segment '+part)
            b=matches[0];a=b['source_anchor']
            selected=[t for t in can['pages'][page-1]['tokens'] if t['index'] in a['token_indices'] and needle in t['text']]
            if unit not in ['context','rating'] and len(selected)!=1:raise ValueError('PDF number ambiguous '+needle)
            box=selected[0]['bbox'] if len(selected)==1 else a['bbox']
            val=re.search(r'[\d,.]+',needle).group().replace(',','') if unit not in ['context','rating'] else None
            add(key,label,val,unit,needle or b['text'],dict(block_id=b['id'],page=page,bbox=box,
                context=[dict(block_id=b['id'],bbox=a['bbox'],text=b['text'])]),role)
        pdf('quote','5 月 21 日参考股价',1,'219.51','219.51','USD_per_share')
        pdf('marketCap','市值',1,'5,312.1','5,312.1','USD_billion')
        pdf('target','报告目标价',1,'We maintain our BUY call','USD250','USD_per_share')
        pdf('peg','目标 P/B 倍数',1,'FY27F forward P/BV','20x','multiple')
        pdf('large','大盘 BUY 严格门槛',3,'for small caps, >10%','>10%','percent')
        pdf('small','小盘 BUY 严格门槛',3,'for small caps, >10%','>15%','percent')
        pdf('rating','报告评级',1,'We maintain our BUY call','BUY','rating')
        pdf('driver','客户资本开支承诺',1,'rising CAPEX commitment','','context','qualitative')
        pdf('risk','同业竞争风险',1,'competition from other chipmakers','','context','qualitative')
        pdf('divRule','股息纳入总回报',3,'Share price appreciation + dividends','','context','qualitative')
        pdf('quoteDate','股价截至日',1,'Closing Price as of 21 May 2026','','context','qualitative')
        for key,label in [('marketCap','Market Cap (USDb)'),('quote','Share Price (USD)')]:
            b=next(x for x in blocks.values() if x['source_anchor']['page']==1 and x['text']==label)
            fields[key]['anchor']['context'].append(dict(block_id=b['id'],bbox=b['source_anchor']['bbox'],text=b['text']))
        return record
    for p in doc['passages']:
        b=blocks[p['block_ids'][0]]
        if b['text']!=p['text']:raise ValueError('HTML passage drift')
        record['passages'].append(dict(id=b['id'],text=b['text'],xpath=b['source_anchor']['xpath']))
    def bind(key,label,pattern,unit='percent',normalize=None,role='printed'):
        matches=[(b,m) for b in record['passages'] for m in re.finditer(pattern,b['text'])]
        if len(matches)!=1:raise ValueError(f'{sid} {key}: {len(matches)} matches')
        b,m=matches[0];literal=m[1]
        number=None if unit in ['context','rating'] else normalize(literal) if normalize else literal.rstrip('%x')
        add(key,label,number,unit,literal,dict(block_id=b['id'],span=list(m.span(1)),context_span=list(m.span()),xpath=b['xpath']),role)
    def context(key,label,quote):
        bind(key,label,'('+re.escape(quote)+')','context',role='qualitative')
    target=r'(?:price of|TP to) US\$([0-9.]+) \(prev\. US\$[0-9.]+\)'
    bind('target','新目标价',target,'USD_per_share')
    bind('oldTarget','原目标价',r'(?:price of|TP to) US\$[0-9.]+ \(prev\. US\$([0-9.]+)\)','USD_per_share')
    if slug=='inventory':
        bind('salesDelta','收入预测维持不变',r'FY26e revenue is (unchanged)',normalize=lambda _:0,role='explicit_unchanged')
        bind('profitDelta','归母利润预测约下调 3%',r'lower our FY26e PATMI by (~3%)',normalize=lambda _: -3,role='approximate_nominal')
    else:
        pre=period+r' revenue/PATMI by '
        bind('salesDelta','收入预测修订幅度',pre+r'([0-9]+%)/-?[0-9]+%')
        bind('profitDelta','归母利润预测修订幅度',pre+r'[0-9]+%/(-?[0-9]+%)')
    bind('rating','新评级',r'(?:maintain |upgrade to |downgrade from BUY to )(ACCUMULATE|BUY)\b','rating')
    if slug=='ai-guidance':
        bind('priorRating','原评级',r'downgrade from (BUY) to ACCUMULATE','rating')
        bind('wacc','加权平均资本成本',r'WACC of ([0-9.]+%)')
        bind('growth','终值增长率',r'terminal growth rate of ([0-9.]+%)')
        bind('guidance','次季收入指引中点',r'guided for a revenue of US\$(11)bn','USD_billion')
        bind('tolerance','指引上下浮动比例',r'US\$11bn \(\+/- (2%)\)')
        bind('consensus','次季市场一致预期',r'consensus estimates of US\$(7\.2)bn','USD_billion')
        context('driver','数据中心增长与费用','higher-than-expected growth in Data Centre business and lower-than-expected operating expenses')
        context('risk','评级变化的原文解释','recent share price performance')
    elif slug in ['blackwell','inventory']:
        bind('wacc','新 WACC',r'our WACC to ([0-9.]+%)')
        bind('oldWacc','原 WACC',r'our WACC to [0-9.]+% \(prev\. ([0-9.]+%)\)')
        if slug=='blackwell':
            context('driver','Blackwell 放量与利润率压力','expected Blackwell ramp until 3Q26e, which is expected to drive revenue growth but lower margins')
            context('risk','关税不确定性','short-term uncertainties from tariff/retaliation announcements')
            bind('gameShare','游戏收入占比',r'gaming segment \((9%) of FY25 revenue')
            bind('gameDrop','游戏收入降幅',r'dropped (11%) YoY due to supply constraints',normalize=lambda x:-F(x[:-1]),role='signed_decline')
        else:
            context('driver','H20 库存减记','one-off US$4.5bn inventory charge from H20 chips')
            context('risk','出口影响与折现率','better clarity of US export impact on Nvidia’s China segment')
            bind('charge','库存减记金额',r'US\$(4\.5)bn inventory write down','USD_billion')
            bind('revAttain','首季收入完成比例',r'revenue/PATMI was (21%)/18%')
            bind('patAttain','首季利润完成比例',r'revenue/PATMI was 21%/(18%)')
    else:
        bind('priorRating','原评级',r'upgrade to BUY \(prev\. (ACCUMULATE)\)','rating')
        bind('wacc','WACC 保持不变',r'WACC is unchanged at (7\.5%)')
        bind('growth','新增长率假设',r'growth rate assumption to (4\.2%)')
        bind('oldGrowth','原增长率假设',r'growth rate assumption to 4\.2% \(prev\. (4\.5%)\)')
        bind('pe','远期市盈率',r'forward PE of (24x)','multiple')
        bind('peers','同业平均市盈率',r'peers’ average of (28x)','multiple')
        bind('discount','原文折价',r'a (13%) discount')
        context('driver','DCF 模型展期','as we roll forward our model')
        context('risk','长期增长可见性','reduced growth visibility beyond 2027e')
    return record
