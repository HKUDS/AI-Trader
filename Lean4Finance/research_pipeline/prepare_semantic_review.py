"""Prepare source-only review tasks; no assignment, gold or access isolation implied."""
import hashlib,json,tarfile,io,gzip
from .store import Store,PROJECT,write_json

def generate(s):
    protocol=PROJECT/'research_v2/semantic_review_protocol.json';tasks=[];files={}
    for source in sorted(s.registry['sources'].values(),key=lambda x:x['id']):
        if source.get('kind')!='report' or not source.get('active_sha256'):continue
        snap=s.active_snapshot(source['id'])
        if snap['kind'] not in ['pdf','html']:continue
        raw=s.root/snap['file'];h=hashlib.sha256(raw.read_bytes()).hexdigest()
        if h!=source['active_sha256']:raise ValueError('Source hash mismatch')
        canonical=json.loads((s.root/source['canonical']['file']).read_text())
        page_count=canonical['coverage'].get('pages_total',0) if snap['kind']=='pdf' else None
        tasks.append({'source_id':source['id'],'source_sha256':h,'source_file':'sources/'+raw.name,
          'source_url':source['url'],'snapshot_kind':snap['kind'],'page_count':page_count,
          'reading_scope':'All pages, figures, tables and disclosures' if page_count else 'Entire acquired HTML snapshot; linked full report or unavailable assets remain separate gaps',
          'assignment':None,'initial_annotations':[],'independent_review_status':'not_started','heldout':False})
        files['sources/'+raw.name]=raw
    manifest={'schema_version':'0.1','protocol_sha256':hashlib.sha256(protocol.read_bytes()).hexdigest(),
        'status':'source_package_prepared_no_independent_review_or_access_separation_yet','suite':'development_not_heldout',
        'selection_rule':'All currently acquired report snapshots, independent of which candidate models compiled.',
        'report_count':len(tasks),'pdf_page_count':sum(t['page_count'] or 0 for t in tasks),'tasks':tasks,
        'not_included':['first_reader_interpretations','Lean_code','model_outputs','found_discrepancies','reference_answers'],
        'limitation':'HTML pages may reference external assets not embedded in this package. Offline missing images must be recorded, not assumed reviewed.',
        'completed_independent_reviews':0}
    dest=s.root/'semantic_review';dest.mkdir(exist_ok=True)
    payload=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode();buffer=io.BytesIO()
    # Archive only original source payloads, protocol and blank tasks. Never candidate output.
    with gzip.GzipFile(fileobj=buffer,mode='wb',mtime=0) as zipped:
        with tarfile.open(fileobj=zipped,mode='w') as tar:
            def add(name,body):
                info=tarfile.TarInfo(name);info.size=len(body);info.mode=0o644;tar.addfile(info,io.BytesIO(body))
            for name,raw in sorted(files.items()):add(name,raw.read_bytes())
            add('semantic_review_protocol.json',protocol.read_bytes());add('tasks.json',payload)
    archive=buffer.getvalue();archive_hash=hashlib.sha256(archive).hexdigest();package=dest/(archive_hash+'.tar.gz');package.write_bytes(archive)
    write_json(dest/'tasks.json',manifest)
    record={'file':'semantic_review/'+package.name,'sha256':archive_hash,
        'bytes':package.stat().st_size,'report_count':len(tasks),'pdf_page_count':manifest['pdf_page_count'],
        'protocol_sha256':manifest['protocol_sha256'],'tasks_sha256':hashlib.sha256(payload).hexdigest(),
        'status':manifest['status'],'completed_independent_reviews':0,'heldout':False}
    write_json(dest/'package.json',record);return record

def main():
    s=Store()
    try:print(generate(s))
    finally:s.close()

if __name__=='__main__':main()
