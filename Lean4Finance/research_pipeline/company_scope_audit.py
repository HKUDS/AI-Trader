"""Read-only post-cleanup audit; deletion receipts retain identifiers but no payloads."""
from pathlib import Path
import json,hashlib,argparse
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def audit(root):
 root=Path(root);r=root/'corpus/nvidia';plan=json.loads((root/'research_v2/nvidia_company_cleanup_plan.json').read_text());reg=json.loads((r/'registry.json').read_text());expected=set(plan['keep_report_ids']+plan['keep_reference_ids']);bad=plan['removed_source_ids']+plan['removed_raw_hashes'];issues=[];snapshots=[]
 if set(reg['sources'])!=expected:issues.append('registry_population_mismatch')
 allowed_raw=set()
 for sid,old in plan['preserve_source_snapshots'].items():
  old_set={(x['file'],x['sha256']) for x in old};new_set={(x['file'],x['sha256']) for x in reg['sources'].get(sid,{}).get('snapshots',[])}
  if old_set!=new_set:issues.append('preservation_plan_mismatch:'+sid)
 for sid,source in reg['sources'].items():
  if source.get('kind')=='report' and source.get('subject_scope')!='nvidia_company':issues.append('subject_scope:'+sid)
  if source.get('canonical') and source.get('language')!='en':issues.append('language:'+sid)
  for snap in source.get('snapshots',[]):
   path=r/snap['file'];allowed_raw.add(snap['file']);ok=path.exists() and digest(path)==snap['sha256'];snapshots.append({'source_id':sid,'sha256':snap['sha256'],'file':snap['file'],'agrees':ok})
   if not ok:issues.append('snapshot:'+sid)
 for path in (r/'raw').glob('*'):
  if str(path.relative_to(r)) not in allowed_raw:issues.append('unregistered_raw:'+path.name)
 for path in root.rglob('*'):
  if not path.is_file():continue
  rel=str(path.relative_to(root))
  if rel.startswith(('.lake/','vendor/','corpus/nvidia/raw/','corpus/nvidia/verification/company_scope_')) or rel=='research_v2/nvidia_company_cleanup_plan.json':continue
  if path.suffix not in {'.json','.md','.py','.lean','.html','.js','.log','.txt','.toml','.sh'}:continue
  text=path.read_text(errors='ignore')
  if any(x in text for x in bad):issues.append('excluded_dependency:'+rel)
 assets=json.loads((r/'public_assets/index.json').read_text())
 for a in assets['assets']:
  if any(x['source_id'] not in expected for x in a['references']):issues.append('asset_scope:'+a.get('file','missing'))
 manifest=json.loads((r/'argument_graph_manifest.json').read_text());parsed={sid for sid,s in reg['sources'].items() if s.get('kind')=='report' and s.get('canonical')}
 if {x['source_id'] for x in manifest['records']}!=parsed:issues.append('graph_population')
 for x in manifest['records']:
  if not (r/x['graph_file']).exists():issues.append('graph_missing:'+x['source_id'])
 return {'success':not issues,'root':str(root),'retained_reports':len(plan['keep_report_ids']),'retained_references':len(plan['keep_reference_ids']),'parsed_reports':len(parsed),'snapshot_records_checked':len(snapshots),'unique_snapshot_files':len(allowed_raw),'snapshot_checks':snapshots,'issues':issues,'deleted_payloads_kept_as_backups':False,'metadata_exception':'Deletion plan and receipts retain IDs, paths, hashes and reasons; no removed source payload is retained in them.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();d=audit(a.root);a.output.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in d.items() if k!='snapshot_checks'});raise SystemExit(0 if d['success'] else 1)
