"""Acquire only image URLs already recorded in the selected public report body.

Run downloads and Apple Vision on the Mac. Server consumes immutable results
offline. A fetched image/OCR is not a reviewed chart or a full-report PDF.
"""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from .store import Store, PROJECT, write_json, now


def acquire(store, proxy, ocr=False):
    references={}
    for source in store.registry['sources'].values():
        if not source.get('logical',{}).get('file'):continue
        logical=json.loads((store.root/source['logical']['file']).read_text())
        for asset in logical['image_assets']:
            url=asset['url']
            if urlparse(url).scheme not in {'https','http'}:continue
            references.setdefault(url,[]).append({'source_id':source['id'],'logical_sha256':source['logical']['sha256'],
                'source_sha256':source['active_sha256'],'asset_id':asset['id'],'canonical_unit_id':asset['canonical_unit_id']})
    output=store.root/'public_assets';output.mkdir(exist_ok=True)
    index_path=output/'index.json'
    previous=json.loads(index_path.read_text())['assets'] if index_path.exists() else []
    records={r['url']:r for r in previous}
    for url,refs in references.items():
        record=records.get(url,{'url':url})
        record['references']=refs
        try:
            if urlparse(url).hostname not in {'www.stocksbnb.com','stocksbnb.com','www.poems.com.sg','poems.com.sg'}:
                record['status']='external_or_authenticated_asset_requires_review'
                record['error']='Embedded URL is outside the reviewed public publisher asset hosts; no authenticated access attempted.'
                records[url]=record
                continue
            raw_path=store.root/record['file'] if record.get('file') else None
            if raw_path is None or not raw_path.exists():
                with tempfile.TemporaryDirectory() as temp:
                    target=Path(temp)/'image'
                    p=subprocess.run(['curl','--proxy',proxy,'-L','-sS','--max-time','45','--connect-timeout','10','-o',str(target),'-w','%{http_code}',url],capture_output=True,text=True)
                    if p.returncode or p.stdout!='200':raise ValueError(f'Image fetch failed: exit={p.returncode}, http={p.stdout}')
                    payload=target.read_bytes()
                from PIL import Image
                import io
                image=Image.open(io.BytesIO(payload));image.verify()
                suffix={'PNG':'.png','JPEG':'.jpg','WEBP':'.webp','GIF':'.gif'}.get(image.format)
                if suffix is None:raise ValueError('Unsupported image format')
                sha=hashlib.sha256(payload).hexdigest();raw_path=output/(sha+suffix)
                raw_path.write_bytes(payload)
                record.update(file=str(raw_path.relative_to(store.root)),sha256=sha,bytes=len(payload),
                    width=image.width,height=image.height,format=image.format,retrieved_at=now(),http_status=200)
            if hashlib.sha256(raw_path.read_bytes()).hexdigest()!=record['sha256']:raise ValueError('Image hash mismatch')
            record['status']='image_acquired_interpretation_pending'
            if ocr:
                ocr_path=raw_path.with_suffix('.ocr.json')
                if not ocr_path.exists():
                    p=subprocess.run(['xcrun','swift',str(PROJECT/'research_pipeline/vision_ocr.swift'),str(raw_path)],capture_output=True,text=True,timeout=90)
                    if p.returncode:raise ValueError('OCR failed: '+p.stderr[-300:])
                    data=json.loads(p.stdout)
                    if data['image_sha256']!=record['sha256']:raise ValueError('OCR image binding mismatch')
                    data['status']='candidate_transcription_not_semantically_reviewed';write_json(ocr_path,data)
                data=json.loads(ocr_path.read_text())
                if data['image_sha256']!=record['sha256']:raise ValueError('Cached OCR image binding mismatch')
                record['ocr']={'file':str(ocr_path.relative_to(store.root)),
                    'sha256':hashlib.sha256(ocr_path.read_bytes()).hexdigest(),'lines':len(data['lines']),'review':'pending'}
            record.pop('error',None)
        except Exception as error:
            record['status']='failed';record['error']=str(error)
        records[url]=record
        write_json(index_path,{'generated_at':now(),'source_scope':'observed_public_body_image_URLs_only',
            'full_PDF_access_obtained':False,'assets':list(records.values())})
        print(json.dumps({'url':url,'status':record['status'],'ocr_lines':record.get('ocr',{}).get('lines'),'error':record.get('error')},ensure_ascii=False),flush=True)
    write_json(index_path,{'generated_at':now(),'source_scope':'observed_public_body_image_URLs_only',
        'full_PDF_access_obtained':False,'assets':list(records.values())})


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--ocr',action='store_true');parser.add_argument('--proxy',default='http://127.0.0.1:1082')
    args=parser.parse_args();store=Store()
    try:acquire(store,args.proxy,args.ocr)
    finally:store.close()

if __name__=='__main__':main()
