from run_default import *
from sem import call
def multiple(labels,limit):
    jobs=[name for name in labels if not Path('sessions/'+name+'.json').exists()]
    with concurrent.futures.ThreadPoolExecutor(limit) as pool:list(pool.map(call,jobs))
if __name__=='__main__':
    if not Path('output/submission.json').is_file():
        host('benchmark')
    multiple([k+'-'+s for s in ('judge','formal','check','loc') for k in cases],6)
    host('nowfix')
    multiple([p.stem for p in Path('sessions').glob('*retry.txt') if 'prior' not in p.name],4)
    host('assess_new')
    host('challenge')
    multiple([k+'-challenge' for k in cases],4)
    host('post')
    host('release')

