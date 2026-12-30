from audit import *
from sem import call
import concurrent.futures as cf
from longdoc import scope
def retry(k):
 d=D/k;label=k+'-review';ir=read(d/'ir.json');g=read(d/'global.json')
 for ext in ['txt','json','syntax']:
    p=A/(label+'.'+ext)
    if p.exists():p.rename(A/(label+'-failed-'+str(time.time_ns())+'.'+ext))
 items=[(x['id'],x['title'],x['a'],x['op'],x['b'],x['ids']) for x in ir['rules']+ir['tests']]
 v=[[n,x['metric'],x['period'],x['unit'],x['role'],[[y['block'],y['token']] for y in x['obs']]] for n,x in ir['vars'].items()]
 queries=[[n,y['status'],y['desc'],y['ids']] for n,y in g['queries'].items()]
 emit(k,'review',guide+"""Concise isolated independent semantic review of admitted model, with a hard need to avoid truncation. Keep your response compact. JSON only. For each admitted variable and claim grade F faithful and sufficient citations, P partial, X wrong. For every r, t and o_ relation check fidelity against original including scope and basis. For each of 12 coverage areas assess the claim set, M means missing. Include empty reason "" when clear. Format {"claims":[[claimID,"F/P/X",shortReason]],"variables":[[name,"F/P/X",shortReason]],"results":[[id,"F/P/X","Verified/Refuted/Inconsistent/Underdetermined/Unsupported/Ambiguous/Unknown/FormalizationError","None/CalculationError/LogicalError/Inconsistency/Underdetermination/Ambiguity/FormalizationError/VerificationLimitation",shortReason,ids]],"topics":[[topicID,"F/P/X/M",shortReason,ids]],"summary":"short Chinese summary"}. Use exactly ONE allowed value per field. Use short reasons <10 characters each. No extended reasoning. Source ids integer array. No score leakage.\n"""+js(dict(claims=ir['claims'],variables=v,tests=items,queries=queries))+'\nORIGINAL\n'+scope(k))
 call(label)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2) as pool:list(pool.map(retry,sys.argv[1:]))
