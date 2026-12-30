from audit import *
from sem import call
from run_default import host
import concurrent.futures as cf
def run_one(label):
 try:call(label)
 except Exception as e:print('FAILED',label,str(e)[:169],flush=True);return label
def generate(keys):
 todo=[];big={}
 for k in keys:
    parts=list(A.glob(k+'-read*.txt'))
    if not parts:todo.append(k+'-design')
    else:big[k]=[f.stem for f in parts]
 with cf.ThreadPoolExecutor(9) as workers:
    long={k:[workers.submit(run_one,t) for t in ts] for k,ts in big.items()}
    futures=[workers.submit(run_one,t) for t in reversed(todo)]
    for k,reads in long.items():
        if not any([t.result() for t in reads]):
            host('audit8 merge '+k)
            futures.append(workers.submit(run_one,k+'-design'))
    for f in futures:f.result()
if __name__=='__main__':
 generate(list(read('v8/map.json').values()))
