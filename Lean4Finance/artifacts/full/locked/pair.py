from audit import *
from sem import call
from run_default import host
import prompts,concurrent.futures as cf
def pre():
 lock=read(BASE/'registration.json')
 for orig in NEW:
    k='pair'+orig
    assert lock[orig][1]==sha(A/(orig+'-gold.json')) and lock[orig][0]==sha(file(orig))
    assert not list(A.glob('*-judge*.json'))
    (D/k).mkdir(exist_ok=True)
    for n in ['input.json','source.pdf']:
        if not (D/k/n).exists():shutil.copyfile(D/orig/n,D/k/n)
    prefix='Be concise, prioritize the decisive financial mechanisms. Return a COMPLETE compact answer within 4300 tokens. No fixed item count. Use brief wording, short names and exact integer line IDs. Think efficiently.\n'
    for name in ['program','design']:
        emit(k,name,prefix+(A/(orig+'-'+name+'.txt')).read_text())
 seal(BASE/'rerun.json',{p.name:sha(p) for p in [BASE/f for f in ['pair.py','pipeline.py','sem.py','review.py','protocol.md','repeat.md','prompts.py','model.py','solve.py','cert.py']]+list(A.glob('pair*-design.txt'))+list(A.glob('pair*-program.txt'))})
def part(arg):
 k,typ=arg
 try:
    call(k+'-'+typ)
    if typ=='program':host('free '+k)
    else:host('compute '+k)
 except Exception as e:print('FAILED',k,typ,str(e)[:320],flush=True)
def through():
 with cf.ThreadPoolExecutor(6) as pool:
    list(pool.map(part,[('pair'+k,t) for k in NEW for t in ['program','design']]))
if __name__=='__main__':
 if sys.argv[1]=='pre':pre()
 else:through()
