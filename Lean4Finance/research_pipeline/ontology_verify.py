"""Build and certify source-grounded entries. Only frozen published observations are executed."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
import ast,json,re
from .ontology import (ART,VERSION,PROJECT,digest,ensure,operator,lookup,compatibility,arguments,arithmetic)
from .ontology_bindings import bind,read
from .store import Store,write_json,now
from .verification_helpers import Runner,ALLOWED_AXIOMS
from .verify_investment_chain import public_theorems

LEAN='ResearchCore/FinancialOntology.lean'
MODULE='ResearchCore.FinancialOntology'
SOURCE='registry.json'
RECEIPT='receipt.json'
LOGS=['Symbols.lean','Axioms.lean','registry_build.log','registry_symbols.log','registry_axioms.log']
ENGINE=['research_pipeline/ontology.py','research_pipeline/ontology_bindings.py','research_pipeline/ontology_verify.py',
        'research_v2/ontology/concepts.tsv','research_v2/ontology/operators.tsv','research_v2/finlean_recipes.json',
        'lean-toolchain','lake-manifest.json']

def dsl_index(s,d):
    # Index names and source fields only. Do not run historical stress recipes.
    ir=read(s.root,'finlean_ir.json')
    ensure(digest(s.root/'finlean_ir.json')==read(s.root,'verification/dsl_result.json')['manifest'],'frozen IR')
    links={}
    for doc in ir['reports']:
        slug=doc['slug'];table=d['bindings'][slug]
        ensure(doc['source']['hash']==d['reports'][slug]['version'],'IR vintage')
        ensure(set(table)==set(doc['observations']),'incomplete input mapping '+slug)
        sources={}
        for k,x in doc['observations'].items():
            y=d['observations'][table[k]]
            if x['value'] is not None:
                ensure(F(x['value'])==F(y['rawValue']),'source value drift '+slug+' '+k)
            sources[k]=dict(id=table[k],concept=y['concept'],qualifier=y['qualifier'])
            if k=='claim:buy_threshold':sources[k]['additional']=[slug+'/small']
        ids=set()
        r=doc['program']
        for text in [*r['bindings'].values(),*r['ops'],*r['cash'],*r['route'],r['comparison']]:
            if not isinstance(text,str):continue
            for x in ast.walk(ast.parse(text,mode='eval')):
                if isinstance(x,ast.Call):
                    ensure(isinstance(x.func,ast.Name),'DSL syntax')
                    ids.add(operator(d,x.func.id)['id'])
        route='valuation.'+r['valuation'].lower()
        ids.add(operator(d,route)['id'])
        links[slug]=dict(fields=sources,operators=sorted(ids),route=route)
    return links

def join_original_controls(s,d):
    """Rejoin all prior statement ratios by their actual PDF block identities."""
    by_block={v['anchors'][0]['block']:k for k,v in d['observations'].items() if v['channel']=='table'}
    by_inputs={(r['op'],*r['inputs']):r for r in d['calls']}
    links=[]
    for report in read(s.root,'source_audit.json')['reports']:
        if report['publisher']!='DBS':continue
        for n in report['nodes']:
            if 'box' not in n['data']:continue
            a,b,c=[by_block[report['claims'][t]['block']] for t in n['inputs']]
            is_growth=n['id'].startswith('yoy')
            op='accounting.growth' if is_growth else 'accounting.margin'
            call=by_inputs[(op,a,b) if is_growth else (op,b,a)]
            printed=d['observations'][c]
            ensure(call['output']==printed['concept'] and F(call['value'])==F(n['data']['implied']),'relation drift')
            ensure(not is_growth or d['observations'][b]['concept']==printed['base'],'growth of wrong series')
            links.append(dict(report=report['slug'],operator=op,check=n['id'],inputs=call['inputs'],output=c,
                              derived=call['value'],published=printed['value'],status=n['status']))
    return links

def generate(s):
    d=bind(s);d['dsl']=dsl_index(s,d)
    d['relations']=join_original_controls(s,d)
    by=defaultdict(list)
    for oid,x in d['observations'].items():
        by[x['concept']].append(oid)
        ensure(x['anchors'] and all(a.get('bbox') or a.get('xpath') for a in x['anchors']),'anchor '+oid)
    for cid,c in d['concepts'].items():
        links=by[cid]
        c['examples']=links
        c['coverage']=len({d['reports'][d['observations'][k]['report']]['family'] for k in links})
        c['origin']='reported' if links else 'library'
    usage=Counter(x['op'] for x in d['calls'])
    for key,op in d['operators'].items():
        op['executions']=usage[key]
        op['dslReports']=[slug for slug,info in d['dsl'].items() if key in info['operators']]
        op['leanHash']=digest(PROJECT/op['path'])
    d['counts']=dict(concepts=len(d['concepts']),grounded=sum(bool(c['coverage']) for c in d['concepts'].values()),
        operators=len(d['operators']),numericOperators=len(usage),calls=len(d['calls']),snapshots=len(d['reports']),
        families=len({r['family'] for r in d['reports'].values()}),observations=len(d['observations']),
        mapped=sum(len(k) for k in d['bindings'].values()),dsl=len(d['dsl']),ambiguous=sum(len(c)>1 for c in d['aliases'].values()))
    d['compatibility']=[]
    for a,b in [('dbs-may/revenue.2027','dbs-nov/revenue.2027'),('dbs-nov/forwardPE','dbs-nov/peg'),
                ('dbs-nov/backlog','dbs-nov/revenue.2028'),('inventory/profitDelta','blackwell/profitDelta'),
                ('inventory/target','psr-a403d3c6e067/oldTarget'),('dbs-may/pb.2027','dbs-may/peg'),
                ('psr-a62f0a57fc24/target','psr-a62f0a57fc24/sidebar'),('dbs-may/yoy.revenue.2027','roll-forward/growth')]:
        d['compatibility'].append(dict(a=a,b=b,**compatibility(d['observations'][a],d['observations'][b])))
    return d

def audit_real(d):
    ensure(len(d['relations'])==60 and sum(r['status']=='conflict' for r in d['relations'])==24,'historical table coverage')
    ensure(len(d['reports'])==22 and d['counts']['families']==21 and len(d['excluded'])==2,'registry scope')
    ensure(len(d['dsl'])==6 and d['counts']['mapped']==99,'DSL coverage')
    ensure(sum(x['channel']=='table' for x in d['observations'].values())==301,'DBS tables')
    for x in d['compatibility']:ensure(not x['interchangeable'],'unsafe equality')
    for key in ('Sales','Revenue'):
        ensure(lookup(d,key)['candidates'][0]['id']=='finance.revenue','sales aliases')
    for key in ['P/E','P/B','growth','CAPEX','BUY']:
        ensure(lookup(d,key)['status']=='ambiguous','ambiguous '+key)
    for key in ('PATMI','Net Profit','adj. PATMI'):
        ensure(lookup(d,key)['status']=='resolved','attribution')
    ensure(len({lookup(d,k)['candidates'][0]['id'] for k in ['PATMI','Net Profit','adj. PATMI']})==3,'profits')
    obs=d['observations']
    ensure(obs['inventory/profitDelta']['precision']=='approximate' and obs['inventory/profitDelta']['value']=='-3','approx')
    ensure(obs['dbs-nov/backlog']['value']=='2500000' and obs['inventory/charge']['value']=='4500','currency')
    ensure(obs['psr-97a098b2da17/bps']['value']=='1/2','points')
    ensure(obs['PSR25/target']['value']==obs['psr-a403d3c6e067/target']['value'],'mirror')
    ensure(all(obs[x]['value'] is None for x in obs if obs[x]['precision']=='missing'),'missing')
    for k,ref in d['dsl'].items():
        ensure(set(ref['operators'])<=set(d['operators']),'operator links')
        for key,v in ref['fields'].items():ensure(v['id'].startswith(k+'/'),'cross issue')
    for row in d['calls']:
        key=row['op'];op=d['operators'][key]
        typ,vals=arguments(d,key,[obs[k] for k in row['inputs']])
        ensure(typ==row['output'] and str(arithmetic(op,vals))==row['value'],'call '+key)
    for coord in ('dbs-may/revenue.2027','dbs-nov/revenue.2027'):
        ensure(obs[coord]['concept']=='finance.revenue','same concept')
    ensure(obs['dbs-nov/spot']['asOf']>d['reports']['dbs-nov']['date'],'version boundary')
    ensure(len({x['id'] for x in d['operators'].values()})==len(d['operators']),'duplicate ID')
    return d['counts']

def lean_source(d):
    lines=['import '+MODULE,'open ResearchCore','set_option maxHeartbeats 1600000']
    # Ask Lean itself to type-check every registered symbol, including the polymorphic propositions.
    for k,op in d['operators'].items():
        t=' → '.join(['ℚ']*len(op['inputs'])+[{'buy':'Bool','pv':'Option ℚ'}.get(op['rule'],'ℚ')])
        if op['rule'] in ('either','both'):t='FinDSL.Status → FinDSL.Status → FinDSL.Status'
        if op['rule']=='typed':
            t={'logic.evaluate':'(Nat → FinDSL.Status) → FinDSL.Rule → FinDSL.Status',
               'logic.forced':'(ℚ → Prop) → (ℚ → Prop) → Prop',
               'logic.underdetermined':'(ℚ → Prop) → (ℚ → Prop) → Prop',
               'logic.contradiction':'SourceAudit.Cells → Prop'}[k]
        lines+=['-- '+k,'#check ('+op['lean']+' : '+t+')']
    def rat(x):
        z=F(x);return f'({z.numerator}/{z.denominator} : ℚ)'
    for i,q in enumerate(d['calls']):
        name=d['operators'][q['op']]['lean']
        call=name+' '+' '.join(map(rat,q['args']))
        lines+=['-- '+q['op']+' '+', '.join(q['inputs']),
                'example : '+call+' = '+rat(q['value'])+' := by decide +kernel']
    return '\n'.join(lines)+'\n'

def verify(s):
    data=generate(s);audit_real(data);ART.mkdir(exist_ok=True)
    rr=Runner(PROJECT,ART,'registry')
    rr.run(['lake','build',MODULE],'build')
    (ART/LOGS[0]).write_text(lean_source(data))
    rr.run(['lake','env','lean',str(ART/LOGS[0])],'symbols')
    ns=public_theorems(PROJECT/LEAN,MODULE)
    proofs=rr.audit(MODULE,ns,ART/LOGS[1])
    write_json(ART/SOURCE,data)
    write_json(ART/RECEIPT,dict(version=VERSION,verified=now(),registry=digest(ART/SOURCE),proofs=proofs,
       counts=data['counts'],files={k:digest(PROJECT/k) for k in ENGINE},logs={k:digest(ART/k) for k in LOGS},
       limits='Source-bound development data. No hidden-test score. Signatures do not establish all semantic mappings.'))
    print(json.dumps(data['counts']),len(proofs),'new Lean theorems')

def current(s):
    d=generate(s);audit_real(d)
    c=read(ART,RECEIPT)
    ensure(c['registry']==digest(ART/SOURCE) and read(ART,SOURCE)==d and c['counts']==d['counts'],'changed registry')
    ensure(c['files']=={k:digest(PROJECT/k) for k in ENGINE} and c['logs']=={k:digest(ART/k) for k in LOGS},'changed dependencies')
    ensure(lean_source(d)==(ART/LOGS[0]).read_text(),'trace mismatch')
    ensure(list(c['proofs'])==public_theorems(PROJECT/LEAN,MODULE) and all(set(xs)<=ALLOWED_AXIOMS for xs in c['proofs'].values()),'axioms')
    return d,c

if __name__=='__main__':
    s=Store()
    try:verify(s);current(s)
    finally:s.close()
