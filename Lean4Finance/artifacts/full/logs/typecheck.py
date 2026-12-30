import sys
sys.path.insert(0,'.')
from native import *
import library
file=library.home/'TypeReview.lean'
r=remote(file.read_text(),library_key=library.active())
print(r['result']['messages'][:3]);s=report_status(r['result'])
assert s['compiled'] and not s['untrusted'] and len(s['theorems'])==3
library.save(library.home/'TypeReview.json',r)
print(s['theorems'])
