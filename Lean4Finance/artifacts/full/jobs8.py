from batch8 import *
def build(k):
 try:
    if not (A/(k+'-check8.txt')).exists():host('audit8 build '+k)
    assert (D/k/'analysis8.json').is_file()
    call(k+'-check8')
 except Exception as e: print('FAILED',k,str(e)[:140],flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(6) as threads:
    list(threads.map(build,sys.argv[1:] or [k for k in read('v8/map.json').values() if (A/(k+'-design.json')).exists()]))
