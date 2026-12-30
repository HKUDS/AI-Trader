"""Offline replay of the frozen data and Lean receipts. Python 3 standard library only."""
from audit import *
from proof import emit
def check():
 v=read('verified.json');cert=read(R/'freeze.json');assert sha(R/'freeze.json')==v['source']
 assert emit()==Path('Shared.lean').read_text() and sha('Shared.lean')==v['lean']
 raw=Path('Shared.log').read_text()
 assert raw.startswith('sha256 '+v['lean']) and raw.endswith('exit 0\n') and sha('Shared.log')==v['log']
 assert not re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b',emit())
 assert v['theorems']==[x['name'] for x in cert['items']]==re.findall(r"'Shared\.(\w+)' (?:does not depend on any axioms|depends on axioms)",raw)
 assert len(v['theorems'])==30 and all(set(r.split(', '))<={'propext','Classical.choice','Quot.sound'} for r in re.findall(r'depends on axioms: \[([^\]]+)\]',raw))
 a=read(A/'blind.json');m=read(R/'meta.json');facts=read(R/'holdout.json')
 assert sha(A/'blind.txt')==a['prompt'] and m['blind']==sha(A/'blind.json') and m['protocol']==sha('protocol.json') and m['facts']==sha(R/'holdout.json')
 obs=json.loads(a['result'])['observations']
 assert len(facts)==len(m['bounds'])==225 and len({x['doc'] for x in facts})==28 and len(m['witness'])==70
 known={r['id']:r for r in facts};assert len(known)==len(facts)
 rawtext=(A/'blind.txt').read_text().splitlines()[2:]
 assert len(rawtext)==45
 for line in rawtext:
    key,*vals=line.split()
    assert [known[key+'-'+c]['value'] for c in 'ROPTN']==list(map(int,vals))
 for row in m['bounds']:
    fact=known[row['id']];y=fact['year'];q=fact['quarter'];metric=fact['metric']
    required=[f'{y}Q{i}Q{metric}' for i in ([q] if fact['period']=='Q' else range(1,q+1))]
    assert row['keys']==required and row['usd']==fact['value']*10**6
    assert abs(sum(m['witness'][k] for k in required)-row['usd'])<500000
 for k,x in m['witness'].items():
    if k.endswith('N'):assert x==m['witness'][k[:-1]+'P']-m['witness'][k[:-1]+'T']
 assert len(m['exact']['pairs'])==105 and all(known[z['ids'][0]]['value']==known[z['ids'][1]]['value'] for z in m['exact']['pairs'])
 assert len(m['exact']['profit'])==24 and all(x['values'][0]-x['values'][1]==x['values'][2] for x in m['exact']['profit'])
 reports={str(x['year'])+'Q'+str(x['q'])+'Y'+x['metric']:x for x in obs if x['kind']=='sum'}
 assert len(m['exact']['sums'])==50 and len(obs)==len(reports)==23
 assert all(x['ytd']-sum(x['values'])==x['diff'] for x in m['exact']['sums'])
 gaps={r['key']:r for r in m['exact']['sums'] if r['diff']}
 assert gaps.keys()==reports.keys() and all(abs(z['diff'])==1 for z in gaps.values())
 assert all(str(v['ytd']) in reports[k]['evidence'].replace(',','') for k,v in gaps.items())
 src=read(R/'sources.json');w=src['wuliangye'];q=read(R/'quarter.json')
 for row in w['ledger']+q['eps']:
    b,c,d=map(D,row['values']);assert b+c==d
 assert len(w['ledger'])==90 and len(q['eps'])==6 and w['annualOpinion']=='标准的无保留意见'
 assert len(w['expert'])==12
 for x in w['expert']:assert (abs(D(x['expertYi'])*10**8-D(x['exact']))<D('5e6'))==x['within']
 assert sum(not x['within'] for x in w['expert'])==1
 assert D(q['actual']['N'][0])-D(q['actual']['N'][1])==D(q['delta'])==D('168633074.71')
 assert q['rounded']=='1.7' and q['expert']==q['residual']=='1.8'
 assert sum(len(x) for x in src['moutai']['oldCells'].values())==90
 g=read(R/'groups.json');assert len(g['models'])==3 and len(g['groups'])==19 and len(g['engine'])==437
 for x in g['models'].values():
    a,b=[set(x['affected'][r])|{r} for r in ['F5','B27']]
    assert len(a|b)==33 and len(a&b)==3 and len(x['blocked'])==33
 assert len(read(R/'lineage.json')['raw'])==63
 print('Receipt + independent arithmetic OK: 225 facts, 14 shared quarterly identities, 23 offsets, 96 revisions, 12 comparisons, 437 formula cases, 30 theorems.')
if __name__=='__main__':check()
