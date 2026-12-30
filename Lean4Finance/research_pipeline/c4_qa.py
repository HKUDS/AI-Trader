"""Post-compilation audit using frozen real sources only. The generator never imports this module."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import subprocess,json,os,sys,re
from .c4_registry import registry,read
from .c4_graph import compile_report
from .c4_batch import OUT,ROOT,BASE
from .c4_document import packet,key,sha
from .c4_joint import verify_bridge_inputs
from .c4_lean import lean
from .verification_helpers import ALLOWED_AXIOMS
from .ontology import ensure,digest,PROJECT
from .store import write_json

def assessment(final=False):
    idx=read(OUT/'index.json');joint=read(OUT/'joint.json')
    programs=[];docs={};cat=registry();receipt=read(OUT/'receipt.json')
    ensure(key(joint)==idx['joint'] and key(receipt)==idx['receipt'] and key(cat)==idx['registry'],'release')
    stats=Counter();mismatch=[]
    inventory=read(BASE/'reading/index.json')
    for row in idx['reports']:
        h=row['source'];root=OUT/h
        f=read(root/'program.json');d=read(root/'document.json');candidate=read(root/'candidate.json')
        answer=read(BASE/'claims'/(h+'.json'))
        ensure(candidate['reply']==answer['result'] and not answer.get('is_error') and answer['type']=='result','host reply')
        ensure(candidate['packet']==sha(packet(d).encode()) and key(d)==f['document'] and f['source']==h and key(f)==row['program'],'frozen docs')
        ensure(h==digest(next((ROOT/'raw').glob(h+'.*'))),'local bytes')
        ensure(f==compile_report(d,candidate['reply'],cat),'host replay')
        ensure(f['host'] and f['date']!='unknown' and d['blocks'] and not d['review'],'source '+h)
        docs[h]=d;programs.append(f)
        stats['blocks']+=len(d['blocks']);stats['unread']+=len(d['unread']);stats['notes']+=len(d['notes'])
        stats['pending']+=len(f['pending']);stats['gaps']+=len(f['gaps']);stats['host']+=len(f['host'])
        stats['properties']+=len(f['properties'])
        if d['kind']=='pdf':
            ensure(len(d['tables'])>=3 and d['lanes'] and d['notes'] and d['geometry'],'layout')
            for pg in d['pages']:
                ids=[k for b in d['blocks'] if b['loc']['page']==pg['number'] for k in b['loc']['tokens']]
                ensure(sorted(ids)==list(range(len(pg['tokens']))),'token coverage')
                stats['tokens']+=len(ids)
            dated=compile_report(d,candidate['reply'],cat,f['date'])
            ensure(all(n['asOf']<=f['date'] for n in dated['nodes'].values() if n['origin']=='calculation'),'time leak')
            stats['asOfBranches']+=len(dated['rules'])
        else:
            ensure(all(b['loc']['xpath'] for b in d['blocks']),'html locator')
            ensure(not f['rules'] and any(g['why']=='missing_issuer_policy' for g in f['gaps']),'policy leak')
        for x in f['nodes'].values():
            if 'block' not in x:continue
            b=d['blocks'][x['block']];l,r=x['span']
            ensure(x['source']==h and x['quote']==b['text'][l:r] and ('bbox' in b['loc'] or 'xpath' in b['loc']) and x['unit']==cat['concepts'][x['concept']]['unit'],'anchor')
            stats['observations']+=1
        for a,b,k in f['edges']:ensure(a in f['nodes'] and b in f['nodes'],'edge')
        for c in f['calls']:
            ensure(c['op'] in cat['operators'] and c['lean']==cat['operators'][c['op']]['lean'],'operation')
            for i in c['inputs']:
                if i.startswith('v'):stats['nested']+=1
                if f['nodes'][i]['tainted']:ensure(c['purpose']=='disclosure_change','goal feedback')
        ensure(f['status']=='insufficient_evidence' and f['gaps'],'false certification')
    verify_bridge_inputs(joint,programs)
    code,names=lean(programs,joint['relations']);spec=read(OUT/'obligations.json')
    ensure(spec['goals']==names and spec['inputs']=={f['source']:f['fingerprint'] for f in programs} and spec['bridges']==joint['relations'],'obligations')
    ensure(key(spec)==receipt['spec'] and sha(code.encode())==receipt['lean']==digest(OUT/'Replay.lean') and receipt['log']==digest(OUT/'check.log'),'Lean trace')
    ensure(set(names)==set(receipt['axioms']) and all(set(ax)<=ALLOWED_AXIOMS for ax in receipt['axioms'].values()),'axiom audit')
    # Held apart until after code and receipts have been reconstructed.
    saved=read(ROOT/'joint_validation.json');prior=read(ROOT/'source_audit.json')
    by={f['source']:f for f in programs}
    for r in saved['phillip']:
        if r['sha'] not in by:continue
        f=by[r['sha']];ns=[v for v in f['nodes'].values() if v['origin']=='pattern']
        if f['date']!=r['day']:mismatch.append([r['day'],'date',f['date']])
        for field,c,q in [('target','valuation.target_price','current'),('prev','valuation.target_price','previous'),('wacc','valuation.wacc','current'),('prevWacc','valuation.wacc','previous'),('g','valuation.terminal_growth','current'),('header','valuation.target_price','sidebar')]:
            vals={F(x['value']) for x in ns if x['concept']==c and x['qualifier']==q and x['value']!=None}
            if r[field]!=None:
                if vals!={F(r[field])}:mismatch.append([r['day'],field,sorted(map(str,vals))])
                else:stats[field]+=1
        ratings={x['quote'] for x in ns if x['concept']=='rating.label' and x['role']=='goal'}
        if ratings!={r['rating']}:mismatch.append([r['day'],'rating',sorted(ratings)])
        else:stats['rating']+=1
    for r in prior['reports']:
        if r['source_sha256'] not in by:continue
        f=by[r['source_sha256']]
        stats['primary']+=1
        if r['publisher']=='DBS':
            original=Counter((tuple(str(F(v)) for v in n['data']['box']),n['status']=='conflict') for n in r['nodes'] if 'box' in n['data'])
            new=Counter((tuple(z['box']),z['status']=='conflict') for z in f['controls'])
            ensure(original==new,'interval input or verdict discrepancy '+f['date'])
        else:
            for n in ('salesDelta','profitDelta'):
                x=r['claims'][n]
                if x.get('value') is None:continue
                q='revenue' if n=='salesDelta' else 'patmi'
                candidates=[v for v in f['nodes'].values() if v.get('concept')=='change.revision' and v['qualifier']==q]
                if not candidates:mismatch.append([r['slug'],n,'not located'])
    sums=idx['totals'];print(sums,dict(stats),'Lean',len(names),flush=True)
    print('differences',mismatch[:20],flush=True)
    if final:
        ensure({r['source'] for r in inventory}==set(by) and len(by)==22 and stats['primary']==6 and not mismatch,'coverage')
        ensure([sums[k] for k in ('families','cells','controls','conflicts','rules','later')]==[21,301,60,24,4,2],'scope')
        ensure({f['fingerprint'] for f in programs} <= {r['reference'] for r in names.values()},'report with no kernel statement')
        ensure(stats['asOfBranches']==2 and stats['nested'] and stats['properties'],'conditional paths')
        ensure(any(x.get('conditionalSplit',{}).get('aligned') for x in joint['relations']),'split')
        ensure(sum(x['kind']=='valuation.target_price' for x in joint['relations'])==16,'target chain')
        ensure(any(x['allowed'] and x['samePrinted'] for x in joint['relations']),'WACC bridge')
        ensure(len(registry('1.0.0')['concepts'])==92 and len(cat['operators'])==44,'release replay')
    detail=dict(stats=dict(stats),lean=len(names),observations=sums,discrepancies=mismatch,
        unknowns=dict(Counter(x['reason'] for f in programs for x in f['pending'])),
        bridgeReasons=dict(Counter(x['kind'] for x in joint['relations'])),
        operators=dict(Counter(x['op'] for f in programs for x in f['calls'])),index=key(idx),receipt=key(receipt))
    if final:write_json(OUT/'assessment.json',detail)
    return dict(programs=programs,joint=joint,docs=docs,proofs=names,lean=code,archive=True)
def render(payload):
    ui=PROJECT/'finlean-plugin/plugins/finlean/scripts/dynamic.html'
    (ROOT/'dynamic.html').write_text(ui.read_text().replace('__DATA__',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')))
def live():
    import zipfile
    version='1.1.1'
    items=json.loads(subprocess.check_output(['claude','plugin','list','--json']))
    plugins=[x for x in items if x['id']=='finlean@finlean-local' and x['enabled'] and x['version']==version]
    ensure(plugins and version in subprocess.check_output(['finlean','--version'],text=True),'installed version')
    bundle=PROJECT/'releases'/('finlean-'+version+'.zip')
    ensure(bundle.with_suffix('.zip.sha256').read_text().split()[0]==digest(bundle),'bundle digest')
    with zipfile.ZipFile(bundle) as z:
        for f in z.namelist():
            ensure(z.read(f)==(PROJECT/'finlean-plugin'/f.split('/',1)[1]).read_bytes(),'bundle drift')
    events=list(map(json.loads,(PROJECT.parent/'tmp/c4-accept/skill4.jsonl').read_text().splitlines()))
    commands=[t for x in events if x['type']=='assistant' for t in x['message']['content'] if t.get('type')=='tool_use']
    valid=[t for x in events if x['type']=='user' for t in x['message']['content'] if isinstance(t,dict) and t.get('type')=='tool_result' and not t.get('is_error')]
    order=[t['name'] for t in commands]
    ensure(order==['Bash','Read','Write','Bash'] and len(valid)==4 and not events[-1]['is_error'],'skill calls')
    ensure('finlean:audit' in events[0].get('slash_commands',[]) and commands[-1]['input']['command'].startswith('finlean compile'),'skill invocation')
    ensure('finlean-audit/'+version in events[-1]['result'],'skill version')
    reader=Path(commands[1]['input']['file_path']);writer=Path(commands[2]['input']['file_path'])
    ensure(reader.name=='input.txt' and reader.parent==writer.parent and writer.read_text()==commands[2]['input']['content'],'candidate file')
    skill,=list((BASE/'skill-release').glob('*/programs.json'))
    runs=read(BASE/'cli/results.json');joint=runs['joint'];ensure(joint['version']==version and joint['protocol']=='1.0.0' and joint['programs']==3,'version or joint')
    counts=[];html=[]
    for out in [skill.parent,*[BASE/'cli'/h for kind,h in runs['runs']],BASE/'cli'/joint['run']]:
        rr=read(out/'receipt.json');spec=read(out/'obligations.json');fs=read(out/'programs.json')
        ensure(rr['spec']==key(spec) and set(spec['goals'])==set(rr['axioms']) and rr['lean']==digest(out/'Replay.lean') and rr['log']==digest(out/'check.log') and rr['status']=='kernel_checked','plugin evidence')
        ensure(all(set(a)<=ALLOWED_AXIOMS for a in rr['axioms'].values()),'plugin axioms')
        for f in fs:
            ensure(f==compile_report(read(OUT/f['source']/'document.json'),(out/'claims.txt').read_text(),registry()) if len(fs)==1 else f['fingerprint']==spec['inputs'][f['source']],'plugin drift')
        html.append(str(out/'audit.html'))
        counts.append(dict(id=out.name,programs=len(fs),proofs=len(rr['axioms']),receipt=digest(out/'receipt.json')))
    env=dict(os.environ,NODE_PATH=str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'))
    (OUT/'browser.log').write_text(subprocess.check_output(['node','research_pipeline/check_c4.cjs',*html],text=True,env=env))
    print((OUT/'browser.log').read_text())
    write_json(OUT/'host.json',dict(host='Claude Code',browser=digest(OUT/'browser.log'),dashboard=digest(ROOT/'dynamic.html'),plugin=version,protocol=joint['protocol'],skill=order,
       bundle=digest(bundle),tests=counts,readPacket=digest(reader),writtenClaims=digest(writer),assessment=digest(OUT/'assessment.json')))
    print('Installed and replayed',version,'proof counts',[x['proofs'] for x in counts])

def catalogue_outputs(payload):
    import difflib
    from .ontology import norm
    grouped={};cat=registry()
    uses=Counter(c['op'] for f in payload['programs'] for c in f['calls'])
    for f in payload['programs']:
        for x in f['pending']:
            if x['reason'] not in ['unregistered','ambiguous_or_derived']:continue
            phrase=norm(x['phrase'])
            entry=grouped.setdefault(phrase,dict(status='quarantined',suggestions=[
                dict(alias=s,ids=cat['aliases'][s]) for s in difflib.get_close_matches(phrase,cat['aliases'],n=4,cutoff=.52)],sources=[]))
            entry['sources'].append(dict(source=f['source'],block=x['block'],quote=x['phrase']))
    write_json(OUT/'quarantine.json',grouped)
    write_json(OUT/'registry.json',dict(**cat,calls=dict(uses)))
    forms={}
    for f in payload['programs']:
        calls={c['id']:c for c in f['calls']}
        def form(i):
            if i not in calls:
                x=f['nodes'][i]
                return [x['concept'],x['unit'],x['role'],x['qualifier'],x.get('base')]
            c=calls[i]
            return [c['op'],c['version'],c['output'],[form(k) for k in c['inputs']]]
        for h in calls:
            tree=form(h)
            forms.setdefault(key(tree),dict(expression=tree,instances=[]))['instances'].append([f['source'],h])
    shared=sum(len(set(a for a,b in x['instances']))>1 for x in forms.values())
    ensure(shared and len(grouped)>0,'reusable formulas and quarantine')
    write_json(OUT/'forms.json',forms)
    print('Canonical typed formulas',len(forms),'multi-report',shared,'candidate groups',len(grouped))
