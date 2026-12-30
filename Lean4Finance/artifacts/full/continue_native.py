from native import *
import concurrent.futures
def handle(old):
 k=store_source(file(old))
 lock=first_ok(k)
 print(old,lock and len(lock['goals']),flush=True)
 part=prove(k,lock) if lock else 'Spec3'
 print('DONE',old,part,flush=True)
 (D/k/'choice.txt').write_text(part)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as p:list(p.map(handle,['pairbirling','pairzacks','alba']))
