from audit import *
from longdoc import scope
from pipeline import compact,verify
def prompt(k,ir,ar,g,r):
 emit(k,'review',guide+"""You are the independent semantic auditor. Re-read the source, not the modeler's intentions. Reject invented definitions, wrong sign, dates, scopes, fake equivalences, precision assumptions and output leakage. Check missing premises against all pages you see. For every result distinguish source error from model error. 'Verified' requires valid source meaning AND sufficient conditions. Treat refutation/ambiguity etc as valid audit outcomes with evidence. For all narrative claims judge if faithful AND cited evidence sufficient, and for every rule and t/o check judge if certified expression reflects author including necessary conditions. Check ALL variables including contextual headings. No alternative forecasts. JSON only:
{"claims":[[claimNumber,"F" or "P" or "X",brief reason]],"variables":[[name,"F" or "P" or "X",brief reason]],"results":[[id,"F" or "P" or "X",audit status,attribution,brief Chinese justification or missing condition,sourceLineIDs]],"topics":[[1to12,"F" or "P" or "X" or "M",material omissions or reasoning,sourceLineIDs]],"summary":"concise scope assessment"}.
F faithful including evidence, P partial, X erroneous, M missing. Results cover each r rule, t test and o observation queried. Status Verified Refuted Inconsistent Underdetermined Unsupported Ambiguous Unknown FormalizationError. Attribution SourceError CalculationError LogicalError Inconsistency Underdetermination Ambiguity FormalizationError VerificationLimitation None. A failed check is not automatically a source defect. Be terse, especially for repeated facts.\\n"""+compact(ir,ar,g,r)+'\nORIGINAL\n'+scope(k))
def judge(k):
 import secrets
 assert k.removeprefix('pair') in NEW
 p=D/k/'blind.json'
 if not p.exists():
    order=list('abcd');secrets.SystemRandom().shuffle(order);seal(p,order)
 g=result(k.removeprefix('pair'),'gold')
 for j,a in enumerate(read(p)):
    sub=result(k,a)
    emit(k,'judge'+str(j),guide+"""Keep your work concise, return a complete JSON within 4500 tokens. Blind, strict independent evaluation. Examine this anonymous submission against the primary source and an earlier independent provisional reference (which may contain errors). Do not rewrite. Only accept legible, matching citations including scope and conclusion. Do NOT penalize a correct decision of missing premises, ambiguity or non-identification. JSON only:
{"topics":[[area1to12,F/P/X/M]],"findings":[[ONE-BASED finding index,F/P/X (faithfulness incl citations),matching reference property ids array,correct status boolean,correct attribution boolean,directly checked by actual mathematical calculation per cited evidence boolean,clearly warranted source defect boolean,short rationale]],"invalidReference":[[reference property id,reason]]}. Match precise properties not merely nearby topics. A direct check requires a valid calculation or grounded formal evidence for that exact proposition. Explicitly review every claimed certain defect. Identify erroneous reference properties. F full P partial X wrong M missing. Include EVERY submission finding. Stay concise.\nREFERENCE\n"""+js(g)+'\nSUBMISSION\n'+js(sub)+'\nORIGINAL\n'+source(k))
 print('blind',k)
def inventory():
 for p in sorted(A.glob('*.json')):
    k,q=p.stem.split('-',1)
    try:
        x=result(k,q) if q!='program' else {}
        print(k,q,read(p)['model'],{n:len(v) for n,v in x.items() if isinstance(v,(dict,list))})
    except Exception as e:print(k,q,str(e)[:220])

def trace(k,ir):
 if k=='sigma2':k='sigma'
 if k not in OLD:return []
 c=read(ROOT/'workbench/public/data'/f'{k}.json');assert c['sourceHash']==ir['source']
 by=collections.defaultdict(set)
 for name,r in ir['vars'].items():
    for x in r['obs']:by[x['block']].add(name)
 for r in ir['rules']+ir['tests']:
    for i in r['ids']:by[i].add('@'+r['id'])
 rows=[]
 for r in c['rows']:
    m=sorted(set().union(*(by[i] for i in r['citations'])))
    rows.append(dict(id=r['id'],parents=r['parents'],claim=r['claim'],ids=r['citations'],candidates=m,scope='shared_evidence_only' if m else 'no_model_link'))
 return rows
