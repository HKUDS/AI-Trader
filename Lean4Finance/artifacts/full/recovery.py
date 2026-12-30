from audit import *
from sem import call
from run_default import host
from batch import batch
def compact(k):
 p=A/(k+'-design.txt')
 emit(k,'design2',"Your previous transport failed without a usable complete JSON object. Return a concise model within 6000 output tokens to avoid truncation. Focus on key material mechanisms, input accuracy and output derivability. Keep all source line numbers exact, use numbers for topic ids. Avoid verbosity.\n"+p.read_text())
 call(k+'-design2')
if __name__=='__main__':
 k=sys.argv[1]
 if k=='sigma2':
    (D/k).mkdir(exist_ok=True)
    for n in ['input.json','source.pdf']:
        if not (D/k/n).exists():shutil.copyfile(D/'sigma'/n,D/k/n)
    for x in ['json','txt']:
        if not (A/f'{k}-design.{x}').exists():shutil.copyfile(A/f'sigma-design.{x}',A/f'{k}-design.{x}')
 else:compact(k)
 host('compute '+k)
 if k=='sigma2':batch([k+'-d',k+'-review'])

