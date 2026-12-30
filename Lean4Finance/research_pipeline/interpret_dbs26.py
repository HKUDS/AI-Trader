"""First reading of the entire DBS26 snapshot, with a reviewed table layout.

The layout and interpretation below were authored after viewing PDF pages 1–2.
This is a development annotation by the same agent, NOT independent review.
Every logical block receives a disposition; charts/disclosures retain open tasks.
"""
import hashlib
import json
from collections import Counter
from fractions import Fraction

from .store import Store, write_json

TABLES=[
 ('financial',120.3,132.3,[('Sales','revenue','USD_million'),('% y/y','revenue_growth','percent'),
 ('Gross Profit','gross_profit','USD_million'),('% y/y','gross_profit_growth','percent'),
 ('EBITDA','ebitda','USD_million'),('% y/y','ebitda_growth','percent'),
 ('Net Profit','net_profit','USD_million'),('% y/y','net_profit_growth','percent'),
 ('FCF','free_cash_flow','USD_million'),('% y/y','free_cash_flow_growth','percent'),
 ('CAPEX','capital_expenditure','USD_million'),('% y/y','capital_expenditure_growth','percent'),
 ('EBITDA Margin (%)','ebitda_margin','percent'),('Net Margin (%)','net_margin','percent'),
 ('ROA (%)','return_on_assets','percent'),('ROE (%)','return_on_equity','percent'),('Tax Rate (%)','tax_rate','percent')]),
 ('valuation',377.2,389.2,[('P/E (x)','price_earnings','multiple'),('P/B (x)','price_book','multiple'),
 ('Dividend Yield (%)','dividend_yield','percent'),('EV/EBITDA (x)','ev_ebitda','multiple'),
 ('FCF Yield (%)','fcf_yield','percent'),('Dividend Per Share (DPS)','dividend_per_share','USD_per_share')]),
 ('credit_cashflow',502.0,514.0,[('Debt / Equity (%)','debt_equity','percent'),('Net Debt / Equity (x)','net_debt_equity','multiple'),
 ('Debt / Assets (%)','debt_assets','percent'),('Net Debt / Assets (x)','net_debt_assets','multiple'),
 ('EBITDA / Int Exp (%)','ebitda_interest_expense','percent_as_printed_definition_unresolved'),
 ('ST Debt / Total Debt (x)','short_total_debt','multiple'),('Debt / EBITDA (x)','debt_ebitda','multiple'),
 ('[Cash + CFO] / ST Debt (%)','cash_cfo_short_debt','percent_as_printed_definition_unresolved'),
 ('Receivables Days','receivables_days','days'),('Days Payable','payable_days','days'),('Inventory Days','inventory_days','days')]),
]


def fraction(raw):
    if raw=='nm':return None
    text=raw.replace(',','')
    if text.startswith('(') and text.endswith(')'):text='-'+text[1:-1]
    f=Fraction(text);return {'numerator':f.numerator,'denominator':f.denominator}


def fvalue(cell):
    q=cell['value'];return Fraction(q['numerator'],q['denominator'])


