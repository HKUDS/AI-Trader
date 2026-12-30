"""Located first-reading records and shared-model instances for company reports.

All public-body clauses remain candidates. Selected numeric model inputs are
authored first-reader interpretations, with quote bindings and explicit limits.
"""
from collections import Counter
from fractions import Fraction
import hashlib
import json
import re
from .logical import statements, roles
from .phillip_specs import SPECS
from .store import Store, PROJECT, write_json


def fraction(value):
    q=Fraction(value);return {'numerator':q.numerator,'denominator':q.denominator}


def validate_model_bindings(model):
    """Check value order/sign against the authored quotation's explicit syntax.

    This is a restricted grammar for this corpus, not general semantic proof.
    Unknown constructions fail closed instead of guessing a numeric binding.
    """
    q=model['quote'];kind=model['kind'];pct=[Fraction(x) for x in re.findall(r'([+-]?\d+(?:\.\d+)?)%',q)]
    periods=re.findall(r'FY\d{2}e',q)
    revision_verb=bool(re.search(r'\b(?:raise|raised|increase|increased|increasing|adjusted)\b',q,re.I))
    if model.get('period') and model['period'] not in periods:raise ValueError('Selected period not in input quote')
    if kind=='margin_revision':
        if model.get('extra_quote'):
            if 'revenue is unchanged' not in model['extra_quote'].lower() or not re.search(r'lower.*PATMI.*\bby\b',q) or len(pct)!=1:raise ValueError('Unsupported unchanged/reduced binding')
            expected=[Fraction(0),-abs(pct[0])]
        elif revision_verb and 'revenue and PATMI by' in q and len(pct)==1:expected=pct*2
        elif revision_verb and 'revenue/PATMI' in q and re.search(r'\bby\b',q) and len(pct)==2:expected=pct
        else:raise ValueError('Unsupported paired revision grammar')
        if [Fraction(model['revenue_pct']),Fraction(model['profit_pct'])]!=expected:raise ValueError('Revision value/order/sign differs from quoted syntax')
    elif kind=='revenue_revision':
        if not revision_verb or not re.search(r'\bby\b',q) or not periods or model['period'] not in periods or len(pct) not in {1,len(periods)}:raise ValueError('Unsupported multi-period revenue syntax')
        expected=pct[0] if len(pct)==1 else pct[periods.index(model['period'])]
        if Fraction(model['delta_pct'])!=expected:raise ValueError('Revenue revision assigned to wrong fiscal year')
    elif kind in {'target_revision','unchanged_target'}:
        values=[Fraction(x) for x in re.findall(r'US\$(\d+(?:\.\d+)?)',q)]
        expected=[Fraction(model['value'])] if kind=='unchanged_target' else [Fraction(model['new']),Fraction(model['old'])]
        if values!=expected:raise ValueError('Target quote/value binding differs')
    elif kind in {'wacc_change','terminal_growth_change','growth_assumption_revision'}:
        if pct!=[Fraction(model['new']),Fraction(model['old'])]:raise ValueError('Rate old/new binding differs')
        if kind=='growth_assumption_revision':
            role='management_guidance' if 'guidance' in q else 'analyst_forecast'
            if model['role']!=role:raise ValueError('Guidance and analyst forecast roles mixed')
    elif kind=='valuation_discount':
        multiples=[Fraction(x) for x in re.findall(r'(\d+(?:\.\d+)?)x',q)]
        if multiples!=[Fraction(model['current']),Fraction(model['reference'])] or pct!=[Fraction(model['reported'])]:raise ValueError('Valuation numerator/denominator/discount binding differs')


