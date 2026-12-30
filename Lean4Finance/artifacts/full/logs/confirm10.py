import sys,json,subprocess
from pathlib import Path
sys.path.insert(0,'.')
from native import *
import library as lib
cli=Path.home()/'.local/bin/finlean'
def read_command(*args):
 p=subprocess.run([str(cli),*args],capture_output=True,text=True,timeout=180)
 if p.returncode:raise RuntimeError(p.stderr[-430:])
 return json.loads(p.stdout)
first=next(D.glob('n60*l*/native.json'))
packet=read(first)
old=read_command('audit','cases/pairbirling/source.pdf','--library-version',packet['library']['key'])
assert old['key']==first.parent.name and old['used']
p=next(D.glob('ned*l*/frozen.json'))
suggestions=read_command('library','suggest',p.parent.name)
assert 'ResearchCore.ForecastRules.compound_band_incompatible_with_bounds' in [r['name'] for r in suggestions]
assert lib.theorem_candidates(p.parent.name)==suggestions
assert 'compound_band_incompatible_with_bounds' in lib.proof_context(p.parent.name)
pure=remote((BASE/'v8/Applicability.lean').read_text())
assert pure['result']['compiled'] and pure['library'] is None and not any(t['library'] for t in pure['result']['declarations'])
lib.save(lib.home/'versions-tested.json',dict(older=old,active=lib.active(),independent=pure,matched=suggestions))
print('verified earlier version, standard library and suggestions')
