from compare import *
import tempfile
prepare()
sys.path.insert(0,str(Path.cwd()))
import offline
offline.check()
out=Path('../../releases/vintage-audit.zip')
paths=[*Path().glob('*.py'),*Path().glob('*.csv'),*Path().glob('*.html'),*Path().glob('Vintage.*'),*R.glob('*.json'),Path('verified.json'),Path('README.md'),Path('review.cjs')]
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for p in paths:z.write(p)
 for n in ['account','ann','listing','crosswalk','tie','datecheck','direct']:z.write(ALT/(n+'.py'),'independent/'+n+'.py')
 z.writestr('SHA256SUMS',''.join(sha(p)+'  '+str(p)+'\n' for p in paths))
with tempfile.TemporaryDirectory() as d:
 with zipfile.ZipFile(out) as z:assert z.testzip() is None;z.extractall(d)
 subprocess.run([sys.executable,'offline.py'],cwd=d,check=True)
 subprocess.run(['node','review.cjs'],cwd=d,env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},timeout=50,check=True)
print('Release passed',sha(out))

