from sem import call
from audit import *
import concurrent.futures as cf
def batch(labels,workers=6):
 def run(label):
    try:call(label)
    except Exception as e:print(label,type(e).__name__,str(e)[:200],flush=True);return label
 with cf.ThreadPoolExecutor(workers) as pool:
    if any(list(pool.map(run,labels))):raise RuntimeError('incomplete sessions')
if __name__=='__main__':batch(sys.argv[1:])
