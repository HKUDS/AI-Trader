from pathlib import Path
import sys,subprocess,json
root=Path.cwd().parents[1]
p=root/'finlean-plugin-1.6'
with open('logs/install-core.txt','w') as f:
 subprocess.run([sys.executable,str(p/'install.py'),'install','--host','claude'],stdout=f,stderr=subprocess.STDOUT,check=True)
cli=Path.home()/'.local/bin/finlean'
assert subprocess.check_output([str(cli),'--version']).strip()==b'1.6.0'
for cmd in ['audit','global']:
 o=subprocess.check_output([str(cli),cmd,'--help']).decode()
 assert '--lean' in o and '--dsl' in o
entries=json.loads(subprocess.check_output(['claude','plugin','list','--json']))
assert any(p['id']=='finlean@finlean-local' and p['enabled'] and p['version']=='1.6.0' for p in entries)
Path('logs/installed-core.txt').write_text('1.6.0 Claude Code global + audit direct Lean\n')
d=json.loads(subprocess.check_output([str(cli),'library','stats']))
assert d['kinds']['theorem']>=282
for q in ['EPS','每股收益','growthPercent','compound_band_incompatible_with_bounds','股数','ForwardMultiple']:
 assert json.loads(subprocess.check_output([str(cli),'library','search',q]))
assert b'compute_sound' in subprocess.check_output([str(cli),'library','show','ResearchCore.EPS.compute_sound'])
print('INSTALLED',d)
