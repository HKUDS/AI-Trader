from audit import *
from run_default import host
from sem import call
import concurrent.futures as cf
def monitor():
 todo={}
 for k in ['pair'+x for x in NEW]:
    for q in list('abcd')+['review']+['judge'+str(i) for i in range(4)]:
        todo[k+'-'+q]=[A/(k+'-'+q+'.txt')]
    todo['judge '+k]=[A/(k+'-'+q+'.json') for q in 'abcd']
 for k in ['pair'+x for x in NEW]+['alba','iowa','henry','sigma2','excel','zacks']:
    todo['finish '+k]=[A/(k+'-'+q+'.json') for q in ['d','review']]
 def doit(name):
    print('started',name)
    try:
        if ' ' in name:host(name)
        else:call(name)
        print('completed',name)
    except Exception as e:print('FAILED',name,str(e)[:200])
 with cf.ThreadPoolExecutor(6) as pool:
    while todo:
        for n,files in list(todo.items()):
            if all(f.exists() for f in files):
                pool.submit(doit,n);del todo[n]
        time.sleep(4)
if __name__=='__main__':monitor()
