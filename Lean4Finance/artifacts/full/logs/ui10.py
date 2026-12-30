import os,subprocess
from pathlib import Path
p=subprocess.run(['node','tests/shared.cjs'],cwd=Path('../../workbench'),env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},capture_output=True,text=True,timeout=170)
Path('logs/ui10.txt').write_text(p.stdout+p.stderr)
print(p.stdout,p.stderr);p.check_returncode()
