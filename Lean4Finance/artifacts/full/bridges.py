from audit import *
from run_default import host
import concurrent.futures as cf
def checkone(k):
 try:
    if not (D/k/'properties.json').exists():host('bridge '+k)
    print(k,'properties', (D/k/'properties.json').exists())
 except Exception as e:print(k,'FAILED',e)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2) as pool:list(pool.map(checkone,sys.argv[1:] or [p.parent.name for p in D.glob('*/kernel.json') if p.parent.name!='sigma']))
