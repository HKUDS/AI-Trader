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
def shape(d):
 rows=d['rows'];out=[];format_notes=[]
 if 'gaps' in rows and 'gaps' not in d:
    index=rows.index('gaps');d['gaps']=rows[-1];rows=rows[:index]
 for z in rows:
    need(isinstance(z,list) and len(z)%7==0,'bad record length')
    for j in range(0,len(z),7):
        a=z[j:j+7]
        if isinstance(a[1],list) and isinstance(a[2],list) and isinstance(a[-1],str):
            a=a[4:]+a[:4];format_notes.append('rotated fields')
        out.append(a)
 if len(out)!=len(d['rows']):format_notes.append('recovered delimiters')
 ids=[int(z[0]) for z in out]
 if ids!=list(range(1,1+len(out))):
    # Preserve every claim. Drop ambiguous or cyclic references and surface them separately.
    for j,z in enumerate(out,1):
        valid=[];old=normrefs(z[5])
        for n in old:
            if ids.count(n)==1 and ids.index(n)+1<j:valid.append(ids.index(n)+1)
            else:format_notes.append('row %s unresolved dependency %s'%(j,n))
        z[0]=j;z[5]=valid
    format_notes.append('renumbered by source order '+str(ids))
 d['rows']=out;d['format_notes']=format_notes
 return d
def textdoc(k):
 def check(d):
    r=shape(d);r=normalize(r)
    if len(r['rows'])!=20:raise ValueError('row count '+str(len(r['rows'])))
    return r
 stage,d,attempts=newest(k,['read','edit','final'],check)
 bad=reviewrows(k,d);b=blocks(k)
 rows=[]
 for j,row in enumerate(d['rows'],1):
    i,t,kind,claim,refs,deps,limit=row
    refs=normrefs(refs);deps=normrefs(deps)
    rows.append(dict(id=j,topic=t,kind=kind,claim=claim,citations=[[n,b.get(n,'[No source]')] for n in refs],parents=deps,limit=limit))
 return dict(rows=rows,gaps=d['gaps'],format_notes=d['format_notes'],stage=stage,errors=bad,attempts=attempts)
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
    for s in ['final','finish']:assert (A/f'{k}-{s}.json').exists(),(k,s)
    d=textdoc(k);m=numeric(k)
    assert all(i['topic'] in range(1,13) and all(0<x<i['id'] for x in i['parents']) for i in d['rows']),(k,d['errors'])
    assert len(m['submitted'])==len(m['goals'])+sum(n.startswith('test ') for n in m['blocked'])
    s=read(O/(k+'-intake.json'))
    assert s['packet']==sha(packet(k)) and s['source']==sha(file(k))
    report=dict(case=k,original=s,text=d,math=m,inventory=[dict(topic=i,title=t,rows=[r['id'] for r in d['rows'] if r['topic']==i],proposed=[n for n,x in m['goals'].items() if x['topic']==i]) for i,t in enumerate(TOPICS,1)])
    seal(O/(k+'.json'),report)
    print(k,d['stage'],len(d['rows']),'unresolved',d['errors'],m['stage'],len(m['goals']),m['submitted'],list(m['blocked']))
 inputs={str(p.relative_to(BASE)):sha(p) for p in [*[O/(k+'.json') for k in CASES],BASE/'ledger.py',BASE/'accept.py',BASE/'rounds.py',BASE/'protocol.json',BASE/'assess.py']}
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
 remote(['artifacts/six_default/Verified.lean','artifacts/six_default/run_lean.py'],'python -m artifacts.six_default.run_lean')
 cfg=Path.home()/'.config/finlean';prof=read(cfg/'config.json')
 ssh=['ssh','-oBatchMode=yes','-oConnectTimeout=12']
 if prof.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
 log=subprocess.check_output([*ssh,prof['alias'],'cd '+prof['project']+' && cat artifacts/six_default/Verified.log'],text=True,timeout=60)
 assert log.startswith('sha256 '+sha('Verified.lean')) and log.endswith('exit 0\n')
 items=re.findall(r"'Fidelity\.([\w.]+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",log)
 assert [n for n,v in items]==names and all(not v or set(v.split(', '))<=ALLOWED_AXIOMS for _,v in items)
 seal('Verified.log',log)
 seal(O/'submission.json',dict(spec=sha(O/'freeze.json'),lean=sha('Verified.lean'),log=sha('Verified.log'),verified=names,host='Claude Code',engine='Lean 4.36.0'))
 print(len(names),'Lean theorems verified')

