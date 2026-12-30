"""Run inside the existing FinLean NAS environment on the four pinned PDFs."""
from research_pipeline.d4_runtime import BASE
from research_pipeline.c4_document import read_document,key
from pathlib import Path
import re,json
root=Path('artifacts/adaptive')
docs={}
for case,meta in json.loads((root/'protocol.json').read_text())['reports'].items():
 h=meta['sha'];assert re.fullmatch('[0-9a-f]{64}',h)
 d=read_document(BASE/'originals'/h)
 assert key(d)==meta['doc'] and d['source']==h
 blocks=[]
 for v in d['blocks']:
    p=v['loc']['page'];tokens=d['pages'][p-1]['tokens']
    words=[tokens[i] for i in v['loc']['tokens']]
    blocks.append([v['id'],p,v.get('row'),v['kind'],v['loc']['bbox'],max(w['font_size'] for w in words),int(any('bold' in w['font'].lower() for w in words)),v.get('headerId'),v['hash']])
 docs[case]=dict(blocks=blocks,unread=len(d['unread']),pages=len(d['pages']))
 print(case,len(blocks),len(d['pages']),len(d['unread']))
(root/'layout.json').write_text(json.dumps(docs,separators=(',',':')))
