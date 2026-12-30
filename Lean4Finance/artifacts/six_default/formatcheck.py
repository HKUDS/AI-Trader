"""Prepare a fresh independent review only when mandatory output fields or IDs are missing.
Keep the first complete array for each portion of a review. Retain all attempts."""
from audit import *
import compare
def request(prefix=''):
 root=BASE.parent/'six/output' if prefix else O
 if not (root/'submission.json').exists():raise RuntimeError('Unsealed')
 for k in CASES:
    m=read(root/(k+'.json'))['math']
    for s in compare.stages:
        tag=prefix+s
        prompt=A/f'{k}-{tag}.txt';response=prompt.with_suffix('.json')
        if not response.exists():continue
        try:
            origO=compare.O;origResult=compare.result
            compare.O=root;compare.result=lambda k,s:result(k,prefix+s)
            compare.parse(k,s)
        except Exception as ex:
            print('Incomplete',k,s,str(ex)[:190])
            names=list(m['inputs'] if s=='loc' else m['goals'])
            ids=','.join(names)
            rules='For the inputs field use ALL '+str(len(names))+' exact IDs: '+ids+'. For rows include all 20 entries.' if s=='loc' else 'For goals grade ALL '+str(len(names))+' exact IDs: '+ids+'. Include all 12 topics with a goal ID array (use [] for N).'+(' Include all 20 claims.' if s!='formal' else '')
            emit(k,tag+'retry',prompt.read_text()+'\nOUTPUT FORMAT: '+rules+' No placeholders or omissions. Recheck ID spelling. Use JSON arrays as specified. Reply only with complete JSON.')
        finally:compare.O=origO;compare.result=origResult
def reconcile(k,s,base,who):
 retry=s+'retry'
 if not (A/f'{k}-{retry}.json').exists():return result(k,s)
 other=result(k,retry)
 try:r=result(k,s)
 except Exception:return other
 m=read(base/(k+'.json'))['math']
 for key in ('rows','inputs','topics','claims','links','goals'):
    if key not in other:continue
    expected=set(m['inputs'] if key=='inputs' else m['goals'] if key=='goals' else range(1,13 if key in ['topics','links'] else 21))
    def parsed(raw):
        items={}
        for item in raw:
            if not isinstance(item,list) or len(item)<3:continue
            if isinstance(item[0],list) and len(item[0])==1:item[0]=item[0][0]
            if not isinstance(item[0],(str,int)):continue
            i=int(item[0]) if str(item[0]).isdigit() else item[0]
            if i not in expected or i in items:continue
            if key in ('topics','links'):
                off=3 if key=='topics' else 1
                if len(item)<off+3 or item[off] not in ('D','N','B','R') or not isinstance(item[off+1],list) or not set(item[off+1])<=set(m['goals']) or (item[off]=='D' and not item[off+1]):continue
                if off==3 and (item[1] not in ('F','P','X','M') or not isinstance(item[2],list) or not all(str(x).isdigit() and 1<=int(x)<=20 for x in item[2])):continue
            elif item[1] not in ('F','P','X','B'):continue
            items[i]=item
        return items
    old=parsed(r.get(key,[]));new=parsed(other[key]);combined={**new,**old}
    r[key]=list(combined.values())
 return r
def bind_current():
 compare.result=lambda k,s:reconcile(k,s,O,'current')

