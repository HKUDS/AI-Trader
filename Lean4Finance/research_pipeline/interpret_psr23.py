"""First reading of the complete acquired public HTML for the 2023 initiation.

The protected PDF is not available. This is a same-agent development reading,
including six visible chart panels; it is not an independent gold annotation.
"""
from collections import Counter
from fractions import Fraction
import hashlib
import json
from .store import Store, write_json

SID='psr-9f3c11be892d'
CHARTS=[
 ('figure2','c8cc98ecc5e503c6a4ef2e7e6d45b5f87b2e015fd64cb06c1516fd8778c5a2aa','revenue','USD_billion',list(range(2017,2026)),['6.9','9.7','11.7','10.9','16.7','26.9','27.0','29.6','35.9'],[0,0,486,335]),
 ('figure3','c8cc98ecc5e503c6a4ef2e7e6d45b5f87b2e015fd64cb06c1516fd8778c5a2aa','gaming_revenue','USD_billion',list(range(2017,2024)),['4.1','5.5','6.2','5.5','7.8','12.5','9.1'],[486,0,972,335]),
 ('figure3','c8cc98ecc5e503c6a4ef2e7e6d45b5f87b2e015fd64cb06c1516fd8778c5a2aa','data_centre_revenue','USD_billion',list(range(2017,2024)),['0.8','1.9','2.9','3.0','6.7','10.6','15.0'],[486,0,972,335]),
 ('figure5','25052f3f3776b69b5cbe903e213e2a1820d4c1f8fdd311b2e766b2b922e1823f','revenue','USD_billion',list(range(2017,2024)),['6.9','9.7','11.7','10.9','16.7','26.9','27.0'],[0,0,483,349]),
 ('figure5','25052f3f3776b69b5cbe903e213e2a1820d4c1f8fdd311b2e766b2b922e1823f','opex','USD_billion',list(range(2017,2024)),['2.1','2.6','3.4','3.9','5.9','7.4','11.1'],[0,0,483,349]),
 ('figure6','25052f3f3776b69b5cbe903e213e2a1820d4c1f8fdd311b2e766b2b922e1823f','opex','USD_billion',list(range(2017,2024)),['2.1','2.6','3.4','3.9','5.9','7.4','11.1'],[483,0,967,349]),
 ('figure6','25052f3f3776b69b5cbe903e213e2a1820d4c1f8fdd311b2e766b2b922e1823f','research_development','USD_billion',list(range(2017,2024)),['1.5','1.8','2.4','2.8','3.9','5.3','7.3'],[483,0,967,349]),
 ('figure7','5e4a4cf99a5b2b7885d8e5cd080af56521e0ad9f76a652b0796b56afbd0a17e0','gross_margin','percent',list(range(2017,2026)),['59','60','61','62','62','65','57','67','67'],[0,0,484,337]),
 ('figure8','5e4a4cf99a5b2b7885d8e5cd080af56521e0ad9f76a652b0796b56afbd0a17e0','net_margin','percent',list(range(2017,2026)),['24','31','35','26','26','36','16','29','32'],[484,0,969,337]),
]

