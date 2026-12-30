"""Immutable full-page OCR supplements, including partially populated text layers.

Runs on the Mac only. Server consumes transferred artifacts offline. A positive
native word count is not sufficient evidence of complete PDF text extraction.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from .store import Store,PROJECT,write_json,now


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def run_source(store,sid,dpi):
    import pdfplumber
    source=store.registry['sources'][sid];snapshot=store.active_snapshot(sid);path=store.root/snapshot['file']
    if snapshot['kind']!='pdf' or sha(path)!=snapshot['sha256']:raise ValueError('Invalid source PDF binding')
    config={'source_id':sid,'source_sha256':snapshot['sha256'],'dpi':dpi,'engine':'Apple Vision','revision':3,
      'language':'en-US','script_sha256':sha(PROJECT/'research_pipeline/vision_ocr.swift'),'coverage':'all_pages_including_sparse_native_layers'}
    run_id=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:20];folder=store.root/'ocr_runs'/sid/run_id;folder.mkdir(parents=True,exist_ok=True)
    records=[]
    with pdfplumber.open(path) as pdf:
        for n,page in enumerate(pdf.pages,1):
            image=folder/f'page-{n:03d}.png';output=folder/f'page-{n:03d}.json'
            if not image.exists():page.to_image(resolution=dpi).original.save(image)
            if not output.exists():
                process=subprocess.run(['xcrun','swift',str(PROJECT/'research_pipeline/vision_ocr.swift'),str(image)],capture_output=True,text=True,timeout=120)
                if process.returncode:raise ValueError('OCR failed: '+process.stderr[-500:])
                data=json.loads(process.stdout)
                if data['image_sha256']!=sha(image):raise ValueError('OCR/raster binding mismatch')
                data.update(source_id=sid,source_sha256=snapshot['sha256'],page=n,render_dpi=dpi,
                   status='candidate_transcription_not_independent_semantic_review',pdf_page_width=page.width,pdf_page_height=page.height)
                write_json(output,data)
            data=json.loads(output.read_text())
            if data['image_sha256']!=sha(image) or data['source_sha256']!=snapshot['sha256'] or data['page']!=n:raise ValueError('Cached OCR binding mismatch')
            record={'page':n,'file':str(output.relative_to(store.root)),'sha256':sha(output),'image_file':str(image.relative_to(store.root)),
              'image_sha256':data['image_sha256'],'lines':len(data['lines']),'review':'candidate_unreviewed'}
            records.append(record);print(json.dumps({'source':sid,'page':n,'lines':record['lines'],'cached_or_completed':True}),flush=True)
    manifest={'config':config,'pages':records,'source_sha256':snapshot['sha256'],'semantic_review':'pending'}
    payload=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode();h=hashlib.sha256(payload).hexdigest();mp=folder/(h+'.manifest.json');write_json(mp,manifest)
    previous=source.get('active_pdf_ocr')
    if previous and previous['sha256']!=h:source.setdefault('pdf_ocr_history',[]).append(previous)
    source['active_pdf_ocr']={'file':str(mp.relative_to(store.root)),'sha256':h,'pages':len(records),'lines':sum(x['lines'] for x in records),'status':'candidate_unreviewed'}
    store.save();return source['active_pdf_ocr']

def main():
    p=argparse.ArgumentParser();p.add_argument('source_ids',nargs='+');p.add_argument('--dpi',type=int,default=140);args=p.parse_args();s=Store()
    try:
        for sid in args.source_ids:print(json.dumps({'source':sid,**run_source(s,sid,args.dpi)}),flush=True)
    finally:s.close()

if __name__=='__main__':main()
