"""Delete excluded report payloads and dependencies; receipts contain no source backups."""
from pathlib import Path
import argparse,hashlib,json,re,tarfile,io
TEXT={'.json','.md','.txt','.log','.lean','.py','.js','.html','.sh','.toml','.yaml','.yml','.csv'}
PROTECTED={'research_pipeline/company_scope_cleanup.py','research_v2/nvidia_company_cleanup_plan.json','corpus/nvidia/registry.json','corpus/nvidia/public_assets/index.json','corpus/nvidia/logical_summary.json','corpus/nvidia/family_candidates.json','corpus/nvidia/family_review.json','research_v2/split_registry.json','research_v2/semantic_review_protocol.json','research_v2/RUN_STATE.json','research_v2/BACKLOG.json','README.md','research_pipeline/README.md','research_v2/PROJECT_PLAN.md','research_v2/DESIGN.md','research_v2/verification_contract.json','research_pipeline/build_review.py','research_pipeline/coverage.py','research_pipeline/freshness.py','research_pipeline/store.py','research_pipeline/cli.py','research_pipeline/argument_graphs.py','research_pipeline/test_argument_readings.py','research_pipeline/test_english_scope.py','research_pipeline/test_strategy.py','research_v2/strategy_protocol.json','lakefile.toml'}
CODE_FRAGMENTS=['cmbi','CMBI','optics_view','pc_view','xr_view','phones_view','peers_view','schematics_view','precision_hardware_view','english_references_view','hardware_references','phone_primary_references','pc_references','xr_references','auto_references','chapter_reader','dbs_batch','dbs_models','remaining_dbs_ocr','pdf_reading_specs','pdf_models','pdf_quality','pdf_ocr','reconcile_pdf_sources','reconcile_dbs_batch','weighted_case','weighted_protocol','WeightedCase','WeightedSourceCase','test_precision_hardware','test_pdf_reading','english_only_cleanup']
def sha(b):return hashlib.sha256(b).hexdigest()
def run(root,plan,apply=False):
 root=Path(root).resolve();r=root/'corpus/nvidia';reg=json.loads((r/'registry.json').read_text());keep=set(plan['keep_report_ids']+plan['keep_reference_ids']);bad=set(plan['removed_source_ids']);tainted=set(plan['removed_raw_hashes']);markers=list(bad)+list(tainted)
 preserved={str(Path('corpus/nvidia')/snap['file']):snap['sha256'] for snapshots in plan['preserve_source_snapshots'].values() for snap in snapshots}
 retained_hashes=set(preserved.values())
 assets=json.loads((r/'public_assets/index.json').read_text());kept_assets=[];asset_paths=set()
 for a in assets['assets']:
  refs=[x for x in a.get('references',[]) if x['source_id'] in keep]
  if refs:
   a={**a,'references':refs};kept_assets.append(a)
   for x in [a,a.get('ocr',{})]:
    if x.get('file'):asset_paths.add('corpus/nvidia/'+x['file'])
    if x.get('sha256'):retained_hashes.add(x['sha256'])
  else:
   for x in [a,a.get('ocr',{})]:
    if x.get('sha256'):tainted.add(x['sha256'])
 def marked(text):return any(x in text for x in markers)
 def archive_bad(raw,depth=0):
  try:
   with tarfile.open(fileobj=io.BytesIO(raw)) as t:
    for m in t:
     if marked(m.name) or any(x in m.name for x in CODE_FRAGMENTS):return True
     if not m.isfile():continue
     body=t.extractfile(m).read()
     if sha(body) in tainted:return True
     if m.name.endswith(('.tar.gz','.tgz')) and depth<3 and archive_bad(body,depth+1):return True
     if Path(m.name).suffix in TEXT:
      text=body.decode('utf-8',errors='ignore')
      if marked(text) or set(re.findall(r'\b[0-9a-f]{64}\b',text))&tainted:return True
  except tarfile.TarError:return False
  return False
 records={};pending=[]
 for path in root.rglob('*'):
  if not path.is_file():continue
  rel=str(path.relative_to(root))
  if rel.startswith(('.lake/packages/','vendor/','.git/')) or rel in PROTECTED or rel.startswith('corpus/nvidia/verification/company_scope_') or rel in preserved or rel in asset_paths:continue
  reason=None
  if rel.startswith(('.lake/build/','nvidia/','NvdaResearch/','ReportCorpus/','ReportModels/ArgumentGraphs/')) or rel in ['NvdaResearch.lean','ReportCorpus.lean']:reason='mixed legacy pilot or regenerable build/aggregate'
  elif '__pycache__' in path.parts:reason='regenerable Python cache'
  elif rel.startswith('corpus/nvidia/raw/'):reason='raw payload not in retained company/reference snapshots'
  elif rel.startswith('corpus/nvidia/public_assets/'):reason='asset not used by retained reports'
  elif any(x in rel for x in CODE_FRAGMENTS) or marked(rel):reason='excluded report-specific path'
  elif rel in ['corpus/nvidia/coverage.json','corpus/nvidia/COVERAGE.md','corpus/nvidia/review.html','corpus/nvidia/structure_manifest.json','corpus/nvidia/argument_graph_manifest.json','corpus/nvidia/verification/structure_result.json','corpus/nvidia/verification/argument_graph_result.json','corpus/nvidia/semantic_review/package.json','corpus/nvidia/semantic_review/tasks.json','ReportModels/ArgumentGraphs.lean','corpus/nvidia/pdf_reading_index.json','corpus/nvidia/dbs_reading_index.json','research_v2/pdf_protocol.json','research_v2/dbs_protocol.json']:reason='withdrawn suite or aggregate to regenerate'
  if reason:
   raw=None if rel.startswith('.lake/build/') else path.read_bytes();h=sha(raw) if raw is not None else None;records[rel]={'sha256':h,'bytes':path.stat().st_size,'reason':reason}
   if h and h not in retained_hashes and len(raw)>128 and path.suffix!='.pyc':tainted.add(h)
  else:
   raw=path.read_bytes();pending.append((path,rel,raw))
 for _ in range(12):
  changed=False
  for path,rel,raw in pending:
   if rel in records:continue
   reason=None;h=sha(raw)
   if h in tainted:reason='excluded payload copy'
   elif rel.endswith(('.tar.gz','.tgz')) and archive_bad(raw):reason='archive containing excluded material'
   elif path.suffix in TEXT:
    text=raw.decode('utf-8',errors='ignore')
    if marked(text) or set(re.findall(r'\b[0-9a-f]{64}\b',text))&tainted:reason='excluded source or transitive artifact dependency'
   if reason:
    records[rel]={'sha256':h,'bytes':len(raw),'reason':reason};changed=True
    if h not in retained_hashes and len(raw)>128:tainted.add(h)
  if not changed:break
 for sid in plan['keep_report_ids']:
  source=reg['sources'][sid]
  for meta in [source.get('canonical'),source.get('logical')]:
   if meta and meta.get('file') and 'corpus/nvidia/'+meta['file'] in records:raise ValueError('Would remove retained parsed company input '+sid)
  index=r/'interpretations'/sid/'index.json'
  if index.exists():
   meta=json.loads(index.read_text())
   if str(index.relative_to(root)) in records or 'corpus/nvidia/'+meta['file'] in records:raise ValueError('Would remove retained company interpretation '+sid)
 for rel,h in preserved.items():
  if rel in records or not (root/rel).exists() or sha((root/rel).read_bytes())!=h:raise ValueError('Retained snapshot would be lost: '+rel)
 if apply:
  reg['sources']={k:v for k,v in reg['sources'].items() if k in keep};reg['discovery_runs']=[];reg['events']=[e for e in reg.get('events',[]) if not marked(json.dumps(e))]
  reg['scope'].update(language='en',subject='nvidia_company',inclusion_rule=plan['scope_rule'],global_discovery_complete=False)
  for k in plan['keep_report_ids']:reg['sources'][k]['subject_scope']='nvidia_company'
  def write(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
  write(r/'registry.json',reg);assets['assets']=kept_assets;write(r/'public_assets/index.json',assets)
  for name,key,field in [('logical_summary.json','sources','id')]:
   path=r/name
   if path.exists():d=json.loads(path.read_text());d[key]=[x for x in d[key] if x[field] in keep];write(path,d)
  path=r/'family_candidates.json'
  if path.exists():d=json.loads(path.read_text());d['families']={k:[x for x in v if x in keep] for k,v in d['families'].items() if any(x in keep for x in v)};write(path,d)
  for rel in records:(root/rel).unlink(missing_ok=True)
  for path in sorted((x for x in root.rglob('*') if x.is_dir() and '.lake/packages/' not in str(x.relative_to(root)) and not str(x.relative_to(root)).startswith('vendor/')),key=lambda x:len(x.parts),reverse=True):
   try:path.rmdir()
   except OSError:pass
 return {'applied':apply,'root':str(root),'deleted_file_count':len(records),'deleted_bytes':sum(x['bytes'] for x in records.values()),'deleted_files':records,'preserved_snapshot_files':preserved,'retained_report_count':len(plan['keep_report_ids']),'retained_reference_count':len(plan['keep_reference_ids']),'payload_backups_created':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--plan',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);p.add_argument('--apply',action='store_true');a=p.parse_args();r=run(a.root,json.loads(a.plan.read_text()),a.apply);a.receipt.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ['deleted_files','preserved_snapshot_files']})
