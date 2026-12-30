"""Compile source-bound strategy calculations; empirical signals stay opaque."""
from fractions import Fraction
import hashlib
import json
from .interpret_strategy import build_one,TABLES
from .strategy_specs import SPECS
from .freshness import reading_is_current
from .store import Store,PROJECT,write_json

def rat(v):
    q=Fraction(v['numerator'],v['denominator']) if isinstance(v,dict) else Fraction(v)
    return f'({q.numerator} / {q.denominator} : ℚ)'

def load_batch(store):
    index=json.loads((store.root/'strategy_reading_index.json').read_text());rebuilt=[build_one(store,x,True) for x in SPECS]
    if rebuilt!=index['records']:raise ValueError('Strategy batch population drift')
    docs=[]
    for r in rebuilt:
        if not reading_is_current(store,r):raise ValueError('Stale strategy reading')
        docs.append((r,json.loads((store.root/r['file']).read_text())))
    return index,docs

def generate(store,check=False):
    index,docs=load_batch(store);lines=['module','public import ResearchCore.Strategy','@[expose] public section','set_option autoImplicit false',
      'namespace ReportModels.StrategyCases','open ResearchCore.Strategy ResearchCore.Finance'];records=[];evals=[]
    defs='grossPnl, referenceReturn, rewardRisk, growthPercent, ratioPercent, evaluateRatio, compoundPercent, impliedWeight, mixture, Within, abs_of_nonneg, abs_of_nonpos'
    for record,doc in docs:
        for m in doc['numeric_models']:
            k=m['kind'];v={name:rat(x['value']) for name,x in m['inputs'].items()};name='S'+hashlib.sha256(m['id'].encode()).hexdigest()[:14]
            if k=='return':expr=f'referenceReturn .{m["side"]} {v["entry"]} {v["exit"]}'
            elif k=='reward_risk':expr=f'rewardRisk .{m["side"]} {v["entry"]} {v["stop"]} {v["target"]}'
            elif k=='growth':expr=f'evaluateRatio .growth {v["previous"]} {v["current"]}'
            elif k=='share':expr=f'evaluateRatio .share {v["denominator"]} {v["numerator"]}'
            elif k=='multiple':expr=f'some ({v["numerator"]}/{v["denominator"]})'
            elif k=='difference':expr=f'some ({v["first"]}-{v["second"]})'
            elif k=='component_effect':expr=f'some (100*({v["new_component"]}-{v["old_component"]})/{v["total"]})'
            elif k=='compound':expr=f'some (compoundPercent {v["first"]} {v["second"]})'
            elif k=='implied_weight':expr=f'impliedWeight {v["total"]} {v["component"]} {v["remainder"]}'
            else:raise ValueError('Unsupported strategy expression '+k)
            goals=[];lines.append(f'-- {m["id"]}; reading SHA256 {record["sha256"]}')
            def goal(suffix,predicate):
                theorem=name+'_'+suffix;lines.extend([f'theorem {theorem} : {predicate} := by',f'  norm_num [{defs}]'])
                goals.append({'theorem':'ReportModels.StrategyCases.'+theorem,'predicate':predicate})
            goal('value',expr+' = some '+rat(m['value']))
            if m.get('reported_value'):
                predicate=f'Within {rat(m["value"])} {rat(m["reported_value"]["value"])} {rat(m["rounding_half_unit"])}'
                goal('display',predicate if m['nominal_display_match'] else '¬ '+predicate)
            if k=='implied_weight':
                w=rat(m['value']);goal('weight_range',f'0 ≤ {w} ∧ {w} ≤ 1')
                goal('mixture_consistency',f'mixture {w} {v["component"]} {v["remainder"]} = {v["total"]}')
                goal('contribution_drag',f'{w} * {v["component"]} < -5')
            records.append({'model_id':m['id'],'kind':k,'source_id':doc['source_id'],'reading_sha256':record['sha256'],'expression':expr,'goals':goals})
            evals.append(f'#eval emit "{m["id"]}" ({expr})')
    lines.append('end ReportModels.StrategyCases')
    ev=['module','import ReportModels.StrategyCases','public meta import ResearchCore.Strategy','public meta import ResearchCore.Finance',
      'open ResearchCore.Strategy ResearchCore.Finance','def emit (name : String) (value : Option ℚ) : IO Unit :=',
      '  match value with','  | none => IO.println s!"NONE|{name}"','  | some q => IO.println s!"NUM|{name}|{q.num}|{q.den}"']+evals
    files={'ReportModels/StrategyCases.lean':'\n'.join(lines)+'\n','corpus/nvidia/verification/StrategyEval.lean':'\n'.join(ev)+'\n'}
    manifest={'reading_index_sha256':hashlib.sha256((store.root/'strategy_reading_index.json').read_bytes()).hexdigest(),
      'records':records,'source_count':len(docs),'model_count':len(records),'files':{f:hashlib.sha256(s.encode()).hexdigest() for f,s in files.items()},
      'scope':'Conditional reference-price/ratio/portfolio equations only; no execution guarantee or technical-pattern efficacy proof.'}
    for f,content in files.items():
        p=PROJECT/f
        if check:
            if p.read_text()!=content:raise ValueError('Generated strategy code mismatch')
        else:p.write_text(content)
    p=store.root/'strategy_model_manifest.json'
    if check:
        if json.loads(p.read_text())!=manifest:raise ValueError('Strategy target manifest mismatch')
    else:write_json(p,manifest)
    return manifest

def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();s=Store()
    try:
        m=generate(s,a.check);print({'sources':m['source_count'],'models':m['model_count'],'theorem_targets':sum(len(r['goals']) for r in m['records']),'check':a.check})
    finally:s.close()

if __name__=='__main__':main()
