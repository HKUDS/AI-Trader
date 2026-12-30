"""Frozen cash-flow regression targets and a source-linked multistep rubric."""
from fractions import Fraction
import hashlib
import json
from .store import Store, PROJECT, write_json


def rat(v):
    if isinstance(v,dict):v=Fraction(v['numerator'],v['denominator'])
    q=Fraction(v);return f'({q.numerator} / {q.denominator} : ℚ)'


def validate_reading(store):
    sid='psr-9f3c11be892d';idx=json.loads((store.root/'interpretations'/sid/'index.json').read_text());raw=(store.root/idx['file']).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=idx['sha256']:raise ValueError('Reading hash mismatch')
    d=json.loads(raw);s=store.registry['sources'][sid];lr=(store.root/s['logical']['file']).read_bytes()
    if hashlib.sha256(lr).hexdigest()!=d['logical_sha256'] or s['active_sha256']!=d['source_sha256']:raise ValueError('Stale source reading')
    logical=json.loads(lr);blocks={b['id']:b for b in logical['blocks']}
    ids=[r['block_id'] for r in d['block_dispositions']]
    if len(ids)!=len(set(ids)) or set(ids)!=set(blocks):raise ValueError('Incomplete reading dispositions')
    nodes=dict(blocks)
    for group in ['passages','assertions','chart_series','chart_points','steps']:
        for item in d[group]:
            if item['id'] in nodes:raise ValueError('Duplicate reading node')
            nodes[item['id']]=item
    for p in d['passages']:
        if p['text']!=' '.join(blocks[b]['text'] for b in p['block_ids']):raise ValueError('Passage text drift')
    for a in d['assertions']:
        p=nodes[a['source_passage']];start,end=a['phrase_span']
        if p['text'][start:end]!=a['phrase']:raise ValueError('Assertion span drift')
        for field in ['quantity','threshold']:
            if field in a:
                q=a[field]
                if q['source_literal'] not in a['phrase'] or Fraction(q['source_literal'].rstrip('%'))!=Fraction(q['value']):raise ValueError('Numeric input not bound to source phrase')
    assets={a.get('sha256'):a for a in json.loads((store.root/'public_assets/index.json').read_text())['assets']}
    for point in d['chart_points']:
        a=point['source_anchor'];asset=assets[a['image_sha256']]
        if hashlib.sha256((store.root/asset['file']).read_bytes()).hexdigest()!=a['image_sha256']:raise ValueError('Image hash drift')
        if a['source_sha256']!=d['source_sha256'] or a['logical_sha256']!=d['logical_sha256']:raise ValueError('Mixed chart version')
        if not any(r['source_id']==sid and r['canonical_unit_id']==a['canonical_image_unit'] for r in asset['references']):raise ValueError('Image not attached to report')
        if Fraction(point['raw_label'])!=Fraction(point['value']['numerator'],point['value']['denominator']):raise ValueError('Chart value transcription record inconsistent')
        if a['period_label'].endswith('e') and point['epistemic_role']!='analyst_forecast':raise ValueError('Chart forecast promoted to history')
        box=a['panel_bbox_pixels']
        if not (0<=box[0]<box[2]<=asset['width'] and 0<=box[1]<box[3]<=asset['height']):raise ValueError('Chart panel outside image')
    deps={}
    for e in d['edges']:
        if e['from'] not in nodes or e['to'] not in nodes:raise ValueError('Dangling reading edge')
        if e['kind']=='supports_candidate' and e.get('is_deductive_entailment'):raise ValueError('Empirical support upgraded to proof')
        if e['kind']=='derivation_input':deps.setdefault(e['to'],[]).append(e['from'])
    visited=set();active=set()
    def visit(n):
        if n in active:raise ValueError('Cyclic derivation')
        if n in visited:return
        active.add(n)
        for v in deps.get(n,[]):visit(v)
        active.remove(n);visited.add(n)
    for step in d['steps']:
        if sorted(deps.get(step['id'],[]))!=sorted(step['input_nodes']):raise ValueError('Dependency record mismatch')
        visit(step['id'])
    return idx,d


