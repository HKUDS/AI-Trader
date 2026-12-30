"""Deterministic targets for all authored numeric models in the 16-source batch."""
from collections import Counter
from fractions import Fraction
import hashlib
import json
from .interpret_phillip import read_source, validate_model_bindings
from .phillip_specs import SPECS
from .store import Store, PROJECT, write_json


def rat(v):
    q=Fraction(v['numerator'],v['denominator']) if isinstance(v,dict) else Fraction(v)
    return f'({q.numerator} / {q.denominator} : ℚ)'


def validate_batch(store):
    index=json.loads((store.root/'phillip_reading_index.json').read_text());expected=[read_source(store,s,check=True) for s in SPECS]
    if index['records']!=expected:raise ValueError('Batch does not cover exactly the authored sources')
    if index['specification_sha256']!=hashlib.sha256((PROJECT/'research_pipeline/phillip_specs.py').read_bytes()).hexdigest():raise ValueError('Reading spec version drift')
    docs=[]
    for r in index['records']:
        raw=(store.root/r['file']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=r['sha256']:raise ValueError('Reading content hash mismatch')
        d=json.loads(raw);source=store.registry['sources'][r['source_id']]
        if d['source_sha256']!=source['active_sha256'] or d['logical_sha256']!=source['logical']['sha256']:raise ValueError('Reading not bound to active source version')
        snapshot=store.active_snapshot(r['source_id'])
        if hashlib.sha256((store.root/snapshot['file']).read_bytes()).hexdigest()!=d['source_sha256']:raise ValueError('Raw source file hash mismatch')
        logical=json.loads((store.root/source['logical']['file']).read_text());blocks={b['id']:b for b in logical['blocks']}
        if Counter(b['block_id'] for b in d['block_dispositions'])!=Counter(blocks.keys()):raise ValueError('Block coverage mismatch')
        passages={p['id']:p for p in d['passages']}
        for p in passages.values():
            if p['text']!=' '.join(blocks[b]['text'] for b in p['block_ids']):raise ValueError('Passage source mismatch')
        for c in d['clause_candidates']:
            a,b=c['span']
            if passages[c['passage_id']]['text'][a:b]!=c['text'] or c['truth_status']!='not_asserted':raise ValueError('Clause span/truth status mismatch')
        for m in d['models']:
            validate_model_bindings(m)
            for a in m['source_anchors']:
                start,end=a['span']
                if blocks[a['block_id']]['text'][start:end]!=a['quote']:raise ValueError('Selected quote span mismatch')
        docs.append((r,d))
    return index,docs


def generate(store,check=False):
    index,docs=validate_batch(store);lines=['module','public import ResearchCore.Revisions','@[expose] public section',
      'set_option autoImplicit false','namespace ReportModels.PhillipRevisions','open ResearchCore.Finance ResearchCore.Revisions']
    records=[];evals=[]
    unfold='multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos'
    for r,d in docs:
        for model in d['models']:
            m=model;k=m['kind'];name='C'+hashlib.sha256(m['id'].encode()).hexdigest()[:14];goals=[];primary=None;output_key=None
            lines += [f'-- {m["id"]}; reading SHA256 {r["sha256"]}',f'-- Assumptions and quote bindings are retained in the immutable reading JSON.']
            def add(suffix,target,proof=None):
                theorem=name+'_'+suffix;lines.extend([f'theorem {theorem} : {target} := by',proof or f'  norm_num [{unfold}]']);goals.append({'name':'ReportModels.PhillipRevisions.'+theorem,'target':target})
            if k=='margin_revision':
                a,b=rat(m['revenue_pct']),rat(m['profit_pct']);factor=rat(m['outputs']['margin_factor']);change=rat(m['outputs']['relative_margin_change_pct'])
                period=json.dumps(m['period']);c=name+'_revenue_context';p=name+'_profit_context'
                lines += [f'def {c} : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", {period}, .usd, .one⟩',
                  f'def {p} : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", {period}, .usd, .one⟩',
                  f'def {name}_revenue : Revision {c} .forecast := ⟨{a}, "{m["id"]}:revenue_pct"⟩',
                  f'def {name}_profit : Revision {p} .forecast := ⟨{b}, "{m["id"]}:profit_pct"⟩']
                add('typed_factor',f'marginFactorTyped {name}_revenue {name}_profit (by decide) = some {factor}',
                  f'  norm_num [marginFactorTyped, {name}_revenue, {name}_profit, {c}, {p}, {unfold}]')
                add('change',f'factorChangePercent (relativeFactor {a} {b}) = {change}')
                f=Fraction(m['outputs']['margin_factor']['numerator'],m['outputs']['margin_factor']['denominator'])
                direction=m['outputs']['direction_for_positive_old_margin']
                theorem=name+'_direction'
                target=f'oldMargin < oldMargin * relativeFactor {a} {b}' if f>1 else (f'oldMargin * relativeFactor {a} {b} < oldMargin' if f<1 else f'oldMargin * relativeFactor {a} {b} = oldMargin')
                lines.append(f'theorem {theorem} (oldMargin : ℚ) (hm : 0 < oldMargin) : {target} := by')
                if f==1:lines.append(f'  norm_num [{unfold}]')
                else:
                    rule='positive_margin_increases' if f>1 else 'positive_margin_decreases'
                    lines.append(f'  exact {rule} oldMargin (relativeFactor {a} {b}) hm (by norm_num [{unfold}])')
                goals.append({'name':'ReportModels.PhillipRevisions.'+theorem,'target':'forall oldMargin>0, '+target})
                primary=f'some (factorChangePercent (relativeFactor {a} {b}))';output_key='relative_margin_change_pct'
            elif k=='revenue_revision':
                primary=f'some (multiplier {rat(m["delta_pct"])})';output_key='revenue_factor';add('factor',f'multiplier {rat(m["delta_pct"])} = {rat(m["outputs"][output_key])}')
            elif k=='target_revision':
                a,b=rat(m['old']),rat(m['new']);primary=f'targetChangePercent {a} {b}';output_key='target_change_pct'
                add('difference',f'{b} - {a} = {rat(m["outputs"]["target_change_USD_per_share"])}');add('relative',f'{primary} = some {rat(m["outputs"][output_key])}')
            elif k=='unchanged_target':
                a=rat(m['value']);primary=f'some ({a}-{a})';output_key='target_change_USD_per_share';add('unchanged',f'{a} - {a} = 0')
            elif k in {'wacc_change','terminal_growth_change'}:
                a,b=rat(m['old']),rat(m['new']);primary=f'some (percentagePointChange {a} {b})';output_key='change_percentage_points'
                add('pp',f'percentagePointChange {a} {b} = {rat(m["outputs"][output_key])}');add('bps',f'basisPointChange {a} {b} = {rat(m["outputs"]["change_basis_points"])}')
            elif k=='growth_assumption_revision':
                a,b=rat(m['old']),rat(m['new']);primary=f'some (factorChangePercent (relativeFactor {a} {b}))';output_key='forecast_level_change_pct_if_same_base'
                add('growth_pp',f'percentagePointChange {a} {b} = {rat(m["outputs"]["growth_change_pp"])}')
                add('fixed_base_factor',f'checkedRelativeFactor {a} {b} = some {rat(m["outputs"]["forecast_level_factor_if_same_base"])}')
                add('fixed_base_level_change',f'factorChangePercent (relativeFactor {a} {b}) = {rat(m["outputs"][output_key])}')
            elif k=='valuation_discount':
                a,b,shown=rat(m['current']),rat(m['reference']),rat(m['reported']);primary=f'valuationDiscount {a} {b}';output_key='nominal_discount_pct'
                add('nominal',f'{primary} = some {rat(m["outputs"][output_key])}')
                pred=f'Within (100 * (1 - {a}/{b})) {shown} {rat(m["display_half_units"]["reported"])}'
                add('display_check',pred if m['outputs']['nominal_matches_reported_rounding'] else '¬ '+pred)
                if m['outputs'].get('constructed_rounding_witness'):
                    w=m['outputs']['constructed_rounding_witness'];wa,wb=rat(w['current']),rat(w['reference'])
                    add('rounding_witness',f'Within {wa} {a} {rat(m["display_half_units"]["current"])} ∧ Within {wb} {b} {rat(m["display_half_units"]["reference"])} ∧ valuationDiscount {wa} {wb} = some {shown}')
            if primary is None:raise ValueError('No executable model '+k)
            records.append({'model_id':m['id'],'kind':k,'source_id':d['source_id'],'reading_sha256':r['sha256'],
                'theorems':goals,'execution_expression':primary,'output_key':output_key,'assumptions':m['assumptions']})
            evals.append(f'#eval emit "{m["id"]}" ({primary})')
    lines.append('end ReportModels.PhillipRevisions');code='\n'.join(lines)+'\n'
    ev='\n'.join(['module','import ReportModels.PhillipRevisions','public meta import ResearchCore.Finance',
      'public meta import ResearchCore.Revisions','open ResearchCore.Finance ResearchCore.Revisions',
      'def emit (key : String) (value : Option ℚ) : IO Unit :=',
      '  match value with','  | none => IO.println s!"NONE|{key}"','  | some q => IO.println s!"NUM|{key}|{q.num}|{q.den}"']+evals)+'\n'
    outputs={'ReportModels/PhillipRevisions.lean':code,'corpus/nvidia/verification/PhillipEval.lean':ev}
    manifest={'reading_batch_sha256':hashlib.sha256((store.root/'phillip_reading_index.json').read_bytes()).hexdigest(),
      'source_count':len(docs),'model_count':len(records),'records':records,'files':{f:hashlib.sha256(c.encode()).hexdigest() for f,c in outputs.items()},
      'semantic_review':'same_agent_selected_input_reading_only','complete_goal':False}
    for rel,content in outputs.items():
        path=PROJECT/rel
        if check:
            if path.read_text()!=content:raise ValueError('Generated target mismatch '+rel)
        else:path.write_text(content)
    mp=store.root/'phillip_model_manifest.json'
    if check:
        if json.loads(mp.read_text())!=manifest:raise ValueError('Model manifest mismatch')
    else:write_json(mp,manifest)
    return manifest


def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args();s=Store()
    try:
        m=generate(s,args.check);print(json.dumps({'sources':m['source_count'],'model_instances':m['model_count'],
          'theorem_targets':sum(len(r['theorems']) for r in m['records']),'check':args.check}))
    finally:s.close()

if __name__=='__main__':main()
