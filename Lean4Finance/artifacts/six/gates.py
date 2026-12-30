from compare import *
def audit():
 d=read(O/'scores.json')
 old=read(H/'results.json')
 assert sha(H/'results.json')==d['baseline'] and sha(O/'submission.json')==d['run']
 assert sha('Verified.lean')==read(O/'submission.json')['lean'] and lean()[0]==Path('Verified.lean').read_text()
 out=[];facts=[]
 for item in d['cases']:
    k=item['key'];before=next(b for b in old['cases'] if b['k']==k)
    assert item['before']['rows']==len(before['claims'])
    # Same formal-only metric as P0-4e. Cross-check second reviewer separately.
    og={z[0]:z[1] for z in before['proofs']}
    ng={name:g['formal'][0] for name,g in item['goals'].items()}
    assert len(og)==before['claimed']
    a=read(O/(k+'.json'));assert a['text']==textdoc(k)
    assert a['math']==numeric(k)
    errors=[s for s in item['formatNotes'] if 'unresolved dependency' in s]
    raw=read(A/(k+'-final.json'))['result']
    for r in item['rows']:
        assert r['claim'] in raw or json.dumps(r['claim'],ensure_ascii=False)[1:-1] in raw,(k,r['id'])
        assert all(blocks(k)[n]==s for n,s in r['citations'])
    pair=[]
    for t in item['topics']:
        direct=t['direct'];hits=list(t['math'][2])
        assert all(n in ng for n in hits)
        pair.append(dict(case=k,topic=t['topic'],id=t['id'],oldSemantic=t['old'],currentSemantic=t['current'],prior=t['shadow'],now=t['math'][1],second=t['b'][3],sameID=t['confirmed'],strict=t['strict'],anySubject=bool(t['a'][2] or t['b'][2]),rowsA=t['a'][2],rowsB=t['b'][2],missingReason=t['math'][-1],formulaIDs=hits,allSupport=t['citedTopic']))
    facts+=pair
    dual=[x for x in pair if x['now']=='D' and x['second']=='D']
    out.append(dict(k=k,previous=len(og),previousFaithful=counted(v=='F' for v in og.values()),new=len(ng),newFaithful=counted(v=='F' for v in ng.values()),reviewerAndB=len(dual),unresolvedLinks=len(errors),countA=counted(t['a'][1]=='F' for t in item['topics']),countB=counted(t['b'][1]=='F' for t in item['topics']),structuralGaps=[(t['id'],t['topic']) for t in a['inventory'] if not t['rows']],unanchored=[n for n,r in item['inputChecks'].items() if r[1]!='F']))
 metrics={key:sum(x[key] for x in out) for key in 'previous previousFaithful new newFaithful reviewerAndB unresolvedLinks countA countB'.split()}
 metrics.update(formalNew=counted(t['prior']!='D' and t['now']=='D' for t in facts),formalLost=counted(t['prior']=='D' and t['now']!='D' for t in facts),materialWithCitations=counted(t['allSupport'] for t in facts),formalRatings=counted(t['id']==11 and t['now']=='D' for t in facts),formalTargets=counted(t['id']==9 and t['now']=='D' for t in facts),rawMath=collections.Counter(t['now'] for t in facts))
 print(metrics)
 print([(row['k'],row['previousFaithful'],row['newFaithful'],row['reviewerAndB'],row['unresolvedLinks'],row['structuralGaps']) for row in out])
 seal(O/'quality.json',dict(byReport=out,total=metrics,topics=facts))