def generate(store,check=False):
    idx,d=validate_reading(store);protocol_path=PROJECT/'research_v2/engine_protocol.json';protocol=json.loads(protocol_path.read_text())
    protocol_hash=hashlib.sha256(protocol_path.read_bytes()).hexdigest();lines=['module','public import ResearchCore.CashFlow',
      '@[expose] public section','set_option autoImplicit false','namespace ReportModels.EngineCases',
      'open ResearchCore.CashFlow',f'-- Protocol SHA256: {protocol_hash}'];cases=[];evaluations=[]
    for c in protocol['cases']:
        name=c['id'];kind=c['kind'];r=Fraction(c['rate'])
        if kind.startswith('npv'):
            flows=[Fraction(v) for v in c['cashflows']];expected=sum(v/(1+r)**i for i,v in enumerate(flows)) if r>-1 else None
            expr=f'checkedNpv {rat(r)} [{", ".join(rat(v) for v in flows)}]'
        else:
            cash,g=Fraction(c['last_cash']),Fraction(c['growth']);expected=cash*(1+g)/(r-g) if -1<g<r else None
            expr=f'terminalValue {rat(cash)} {rat(g)} {rat(r)}'
        target=expr+' = '+('none' if expected is None else 'some '+rat(expected))
        lines += [f'theorem {name} : {target} := by',
                  '  norm_num [checkedNpv, npv, terminalValue]']
        cases.append({'id':name,'theorem':'ReportModels.EngineCases.'+name,'target':target,'expected_kind':'none' if expected is None else 'rational'})
        evaluations.append((name,expr))
    lines.append('end ReportModels.EngineCases')
    case_code='\n'.join(lines)+'\n'
    points={p['id']:p for p in d['chart_points']};source_lines=['module','public import ResearchCore.CashFlow',
       '@[expose] public section','set_option autoImplicit false','namespace ReportModels.PSR23',
       'open ResearchCore.Finance ResearchCore.CashFlow',f'-- Reading SHA256: {idx["sha256"]}',
       '-- Same-agent chart reading; nominal labels and declared arithmetic-mean interpretation.']
    names=[];defs=[];step_map=[]
    for year in range(2020,2024):
        point=points[f'PSR23:figure2:revenue:FY{year}'];name=f'revenue{year}';defs.extend([name,name+'_context'])
        source_lines += [f'def {name}_context : Context := ⟨"NVIDIA", "revenue", "as-reported chart label", "FY{year}", .usd, .billion⟩',
            f'def {name} : Quantity {name}_context .sourceReportedHistorical := ⟨{rat(point["value"])}, "{point["id"]}"⟩']
    step_lookup={s['id']:s for s in d['steps']}
    for year in [2021,2022,2023]:
        name=f'growth{year}';defs.append(name);step=step_lookup[f'PSR23:step:growth{year}']
        source_lines += [f'def {name} : ℚ := growthPercent revenue{year-1}.value revenue{year}.value',
            f'theorem {name}_typed_execution : evaluateGrowthTyped revenue{year-1} revenue{year} (by decide) = some {name} := by',
            f'  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, {", ".join(defs)}]',
            f'theorem {name}_value : {name} = {rat(step["expected"])} := by',
            f'  norm_num [growthPercent, {", ".join(defs)}]']
        names += ['ReportModels.PSR23.'+name+'_typed_execution','ReportModels.PSR23.'+name+'_value']
        step_map.append({'id':step['id'],'theorem':'ReportModels.PSR23.'+name+'_value','expr':'some '+name})
    assertions={a['id']:a for a in d['assertions']}
    margin=assertions['PSR23:ebitda_margin']['quantity']['value'];reported_mean=assertions['PSR23:mean_growth']['quantity']['value']
    reported_score=assertions['PSR23:rule40_score']['quantity']['value'];threshold=assertions['PSR23:rule40_score']['threshold']['value']
    source_lines += ['def annualGrowth : List ℚ := [growth2021, growth2022, growth2023]',
        'def meanGrowth : ℚ := (meanPercent annualGrowth).getD 0',
        f'def reportedEbitdaMargin : ℚ := {rat(margin)}',
        'def score : ℚ := rubricScore meanGrowth reportedEbitdaMargin']
    defs += ['annualGrowth','meanGrowth','reportedEbitdaMargin','score','meanPercent','rubricScore','growthPercent']
    targets=[('mean_valid','meanPercent annualGrowth = some meanGrowth'),
        ('mean_value',f'meanGrowth = {rat(step_lookup["PSR23:step:mean_growth"]["expected"])}'),
        ('mean_rounding',f'Within meanGrowth {rat(reported_mean)} (1 / 2)'),
        ('score_value',f'score = {rat(step_lookup["PSR23:step:rubric_score"]["expected"])}'),
        ('score_rounding',f'Within score {rat(reported_score)} (1 / 2)'),('threshold',f'{rat(threshold)} < score')]
    for name,target in targets:
        source_lines += [f'theorem {name} : {target} := by',f'  norm_num [Within, abs_of_nonneg, abs_of_nonpos, {", ".join(defs)}]'];names.append('ReportModels.PSR23.'+name)
    source_lines.append('end ReportModels.PSR23');source_code='\n'.join(source_lines)+'\n'
    step_map += [{'id':'PSR23:step:mean_growth','theorem':'ReportModels.PSR23.mean_value','expr':'some meanGrowth'},
      {'id':'PSR23:step:rubric_score','theorem':'ReportModels.PSR23.score_value','expr':'some score'},
      {'id':'PSR23:step:threshold','theorem':'ReportModels.PSR23.threshold','expr':None}]
    eval_lines=['module','import ReportModels.EngineCases','import ReportModels.PSR23',
      'public meta import ResearchCore.Finance','public meta import ResearchCore.CashFlow','public meta import ReportModels.PSR23',
      'open ResearchCore.CashFlow ReportModels.PSR23',
      'def emit (name : String) (value : Option ℚ) : IO Unit :=',
      '  match value with',
      '  | none => IO.println s!"NONE|{name}"',
      '  | some q => IO.println s!"NUM|{name}|{q.num}|{q.den}"']
    for name,expr in evaluations:eval_lines.append(f'#eval emit "{name}" ({expr})')
    for s in step_map:
        if s['expr']:eval_lines.append(f'#eval emit "{s["id"]}" ({s["expr"]})')
    outputs={'ReportModels/EngineCases.lean':case_code,'ReportModels/PSR23.lean':source_code,
       'corpus/nvidia/verification/EngineEval.lean':'\n'.join(eval_lines)+'\n'}
    manifest={'protocol_sha256':protocol_hash,'reading_sha256':idx['sha256'],'source_sha256':d['source_sha256'],
      'cases':cases,'source_theorems':names,'source_steps':step_map,'files':{p:hashlib.sha256(v.encode()).hexdigest() for p,v in outputs.items()},
      'reference_independence':'Third-party numpy-financial code; source meaning remains unreviewed independently.',
      'scope':'Development cash-flow comparisons and PSR23 modified-Rule-of-40 arithmetic chain; no full broker DCF target reproduction.'}
    for rel,code in outputs.items():
        path=PROJECT/rel
        if check:
            if path.read_text()!=code:raise ValueError('Generated engine target mismatch '+rel)
        else:path.parent.mkdir(parents=True,exist_ok=True);path.write_text(code)
    mp=store.root/'engine_manifest.json'
    if check:
        if json.loads(mp.read_text())!=manifest:raise ValueError('Engine manifest mismatch')
    else:write_json(mp,manifest)
    return manifest


def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args();s=Store()
    try:
        m=generate(s,args.check);print(json.dumps({'regression_cases':len(m['cases']),'source_theorems':len(m['source_theorems']),'check':args.check}))
    finally:s.close()

if __name__=='__main__':main()
