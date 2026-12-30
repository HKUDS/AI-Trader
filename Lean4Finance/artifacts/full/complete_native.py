from native import *
import concurrent.futures
def complete(old):
 k=store_source(file(old));p=D/k/'choice.txt'
 while not p.exists():
    if not any(Path('logs').glob('direct-progress.txt')):raise RuntimeError('worker unavailable')
    time.sleep(3)
 finish(k,p.read_text());note(k,'done')
 print(old,'complete',flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as p:list(p.map(complete,['pairbirling','pairzacks','alba']))
