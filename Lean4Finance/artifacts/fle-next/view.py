from audit import *
def build():
 reg=read(R/'lineage.json')['raw'];d=read(R/'groups.json');src=read(R/'sources.json')
 l=Path('Shared.lean').read_text()
 decl={x['name']:l.split('theorem '+x['name']+' : ')[1].split('#print')[0] for x in read(R/'freeze.json')['items']}
 d.update(urls={r['key']:r['url'] for r in reg},hashes={r['key']:r['sha256'] for r in reg},period=read(R/'period.json'),fund=src['fund'],cash=read(R/'cash.json'),meta=read(R/'meta.json'),facts=read(R/'holdout.json'),w=src['wuliangye'],q=read(R/'quarter.json'),proof=decl,log=Path('Shared.log').read_text())
 assert all(u.startswith('https://') for u in d['urls'].values())
 t=Path('page.html').read_text().replace('__DATA__',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
 Path('index.html').write_text(t)
 subprocess.run(['node','inspect.cjs'],env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},timeout=70,check=True)
