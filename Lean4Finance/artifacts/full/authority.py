"""End-to-end checks on concrete archived jobs and kernel receipts only."""
from audit import *
import model,solve,cert
import z3 as Z
def keys():
 ids=['alba','henry','iowa','sigma2','pairbirling','pairzacks','pairmorning','excel']
 ids+=sorted(p.name for p in D.glob('u*') if (p/'report.json').exists())
 return ids
def check_one(k):
 from acceptance import checkcache
 checkcache(k)
 d=D/k;h=d/'replay';view=read(d/'final.json');g=view['solver'];ir=view['ir']
 assert g['catalog']==read(h/'global.json')['catalog']
 assert ir==read(h/'ir.json') and view['ar']==model.local(ir)
 assert view['receipt']==cert.run(k+'/replay',ir,view['ar'],g) and view['index']==read(h/'index.json')
 assert len(view['sessions'])==3 and all(x['model']==['MiniMax-M4'] for x in view['sessions'])
 assert len(view['review']['topics'])==len(view['findings']['topics'])==12
 assert (A/f'{k}-faith.json').exists() and result(k,'faith')==view['finalReview']
 assert len(view['input']['blocks'])==len(doc(k)['blocks'])
 assert set(ir['vars'])==set(view['properties']['registry'])
 assert all(v['role'] in ('input','assumption') for n,v in ir['vars'].items() if 'o_'+n+'_0' in g['base'])
 assert all('o_'+n+'_'+str(j) in g['base'] for n,v in ir['vars'].items() for j,_ in enumerate(v['obs']) if v['role'] in ('input','assumption'))
 for n,v in ir['vars'].items():
    for o in v['obs']:
        a,b=o['span'];assert docblocks(view,o['block'])[a:b]==o['token']
 atoms,_,_,_,catalog=solve.symbolic(ir)
 assert set(atoms)==set(g['disclosures'])
 assert catalog==g['catalog']
 count=0
 def validate(witness,indices):
    nonlocal count
    vals=g['worlds'][witness];count+=1
    for idx in indices:
        if idx.startswith('o_'):
            n=catalog[idx]['names'][0];o=ir['vars'][n]['obs'][int(idx.split('_')[-1])]
            assert abs(model.F(vals[n])-model.F(o['value']))<=model.F(o['radius'])
        else:
            r=next(r for r in ir['rules'] if r['id']==idx)
            c=model.Context(ir,vals);assert c.relation(r)[0] and all(g for g,t in c.guards)
 for group in ['all','premises']:
    for j,c in enumerate(g[group]):
        if c['status']=='sat':
            validate(c['witness'],g['base' if group=='premises' else 'disclosures'])
            assert group in view['index']['bundles']
        if c['status']=='unsat':
            ids=c['core'];s=Z.SolverFor('QF_NRA');s.set(timeout=9000);s.add(*[atoms[n] for n in ids])
            assert s.check()==Z.unsat
            if c['minimal']:
                assert c['dropProofs']
                for n in ids:validate(c['removals'][n][1],[x for x in ids if x!=n])
 violations=0;two=0
 for n,q in g['queries'].items():
    if q.get('consistent')!='sat':
        assert q['status'] in ('Unknown','Inconsistent')
        continue
    if q.get('subject'):
        assert all(q['subject'] not in catalog[i]['names'] for i in q['premises'] if i.startswith('o_'))
    for f in ('holds','violated','different'):
        item=q.get(f)
        if item and item[0]=='sat' and item[1]:
            v=item[1];validate(v,q['premises'])
            bundle=view['index']['bundles'][n+'.'+f]
            assert bundle['world']==v and set(bundle['proofs'])==set(q['premises'])|{'conclusion'}
            if f=='violated':violations+=1
            if f=='different':assert g['worlds'][q['first']][q['subject']]!=g['worlds'][v][q['subject']]
    if q['status']=='Underdetermined':
        two+=1;assert q['holds'][1]!=q['violated'][1] and q['holds'][1] and q['violated'][1]
 assert violations==view['metrics']['counterexamples']
 for x,folder,stem,pre,statements in [(view['properties'],d,'Bridges','Bridges',view['properties']['properties']),(view['bounds']['receipt'],h,'Bounds','Bounds',view['bounds']['certificates'])]:
    if statements:
        assert x['sha']==sha(folder/(stem+'.lean')) and x['log']==sha(folder/(stem+'.log'))
        log=(folder/(stem+'.log')).read_text()
        assert x['sha'] in log and 'sorry' not in log and 'error:' not in log
        for r in statements:assert "'"+pre+"."+r['id']+"' " in log
 if g['all'][0]['status']=='unsat':
    assert len(view['sourceReview'])==len(g['all'])
    assert all(c.get('adjudication') and c['adjudication'][3] for c in g['all'])
 if k=='pairmorning':
    e=read(d/'periods.json')
    assert sha(d/'Periods.lean')==e['proof'] and sha(d/'Periods.log')==e['log']
    assert e['source']==sha(file(k))
 metrics=view['metrics']
 return dict(sha=sha(d/'final.json'),source=sha(file(k)),pages=view['input']['pages'],vars=metrics['variables'],rules=metrics['rules'],tests=metrics['tests'],errors=metrics['errors'],mapped=metrics['links'],witnesses=count,negatives=violations,nonunique=two,kernel=view['receipt']['count'],bridges=metrics['bridges'],contradictions=metrics['contradictions'],premises=g['premises'][0]['status'],all=g['all'][0]['status'],minimal=metrics['cores'],modelFaith=metrics['fidelity'],graded=metrics['statuses'])
