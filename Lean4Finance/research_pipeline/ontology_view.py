"""Read-only, offline catalogue from a verified version."""
import json
from .ontology_verify import current,ART,Store,PROJECT
UI=PROJECT/'research_pipeline/ontology_ui'

def build(s):
    d,c=current(s)
    d['proofs']=list(c['proofs'])
    d['checkedAt']=c['verified']
    payload=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    html=(UI/'index.html').read_text().replace('__CSS__',(UI.parent/'november_ui/style.css').read_text()+(UI/'style.css').read_text()).replace('__SCRIPT__',(UI/'app.js').read_text()).replace('__DATA__',payload)
    (ART.parent/'ontology.html').write_text(html)
    print('Read-only catalogue built.')
if __name__=='__main__':
    s=Store()
    try:build(s)
    finally:s.close()