def interpret(store):
    source=store.registry['sources']['DBS26'];logical=json.loads((store.root/source['logical']['file']).read_text())
    if hashlib.sha256((store.root/source['logical']['file']).read_bytes()).hexdigest()!=source['logical']['sha256']:raise ValueError('Logical hash mismatch')
    blocks=logical['blocks'];p2=[b for b in blocks if b['source_anchor']['page']==2]
    used={};cells=[];table_records=[]
    def row_at(y):
        return sorted([b for b in p2 if abs(b['source_anchor']['bbox'][1]-y)<0.8],key=lambda b:b['source_anchor']['bbox'][0])
    for table,header_y,first_y,rows in TABLES:
        headers=row_at(header_y)
        expected=['FY Apr','FY2024(A)','FY2025(A)','FY2026(A)','FY2027(F)']
        if [b['text'] for b in headers]!=expected:raise ValueError(f'Changed table headers: {table}')
        t={'id':table,'page':2,'raw_fiscal_header':'FY Apr','header_blocks':[b['id'] for b in headers],
           'period_alignment':'unresolved_Apr_label_conflicts_with_NVIDIA_January_year_end','rows':[]}
        for i,(label,metric,unit) in enumerate(rows):
            parts=row_at(first_y+12.01*i)
            if len(parts)!=5 or parts[0]['text']!=label:raise ValueError(f'Changed row {table}/{label}: {[b["text"] for b in parts]}')
            row={'id':table+':'+metric,'label':label,'label_block':parts[0]['id'],'cell_ids':[]}
            for j,b in enumerate(parts[1:]):
                year=2024+j;cid=f'DBS26:{metric}:FY{year}'
                cell={'id':cid,'entity':'NVIDIA','business_scope':'consolidated_candidate','metric':metric,
                    'unit':unit,'accounting_basis':'source_label_only_definition_unresolved',
                    'period':{'raw_column':headers[j+1]['text'],'raw_fiscal_header':'FY Apr','fiscal_label_year':year,
                              'start':None,'end':None,'status':'unresolved'},
                    'epistemic_role':'forecast' if year==2027 else 'source_reported_historical',
                    'raw_value':b['text'],'value':fraction(b['text']),
                    'source_anchor':{'source_sha256':logical['source_sha256'],'logical_sha256':source['logical']['sha256'],
                        'value_block':b['id'],'row_label_block':parts[0]['id'],'column_header_block':headers[j+1]['id'],
                        'fiscal_header_block':headers[0]['id'],'page':2,'bbox':b['source_anchor']['bbox']},
                    'reading_review':'agent_first_reading','independent_review':'pending',
                    'real_world_truth':'not_certified'}
                cells.append(cell);row['cell_ids'].append(cid);used[b['id']]=cid
            t['rows'].append(row)
        table_records.append(t)
    # Explicitly located prose passages. None of these relations is silently
    # promoted from reported reasoning into an unconditional financial theorem.
    passage_specs=[
      ('company_profile',172,246,['definition','reported_description'],'Company and segment descriptions; primary disclosure comparison pending.'),
      ('competitive_position',277,336,['qualitative_claim','forecast'],'GPU leadership/preference and annual roadmap; no quantified market-share evidence is supplied here.'),
      ('revenue_visibility',346,437,['guidance','forecast','causal_hypothesis'],'Includes USD78bn revenue guidance, USD13bn sequential change, roughly 75% gross margin, and cumulative AI targets over different horizons.'),
      ('valuation_thesis',443,539,['recommendation','valuation','assumption','causal_hypothesis'],'USD250 target at FY27F 20x P/BV; underlying FY27F BVPS and historical-average sample are not supplied. CAPEX/buildout/transition rationale is empirical support, not deductive entailment.'),
      ('risks',570,591,['risk'],'Scrutiny/expectations and competition; final sentence appears incomplete in the snapshot.'),
    ]
    passages=[]
    for name,y0,y1,roles,note in passage_specs:
        selected=[b for b in blocks if b['source_anchor']['page']==1 and b['source_anchor']['bbox'][0]<320 and y0<=b['source_anchor']['bbox'][1]<=y1]
        if not selected:raise ValueError('Empty passage '+name)
        passage={'id':'DBS26:passage:'+name,'block_ids':[b['id'] for b in selected],
            'text':' '.join(b['text'] for b in selected),'roles':roles,'interpretation_note':note,
            'review_basis':'same_agent_source_reading','independent_review':'pending','formalized_entailment':False}
        passages.append(passage)
        for b in selected:used[b['id']]=passage['id']
    # Authored first-reading assertions are kept apart from regex candidates.
    # Each selected phrase must occur in the assembled source passage.
    assertion_specs=[
      ('segments','company_profile','reported_description','Company’s segments include Compute & Networking and Graphics.',None),
      ('gpu_leadership','competitive_position','empirical_claim','leading and dominant market share',None),
      ('rubin_roadmap','competitive_position','forecast','upcoming Rubin to replace the current Blackwell generation.',None),
      ('guidance_revenue','revenue_visibility','management_guidance','1QFY27 revenue guidance of USD78bn',{'amount':'78','unit':'USD_billion','period':'1QFY27','basis':'as reported by DBS'}),
      ('sequential_change','revenue_visibility','reported_implication','q/q increase of USD13bn',{'amount':'13','unit':'USD_billion','period':'1QFY27 vs prior quarter','basis':'as reported by DBS'}),
      ('gross_margin','revenue_visibility','forward_expectation','gross margins back towards the 75% range in the coming quarter.',{'amount':'75','unit':'percent_approximate','period':'coming quarter','basis':'GAAP/non-GAAP unresolved'}),
      ('new_cumulative_ai_target','revenue_visibility','management_target_as_reported','USD1trn in cumulative AI chip revenue through CY2027 (FY28F)',{'amount':'1000','unit':'USD_billion_cumulative','period':'through CY2027 (FY28F); start unspecified','basis':'AI chip revenue scope unresolved'}),
      ('old_cumulative_ai_target','revenue_visibility','prior_management_target_as_reported','USD500bn target through CY2025/26 (FY26/27F)',{'amount':'500','unit':'USD_billion_cumulative','period':'through CY2025/26 (FY26/27F); start unspecified','basis':'not the same endpoint as the newer target'}),
      ('buy_rating','valuation_thesis','recommendation','maintain our BUY call',None),
      ('target_price','valuation_thesis','valuation_forecast','target price of USD250',{'amount':'250','unit':'USD_per_share','period':'12-month target; horizon specified in sidebar','basis':'not realized price'}),
      ('pb_multiple','valuation_thesis','valuation_assumption','FY27F forward P/BV valuation peg of 20x',{'amount':'20','unit':'multiple','period':'FY27F','basis':'P/BV'}),
      ('historical_pb_average','valuation_thesis','empirical_claim','in line with its 3-year average',{'amount':None,'unit':'multiple','period':'3-year sample unspecified','basis':'sample and averaging method missing'}),
      ('capex_support','valuation_thesis','causal_hypothesis','rising CAPEX commitment by key hyperscalers',None),
      ('transition_assumption','valuation_thesis','forecast_assumption','expectations for smooth Blackwell-to-Rubin transition',None),
      ('expectations_risk','risks','risk','Increased scrunity and expectation as the world\'s largest stock.',None),
      ('competition_risk','risks','risk','Rising competition from other chipmakers eyeing.',None),
    ]
    assertions=[];pmap={p['id'].split(':')[-1]:p for p in passages}
    for name,pname,role,phrase,quantity in assertion_specs:
        passage=pmap[pname];start=passage['text'].find(phrase)
        if start<0:raise ValueError('First-reading phrase no longer matches: '+name)
        assertions.append({'id':'DBS26:assertion:'+name,'role':role,'entity':'NVIDIA','quantity':quantity,
          'source_passage':passage['id'],'phrase_span':[start,start+len(phrase)],'phrase':phrase,
          'review_basis':'same_agent_source_reading','independent_review':'pending',
          'semantic_status':'interpretation_candidate','truth_status':'not_certified'})
    dispositions=[]
    for b in blocks:
        a=b['source_anchor'];page=a['page'];y=a['bbox'][1]
        if b['id'] in used:status='linked_first_reading_object';reason=None
        elif page==1 and 480<y<690 and a['bbox'][0]>=320:status='chart_or_chart_caption_pending';reason='Price-index chart requires separate data/axis review.'
        elif page==3 and y<270:status='rating_history_or_definitions_pending';reason='Chart and rating definitions retained for later interpretation.'
        elif page>=3 or y>740:status='disclosure_or_distribution_text_retained';reason='Not discarded; compliance/definition interpretation remains pending.'
        elif page==2:status='table_header_label_or_source_retained';reason='Table metadata and labels support cell provenance.'
        else:status='metadata_or_sidebar_pending';reason='Includes rating, quote date and financial key data; not all sidebar metrics formalized.'
        dispositions.append({'block_id':b['id'],'status':status,'object_id':used.get(b['id']),'reason':reason})
    by={(c['metric'],c['period']['fiscal_label_year']):c for c in cells};calculations=[]
    def comparison(cid,rule,inputs,reported):
        values=[fvalue(c) for c in inputs]
        if values[0]==0:raise ValueError('Zero denominator')
        expected=100*(values[1]/values[0]-1) if rule=='growth_percent' else 100*values[1]/values[0]
        shown=fvalue(reported);delta=expected-shown;tolerance=Fraction(1,20)
        calculations.append({'id':cid,'rule':rule,'input_cells':[c['id'] for c in inputs],
          'reported_cell':reported['id'],'expected':{'numerator':expected.numerator,'denominator':expected.denominator},
          'expected_decimal':float(expected),'displayed_decimal':float(shown),'absolute_delta':float(abs(delta)),
          'tolerance':{'numerator':1,'denominator':20,'unit':'percentage_point'},
          'comparison':'compatible_at_displayed_point_values' if abs(delta)<=tolerance else 'mismatch_at_displayed_point_values',
          'assumptions':['Use same-table period labels without resolving calendar dates.',
                         'Use displayed amounts as exact nominal inputs; no hidden precision assertion.',
                         'The printed ratio/growth is intended to use the selected cells.'],
          'proof_status':'not_yet_compiled','is_independent_reference_comparison':False})
    for metric in ['revenue','gross_profit','ebitda','net_profit','free_cash_flow','capital_expenditure']:
        for year in [2025,2026,2027]:comparison(f'DBS26:calc:{metric}_growth:{year}','growth_percent',
          [by[metric,year-1],by[metric,year]],by[metric+'_growth',year])
    for metric,ratio in [('ebitda','ebitda_margin'),('net_profit','net_margin')]:
        for year in range(2024,2028):comparison(f'DBS26:calc:{ratio}:{year}','ratio_percent',
          [by['revenue',year],by[metric,year]],by[ratio,year])
    edges=[]
    for a in assertions:edges.append({'kind':'reports','from':a['source_passage'],'to':a['id'],
        'basis':'source_reading','semantic_review':'same_agent_only','is_deductive_entailment':False})
    for premise,conclusion in [('capex_support','new_cumulative_ai_target'),('transition_assumption','new_cumulative_ai_target'),
                              ('gpu_leadership','buy_rating'),('guidance_revenue','buy_rating')]:
        edges.append({'kind':'supports_candidate','from':'DBS26:assertion:'+premise,'to':'DBS26:assertion:'+conclusion,
          'basis':'first_reader_interpretation_of_investment_narrative','independent_review':'pending',
          'is_deductive_entailment':False,'formal_proof':None})
    edges.append({'kind':'assumes','from':'DBS26:assertion:pb_multiple','to':'DBS26:model:pb_valuation',
                  'basis':'source_reading','independent_review':'pending'})
    open_models=[{'id':'DBS26:model:pb_valuation','expression':'target_price = forward_BVPS * PB_multiple',
       'available_assertions':['DBS26:assertion:target_price','DBS26:assertion:pb_multiple'],
       'missing_inputs':['independently supplied FY27F BVPS and its definition'],
       'status':'inverse_implied_BVPS_possible_forward_target_reproduction_incomplete',
       'note':'Solving 250/20=12.5 produces an implied value; it does not independently reproduce the target.'}]
    for c in cells:edges.append({'kind':'reports','from':c['source_anchor']['value_block'],'to':c['id'],'basis':'source_reading','semantic_review':'same_agent_only'})
    for c in calculations:
        for inp in c['input_cells']:edges.append({'kind':'derivation_input','from':inp,'to':c['id'],'proof_status':'pending'})
        edges.append({'kind':'compares_with','from':c['id'],'to':c['reported_cell'],'scope':'conditional_table_arithmetic'})
    result={'schema_version':'0.1','source_id':'DBS26','source_sha256':logical['source_sha256'],
        'logical_sha256':source['logical']['sha256'],'review_process':{'reader':'primary_development_agent','first_pass':'source_text_and_visual_table_layout',
        'visual_pages':[1,2],'independent_second_reading':'not_performed'},
        'tables':table_records,'cells':cells,'passages':passages,'assertions':assertions,'open_models':open_models,'block_dispositions':dispositions,
        'calculations':calculations,'edges':edges,'complete_report_formalization':False,
        'open_issues':['Fiscal header FY Apr unresolved.','Accounting definitions unresolved.',
            'Full chart, sidebar, rating-definition and disclosure interpretation pending.',
            'Independent semantic review, external engine comparison and heldout evaluation incomplete.']}
    encoded=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode();sha=hashlib.sha256(encoded).hexdigest()
    path=store.root/'interpretations'/'DBS26'/f'{sha}.json';write_json(path,result)
    index={'file':str(path.relative_to(store.root)),'sha256':sha,'source_id':'DBS26','cells':len(cells),'passages':len(passages),
        'block_dispositions':len(dispositions),'assertions':len(assertions),'calculations':len(calculations),'independent_review':'pending','full_report_complete':False}
    write_json(store.root/'interpretations'/'DBS26'/'index.json',index)
    print(json.dumps({**index,'comparison_counts':dict(Counter(c['comparison'] for c in calculations))},ensure_ascii=False))
    return result


def main():
    store=Store()
    try:interpret(store)
    finally:store.close()

if __name__=='__main__':main()