def docblocks(v,i):return v['input']['blocks'][i][2].replace('−','-')
def run(mode):
 complete={}
 for k in keys():
    if mode=='partial' and not (D/k/'final.json').exists():continue
    complete[k]=check_one(k)
    print(k,complete[k]['witnesses'],complete[k]['negatives'],flush=True)
 if mode=='partial':return
 assert sum(v['mapped'] for v in complete.values())==1401
 assert len(set(v['source'] for v in complete.values()))==len(complete)>=10
 assert read(D/'excel/input.json')['workbook']['count']==1699
 assert all(len(v['topics'])==12 for v in [result(k,'gold') for k in NEW])
 assert all(sha((A/n) if n.endswith('.txt') else (BASE/'locked'/n))==v for n,v in read(BASE/'rerun.json').items())
 comparison=read(BASE/'comparison.json')
 for k in NEW:
    assert read(BASE/'registration.json')[k][0]==sha(file('pair'+k))
    assert all(row['reviewed'][0]==row['reviewed'][1] for row in comparison['cases'][k]['rows'])
    assert read(A/(k+'-gold.json'))['finish']<read(A/('pair'+k+'-design.json'))['start']
    assert all(len(set(row['sessions'][i]['model']))==1 for row in comparison['cases'][k]['rows'] for i in [0,1])
 assert set(r['arm'] for r in comparison['total'])==set('ABCD')
 ui=read(ROOT/'workbench/build/full-qa.json')
 assert set(complete)<=set(x[0] for x in ui)
 assert any(r[:2]==['finlean@finlean-local','1.4.0'] and r[2] for r in read(BASE/'logs/plugin.txt'))
 assert sum(len(y) for y in read(BASE/'supplement.json').values())==27
 assert sum(x['reviewed'][0] for x in comparison['total'])==391
 assert [x['discovery'][0] for x in comparison['total']]==[83,86,83,98]
 assert any('finlean:global' in json.loads(f.open().readline()).get('skills',[]) for f in (BASE/'logs').glob('finish-pair*.jsonl'))
 seal(BASE/'verified.json',dict(cases=complete,comparison=sha(BASE/'comparison.json'),supplement=sha(BASE/'supplement.json'),ui=ui))
 print('FINAL_AUDIT_OK',len(complete))

