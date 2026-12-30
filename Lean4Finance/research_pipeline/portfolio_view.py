"""Unified entry to the six issuer-specific four-stage audits."""
import json
from .portfolio_p0 import current,LEAN
from .build_source_lean_view import declarations
from .store import Store,PROJECT
UI=PROJECT/'research_pipeline/portfolio_ui'

def build(s):
    d,c=current(s)
    data=dict(reports=d['reports'],verified=dict(outputs=c['outputs'],proofs=c['proofs'],rejected=c['rejected'],at=c['at']),
              code={e['name']:e for f in LEAN for e in declarations(PROJECT/f,f[:-5].replace('/','.'))})
    html=(UI/'index.html').read_text().replace('__CSS__',(UI.parent/'november_ui/style.css').read_text()+(UI.parent/'november_p0_ui/style.css').read_text()+(UI/'style.css').read_text()).replace('__APP__',(UI/'app.js').read_text()).replace('__JSON__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
    (s.root/'portfolio_p0.html').write_text(html)
    print('Portfolio built',len(data['reports']),len(c['proofs']))

if __name__=='__main__':
    s=Store()
    try:build(s)
    finally:s.close()
