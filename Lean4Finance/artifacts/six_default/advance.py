from run_default import *
from sem import call
def go():
    targets={'read':'edit','math':'refine','edit':'final','refine':'finish'}
    work=[f'{k}-{s}' for k in cases for s in ('edit','refine','final','finish')]
    def ready(label,ext='json'):return Path('sessions',label+'.'+ext).is_file()
    queue={};start=time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        while True:
            for name in list(queue):
                if queue[name].done():queue.pop(name).result()
            todo=[n for n in work if not ready(n) and n not in queue]
            if not todo and not queue:break
            if time.monotonic()-start>2200:raise TimeoutError('see saved sessions')
            unprepared=[(k,t) for k in cases for s,t in targets.items() if ready(k+'-'+s) and not ready(k+'-'+t,'txt')]
            if unprepared and len(queue)<5:
                host('nextbatch')
            for name in todo:
                if ready(name,'txt') and len(queue)<5:queue[name]=pool.submit(call,name)
            time.sleep(3)
    host('check')
if __name__=='__main__':go()
