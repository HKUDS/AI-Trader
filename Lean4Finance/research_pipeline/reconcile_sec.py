"""As-of-date companyfacts comparison; never infer fiscal period from `fy`.

This is an external reported-data comparison, not a finding that a report is
wrong. Calendar/metric mappings below are explicit unresolved hypotheses.
"""
from collections import Counter
from fractions import Fraction
import hashlib
import json
from .store import Store, write_json, now

PERIODS={2024:('2023-01-30','2024-01-28'),2025:('2024-01-29','2025-01-26'),2026:('2025-01-27','2026-01-25')}
TAG_MAP={'revenue':'Revenues','gross_profit':'GrossProfit','net_profit':'NetIncomeLoss',
         'capital_expenditure':'PaymentsToAcquireProductiveAssets'}


def select_as_of(data,tag,unit,start,end,as_of,forms=('10-K',)):
    values=data['facts'].get('us-gaap',{}).get(tag,{}).get('units',{}).get(unit,[])
    candidates=[(i,v) for i,v in enumerate(values) if v.get('start')==start and v.get('end')==end
                and v.get('form') in forms and v.get('filed','9999')<=as_of]
    if not candidates:raise ValueError(f'No matching as-of fact: {tag} {start} {end} {as_of}')
    # Preserve conflicting values in the latest eligible filing instead of
    # taking an arbitrary aggregate or matching whatever equals the report.
    latest=max(v['filed'] for _,v in candidates);selected=[(i,v) for i,v in candidates if v['filed']==latest]
    if len({str(v['val']) for _,v in selected})!=1:raise ValueError('Conflicting latest facts')
    i,value=sorted(selected,key=lambda iv:(iv[1]['accn'],iv[0]))[-1]
    unit_pointer=unit.replace('~','~0').replace('/','~1')
    return {'taxonomy':'us-gaap','tag':tag,'unit':unit,'json_pointer':f'/facts/us-gaap/{tag}/units/{unit_pointer}/{i}',
            'record':value,'selection':'exact_start_end_unit_10K_latest_filed_on_or_before_report_date' if forms==('10-K',) else 'exact_start_end_unit_forms_'+','.join(forms)+'_latest_filed_on_or_before_report_date'}


def reconcile(store):
    folder=store.root/'official';metadata=json.loads((folder/'fetch.json').read_text());raw=(folder/'companyfacts.response').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=metadata['sha256']:raise ValueError('SEC snapshot hash mismatch')
    data=json.loads(raw)
    if data['cik']!=1045810 or data['entityName']!='NVIDIA CORP':raise ValueError('Wrong companyfacts entity')
    idx=json.loads((store.root/'interpretations/DBS26/index.json').read_text());payload=(store.root/idx['file']).read_bytes()
    if hashlib.sha256(payload).hexdigest()!=idx['sha256']:raise ValueError('Interpretation hash mismatch')
    interpretation=json.loads(payload);source=store.registry['sources']['DBS26'];as_of=source['published'];results=[]
    for cell in interpretation['cells']:
        year=cell['period']['fiscal_label_year'];metric=cell['metric']
        if year not in PERIODS or metric not in {*TAG_MAP,'free_cash_flow'}:continue
        start,end=PERIODS[year]
        try:
            if metric=='free_cash_flow':
                refs=[select_as_of(data,t,'USD',start,end,as_of) for t in
                      ['NetCashProvidedByUsedInOperatingActivities','PaymentsToAcquireProductiveAssets']]
                reference_value=Fraction(str(refs[0]['record']['val']))-Fraction(str(refs[1]['record']['val']))
                definition='Explicit comparator: operating cash flow minus acquisition of property/equipment/intangibles; source FCF definition remains unresolved.'
            else:
                refs=[select_as_of(data,TAG_MAP[metric],'USD',start,end,as_of)]
                reference_value=Fraction(str(refs[0]['record']['val']))
                definition='Candidate mapping of printed row label to listed GAAP tag; not approved as an equivalent accounting definition.'
            shown=Fraction(cell['value']['numerator'],cell['value']['denominator']);reference=reference_value/1000000;delta=shown-reference
            results.append({'cell_id':cell['id'],'source_anchor':cell['source_anchor'],'report_date':as_of,
                'source_role':cell['epistemic_role'],'period_hypothesis':{'fiscal_label':year,'start':start,'end':end,
                'source_header':'FY Apr','alignment':'unresolved'},'definition_hypothesis':definition,
                'report_value_USD_million':str(shown),'reference_value_USD_million':str(reference),
                'delta_USD_million':str(delta),'numeric_comparison':'equal_nominal_values' if delta==0 else 'different_nominal_values',
                'official_records':refs,'semantic_comparison':'not_adjudicated_period_and_basis_unresolved',
                'finding_basis':'official_filing_data_plus_program_check','report_error_proven':False})
        except ValueError as e:results.append({'cell_id':cell['id'],'status':'unavailable_or_ambiguous','error':str(e)})
    result={'compared_at':now(),'source_id':'DBS26','interpretation_sha256':idx['sha256'],
       'official_snapshot':{'url':metadata['url'],'sha256':metadata['sha256'],'bytes':metadata['bytes'],'cik':data['cik']},
       'as_of_date':as_of,'selection_does_not_use_fy_field':True,'comparison_scope':'conditional_period_and_metric_mapping',
       'results':results,'counts':dict(Counter(v.get('numeric_comparison',v.get('status')) for v in results)),
       'semantic_matches_certified':0,'independent_semantic_review':'pending','heldout_evaluation':False}
    write_json(folder/'dbs26_comparison.json',result)
    rows=['# DBS26 与 SEC 披露的条件性对照','',
      '这是实际执行的独立原始披露对照。只选报告发布日之前已披露的 10-K，并按起止日、单位和 accession 留档。',
      '源表的 `FY Apr` 与英伟达截至 1 月的财年尚未对齐；利润/现金流定义也未完成核实。因此下表只表示所列映射假设下的数字相同或不同，不表示已证明研报错误。','',
      '| 研报数据单元 | 研报值（百万美元） | SEC值/明确计算值 | 差额 |',
      '| --- | ---: | ---: | ---: |']
    for r in results:
        if 'numeric_comparison' in r:rows.append(f'| {r["cell_id"]} | {r["report_value_USD_million"]} | {r["reference_value_USD_million"]} | {r["delta_USD_million"]} |')
    rows += ['',f'快照 SHA256：`{metadata["sha256"]}`。完整 XBRL 路径、披露日、期间与 accession 见 [JSON](dbs26_comparison.json)。',
       '', '同一公司提交的 IR/SEC 副本不应计为两份独立经济证据；这里的独立性是相对于券商研报的原始披露来源。']
    (folder/'DBS26_COMPARISON.md').write_text('\n'.join(rows)+'\n')
    print(json.dumps({'comparisons':len(results),'counts':result['counts'],'semantic_matches_certified':0},ensure_ascii=False))
    return result


def main():
    store=Store()
    try:reconcile(store)
    finally:store.close()

if __name__=='__main__':main()
