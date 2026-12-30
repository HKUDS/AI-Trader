import compare
import os,subprocess
from pathlib import Path
compare.prepare()
subprocess.run(['node','review.cjs'],env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},timeout=60,check=True)
