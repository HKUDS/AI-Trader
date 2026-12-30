from audit import *
def full(k):
 d=D/k
 r=read(d/'report.json')
 if not (d/'properties.json').exists():
    import properties
    properties.run(k)
 r['properties']=read(d/'properties.json')
 for row in r['review']['results']:
    if not isinstance(row,list) or not row:continue
    n=str(row[0])
    if n not in r['records']:continue
    v=r['records'][n]
    if len(row)==5 and isinstance(row[-1],list) and row[1] not in ('F','P','X'):
        v['review']=[n,'未标注',*row[1:]]
        if row[1]=='FormalizationError':v.update(status='FormalizationError',cause='FormalizationError')
    # Preserve unsupported findings, never imply a verified original opinion from calculation alone.
    if v.get('globalStatus') in ('Inconsistent','Unknown') and v['status']=='Verified':v.update(status='Unknown',cause='VerificationLimitation')
 r['metrics']['reviewMissing']=[n for n,v in r['records'].items() if not n.startswith('blocked') and not v.get('review')]
 r['metrics']['statuses']=collections.Counter(v['status'] for v in r['records'].values())
 r['metrics']['bridges']=len(r['properties']['properties'])
 r['metrics']['missingGrade']=[n for n,v in r['records'].items() if v.get('review') and v['review'][1] not in ('F','P','X')]
 r['metrics']['unreviewedInputs']=sorted(set(r['ir']['vars'])-set(str(y[0]) for y in r['review']['variables']))
 for name in ('premises','all'):
    for c in r['solver'][name]:
        if not c.get('core'):continue
        related=[r['records'].get(t) for t in c['core']]
        c['interpretationFlags']=[t for t,v in zip(c['core'],related) if v and (v['status']=='FormalizationError' or v.get('variablesPending') or not v.get('review') or v['review'][1]!='F')]
        varGrades={str(v[0]):v[1] for v in r['review']['variables']}
        c['interpretationFlags']+=sorted({n for t in c['core'] for n in r['solver']['catalog'][t]['names'] if varGrades.get(n)!='F'})
        c['cause']='Ambiguity' if c['interpretationFlags'] else 'Inconsistency'
 for n,q in r['solver']['queries'].items():
    q['scopeWarnings']=[t for t in q.get('premises',[]) if t.startswith('r') and (not r['records'][t].get('review') or r['records'][t]['review'][1]!='F')]
    if q.get('violated') and q['violated'][1]:q['certifiedNegative']=n+'.violated' in r['index']['bundles']
 r['rawHash']=sha(d/'report.json')
 seal(d/'view.json',r)
 print('VIEW',k,len(r['records']),len(r['metrics']['reviewMissing']),len(r['metrics']['missingGrade']),r['metrics']['bridges'])
