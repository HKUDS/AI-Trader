"""Recover a terminal failed non-experimental delivery. Retain original request/response."""
from audit import *
from sem import call
def shorter(label):
 assert not label.startswith('pair')
 for ext in ['txt','json','syntax']:
    p=A/(label+'.'+ext)
    if p.exists():p.rename(A/(label+'-failed-'+str(time.time_ns())+'.'+ext))
 text=max(A.glob(label+'-failed-*.txt')).read_text()
 seal(A/(label+'.txt'),'Previous response exceeded transport limits or invalid syntax. You must give a concise complete valid JSON response, keep under 3000 output tokens. Think and write briefly, keep all listed fields, no arbitrary statement limit. Focus on the material argument.\n'+text)
 call(label)
if __name__=='__main__':shorter(sys.argv[1])
