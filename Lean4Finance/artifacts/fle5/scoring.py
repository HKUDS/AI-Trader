"""Pure scoring of complete real verdicts. This does not execute a downloaded verifier or judge."""
from pipeline import *
def contract(v):
    rules=rubric(v);cfg=load(task(v)/'tests/grader_config.json')
    weights={r['id']:r['weight'] for r in rules if r.get('scored',r['role'].startswith('Scored'))}
    gates=cfg['hard_gates']
    assert len(rules)==21 and len(weights)==20 and sum(weights.values())==64 and weights['S15']==1
    assert set(weights)==set(r['id'] for r in rules)-{'G02'}
    assert set(gates)=={r['id'] for r in rules if r.get('critical')}
    return weights,gates
def evaluate(v,items,*,block_allocation=None):
    weights,gates=contract(v);ids=set(weights)|{'G02'}
    if len(items)!=len(ids) or set(i['id'] for i in items)!=ids:raise ValueError('expected all IDs once')
    if not all(type(i['pass']) is bool and type(i.get('na',False)) is bool for i in items):raise ValueError('non-boolean')
    na={i['id'] for i in items if i.get('na')};passed={i['id'] for i in items if i['pass']}
    if na&set(gates):raise ValueError('NA on active gate')
    live=set(weights)-na
    if not live:raise ValueError('no live scored items')
    denom=sum(weights[i] for i in live);earned=sum(weights[i] for i in live&passed)
    flags=['NA outside declared applicability: '+i for i in sorted(na-{'S15'})]
    if block_allocation is not None and (('S15' in na)==block_allocation):flags+=['S15 applicability mismatch']
    failed=sorted(set(gates)-passed)
    return dict(earned=earned,total=denom,exact=str(F(earned,denom)),ungated=round(earned/denom,4),
        gated=0.0 if failed else round(earned/denom,4),failed=failed,review=flags)
def jury(v,verdicts):
    if not verdicts:raise ValueError('unjudged, not a graded zero')
    scores=[evaluate(v,vote) for vote in verdicts]
    return dict(judges=scores,mean=sum(s['gated'] for s in scores)/len(scores))
def audit():
    records=[];maps={}
    for v in SIDES:
        path=task(v)/'tests/verify.py';tree=ast.parse(path.read_text())
        fns={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
        agg=fns['aggregate'];code=ast.unparse(agg)
        terms=['set(ids) != set(rules)','if not live:',"res[gid].get('na')",'earned / total','ungated if gate_pass else 0.0','round(gated, 4)']
        assert all(t in code for t in terms)
        src=path.read_text()
        assert 'agg = aggregate(rubric, judgment, hard_gates=grader_cfg.get("hard_gates"))' in src and 'rewards["reward"] = agg["gated"]' in src
        w,g=contract(v);cfg=load(V/('score-'+v+'.json'))
        assert g==cfg['gates']
        mapping=decode('map-'+v)
        nodes=load(V/('task-'+v+'.json'))['rules']
        assert len(mapping)==len(rubric(v)) and {m[0] for m in mapping}=={x['id'] for x in rubric(v)}
        lookup={x['id']:x for x in nodes}
        maps[v]=[]
        for id,related,kind,why in mapping:
            wrong=[i for i in related if i not in lookup or not lookup[i]['matched']]
            maps[v].append(dict(id=id,linked=related,classification=kind,note=why,unconfirmed=wrong))
        records.append(dict(variant=v,weights=w,gates=g,aggregateLines=[agg.lineno,agg.end_lineno],
            ast=sha(ast.dump(agg).encode()),loader=sha(ast.dump(fns['load_rubric']).encode()),
            raw=sha(path.read_bytes()),naBranch='aggregate checks bool, nonempty denominator and no NA on current gates',
            notInPrompt=[r['id'] for r in rubric(v) if r['not_in_prompt']]))
    a,b=records
    assert a['weights']==b['weights'] and a['ast']==b['ast'] and a['loader']==b['loader']
    assert not set(a['gates'])&set(b['gates'])
    changes={}
    for x,y in zip(rubric('short'),rubric('long')):
        diff=[k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)]
        assert set(diff)<={'critical','not_in_prompt'}
        if diff:changes[x['id']]=sorted(diff)
    result=dict(variants=records,changed=changes,commonDenominator=[64,63],union=sorted(set(a['gates']+b['gates'])),
        method='conditional on valid deliverables and complete judgments. No live votes in public package.')
    seal(V/'scoring.json',result);seal(V/'alignment.json',maps)
    print('same AST',a['ast'],'changes',changes)
    for v,m in maps.items():print(v,Counter(z['classification'] for z in m),'unconfirmed links',[(z['id'],z['unconfirmed']) for z in m if z['unconfirmed']])
    return a,b
if __name__=='__main__':audit()
