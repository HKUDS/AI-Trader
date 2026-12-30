"""Fail closed on modified provenance before compiling a scenario for a registered report.
Use new bindings through an explicit new document registration rather than rewriting a frozen source."""
import json,sys
from pathlib import Path
from .fin_dsl import Store,build,compile_document,guard,BLOCKS

def check(doc,registry):
    original=next((d for d in registry if d['slug']==doc.get('slug')),None)
    guard(original is not None,'unregistered report')
    for k in ('source','issuer','version','observations','axes','evidence','namespace','module','comparisonOnly','obligations'):
        guard(doc.get(k)==original[k],'rebind explicitly: '+k)
    guard(set(doc['program'])==set(original['program']),'schema drift')
    code,graph,keys=compile_document(doc)
    guard(keys==doc['inputs'],'input list changed')
    same=doc['program']==original['program']
    guard(same or doc['conditions']!=original['conditions'],'scenario must describe its changes')
    return dict(route=BLOCKS[doc['program']['valuation']][0],model=code,graph=graph,
                sourceKeys=keys,registered=same,proofStatus='see frozen certificate' if same else 'new scenario, unproved')

if __name__=='__main__':
    s=Store()
    try:
        refs=build(s)
        candidate=json.loads(Path(sys.argv[1]).read_text())
        print(json.dumps(check(candidate,refs),ensure_ascii=False,indent=2))
    finally:s.close()
