"""Adapt current immutable readings without turning citation/support into deduction."""
from collections import Counter
import hashlib,heapq,json
from .store import Store,PROJECT,write_json
from .freshness import reading_is_current

COLLECTIONS={'regions':'locator','passages':'locator','assertions':'reportedClaim','claims':'reportedClaim','cells':'reportedData',
 'calculations':'calculation','computations':'calculation','models':'calculation','numeric_models':'calculation','chart_points':'reportedData',
 'chart_series':'locator','steps':'calculation','open_models':'openModel','scenarios':'assumption','clause_candidates':'reportedClaim'}
EDGE_MAP={'reports':'reports','locates':'locates','cites':'cites','supports_candidate':'supportsCandidate','qualifies_candidate':'qualifiesCandidate',
 'assumes':'assumes','calculation_input':'derives','derivation_input':'derives','compares_with':'compares','reading_continuation':'continuation',
 'reports_selected_input':'reports','other_recorded':'otherRecorded'}

def build_graph(s,index):
    if not reading_is_current(s,index):raise ValueError('Stale source interpretation')
    d=json.loads((s.root/index['file']).read_text());sid=d['source_id'];source=s.registry['sources'][sid]
    extensions=[]
    extension_dir=s.root/'interpretation_extensions'
    if extension_dir.exists():
        for path in sorted(extension_dir.glob('*.json')):
            ext=json.loads(path.read_text())
            if ext.get('source_id')!=sid:continue
            if path.name=='investment_chain.json' and ext.get('kind')=='investment_chain_extension':
                from .generate_investment_chain import generate as investment
                _,rebuilt=investment(s,True)
            elif ext.get('kind')=='company_revision' and path.name=='revision_'+ext['slug']+'.json':
                from .generate_company_revisions import generate_one
                _,rebuilt=generate_one(s,ext['slug'],True)
            elif ext.get('kind')=='thesis_extension' and path.name=='thesis_'+ext['slug']+'.json':
                from .generate_thesis import build_one
                rebuilt=build_one(s,ext['slug'],True)[1]
            else:
                raise ValueError('Unknown company reading extension')
            if rebuilt!=ext or ext['reading_sha256']!=index['sha256']:raise ValueError('Stale investment extension')
            for dependency,h in ext['input_dependencies'].items():
                if hashlib.sha256((s.root/dependency).read_bytes()).hexdigest()!=h:raise ValueError('Stale investment dependency')
            for collection in [*COLLECTIONS,'edges']:
                if collection in ext:d.setdefault(collection,[]).extend(ext[collection])
            extensions.append({'file':str(path.relative_to(s.root)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'scope':ext['scope']})
    logical=json.loads((s.root/source['logical']['file']).read_text());nodes={};edge_map={};gaps=[]
    canonical=source['canonical']
    if hashlib.sha256((s.root/canonical['file']).read_bytes()).hexdigest()!=canonical['canonical_sha256'] or logical['canonical_sha256']!=canonical['canonical_sha256']:raise ValueError('Canonical/logical provenance drift')
    lineage=source.get('evidence_lineage')
    if lineage:
        raw=(s.root/lineage['comparison_file']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=lineage['comparison_sha256']:raise ValueError('Source-family comparison drift')
        family=json.loads(raw)
        for peer,h in family['source_hashes'].items():
            if s.registry['sources'][peer]['active_sha256']!=h:raise ValueError('Source-family snapshot drift')
        for path,h in family['input_dependencies'].items():
            if hashlib.sha256((s.root/path).read_bytes()).hexdigest()!=h:raise ValueError('Source-family reading drift')
    def add_node(key,kind,origin,**metadata):
        if key in nodes:
            if nodes[key]['kind']!=kind:raise ValueError('Conflicting node kinds '+key)
            return
        nodes[key]={'id':key,'kind':kind,'origin':origin,'independent_semantic_review':'pending',**metadata}
    def add_edge(a,b,kind,origin):
        if a not in nodes or b not in nodes:raise ValueError('Unknown edge endpoint '+str((a,b,origin)))
        key=(a,b,kind)
        if key not in edge_map:edge_map[key]={'from':a,'to':b,'kind':kind,'origins':[]}
        if origin not in edge_map[key]['origins']:edge_map[key]['origins'].append(origin)
    for block in logical['blocks']:add_node(block['id'],'locator','logical.blocks',page=block['source_anchor'].get('page'))
    records=[]
    for collection,kind in COLLECTIONS.items():
        for i,obj in enumerate(d.get(collection,[])):
            if not isinstance(obj,dict) or 'id' not in obj:continue
            add_node(obj['id'],kind,collection,source_role=obj.get('role',obj.get('epistemic_role')),first_reader_status=obj.get('truth_status','not_certified'))
            records.append((collection,i,obj))
    for i,e in enumerate(d.get('edges',[])):
        if e['kind'] not in EDGE_MAP:raise ValueError('Unmapped relation '+e['kind'])
        subtype=':'+e['recorded_relation_kind'] if e.get('recorded_relation_kind') else ''
        add_edge(e['from'],e['to'],EDGE_MAP[e['kind']],f'original.edges[{i}]:{e["kind"]}'+subtype)
    # Reading regions can span parts of several geometric blocks. Bind exact
    # source identifiers, never approximate text matches or nearest rectangles.
    native_lookup={};ocr_lookup={};ocr_hashes={}
    for block in logical['blocks']:
        a=block['source_anchor'];page=a.get('page')
        for token in a.get('token_indices',[]):native_lookup.setdefault((page,token),set()).add(block['id'])
        if 'ocr_line' in a:ocr_lookup.setdefault((page,a['ocr_sha256'],a['ocr_line']),set()).add(block['id'])
    if d.get('ocr_manifest'):
        meta=d['ocr_manifest'];raw=(s.root/meta['file']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=meta['sha256']:raise ValueError('OCR manifest drift')
        ocr_hashes={p['page']:p['sha256'] for p in json.loads(raw)['pages']}
    for i,r in enumerate(d.get('regions',[])):
        matches=set()
        if r.get('visual_source'):
            gaps.append({'node':r['id'],'kind':'raster_region_without_native_text_alignment','source':r['visual_source'],'bbox':r['bbox'],'review':'visual transcription/location needs independent review'})
        if 'ocr_line_indices' in r:
            for line in r['ocr_line_indices']:
                found=ocr_lookup.get((r['page'],ocr_hashes.get(r['page']),line),set())
                if not found:raise ValueError('OCR region line lacks an exact logical-block binding')
                matches.update(found)
            basis='OCR_page_hash_and_line_index'
        else:
            for token in r.get('token_indices',[]):
                found=native_lookup.get((r['page'],token),set())
                if not found:raise ValueError('Native region word lacks an exact page/token binding')
                matches.update(found)
            basis='native_page_and_token_overlap_not_full_block_membership'
        for key in sorted(matches):add_edge(key,r['id'],'locates',f'regions[{i}].{basis}')
    for collection,i,obj in records:
        oid=obj['id'];origin=f'{collection}[{i}]'
        for key in obj.get('block_ids',[]):add_edge(key,oid,'locates',origin+'.block_ids')
        for field in ['passage_id','source_passage']:
            if obj.get(field):add_edge(obj[field],oid,'reports',origin+'.'+field)
        for field in ['input_ids','input_cells','input_nodes']:
            for key in obj.get(field,[]):add_edge(key,oid,'derives',origin+'.'+field)
        if nodes[oid]['kind']=='calculation':
            inputs=obj.get('inputs')
            if isinstance(inputs,dict):
                for name,value in inputs.items():
                    if not isinstance(value,dict) or 'value' not in value:continue
                    key=oid+':bound_input:'+name;add_node(key,'reportedData',origin+'.inputs.'+name,source_role=value.get('role','source_input_interpretation'))
                    add_edge(key,oid,'derives',origin+'.inputs.'+name)
                    a=value.get('source_anchor',value.get('anchor',{}));loc=a.get('block_id',a.get('region_id',a.get('value_block')))
                    if loc:add_edge(loc,key,'locates',origin+'.inputs.'+name+'.anchor')
                    else:gaps.append({'node':key,'kind':'non_block_input_locator_requires_separate_asset_review','source_anchor':a})
            # Phillip's frozen revision grammar exposes named scalar roles.
            for name,role in obj.get('value_roles',{}).items():
                if name not in obj:raise ValueError('Declared scalar role without value')
                key=oid+':bound_input:'+name;add_node(key,'reportedData',origin+'.'+name,source_role=role)
                add_edge(key,oid,'derives',origin+'.value_roles.'+name)
                anchors=obj.get('source_anchors',[])
                if not anchors:gaps.append({'node':key,'kind':'scalar_quote_anchor_missing'})
                for a in anchors:
                    if a.get('block_id'):add_edge(a['block_id'],key,'locates',origin+'.source_anchors')
            for j,assumption in enumerate(obj.get('assumptions',[])):
                key=oid+f':declared_assumption:{j}';add_node(key,'assumption',origin+'.assumptions',text=assumption)
                add_edge(key,oid,'assumes',origin+'.declared_assumptions_not_Lean_extracted')
    edges=list(edge_map.values());parents={k:set() for k in nodes};children={k:set() for k in nodes}
    for e in edges:
        if e['kind']=='derives':
            if nodes[e['to']]['kind']!='calculation':raise ValueError('Derivation would promote a reported fact')
            parents[e['to']].add(e['from']);children[e['from']].add(e['to'])
    # Compact computational nodes near the start: kernel Array access follows
    # its list representation, so unrelated page locators need not precede
    # every source input used by a calculation.
    active={e[k] for e in edges if e['kind']=='derives' for k in ['from','to']}
    priority=lambda key:(0 if key in active else 1,key)
    remaining={k:len(v) for k,v in parents.items()};queue=[priority(k) for k,v in remaining.items() if not v];heapq.heapify(queue);order=[]
    while queue:
        _,node=heapq.heappop(queue);order.append(node)
        for child in sorted(children[node]):
            remaining[child]-=1
            if remaining[child]==0:heapq.heappush(queue,priority(child))
    if len(order)!=len(nodes):raise ValueError('Computational dependency cycle; support edges are not part of this test')
    positions={key:i for i,key in enumerate(order)};closures={}
    for key in order:
        found=set()
        for parent in parents[key]:found.add(positions[parent]);found.update(closures[parent])
        closures[key]=found
    raw_edges=[{**e,'source':positions[e['from']],'target':positions[e['to']]} for e in sorted(edges,key=lambda e:(positions[e['from']],positions[e['to']],e['kind']))]
    blockids={b['id'] for b in logical['blocks']};linked={e['from'] for e in edges if e['from'] in blockids}|{e['to'] for e in edges if e['to'] in blockids}
    result={'schema_version':'0.1','source_id':sid,'reading_file':index['file'],'reading_sha256':index['sha256'],'source_sha256':d['source_sha256'],'logical_sha256':d['logical_sha256'],
      'nodes':[nodes[k] for k in order],'edges':raw_edges,'closure_rows':[sorted(closures[k]) for k in order],
      'original_edge_count':len(d.get('edges',[])),'original_edges_accounted':sum(any(f'original.edges[{i}]:' in origin for e in edges for origin in e['origins']) for i in range(len(d.get('edges',[])))),
      'relation_counts':dict(Counter(e['kind'] for e in edges)),'unlinked_logical_blocks':sorted(blockids-linked),
      'binding_gaps':gaps,'extensions':extensions,'mirror_of':d.get('mirror_of'),
      'independent_evidence_source':False if d.get('mirror_of') or source.get('evidence_lineage') else None,
      'evidence_independence_status':'not_independent_of_related_source' if d.get('mirror_of') or source.get('evidence_lineage') else 'not_established',
      'evidence_lineage':source.get('evidence_lineage'),
      'declared_assumptions_are_not_proof_term_dependencies':True,'critical_claim_coverage_review':'pending','independent_semantic_review':'pending','full_report_complete':False,
      'scope':'Checks encoded endpoints, computational order and closure only; all logical blocks retained, unlinked blocks and incomplete bindings visible.'}
    if result['original_edges_accounted']!=result['original_edge_count']:raise ValueError('An original relation disappeared')
    return result

def generate(s,check=False):
    records=[];modules=[];theorems=[];seen=[]
    for ip in sorted((s.root/'interpretations').glob('*/index.json')):
        index=json.loads(ip.read_text());d=build_graph(s,index);seen.append(d['source_id'])
        raw=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode();h=hashlib.sha256(raw).hexdigest();rel=f'argument_graphs/{d["source_id"]}/{h}.json'
        name='A'+hashlib.sha256(d['source_id'].encode()).hexdigest()[:16];ns='ReportModels.Arguments.'+name;path='ReportModels/Arguments/'+name+'.lean'
        depth=max(30000,8*len(d['edges']))
        lines=['module','public import ResearchCore.ArgumentGraph','@[expose] public section','set_option autoImplicit false',f'set_option maxRecDepth {depth}','set_option maxHeartbeats 4000000',f'namespace {ns}','open ResearchCore.ArgumentGraph',f'-- Frozen reading {index["sha256"]}; graph {h}',
          'def nodes : Array NodeKind := #['+','.join('.'+n['kind'] for n in d['nodes'])+']',
          'def edges : List Edge := ['+','.join('⟨'+str(e['source'])+','+str(e['target'])+',.'+e['kind']+'⟩' for e in d['edges'])+']',
          'def closureRows : Array (List Nat) := #['+','.join('['+','.join(map(str,row))+']' for row in d['closure_rows'])+']',
          'theorem edges_checked : checkEdges nodes edges = true := by decide',
          'theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked',
          'theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide',
          'theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked',
          'theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n',
          f'end {ns}'];body='\n'.join(lines)+'\n'
        if check:
            if (s.root/rel).read_bytes()!=raw or (PROJECT/path).read_text()!=body:raise ValueError('Frozen graph reconstruction mismatch')
        else:
            write_json(s.root/rel,d);(PROJECT/path).parent.mkdir(parents=True,exist_ok=True);(PROJECT/path).write_text(body)
        names=[ns+'.'+n for n in ['edges_checked','edges_valid','closure_checked','closure_valid','no_calc_cycle']];theorems+=names;modules.append(ns)
        records.append({'source_id':d['source_id'],'reading_file':index['file'],'reading_sha256':index['sha256'],'graph_file':rel,'graph_sha256':h,'module':ns,'lean_file':path,'lean_sha256':hashlib.sha256(body.encode()).hexdigest(),'nodes':len(d['nodes']),'edges':len(d['edges']),'computational_edges':d['relation_counts'].get('derives',0),'unlinked_blocks':len(d['unlinked_logical_blocks']),'binding_gaps':len(d['binding_gaps']),'mirror_reuse':bool(d['mirror_of'])})
    aggregate='module\n'+'\n'.join('public import '+m for m in modules)+'\n';path=PROJECT/'ReportModels/ArgumentGraphs.lean'
    if check:
        if path.read_text()!=aggregate:raise ValueError('Graph population differs')
    else:path.write_text(aggregate)
    missing=[sid for sid,src in s.registry['sources'].items() if src.get('kind')=='report' and (src.get('canonical') or {}).get('file') and sid not in seen]
    manifest={'records':records,'source_theorems':theorems,'aggregate_sha256':hashlib.sha256(aggregate.encode()).hexdigest(),'acquired_without_first_reading':missing,'scope':'Current first-reader graphs only; completeness, semantic support and empirical truth are not certified.'}
    path=s.root/'argument_graph_manifest.json'
    if check:
        if json.loads(path.read_text())!=manifest:raise ValueError('Graph manifest drift')
    else:write_json(path,manifest)
    return manifest

def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();s=Store()
    try:
        m=generate(s,a.check);print({'graphs':len(m['records']),**{k:sum(r[k] for r in m['records']) for k in ['nodes','edges','computational_edges','unlinked_blocks','binding_gaps']},'without_reading':m['acquired_without_first_reading']})
    finally:s.close()

if __name__=='__main__':main()
