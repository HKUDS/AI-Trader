"""Bind every frozen DBS26 calculation to an exact Lean proposition.

Checks the emitted bytes, not just theorem-name strings. Neither interpretation
nor the assumption that the source uses this formula is certified by arithmetic.
"""
import argparse
import hashlib
import json
import re
from fractions import Fraction
from .store import Store, PROJECT, write_json


def rational(value):
    f=Fraction(value['numerator'],value['denominator'])
    return f'({f.numerator} / {f.denominator} : ℚ)'


def generate(store, check=False):
    index=json.loads((store.root/'interpretations/DBS26/index.json').read_text())
    path=store.root/index['file'];payload=path.read_bytes()
    if hashlib.sha256(payload).hexdigest()!=index['sha256']:raise ValueError('Interpretation hash mismatch')
    d=json.loads(payload);source=store.registry['sources']['DBS26']
    if source['active_sha256']!=d['source_sha256'] or source['logical']['sha256']!=d['logical_sha256']:raise ValueError('Interpretation is stale')
    cells={c['id']:c for c in d['cells']};lines=['module','public import ResearchCore.Finance','',
      '@[expose] public section','set_option autoImplicit false','namespace ReportModels.DBS26',
      'open ResearchCore.Finance',f'-- Interpretation SHA256: {index["sha256"]}',
      f'-- Source SHA256: {d["source_sha256"]}',
      '-- Conditional checks of displayed cells, not source truth or future outcomes.']
    records=[]
    def ident(value):return re.sub('[^a-zA-Z0-9_]','_',value)
    def literal(value):return json.dumps(value,ensure_ascii=False)
    for cell in d['cells']:
        if cell['unit']!='USD_million':continue
        name=ident(cell['id']);role='forecast' if cell['epistemic_role']=='forecast' else 'sourceReportedHistorical'
        context=f'⟨"NVIDIA", {literal(cell["metric"])}, "source_label_only_definition_unresolved", {literal(cell["period"]["raw_column"]+"; FY Apr unresolved")}, .usd, .million⟩'
        lines += [f'def {name}_context : Context := {context}',
          f'def {name} : Quantity {name}_context .{role} := ⟨{rational(cell["value"])}, {literal(cell["source_anchor"]["value_block"])}⟩','']
    for calc in d['calculations']:
        first,last=[cells[c] for c in calc['input_cells']];shown=cells[calc['reported_cell']]
        fn='growthPercent' if calc['rule']=='growth_percent' else 'ratioPercent'
        rule='growth' if fn=='growthPercent' else 'share'
        name=ident(calc['id'])
        a,b,c,t=rational(first['value']),rational(last['value']),rational(shown['value']),rational(calc['tolerance'])
        within=f'Within ({fn} {a} {b}) {c} {t}'
        target=within if calc['comparison'].startswith('compatible') else '¬ '+within
        # One equality binds the executable function; a second theorem binds
        # the observed agreement/mismatch to the exact intended predicate.
        typed='evaluateGrowthTyped' if rule=='growth' else 'evaluateShareTyped'
        compatible='SameSeries' if rule=='growth' else 'SameRatioContext'
        first_name,last_name=ident(first['id']),ident(last['id'])
        defs=f'{first_name}, {last_name}, {first_name}_context, {last_name}_context'
        eq=f'{typed} {first_name} {last_name} (by decide) = some {rational(calc["expected"])}'
        lines += [f'-- {calc["id"]}; assumptions remain in immutable interpretation JSON.',
          f'theorem {name}_exec : {eq} := by',
          f'  norm_num [{typed}, evaluateRatio, growthPercent, ratioPercent, {defs}]',
          f'theorem {name} : {target} := by',
          '  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]','']
        records.append({'claim_id':calc['id'],'theorem':'ReportModels.DBS26.'+name,
          'execution_theorem':'ReportModels.DBS26.'+name+'_exec','target':target,'execution_target':eq,
          'input_cells':calc['input_cells'],'reported_cell':calc['reported_cell'],'comparison':calc['comparison']})
    lines.append('end ReportModels.DBS26');code='\n'.join(lines)+'\n'
    output=PROJECT/'ReportModels/DBS26.lean';root=PROJECT/'ReportModels.lean';root_text='module\npublic import ReportModels.DBS26\n'
    manifest={'interpretation_sha256':index['sha256'],'source_sha256':d['source_sha256'],
      'logical_sha256':d['logical_sha256'],'file':str(output.relative_to(PROJECT)),
      'code_sha256':hashlib.sha256(code.encode()).hexdigest(),'records':records,
      'basis':'formal_proof_of_conditional_table_arithmetic','independent_semantic_review':'pending'}
    if check:
        if output.read_text()!=code or root.read_text()!=root_text:raise ValueError('Generated finance code differs from frozen targets')
        if json.loads((store.root/'finance_manifest.json').read_text())!=manifest:raise ValueError('Finance manifest differs from frozen targets')
    else:
        output.parent.mkdir(exist_ok=True);output.write_text(code);root.write_text(root_text)
        write_json(store.root/'finance_manifest.json',manifest)
    return manifest


def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args();s=Store()
    try:print(json.dumps({'calculations':len(generate(s,args.check)['records']),'checked':args.check}))
    finally:s.close()

if __name__=='__main__':main()
