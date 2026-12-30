from native import *
import concurrent.futures
def one(old):
 k=store_source(file(old))
 print(k,flush=True);design(k)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(one,['pairbirling','pairzacks','alba']))
