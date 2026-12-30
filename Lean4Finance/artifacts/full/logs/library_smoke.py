from pathlib import Path
import sys,subprocess,json
sys.path.insert(0,'.')
import library as lib
from native import *
cli=Path.home()/'.local/bin/finlean'
def cmd(*args):
 p=subprocess.run([str(cli),*args],capture_output=True,text=True,timeout=120)
 if p.returncode:raise RuntimeError(p.stderr[-700:])
 return p.stdout
data,src=lib.get()
version=data['key']
assert version==lib.version(lib.sources())
assert json.loads(cmd('library','stats'))==lib.stats(data)
assert len(json.loads(cmd('library','list')))==len(src)
for name in ['ResearchCore','ResearchExtensions.ForwardMultiple']:
 assert cmd('library','show',name).strip()==src[name].strip()
for term,expect in [('股数','ResearchExtensions.ShareBasis'),('EPS','ResearchCore.EPS'),('compound_band_incompatible_with_bounds','ResearchCore.ForecastRules'),('no_common_eps_of_cross_ne','ResearchExtensions.ForwardMultiple')]:
 result=json.loads(cmd('library','search',term))
 assert any(x['module']==expect for x in result),(term,result[:1])
old=json.loads(cmd('global','cases/pairbirling/source.pdf','--stdlib'))
assert old['library']==None and not old['used']
assert json.loads(cmd('library','stats','--version',read(lib.home/'extensions/ForwardMultiple.json')['parent']))['entries']<len(data['entries'])
assert '1.6.0' in cmd('--version')
print('SMOKE PASS',len(src),len(data['entries']),old['status'])
lib.save(lib.home/'smoke.json',dict(version=version,modules=len(src),stdlib=old['key'],cli=cmd('--version').strip()))
