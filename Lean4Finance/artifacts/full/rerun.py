from audit import *
from run_default import host
import concurrent.futures as cf
def one(k):
 try:
    if not (D/k/'properties.json').exists():host('bridge '+k)
    if not (D/k/'replay.json').exists():host('strict '+k)
    assert (D/k/'replay.json').exists()
    print(k,'OK')
 except Exception as e:print(k,'FAILED',e)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as pool:list(pool.map(one,sys.argv[1:] or [p.parent.name for p in D.glob('*/kernel.json') if p.parent.name!='sigma']))
