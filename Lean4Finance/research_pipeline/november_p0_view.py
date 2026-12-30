"""Build the standalone four-stage audit. Do not publish stale proof results."""
import json
from .november_p0 import current,FILES
from .build_source_lean_view import declarations
from .store import Store,PROJECT
UI=PROJECT/'research_pipeline/november_p0_ui'

def build(s):
    doc,cert=current(s)
    doc['verified']={k:cert[k] for k in ['time','outputs','type_rejections','proofs']}
    doc['modules']=[dict(path=f,source=(PROJECT/f).read_text(),items=declarations(PROJECT/f,f[:-5].replace('/','.'))) for f in FILES]
    html=(UI/'index.html').read_text().replace('__CSS__',(UI.parent/'november_ui/style.css').read_text()+(UI/'style.css').read_text()).replace('__JS__',(UI/'app.js').read_text()).replace('__DATA__',json.dumps(doc,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
    out=s.root/'november_p0.html';out.write_text(html)
    print(out,len(html))
if __name__=='__main__':
    s=Store()
    try:build(s)
    finally:s.close()
