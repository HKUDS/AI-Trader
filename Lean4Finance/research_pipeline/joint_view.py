"""Build the cross-report page from the checked joint ledger."""
import json
from .store import Store,PROJECT
from .joint_validation import current,CORE,MODEL
from .build_source_lean_view import declarations

def build(s):
    d,c=current(s)
    ui=PROJECT/'research_pipeline/joint_ui'
    d['proofs']=c['proofs'];d['outputs']=c['outputs'];d['verified']=c['at']
    d['code']=[e for path in (MODEL,CORE) for e in declarations(PROJECT/path,path[:-5].replace('/','.'))]
    raw=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    html=(ui/'index.html').read_text().replace('__CSS__',(ui.parent/'november_ui/style.css').read_text()+(ui/'style.css').read_text()).replace('__APP__',(ui/'app.js').read_text()).replace('__DATA__',raw)
    out=s.root/'joint.html';out.write_text(html);print('Joint',len(d['proofs']),'proofs',len(d['pairs']),'primary pairs')

if __name__=='__main__':
    s=Store()
    try:build(s)
    finally:s.close()
