"""Materialize the latest audit independent of the sealed comparison and raw model artifacts."""
from audit import *
import quality,products,cert,model,solve
def create(k):
 d=D/k
 if not (d/'view.json').exists():quality.full(k)
 raw=read(d/'view.json')
 if not (d/'replay.json').exists():
    import replay
    replay.run(k)
 h=d/'replay';more=read(d/'replay.json')
 if not (h/'products.json').exists():products.run(k)
 r={**raw,'ir':read(h/'ir.json'),'solver':read(h/'global.json'),'ar':read(h/'local.json'),'receipt':read(h/'kernel.json'),'index':read(h/'index.json'),'checks':more,'bounds':read(h/'products.json'),'rawHash':sha(d/'report.json')}
 g=r['solver'];ir=r['ir']
 assert ir['source']==sha(file(k)) and raw['freeze']['ir.json']==sha(d/'ir.json')
 assert cert.run(k+'/replay',ir,r['ar'],g)==r['receipt']
 info=A/(k+'-scope.json')
 if info.exists():r['scope']=result(k,'scope')
 changes={v['name'] for v in more['changes']};bad={v[0] for v in more['flags']}
 for b in r['properties']['properties']:
    ids=set(x for dep in b['dependencies']+[b['subject']] for x in raw['solver']['catalog'][dep]['names'])
    b['historical']=bool(changes&ids)
 r['properties']['priorOnly']=bool(changes or more['additional'])
 original=r['records'];r['records']={}
 for n in [x['id'] for x in ir['rules']]+list(g['queries'])+[z for z in original if z.startswith('blocked')]:
    q=g['queries'].get(n,{})
    rec=dict(original.get(n,dict(status='Unknown',cause='VerificationLimitation',variablesPending=[])))
    if n.startswith('r') and n in g['catalog']:names=set(g['catalog'][n]['names'])
    else:names=set(q.get('names',[]))
    if (changes|bad)&names or n in more['changed'] or n.startswith('leave_'):
        rec.update(status='Unknown',cause='VerificationLimitation',basisChanged=True)
    if q:rec['globalStatus']=q['status']
    r['records'][n]=rec
 edges=collections.defaultdict(set)
 for rule in ir['rules']:
    for x in rule['outputs']:edges[x].update(rule['inputs'])
 for t in ir['tests']:
    for x in t['inputs']:edges[x].update(t['outputs'])
 vg={str(v[0]):v[1] for v in r['review']['variables']}
 for group in ('all','premises'):
    for idx,c in enumerate(g[group]):
        if 'core' not in c:continue
        scope={x for n in c['core'] for x in g['catalog'][n]['names']}
        queue=list(scope)
        c['interpretationFlags']=sorted(x for x in scope if vg.get(x)!='F' or x in bad|changes)
        for n in c['core']:
            if n.startswith('r') and (not original[n].get('review') or original[n]['review'][1]!='F'):c['interpretationFlags'].append(n)
        while queue:
            for n in edges[queue.pop()]-scope:scope.add(n);queue.append(n)
        c['impact']=sorted(scope);c['priceOrReturn']=sorted(n for n in scope if ir['vars'][n]['role'] in ('target','return'))
        c['dropProofs']=c['minimal'] and all(group+'.'+str(idx)+'.drop.'+n in r['index']['bundles'] for n in c['core'])
        if group=='all':
            c['certificate']=next((b for b in r['bounds']['certificates'] if b['core']==c['core']),None)
            c['adjudication']=next((a for a in r.get('scope',{}).get('issues',[]) if str(a[0])==str(idx+1)),None)
        c['cause']=c['adjudication'][1] if c.get('adjudication') else ('Ambiguity' if c['interpretationFlags'] else 'VerificationLimitation')
 for n,q in g['queries'].items():
    q['scopeWarnings']=[t for t in q.get('premises',[]) if t.startswith('r') and (not original[t].get('review') or original[t]['review'][1]!='F')]
    q['certifiedNegative']=n+'.violated' in r['index']['bundles']
    # Distinguish mathematical validity from review of all premises and source completeness.
    q['reviewPending']=bool(q['scopeWarnings'] or any(vg.get(x)!='F' or x in bad|changes for t in q.get('premises',[]) for x in g['catalog'][t]['names']) or ir['errors'] or ir['gaps'])
 m=r['metrics'];m.update(statuses=collections.Counter(v['status'] for v in r['records'].values()),bridges=sum(not b['historical'] for b in r['properties']['properties']),formal=len(r['records']),witnesses=len(r['index']['bundles']),counterexamples=sum(q['certifiedNegative'] for q in g['queries'].values()),cores=sum(bool(v.get('minimal')) for v in g['all']),contradictions=len(r['bounds']['certificates']))
 # Preserve empty or malformed review fields visibly.
 for x in r['review']['topics']:
    if len(x)==3:x.append([])
 for x in r['findings']['findings']:
    if not isinstance(x[2],list):x[2]=[]
 r['files']={n:sha(h/n) for n in ('ir.json','global.json','Audit.lean','Audit.log','Bounds.lean','Bounds.log') if (h/n).exists()}
 r['archive']=sha(d/'view.json')
 seal(d/'current.json',r)
 print('PUBLISHED',k,r['receipt']['count'],m['bridges'],m['cores'],m['counterexamples'])

