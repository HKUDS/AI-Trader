"""Advance actual sealed outputs once. Failed stages need diagnosis, not background restart."""
from audit import *
from sem import call
from run_default import host
import concurrent.futures as cf
def supervise():
 pending={}
 def add(k,phase,depends,cmd):
    pending[k+'-'+phase]=(list(A/(k+'-'+d+'.json') for d in depends),cmd)
 def schedule(k):
    if k=='excel':
        add(k,'join',['read'+str(i) for i in range(8)],lambda:(host('join '+k),call(k+'-design')))
    if k in NEW:
        if not (D/k/'free.json').exists():add(k,'free',['program'],lambda:host('free '+k))
        add(k,'judge',list('abcd'),lambda:host('judge '+k))
    add(k,'compute',['design'],lambda:host('compute '+k))
    for q in (['a','b','c']+['judge'+str(i) for i in range(4)] if k in NEW else [])+['d','review']:
        def do(q=q):call(k+'-'+q)
        pending[k+'-'+q]=([A/(k+'-'+q+'.txt')],do)
 for k in OLD+NEW+('excel',):schedule(k)
 def run(id,job):
    print('started',id,flush=True)
    try:job();print('finished',id,flush=True)
    except Exception as e:print('FAILED',id,str(e)[:320],flush=True)
 with cf.ThreadPoolExecutor(8) as pool:
    while pending:
        for name,(deps,fn) in list(pending.items()):
            if all(p.exists() for p in deps):
                pool.submit(run,name,fn);del pending[name]
        time.sleep(4)
if __name__=='__main__':supervise()
