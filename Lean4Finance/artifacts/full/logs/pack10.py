from pathlib import Path
import sys,traceback
sys.path.insert(0,'.')
import shared_package
try:
 shared_package.build()
 Path('logs/pack10-report.txt').write_text('ZIP VERIFIED')
except Exception:
 Path('logs/pack10-report.txt').write_text(traceback.format_exc());raise