# A role is a reading judgment about the source sentence, not an assertion of
# real-world truth. Full statements remain traceable via their containing block.
SPECS=[
 ('dgp_share','Market leadership in PC/data centre dGPU market with 88%/95% share.','reported_empirical_claim','PC and data-centre discrete GPU shares have different market denominators.'),
 ('dc_growth','Data Centre revenue quintupled in 3 years','reported_historical','FY20 to FY23 endpoints; chart nominal amounts 3 to 15.'),
 ('dc_forecast','2-year CAGR of 19%','analyst_forecast','Future data-centre CAGR, not total-company revenue CAGR.'),
 ('dcf_parameters','DCF-based target price (WACC 6.8%, g 4.5%) of US$315.00.','valuation_forecast','Full forecast cash flows, terminal-year convention, net debt and diluted share assumptions absent from public body.'),
 ('company_segments','Graphics (44% of FY23 revenue)','reported_definition','Company reporting segments differ from end-market revenue categories.'),
 ('supercomputers','powering 72% of total and 90% of the new systems','reported_empirical_claim','Denominators differ; underlying Top500 lists require independent lookup.'),
 ('cuda_moat','locking them into its platform and acting as a strong moat','causal_hypothesis','Proposed competitive support, not deductive financial law.'),
 ('ai_spending','4-year CAGR of 27% to surpass US$300bn by 2026','industry_forecast','Industry AI spending, not NVIDIA revenue; external forecast source not resolved.'),
 ('margin_adjustment','Excluding one-off inventory charges and acquisition termination charges','adjusted_metric_definition','Keep charge-adjusted gross/net margins separate from reported GAAP.'),
 ('guidance_margin','gross margin of 66.5% in 1Q24','management_guidance','Source attribution to company; accounting definition requires primary release.'),
 ('revenue23','total revenue of US$27bn for FY23','reported_historical','Rounded nominal value.'),
 ('market_mix','Gaming (34% of FY23 revenue) and Professional Visualization (6%)','reported_historical','End-market scope; not interchangeable with the 44% Graphics segment share.'),
 ('gaming_channels','The Gaming business earns revenue by:','reported_business_model','Handled by paragraph description if punctuation differs.'),
 ('gaming_decline','Revenue from this segment was US$9bn in FY23, falling by 27% YoY.','reported_historical','Rounded gaming revenue and growth.'),
 ('gaming_crypto','transition of Ethereum from proof-of-work to proof-of-stake','causal_hypothesis','One proposed cause among several; no quantified causal identification.'),
 ('dc_revenue','Revenue from this segment grew 41% YoY to US$15bn in FY23.','reported_historical','Data-centre scope.'),
 ('dc_software','no breakdown between hardware and software revenue','evidence_limitation','Do not infer an exact software revenue from an unspecified hundreds-of-millions description.'),
 ('professional_visualization','Professional visualization revenue was US$1.5bn in FY23, down 27% YoY.','reported_historical','Rounded segment value.'),
 ('auto_revenue','revenue of US$903mn, up 60% YoY','reported_historical','Automotive; million-unit scale.'),
 ('auto_pipeline','6-year pipeline worth US$11bn','reported_pipeline','Backlog/pipeline is not realized revenue.'),
 ('oem_revenue','Revenue was US$455mn in FY23, down 61% YoY','reported_historical','OEM and other scope.'),
 ('revenue_forecast','forecast revenue for FY24e to grow to US$29bn','analyst_forecast','Narrative is rounded more coarsely than Figure2 FY24e 29.6; not silently replaced.'),
 ('modified_rubric','averaging revenue growth over a 3-year period','analyst_method','Arithmetic mean of three annual percentage changes is the explicit working interpretation; independent review pending.'),
 ('mean_growth','3-year average revenue growth of 38%','reported_derived_metric','Nominal displayed percentage; compare with chart-derived arithmetic mean under fixed rounding.'),
 ('ebitda_margin','FY23 EBITDA margin of 21%','reported_derived_metric','EBITDA definition and exact underlying values are not provided in the public text.'),
 ('rule40_score','the total of 59% is more than our required threshold of 40%','rubric_conclusion','This conclusion concerns the modified rubric, not a proof of investment quality.'),
 ('inventory_charge','US$2bn inventory charge','reported_adjustment','Compare gross margins only with explicit charge treatment.'),
 ('rnd','R&D expenses were US$7.3bn, up 39% YoY','reported_historical','Operating expense component.'),
 ('sga','SG&A came in at US$2.4bn, up 13%','reported_historical','Operating expense component.'),
 ('termination','US$1.3bn termination charge related to its ARM acquisition','reported_adjustment','One-off expense; adjusted metric exclusion must be explicit.'),
 ('gross_recovery','gross margin to rebound and reach 67% in FY24e','analyst_forecast','Forward margin is not historical realized gross margin.'),
 ('net_recovery','net margins to recover to 29% in FY24e','analyst_forecast','Conditional on absence of one-off charges.'),
 ('cash','cash, cash equivalents and marketable securities totalled US$13bn in FY23','reported_historical','Broader cash/securities measure than cash equivalents alone.'),
 ('buybacks','US$10bn share repurchase','reported_historical','Cash-flow use, not operating expense.'),
 ('inventory','Inventory was US$5bn, double from FY22','reported_historical','Rounded balance-sheet amount.'),
 ('debt','long-term debt of US$9.7bn (55% of total liabilities)','reported_historical','Reported fraction and denominator need original balance-sheet reconciliation.'),
 ('liabilities','Total liabilities were US$19bn','reported_historical','Rounded value; other current/noncurrent definitions retained in paragraph.'),
]


