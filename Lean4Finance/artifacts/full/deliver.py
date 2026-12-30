"""Finalize evidence. Current packages keep historical failed cases out of newly uploaded sources."""
from audit import *
from assure import ready
def final(k):
 d=D/k
 if not (d/'validated.json').exists():ready(k)
 r=read(d/'validated.json');g=r['solver']
 if g['all'][0]['status']=='unsat':
    verdict=result(k,'adjudicate')
    for j,c in enumerate(g['all'],1):
        a=verdict.get('K'+str(j))
        if isinstance(a,list) and len(a)==4 and isinstance(a[2],str) and re.fullmatch(r'\[[0-9, ]+\]',a[2]):a[2]=json.loads(a[2])
        if isinstance(a,list) and len(a)==4 and isinstance(a[2],list) and all(isinstance(x,int) and 0<=x<len(r['input']['blocks']) for x in a[2]):
            c['adjudication']=[j]+a;c['cause']=a[0]
        else:c['adjudication']=None;c['cause']='VerificationLimitation'
    r['sourceReview']=verdict
 r['metrics']['models']=len(g['worlds'])
 r['metrics']['paired']=sum(q['status']=='Underdetermined' for q in g['queries'].values())
 r['metrics']['coverage']='部分模型，口径按原文逐项审查'
 r['versions']=dict(preliminary=sha(d/'report.json'),strict=sha(d/'validated.json'))
 r['limits']=['显示精度区间按末位半单位封闭处理。','独立前提不含原文目标价、评级和待推导回报。留一检查用于相容性，不证明独立推出。','文档外事实没有在本流程中核实。全文是否无遗漏仍需人工判断。','Lean 核验精确算式、具体状态、已生成的充要条件与部分乘除冲突。其余不可满足判定来自 Z3。']
 r['gradeHistory']={q:sha(A/f'{k}-{q}.json') for q in ('faith','review','scope','adjudicate') if (A/f'{k}-{q}.json').exists()}
 seal(d/'final.json',r)
 print('FINAL',k,len(g['queries']),len(g['worlds']),len(r.get('sourceReview',{})))
def collect():
 from authority import keys
 for k in keys():
    d=D/k
    if (d/'final.json').exists() or not (d/'report.json').exists() or not (A/f'{k}-faith.json').exists():continue
    if read(d/'replay.json')['after']=='unsat' and not (A/f'{k}-adjudicate.json').exists():continue
    final(k)
