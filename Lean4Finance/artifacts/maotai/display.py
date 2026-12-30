from maotai import *
def inspect():
 v=read('verified.json')
 for k,f in [('spec',OUT/'spec.json'),('lean','Workbook.lean'),('log','Workbook.log'),('proofs','sessions/proofs.json')]:
    assert sha(Path(f))==v[k]
 spec=read(OUT/'spec.json')
 for p,h in spec['sources'].items():assert sha(Path(p))==h,p
 proof=Path('Workbook.lean').read_text()
 for x in spec['items']:
    line=next(i for i in proof.splitlines() if i.startswith(x['decl']))
    x['decl']=line
 books={}
 for k in read(OUT/'all.json'):
    g=read(OUT/(k+'.graph.json'))
    for c in g['cells'].values():
        for f in ['address','ast','style']:c.pop(f,None)
    books[k]=g
 inv=read(OUT/'inventory.json')
 listing=[[f,m['sha'][:9]] for f,m in inv.items()]+[['公开 · Nvidia2024.xlsx','dd78fcdb8']]
 a=read(OUT/'audit.json');rules=[]
 for group,b in [('legacy','f1e959807'),('public','dd78fcdb8')]:
    for r in a.pop(group)['rules']:rules.append(dict(r,book=b))
 a['rules']=rules
 D=dict(audit=a,books=books,inventory=listing,proofs=spec['items'],hf=read(OUT/'hf.json')['books'],bridge=read(OUT/'bridge.json')['local'])
 Path('index.html').write_text(Path('view.html').read_text().replace('__DATA__',json.dumps(D,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<',r'\u003c')))
 subprocess.run(['node','ui.cjs'],env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},check=True,timeout=70)
 print('OK',sha(Path('index.html')))
