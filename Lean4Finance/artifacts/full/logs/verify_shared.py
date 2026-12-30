import sys,concurrent.futures
sys.path.insert(0,'.')
from native import *
def one(k):
 d=D/k;start=time.monotonic()
 try:
    while not (d/'Spec0.lean').exists():
        if time.monotonic()-start>1800:raise TimeoutError(k+' generation incomplete')
        time.sleep(4)
    print('checking',k,flush=True)
    lock=first_ok(k)
    part=prove(k,lock) if lock else 'Spec3'
    finish(k,part);note(k,'done')
    r=read(d/'native.json')
    print('DONE',k,r['status'],[a['name'] for a in r['library']['symbols']],flush=True)
 except Exception as e:print('FAILED',k,str(e)[:280],flush=True)
if __name__=='__main__':
 keys=sys.argv[1:] or [f.parent.name for f in D.glob('n*l*/retrieval.json')]
 with concurrent.futures.ThreadPoolExecutor(3) as p:list(p.map(one,keys))
