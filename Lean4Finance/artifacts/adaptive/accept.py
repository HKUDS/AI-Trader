from rounds import *
def newest(k,stages,fn):
 attempts=[];best=None
 for s in stages:
    p=A/f'{k}-{s}.json'
    if not p.exists():continue
    try:
        r=fn(result(k,s));attempts.append([s,'parsed',sha(p)])
        best=(s,r)
    except Exception as exc:attempts.append([s,str(exc)[:170],sha(p)])
 if not best:raise ValueError((k,attempts))
 return (*best,attempts)
def numeric(k):
 def check(m):
    r=compile_model(k,m)
    return dict(**r,submitted=[t[0] for t in m['tests']])
 stage,m,tries=newest(k,['math','refine','finish'],check)
 changes=[]
 for s,tag,_ in tries:
    if tag=='parsed':
        older=check(result(k,s))
        changes.append(dict(stage=s,submitted=older['submitted'],blocked=older['blocked'],parsed=list(older['goals'])))
 return dict(**m,attempts=tries,stage=stage,history=changes)
def observe():
 for k in CASES:
    try:
        x=textdoc(k)
        print(k,x['stage'],len(x['rows']),x['errors'][:4],x['attempts'][-1][:2])
    except Exception as e:print('text',k,e)
    try:
        z=numeric(k);print(k,z['stage'],'inputs',len(z['inputs']),'checks',len(z['goals']),'unresolved',[(n,s[:56]) for n,s in z['blocked'].items()][:10],'last',z['attempts'][-1][:2])
    except Exception as e:print('math',k,e)
def freeze():
 assert sha(H/'results.json')==read('protocol.json')['prior']
 for k in CASES:
    for s in ['audit','finish']:assert (A/f'{k}-{s}.json').exists(),(k,s)
    d=textdoc(k);m=numeric(k)
    assert all(i['topic'] in range(1,13) and all(0<x<=len(d['rows']) and x!=i['id'] for x in i['parents']) for i in d['rows']),(k,d['errors'])
    assert len(m['submitted'])==len(m['goals'])+sum(n.startswith('test ') for n in m['blocked'])
    s=read(O/(k+'-intake.json'))
    assert s['packet']==sha(packet(k)) and s['source']==sha(file(k))
    report=dict(case=k,original=s,text=d,math=m,inventory=[dict(topic=i,title=t,rows=[r['id'] for r in d['rows'] if r['topic']==i],proposed=[n for n,x in m['goals'].items() if x['topic']==i]) for i,t in enumerate(TOPICS,1)])
    seal(O/(k+'.json'),report)
    print(k,d['stage'],len(d['rows']),'structure diagnostics',len(d['errors']),m['stage'],len(m['goals']),len(m['submitted']),list(m['blocked']))
 inputs={str(p.relative_to(BASE)):sha(p) for p in [*[O/(k+'.json') for k in CASES],BASE/'ledger.py',BASE/'accept.py',BASE/'rounds.py',BASE/'protocol.json',BASE/'assess.py',BASE/'sections.py',BASE/'layout.json',BASE/'audit.py',O/'segmentation.json',*[O/(k+'-candidates.json') for k in CASES],*[O/(k+'-intermediate.json') for k in CASES]]}
 seal(O/'freeze.json',inputs)
 print('frozen',sha(O/'freeze.json'))
def lean():
 for p,h in read(O/'freeze.json').items():assert sha(p)==h,p
 lines=['import Init','namespace Fidelity','set_option maxRecDepth 4096','set_option maxHeartbeats 2000000'];names=[]
 for k in CASES:
    m=read(O/(k+'.json'))['math']
    lines+=['namespace '+k]
    for n,i in m['inputs'].items():
        assert re.fullmatch('[A-Za-z][A-Za-z0-9_]*',n)
        lines.append(f"-- block {i['block']} {i['unit']}")
        lines.append('def v_'+n+' : Rat := '+rat(i['value']))
    for name,g in m['goals'].items():
        assert re.fullmatch('[A-Za-z][A-Za-z0-9_]*',name)
        statement=g['statement'];assert re.fullmatch(r'[a-zA-Z0-9_\- /+*():≤≥∧=<>]+',statement)
        neg=g['direction']=='refute';id=('reject_' if neg else 'verify_')+name
        names.append(k+'.'+id)
        lines+=['theorem '+id+' : '+('¬ ('+statement+')' if neg else statement)+' := by decide +kernel','#print axioms '+id]
    lines.append('end '+k)
 return '\n'.join(lines+['end Fidelity','']),names
def kernel():
 text,names=lean()
 seal('Verified.lean',text)
 from research_pipeline.ontology_host import remote
 from research_pipeline.verification_helpers import ALLOWED_AXIOMS
 remote(['artifacts/adaptive/Verified.lean','artifacts/adaptive/run_lean.py'],'python -m artifacts.adaptive.run_lean')
 cfg=Path.home()/'.config/finlean';prof=read(cfg/'config.json')
 ssh=['ssh','-oBatchMode=yes','-oConnectTimeout=12']
 if prof.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
 log=subprocess.check_output([*ssh,prof['alias'],'cd '+prof['project']+' && cat artifacts/adaptive/Verified.log'],text=True,timeout=60)
 assert log.startswith('sha256 '+sha('Verified.lean')) and log.endswith('exit 0\n')
 items=re.findall(r"'Fidelity\.([\w.]+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",log)
 assert [n for n,v in items]==names and all(not v or set(v.split(', '))<=ALLOWED_AXIOMS for _,v in items)
 seal('Verified.log',log)
 seal(O/'submission.json',dict(spec=sha(O/'freeze.json'),lean=sha('Verified.lean'),log=sha('Verified.log'),verified=names,host='Claude Code',engine='Lean 4.36.0'))
 print(len(names),'Lean theorems verified')