def usage(k,q):
 r=read(A/f'{k}-{q}.json')
 return dict(stage=q,model=r['model'],seconds=round(r['finish']-r['start'],2),usage=r['usage'],cost=r['cost'],session=r['session'],prompt=r['prompt'],sha=sha(A/f'{k}-{q}.json'))
def finish(k):
 import cert
 verify(k)
 d=D/k;ir=read(d/'ir.json');ar=read(d/'local.json');g=read(d/'global.json');receipt=cert.run(k,ir,ar,g)
 assert receipt==read(d/'kernel.json')
 index=read(d/'index.json');rep=result(k,'d');rev=result(k,'review')
 links=trace(k,ir)
 by={str(r[0]):r for r in rev['results'] if len(r)>=6}
 vm={str(r[0]):r for r in rev['variables'] if len(r)>=3}
 mentions={r['id']:r['names'] for r in ir['tests']+ir['rules']}
 def bound(ids):return all(type(n)==int and 0<=n<len(blocks) for n in ids) and bool(ids)
 blocks=doc(k)['blocks']
 records={}
 for n in list(mentions)+[q for q in g['queries'] if q not in mentions]:
    item=by.get(n);outcome=g['queries'].get(n,{});names=mentions.get(n,outcome.get('names',[]))
    local=ar.get(n,{});bad=[x for x in names if vm.get(x,[0,'-'])[1]!='F']
    rec=dict(review=item,variablesPending=bad,globalStatus=outcome.get('status'),center=local.get('value'))
    if not item or not bound(item[5]) or item[1]!='F' or bad:
        rec.update(status='FormalizationError' if item and item[1]=='X' else 'Unknown',cause='FormalizationError' if item and item[1]=='X' else 'VerificationLimitation')
    elif item[2] in ['Unsupported','Ambiguous','FormalizationError','Unknown']:
        rec.update(status=item[2],cause=item[3])
    elif outcome.get('status')==item[2]:
        rec.update(status=item[2],cause=item[3])
    elif n.startswith('r') and item[2]=='Verified' and local.get('value') is True:
        rec.update(status='Verified',cause='None',localOnly=True)
    else:rec.update(status='Unknown',cause='VerificationLimitation')
    records[n]=rec
 for i,(kind,name,msg,v) in enumerate(ir['errors']):
    records['blocked'+str(i)]=dict(status='FormalizationError',cause='FormalizationError',kind=kind,item=name,reason=msg)
 # Dependency closure reports possible impact, never a world excluding inconvenient premises.
 edges=collections.defaultdict(set)
 for r in ir['rules']+ir['tests']:
    a,b=(r['outputs'],r['inputs']) if r['id'].startswith('r') else (r['inputs'],r['outputs'])
    for x in a:edges[x].update(b)
 for c in g['all']+g['premises']:
    if c.get('core'):
        reached=set(x for key in c['core'] for x in g['catalog'][key]['names']);queue=list(reached)
        while queue:
            for n in edges[queue.pop()]-reached:queue.append(n);reached.add(n)
        c['impact']=sorted(reached);c['priceOrReturn']=sorted(n for n in reached if ir['vars'][n]['role'] in ('target','return'))
        c['dropProofs']=all(row[1] for row in c['removals'].values()) and c['minimal']
 allIds=set(mentions)|set(g['queries'])
 metrics=dict(claims=len(ir['claims']),variables=len(ir['vars']),rules=len(ir['rules']),tests=len(ir['tests']),errors=len(ir['errors']),links=len(links),formal=len(records),verifiedClaims=sum(1 for z in ir['claims'] if any(str(y[0])==str(z['id']) and y[1]=='F' for y in rev['claims'])),complete=len({x[0] for x in rev['topics'] if x[1]=='F'}),reviewMissing=sorted(allIds-set(by)),statuses=collections.Counter(x['status'] for x in records.values()),witnesses=len(index['bundles']),counterexamples=sum(x.endswith('.violated') for x in index['bundles']))
 packet=dict(input=doc(k),format=file(k).suffix,ir=ir,ar=ar,solver=g,index=index,receipt=receipt,review=rev,findings=rep,records=records,links=links,metrics=metrics,freeze=read(d/'freeze.json'),sessions=[usage(k,t) for t in [('design2' if (A/(k+'-design2.json')).exists() else 'design'),'d','review']])
 if (d/'sections.json').exists():packet['sections']=read(d/'sections.json')
 seal(d/'report.json',packet)
 print('FINISHED',k,metrics,'receipt',receipt['count'])

