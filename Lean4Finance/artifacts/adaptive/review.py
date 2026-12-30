from run_default import *
import sem
def execute(which):
 ctrl=which=='control'
 if ctrl:
    import control
    control.configure()
    folder=control.inp
 else:folder=base/'sessions'
 def batch(jobs):
    jobs=[n for n in jobs if not (folder/(n+'.json')).exists()]
    if not jobs:return
    with concurrent.futures.ThreadPoolExecutor(3 if ctrl else 10) as pool:
        futures={pool.submit(sem.call,n):n for n in jobs}
        for done in concurrent.futures.as_completed(futures):
            try:done.result()
            except Exception as e:print('error',futures[done],str(e)[:210],flush=True)
    failed=[n for n in jobs if not (folder/(n+'.json')).exists()]
    if failed:raise RuntimeError(str(failed))
 import compare
 jobs=[k+'-'+s for k in cases for s in compare.flow(k)]
 if not ctrl:jobs.extend(x.stem for x in folder.glob("*-missing*.txt"))
 batch(jobs)
 for suffix in ['retry','extra']:
    host('control_fix' if ctrl else 'prepfix')
    need=[f.stem for f in folder.glob('*'+suffix+'.txt') if f.stem[:-len(suffix)] in jobs]
    if not need:break
    batch(need)
 host('control_score' if ctrl else 'scores')
if __name__=='__main__':execute(sys.argv[1])

