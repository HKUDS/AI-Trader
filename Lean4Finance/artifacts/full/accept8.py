"""Real issuer-material acceptance. Assertions here are never in generation or diagnosis."""
from work8 import *
def check():
 rows={};sessions=set();counts=collections.Counter();supplement=[]
 ui=read(ROOT/'workbench/build/basis-all.json')
 assert len(ui)==10 and sum(t[1] for t in ui)==12 and sum(t[2] for t in ui)==7
 originals=read(BASE/'verified.json')['cases']
 assert len(originals)==10
 for old,k in ids8().items():
    d=D/k;src=sha(file(k));resultfile=V/'reports'/(src+'.json');v=read(resultfile);srcrows=doc(k)['blocks']
    assert v['source']==src==originals[old]['source']==sha(file(old))
    assert sha(D/old/'final.json')==originals[old]['sha']
    assert v['review']==parse_review(k) and v['review'].get('summary')
    assert len(v['claims'])>0 and len(v['newTests'])+len(v['newRules'])>0
    assert v['freeze']==sha(d/'frozen8.json')
    g=v['solver'];f=read(d/'frozen8.json')
    assert v['reviewSessions'][0]['sha']==f['design']
    for a in v['reviewSessions']:
        assert a['model']==['MiniMax-M4'] and a['session'] not in sessions and sha(A/(k+'-'+a['stage']+'.txt'))==a['prompt']
        sessions.add(a['session'])
    assert f['input']==sha(d/'input.json') and f['ir']['source']==src and f['ir']['claims']==v['claims']
    assert all(i not in {r['id'] for r in v['newRules']+v['newTests']} for i in [x['id'] for x in v['conditional']])
    assert not set(g['base'])&{x['id'] for x in v['conditional']}
    assert v['receipt']==cert.run(k,f['ir'],model.local(f['ir']),g)
    assert v['receipt']['count']>0
    assert v['evidence']==causes8.prove(d,v['probes'])
    assert all(all(0<=i<len(srcrows) for i in z['ids']) and z.get('assessment') and z['assessment'][0]!='unknown' for z in v['probes'])
    assert v['lean']['model']==(d/'Audit.lean').read_text()
    assert all(x['minimal'] for x in v['history']['rows'])
    for n in ('claims','vars','rules','tests','blocked','conditional','proved','probes'):
        counts[n]+=v['counts'][n]
    if v['regression']:
        rep=v['regression'];oldcores=read(D/old/'final.json')['solver']['all']
        assert [x['core'] for x in rep['rows']]==[c['core'] for c in oldcores]
        assert all(x['minimal'] and x['cause'] for x in rep['rows'])
        assert rep['sha']==src and rep['file']==read(V/'map.json')[old]
        if any(t['status']=='excluded' for t in rep['rows']):
            a=rep['jointProof']; assert a['count']==len(rep['union'])
            path=V/'consistency'/rep['file']
            assert a['sha']==sha(path/'Evidence.lean') and a['receipt']==sha(path/'Evidence.log')
            assert rep['combined']['status']=='sat'
            assert all(x['witness']['status']=='sat' for x in rep['rows'] if x['status']=='excluded')
    rows[old]=dict(run=k,hash=sha(resultfile),input=src,**v['counts'],issues=len(v['history']['rows']),review=sha(A/f'{k}-check8.json'))
    if file(k).suffix=='.xlsx':
        assert len(read(d/'sections.json'))==len(list(A.glob(k+'-read*.json')))
        assert sum(q[1]-q[0]+1 for q in read(d/'sections.json'))==len(srcrows)
        assert all(read(j)['model']==['MiniMax-M4'] for j in A.glob(k+'-read*.json'))
        book=read(d/'book.json')
        assert book['count']==1699 and book['counts']['match']==1640
        assert any(x['address'].endswith('!A28') and x['segment']=='auto' for x in book['labels'])
        assert any(x['address'].endswith('!M59') and x['status']!='阻断' for x in book['references'])
        assert book['formulas']['Valuation output!M59']['active']==['Input sheet!B59','Input sheet!B60']
        assert all(not t['recalc']['unverified'] and t['recalc']['formulas'] and all(x['verified'] for x in t['precision']) for t in rep['rows'])
        assert len(rep['union'])==23 and len(rep['rows'])==5
        assert any(y['status']=='excluded' for y in v['history']['rows'])
    if old=='pairbirling':
        assert len(rep['union'])==7 and len(rep['substitutions'])==2
        assert len(v['probes'])==2 and all(x['issuerTie'] and x['status']=='alternative' for x in v['probes'])
        assert all(len(z['filings'])==4 and all(t['published']<=z['cutoff'] and t['sha']==sha(V/f'issuer{i}.html') for i,t in enumerate(z['filings'])) for z in v['probes'])
        assert [round(x['perShare'],2) for x in v['probes']]==[30.27,62.39]
    if old=='pairzacks':
        assert v['probes'][0]['status']=='ambiguous' and v['probes'][0]['displayCompatible']
        assert rep['rows'][0]['status']=='ambiguous'
    if old=='pairmorning':
        assert any(x['kind']=='growthPeriod' and x['firstGrowthYearFits'] and x['years']==2 for x in v['probes'])
    if old.startswith('uaa'):
        assert [t['status'] for t in rep['rows']]==['propagated','direct','propagated','direct']
        assert {x['status'] for x in v['probes'] if x.get('period')=='FY2027(F)'}=={'sourceCandidate','roundingBoundary'}
        assert all(x.get('proof') for x in v['probes'])
 assert len(sessions)==20
 counts['excluded']=sum(x['status']=='excluded' for q in read(V/'regression.json').values() for x in q['rows'])
 assert counts['excluded']==7 and sha(V/'Applicability.lean') in (V/'Applicability.log').read_text()
 seal(V/'acceptance.json',dict(totals=counts,evidence=rows,ui=ui,old=sha(BASE/'verified.json'),regression=sha(V/'regression.json'),law=sha(V/'Applicability.lean')))
 print('P08 VERIFIED',counts)

