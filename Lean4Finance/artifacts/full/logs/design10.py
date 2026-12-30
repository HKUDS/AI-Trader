import sys,concurrent.futures
sys.path.insert(0,'.')
from native import *
import library
def one(old):
 k=store_source(file(old),library_key=library.active())
 print(k,flush=True)
 design(k)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(one,['pairmorning','pairbirling',next(p.name for p in D.glob("uaa*") if (p/'final.json').exists())]))