def build(store):
    source=store.registry['sources'][SID];lp=store.root/source['logical']['file'];raw=lp.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=source['logical']['sha256']:raise ValueError('Logical hash mismatch')
    logical=json.loads(raw);blocks=logical['blocks'];passages=[];dispositions=[]
    for b in blocks:
        if b.get('exact_text_duplicate_candidate_of'):
            status='duplicate_rendering_retained_not_independent_evidence'
        elif b.get('section_category')=='disclosure':status='disclosure_retained_interpretation_pending'
        elif b['kind'] in {'heading','control','image'}:status={'heading':'heading_retained','control':'navigation_or_access_gate_retained','image':'image_linked_to_chart_reading'}[b['kind']]
        else:
            status='first_reading_passage'
            passages.append({'id':b['id']+':reading','block_ids':[b['id']],'text':b['text'],
               'review_basis':'same_agent_full_public_body_reading','independent_review':'pending'})
        dispositions.append({'block_id':b['id'],'status':status,'duplicate_of':b.get('exact_text_duplicate_candidate_of')})
    assertions=[];omissions=[]
    for name,phrase,role,note in SPECS:
        matches=[p for p in passages if phrase in p['text']]
        if not matches:
            # Record a known punctuation mismatch explicitly; the enclosing
            # business-model paragraph remains represented and reviewable.
            if name=='gaming_channels':
                phrase='The Gaming business earns revenue by';matches=[p for p in passages if phrase in p['text']]
            if not matches:raise ValueError('Unmatched reading phrase '+name)
        p=matches[0];start=p['text'].index(phrase)
        assertions.append({'id':'PSR23:'+name,'source_passage':p['id'],'phrase':phrase,'phrase_span':[start,start+len(phrase)],
             'role':role,'interpretation_note':note,'reading_review':'same_agent_first_reading',
             'independent_review':'pending','truth_status':'not_certified'})
    for a in assertions:
        values={'PSR23:mean_growth':('38','percent'),'PSR23:ebitda_margin':('21','percent'),
                'PSR23:rule40_score':('59','percent_score')}
        if a['id'] in values:
            value,unit=values[a['id']];a['quantity']={'value':value,'unit':unit,'source_literal':value+'%'}
        if a['id']=='PSR23:rule40_score':a['threshold']={'value':'40','unit':'percent_score','source_literal':'40%','comparison':'strictly_greater_than'}
    assets=json.loads((store.root/'public_assets/index.json').read_text())['assets'];bysha={a.get('sha256'):a for a in assets};series=[];points=[]
    for figure,sha,metric,unit,years,values,bbox in CHARTS:
        a=bysha[sha];path=store.root/a['file']
        if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:raise ValueError('Changed source chart image')
        refs=[r for r in a['references'] if r['source_id']==SID]
        if not refs:raise ValueError('Chart image not bound to this source')
        sid=f'PSR23:{figure}:{metric}';ids=[]
        for year,number in zip(years,values):
            pid=f'{sid}:FY{year}';ids.append(pid);q=Fraction(number)
            points.append({'id':pid,'metric':metric,'period':f'FY{year}'+('e' if year>2023 else ''),
              'epistemic_role':'analyst_forecast' if year>2023 else 'source_reported_historical',
              'unit':unit,'value':{'numerator':q.numerator,'denominator':q.denominator},'raw_label':number,
              'source_anchor':{'image_sha256':sha,'image_file':a['file'],'figure':figure,'series':metric,
                 'period_label':f'FY{str(year)[-2:]}'+('e' if year>2023 else ''),'panel_bbox_pixels':bbox,
                 'source_sha256':source['active_sha256'],'logical_sha256':source['logical']['sha256'],
                 'canonical_image_unit':refs[0]['canonical_unit_id']},
              'reading_basis':'same_agent_visual_reading_of_printed_labels_not_OCR_certification',
              'independent_review':'pending'})
        series.append({'id':sid,'figure':figure,'metric':metric,'image_sha256':sha,'point_ids':ids})
    nodes={p['id']:p for p in points};growth=[];steps=[];edges=[]
    def frac(q):return {'numerator':q.numerator,'denominator':q.denominator}
    for year in [2021,2022,2023]:
        before=f'PSR23:figure2:revenue:FY{year-1}';after=f'PSR23:figure2:revenue:FY{year}'
        a,b=[Fraction(nodes[x]['raw_label']) for x in [before,after]];value=100*(b/a-1);growth.append(value)
        sid=f'PSR23:step:growth{year}';steps.append({'id':sid,'rule':'growth_percent','input_nodes':[before,after],'expected':frac(value),'unit':'percent','proof_status':'pending'})
        edges += [{'kind':'derivation_input','from':x,'to':sid} for x in [before,after]]
    mean=sum(growth)/3;score=mean+21
    steps += [{'id':'PSR23:step:mean_growth','rule':'arithmetic_mean_percent','input_nodes':[f'PSR23:step:growth{y}' for y in [2021,2022,2023]],'expected':frac(mean),'unit':'percent'},
      {'id':'PSR23:step:rubric_score','rule':'mean_growth_plus_ebitda_margin','input_nodes':['PSR23:step:mean_growth','PSR23:ebitda_margin'],'expected':frac(score),'unit':'percent_score'},
      {'id':'PSR23:step:threshold','rule':'strictly_exceeds','input_nodes':['PSR23:step:rubric_score','PSR23:rule40_score'],'threshold':40,'expected':True}]
    for step in steps[3:]:edges += [{'kind':'derivation_input','from':x,'to':step['id']} for x in step['input_nodes']]
    for a in assertions:edges.append({'kind':'reports','from':a['source_passage'],'to':a['id'],'semantic_review':'same_agent_only','is_deductive_entailment':False})
    for premise,conclusion in [('cuda_moat','dcf_parameters'),('ai_spending','dc_forecast'),('gaming_crypto','gaming_decline'),('inventory_charge','gross_recovery'),('termination','net_recovery')]:
        edges.append({'kind':'supports_candidate','from':'PSR23:'+premise,'to':'PSR23:'+conclusion,
          'basis':'source_reading','independent_review':'pending','is_deductive_entailment':False})
    result={'schema_version':'0.2','source_id':SID,'alias':'PSR23','source_sha256':source['active_sha256'],
       'logical_sha256':source['logical']['sha256'],'document_scope':'acquired_public_HTML_only_full_PDF_not_acquired',
       'passages':passages,'assertions':assertions,'chart_series':series,'chart_points':points,'steps':steps,'edges':edges,
       'block_dispositions':dispositions,'review_process':'same_agent_first_reading_of_public_body_and_three_images',
       'independent_review':'pending','complete_report_formalization':False,
       'chain_assumptions':['Three-year average means arithmetic mean of FY21/FY22/FY23 annual percentage growth.',
         'Printed chart labels are exact nominal inputs for this calculation; latent unrounded values are unknown.',
         'The reported 21% EBITDA margin is accepted as a source input without independent accounting validation.',
         'Passing a modified Rule-of-40 threshold does not establish future returns or correctness of a BUY rating.'],
       'open_models':[{'id':'PSR23:DCF','discount_rate':'0.068','terminal_growth':'0.045','reported_target_USD':'315',
          'missing':['explicit forecast FCF sequence','terminal-year definition','net debt/other EV adjustments','diluted share basis and share-split convention'],
          'status':'parameterized_but_full_target_not_reproduced'}],
       'open_issues':['Full PDF requires login.','Textual Figure1/Figure4 references are not resolved to acquired visible chart panels.',
          'Narrative FY24e revenue USD29bn and Figure2 USD29.6bn use different displayed precision; retain both.',
          'Business segment and end-market scope mappings need primary disclosure review.',
          'Independent reading, full accounting reconciliation and investment-outcome evaluation remain open.']}
    encoded=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode();sha=hashlib.sha256(encoded).hexdigest();rel=f'interpretations/{SID}/{sha}.json';write_json(store.root/rel,result)
    index={'file':rel,'sha256':sha,'source_id':SID,'alias':'PSR23','passages':len(passages),'assertions':len(assertions),
      'chart_series':len(series),'chart_points':len(points),'block_dispositions':len(dispositions),'steps':len(steps),
      'independent_review':'pending','full_report_complete':False};write_json(store.root/'interpretations'/SID/'index.json',index)
    source['split']='development';source['exposure']='used_for_same_agent_reading_and_model_development';store.save()
    print(json.dumps({**index,'mean_growth_percent':float(mean),'rubric_score':float(score)},ensure_ascii=False));return result


def main():
    s=Store()
    try:build(s)
    finally:s.close()

if __name__=='__main__':main()
