"""Integrity checks for first-reading objects; no semantic truth certification."""
import hashlib
import json
from collections import Counter
from .store import Store, write_json, now


def validate_objects(d,logical):
    blocks={b['id']:b for b in logical['blocks']}
    dispositions=d['block_dispositions']
    if Counter(r['block_id'] for r in dispositions)!=Counter(blocks.keys()):raise ValueError('Disposition coverage is not exactly once per logical block')
    nodes={};nodes.update(blocks)
    for collection in ['cells','passages','assertions','calculations','open_models']:
        for item in d[collection]:
            if item['id'] in nodes:raise ValueError('Duplicate graph node ID')
            nodes[item['id']]=item
    for cell in d['cells']:
        a=cell['source_anchor'];value=blocks[a['value_block']]
        if value['text']!=cell['raw_value']:raise ValueError('Cell value no longer matches source block')
        if blocks[a['column_header_block']]['text']!=cell['period']['raw_column']:raise ValueError('Column label mismatch')
        if blocks[a['fiscal_header_block']]['text']!=cell['period']['raw_fiscal_header']:raise ValueError('Fiscal label mismatch')
        if a['logical_sha256']!=d['logical_sha256'] or a['source_sha256']!=d['source_sha256']:raise ValueError('Mixed source version')
        blocks[a['row_label_block']]
        if cell['period']['raw_column'].endswith('(F)') and cell['epistemic_role']!='forecast':raise ValueError('Forecast upgraded to history')
    for passage in d['passages']:
        if ' '.join(blocks[b]['text'] for b in passage['block_ids'])!=passage['text']:raise ValueError('Passage text mismatch')
    for assertion in d['assertions']:
        p=nodes[assertion['source_passage']];start,end=assertion['phrase_span']
        if p['text'][start:end]!=assertion['phrase']:raise ValueError('Assertion phrase locator mismatch')
    dependencies={}
    for edge in d['edges']:
        if edge['from'] not in nodes or edge['to'] not in nodes:raise ValueError('Dangling graph endpoint')
        if edge['kind']=='supports_candidate' and (edge.get('is_deductive_entailment') or edge.get('formal_proof')):raise ValueError('Text support upgraded to deductive proof')
        if edge['kind']=='derivation_input':dependencies.setdefault(edge['to'],[]).append(edge['from'])
    visited=set();active=set()
    def walk(node):
        if node in active:raise ValueError('Cyclic derivation dependency')
        if node in visited:return
        active.add(node)
        for parent in dependencies.get(node,[]):walk(parent)
        active.remove(node);visited.add(node)
    for node in dependencies:walk(node)
    for calc in d['calculations']:
        if Counter(dependencies.get(calc['id'],[]))!=Counter(calc['input_cells']):raise ValueError('Decorative graph differs from actual calculation inputs')
    return {'nodes':len(nodes),'edges':len(d['edges']),'blocks_accounted_for':len(dispositions),
            'cells_with_value_row_column_anchors':len(d['cells']),'assertion_phrase_anchors':len(d['assertions']),
            'derivation_graph_acyclic':True,'independent_semantic_review':'pending'}


def validate(store):
    idx=json.loads((store.root/'interpretations/DBS26/index.json').read_text());raw=(store.root/idx['file']).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=idx['sha256']:raise ValueError('Interpretation hash mismatch')
    d=json.loads(raw);source=store.registry['sources']['DBS26'];lpath=store.root/source['logical']['file'];lraw=lpath.read_bytes()
    if hashlib.sha256(lraw).hexdigest()!=d['logical_sha256']:raise ValueError('Logical hash mismatch')
    if source['active_sha256']!=d['source_sha256']:raise ValueError('Stale source snapshot')
    result={'success':True,'checked_at':now(),'interpretation_sha256':idx['sha256'],**validate_objects(d,json.loads(lraw)),
        'basis':'program_check_of_record_integrity','semantic_truth_proven':False}
    write_json(store.root/'verification'/'interpretation_result.json',result);return result


def main():
    s=Store()
    try:print(json.dumps(validate(s),ensure_ascii=False))
    finally:s.close()

if __name__=='__main__':main()