def read_source(store,spec,check=False,return_document=False):
    sid=spec['id'];source=store.registry['sources'][sid];raw=(store.root/source['logical']['file']).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=source['logical']['sha256']:raise ValueError('Logical hash mismatch '+sid)
    logical=json.loads(raw);blocks=logical['blocks'];passages=[];clauses=[];dispositions=[]
    for block in blocks:
        if block.get('exact_text_duplicate_candidate_of'):status='duplicate_location_retained'
        elif block.get('section_category')=='disclosure':status='disclosure_retained_semantics_pending'
        elif block['kind']=='image':status='image_and_OCR_candidates_retained_review_pending'
        elif block['kind'] in {'heading','metadata','control'}:status='structural_or_navigation_item_retained'
        elif block['text'].startswith('PSR Recommendation:'):status='sidebar_metadata_first_read'
        else:
            status='public_text_first_read_clause_candidates_retained'
            p={'id':sid+':passage:'+block['id'].split(':')[-1],'block_ids':[block['id']],'text':block['text'],
               'section_path':block.get('section_path_candidate',[]),'first_reading':'same_development_agent',
               'independent_review':'pending'};passages.append(p)
            for a,b,text in statements(block['text']):
                cid=p['id']+f':clause:{len(clauses)}'
                clauses.append({'id':cid,'passage_id':p['id'],'span':[a,b],'text':text,'role_candidates':roles(text),
                   'semantic_status':'candidate_atomization_not_independent_review','truth_status':'not_asserted'})
        dispositions.append({'block_id':block['id'],'status':status})
    def quote_anchor(quote):
        matches=[(b,b['text'].find(quote)) for b in blocks if quote in b['text']]
        if not matches:raise ValueError(f'Unmatched selected quote in {sid}: {quote}')
        b,start=matches[0]
        return {'block_id':b['id'],'span':[start,start+len(quote)],'quote':quote,
          'text_sha256':hashlib.sha256(quote.encode()).hexdigest(),'source_sha256':source['active_sha256'],
          'logical_sha256':source['logical']['sha256']}
    models=[];edges=[]
    for index,m in enumerate(spec['models']):
        validate_model_bindings(m)
        model={**m,'id':sid+f':model:{index}','source_anchors':[quote_anchor(m['quote'])],
          'input_interpretation':'same_agent_first_reading','independent_review':'pending',
          'numeric_scope':'displayed_nominal_inputs_treated_as_exact_inside_conditional_model',
          'model_proof_status':'pending'}
        if m.get('extra_quote'):model['source_anchors'].append(quote_anchor(m['extra_quote']))
        k=m['kind'];assumptions=[];outputs={}
        if k=='margin_revision':
            dr,dp=Fraction(m['revenue_pct']),Fraction(m['profit_pct']);factor=(100+dp)/(100+dr)
            outputs={'margin_factor':fraction(factor),'relative_margin_change_pct':fraction(100*(factor-1)),
              'direction_for_positive_old_margin':'increase' if factor>1 else ('decrease' if factor<1 else 'unchanged')}
            assumptions=['Old and new forecasts refer to the same stated fiscal period, entity and PATMI/revenue definitions.',
              'Revenue baseline is positive; interpreting an increase/decrease in margin also requires positive old PATMI margin.',
              'Relative margin change is not a percentage-point change; the absolute old margin is not supplied.']
            if m.get('approximate'):assumptions.append('Approximate source revision uses its displayed central value; this is not an exact-source assertion or a bound on hidden precision.')
            model['value_roles']={'revenue_pct':'analyst_forecast_revision','profit_pct':'analyst_forecast_revision'}
        elif k=='revenue_revision':
            outputs={'revenue_factor':fraction(1+Fraction(m['delta_pct'])/100)}
            assumptions=['This revision applies to revenue for the selected period; no PATMI revision is inferred from the adjacent number.']
        elif k=='growth_assumption_revision':
            a,b=Fraction(m['old']),Fraction(m['new']);factor=(100+b)/(100+a)
            outputs={'growth_change_pp':fraction(b-a),'forecast_level_factor_if_same_base':fraction(factor),
              'forecast_level_change_pct_if_same_base':fraction(100*(factor-1))}
            assumptions=['Old and new growth assumptions refer to the same future period and metric.',
              'The base-period revenue is held fixed as an additional model assumption; the report does not establish it here.',
              'Management guidance and analyst forecasts retain separate roles.']
        elif k=='target_revision':
            a,b=Fraction(m['old']),Fraction(m['new']);outputs={'target_change_USD_per_share':fraction(b-a),'target_change_pct':fraction(100*(b/a-1))}
            assumptions=['The stated old/new prices are interpreted on a common share and currency basis within the same quoted sentence.',
              'This is a change in analyst target; valuation-horizon roll-forward may also contribute and no realised return is asserted.']
        elif k=='unchanged_target':
            outputs={'target_change_USD_per_share':fraction(0)};assumptions=['Unchanged is read literally; the previous target is implied rather than separately fetched.']
        elif k in {'wacc_change','terminal_growth_change'}:
            a,b=Fraction(m['old']),Fraction(m['new']);outputs={'change_percentage_points':fraction(b-a),'change_basis_points':fraction(100*(b-a))}
            assumptions=['The inputs are rates expressed in percent; one percentage point equals 100 basis points.']
        elif k=='valuation_discount':
            a,b,shown=Fraction(m['current']),Fraction(m['reference']),Fraction(m['reported']);actual=100*(1-a/b)
            def half(raw):return Fraction(1,2*10**(len(raw.split('.')[1]) if '.' in raw else 0))
            outputs={'nominal_discount_pct':fraction(actual),'nominal_matches_reported_rounding':abs(actual-shown)<=half(m['reported'])}
            # A constructed compatibility witness is not the broker's unrounded
            # value. Only emit one when it satisfies the frozen display bands.
            witness=(1-shown/100)*b
            if abs(witness-a)<=half(m['current']):outputs['constructed_rounding_witness']={'current':fraction(witness),'reference':fraction(b),'discount_pct':fraction(shown)}
            model['display_half_units']={key:fraction(half(m[key])) for key in ['current','reference','reported']}
            assumptions=['Discount is defined as 100*(1-current_PE/reference_PE).',
              'Forward period, earnings basis and peer/index comparability remain unreviewed.',
              'Point-value comparison and rounding-compatibility witness are different checks.']
        else:raise ValueError('Unsupported authored model kind '+k)
        model['assumptions']=assumptions;model['outputs']=outputs;models.append(model)
        for anchor in model['source_anchors']:
            edges.append({'kind':'reports_selected_input','from':anchor['block_id'],'to':model['id'],
              'basis':'same_agent_source_reading','semantic_certification':False})
    # Preserve sidebar/prose divergences without choosing an unrecorded fix.
    findings=[]
    sidebar=next((b for b in blocks if b['text'].startswith('PSR Recommendation:')),None)
    targets=[m for m in models if m['kind']=='target_revision']
    if sidebar and targets:
        found=re.search(r'Target Price:\s*(?:USD|US\$|US|S\$)?\s*([\d,.]+)',sidebar['text'])
        if found:
            sidebar_value=Fraction(found.group(1).replace(',',''));body_value=Fraction(targets[0]['new'])
            if sidebar_value!=body_value:
                findings.append({'id':sid+':finding:sidebar_prose_target','kind':'same_snapshot_numeric_divergence',
                  'sidebar_anchor':quote_anchor(found.group()),'body_anchor':targets[0]['source_anchors'][0],
                  'sidebar_value':str(sidebar_value),'body_value':str(body_value),'body_to_sidebar_ratio':str(body_value/sidebar_value),
                  'status':'share_basis_or_page_version_review_required','report_error_proven':False,
                  'note':'A web sidebar may have a different update time or split basis. No historical website state or common share basis is established.'})
    result={'schema_version':'0.3','source_id':sid,'source_sha256':source['active_sha256'],'logical_sha256':source['logical']['sha256'],
      'published_candidate':logical['metadata']['published_candidate'],'title_candidate':logical['metadata']['title_candidate'],
      'document_scope':'complete_acquired_public_text_blocks_plus_unreviewed_image_objects_not_full_protected_PDF',
      'first_reader_note':spec['note'],'risk_and_scope_notes':spec['risks'],'passages':passages,'clause_candidates':clauses,
      'models':models,'edges':edges,'block_dispositions':dispositions,'findings':findings,
      'image_assets_pending_review':logical['image_assets'],'independent_review':'pending','full_report_formalization_complete':False}
    if return_document:return result
    payload=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode();sha=hashlib.sha256(payload).hexdigest();rel=f'interpretations/{sid}/{sha}.json'
    idx={'source_id':sid,'file':rel,'sha256':sha,'passages':len(passages),'clause_candidates':len(clauses),'models':len(models),
      'block_dispositions':len(dispositions),'images_pending':len(logical['image_assets']),'independent_review':'pending','full_report_complete':False}
    ip=store.root/'interpretations'/sid/'index.json'
    if check:
        if (store.root/rel).read_bytes()!=payload or json.loads(ip.read_text())!=idx:raise ValueError('Frozen reading differs from exact source/spec reconstruction')
    else:
        write_json(store.root/rel,result);write_json(ip,idx)
        source['split']='development';source['exposure']='used_for_first_reading_and_shared_revision_model';store.save()
    return idx


def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    store=Store()
    try:
        records=[read_source(store,s,check=args.check) for s in SPECS]
        result={'specification_sha256':hashlib.sha256((PROJECT/'research_pipeline/phillip_specs.py').read_bytes()).hexdigest(),
          'records':records,'scope':'16 public company-research snapshots; same-agent first reading, protected PDFs/images not fully reviewed',
          'independent_review':'pending','heldout_evaluation':False}
        if args.check:
            if json.loads((store.root/'phillip_reading_index.json').read_text())!=result:raise ValueError('Batch index mismatch')
        else:write_json(store.root/'phillip_reading_index.json',result)
        print(json.dumps({'sources':len(records),**{k:sum(r[k] for r in records) for k in ['passages','clause_candidates','models','block_dispositions','images_pending']}},ensure_ascii=False))
    finally:store.close()

if __name__=='__main__':main()
