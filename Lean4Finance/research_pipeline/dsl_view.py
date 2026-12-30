"""Public proof dashboard. Only commitments and aggregate scores, no evaluation inputs or keys."""
from pathlib import Path
from .verify_fin_dsl import *
from .build_source_lean_view import declarations
from .blind.public_checks import controls
from .blind import candidate_v2
UI=PROJECT/'research_pipeline/fin_dsl_ui'

def summary(s):
    docs,v=current(s)
    path=s.root/'verification'
    read=lambda name:json.loads((path/(name+'.json')).read_text())
    h,r,c,z=map(read,['hidden_H1_freeze','hidden_R1_freeze','hidden_H1_commit','hidden_H1_result'])
    guard(z['retired'] and z['freezeSha256']==c['frozen']==sha(path/'hidden_H1_freeze.json') and
          z['submission']==c['sha256'] and c['wrapper']==sha(PROJECT/'research_pipeline/blind/submit.py'),'receipt')
    guard(h['size']==z['total']==c['attempted']==sum(x['total'] for x in z['groups'].values()),'denominator')
    guard(h['groups']=={k:y['total'] for k,y in z['groups'].items()} and
          c['missing']==sum(y['missing'] for y in z['groups'].values())==h['size']-c['submitted'],'missing submissions')
    for g in z['groups'].values():guard(0<=g['correct']<=g['total']-g['missing']<=g['total'],'invalid score')
    guard(h['input']!=r['input'] and r['commitment']!=h['commitment'] and r['files']==h['files'],'split overlap')
    for k,val in h['files'].items():
        if k=='corpus/nvidia/verification/dsl_result.json':
            anchor=path/'hidden_H1_dsl_anchor.json'
            guard(sha(anchor)==val,'frozen certificate')
            frozen=json.loads(anchor.read_text())
            guard(all(frozen[a]==v[a] for a in ['manifest','proofs','counts','files']),'proof drift')
        else:
            guard(sha(PROJECT/k)==val,'snapshot '+k)
    guard(not (path/'hidden_R1_result.json').exists(),'reserve no longer sealed')
    reg={x.get('active_sha256') for x in s.registry['sources'].values()}
    guard(all(x['digest'] not in reg for x in h['real']['reports']),'prior exposure')
    openv=read('transport_v2')
    guard(openv['candidate']==sha(Path(candidate_v2.__file__)) and openv['driver']==sha(PROJECT/'research_pipeline/blind/public_checks.py')
       and len(controls()[0])==openv['correct']==openv['items'] and not openv['blind'],'transport')
    proofs=[]
    for file in LEAN:
        mod=file[:-5].replace('/','.').replace('FinRefinement','FinDSL')
        for e in declarations(PROJECT/file,mod):
            if e['declaration_kind']=='theorem':
                guard(e['id'] in v['proofs'],'unverified symbol')
                proofs.append(dict(name=e['name'],file=file,line=e['start_line'],code=e['code'],axioms=v['proofs'][e['id']]))
    guard(len(proofs)==len(v['proofs']),'proof coverage')
    baseline={}
    for line in (path/LOGS[-1]).read_text().splitlines():
        if line.startswith('F|'):
            _,k,*xs=line.split('|')
            baseline.setdefault(k,xs)
    return dict(docs=docs,counts=v['counts'],proofs=proofs,baseline=baseline,score=z,freeze=h,standby=r,transport=openv,commit=c)

def published(s):
    from .published_findings import current as audit
    checked=audit(s)
    folder=s.root/'verification'
    v=json.loads((folder/'dsl_result.json').read_text())
    guard(v['success'] and sha(s.root/OUT)==v['manifest'] and all(sha(PROJECT/f)==h for f,h in v['files'].items()),'source integrity')
    docs=json.loads((s.root/OUT).read_text())['reports']
    # Keep raw bindings and evidence only. Do not load scenario grids or candidate controls.
    docs=[{k:d[k] for k in ('slug','source','issuer','observations','inputs','version','comparisonOnly')} for d in docs]
    proofs=[]
    for f in LEAN+['ReportModels/PublishedFindings.lean']:
        mod=f[:-5].replace('/','.').replace('FinRefinement','FinDSL')
        for e in declarations(PROJECT/f,mod):
            if e['declaration_kind']!='theorem':continue
            ax=(checked if mod=='ReportModels.PublishedFindings' else v)['proofs'][e['id']]
            guard(set(ax)<=ALLOWED_AXIOMS,'axioms')
            proofs.append(dict(name=e['name'],file=f,line=e['start_line'],code=e['code'],axioms=ax))
    return dict(docs=docs,proofs=proofs,real=checked['record'])

if __name__=='__main__':
    s=Store()
    try:
        data=published(s);raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
        html=(UI/'index.html').read_text().replace('__CSS__',(UI.parent/'november_ui/style.css').read_text()+(UI/'style.css').read_text()).replace('__JS__',(UI/'app.js').read_text()).replace('__PAYLOAD__',raw)
        (s.root/'finlean.html').write_text(html)
        print('Published',len(data['proofs']),'proofs and aggregate results')
    finally:s.close()
