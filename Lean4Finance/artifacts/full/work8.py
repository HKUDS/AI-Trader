from audit import *
import basis8,precision8,model,solve,cert
from source8 import V
def dispatch(cmd,*args):
 if cmd=='issuer':return basis8.issuer()
 return globals()[cmd](*args)
def scan():
 for old,k in read(V/'map.json').items():
    b=doc(k)['blocks'];probes=basis8.probes(b)
    print(k,[(x['kind'],x.get('metric'),x.get('period'),x['status'],x['valueLine']) for x in probes])
    if file(k).suffix=='.xlsx':
        w=precision8.load(k);e=precision8.evidence(w)
        print('book',len(e['references']),len(e['labels']),e['labels'][:1])
        r=read(D/old/'final.json');ir,meta,risks=precision8.apply(k,r['ir'],w,e)
        print('risks',len(risks),risks[:3])
        for c in r['solver']['all']:
            addresses=[meta[n][0]['address'] for i in c['core'] for n in r['solver']['catalog'][i]['names'] if n in meta]
            print('unverified',precision8.trail(e,addresses)['unverified'][:10])
import causes8,replay
def regress():
 outputs={}
 for old,k in read(V/'map.json').items():
    if not read(BASE/'verified.json')['cases'][old]['minimal']:continue
    prior=read(D/old/'final.json');g=prior['solver'];ir=prior['ir']
    assert sha(D/old/'final.json')==read(BASE/'verified.json')['cases'][old]['sha'] and sha(file(k))==ir['source']
    assert doc(k)['blocks']==prior['input']['blocks']
    w=precision8.load(k);work=precision8.evidence(w) if w else None
    fixed,meta,risks=precision8.apply(k,ir,w,work)
    probes=basis8.probes(doc(k)['blocks'])
    report=causes8.retest(ir,fixed,probes,work,meta,g['all'])
    report.update(roots=causes8.groups(report,probes,g['catalog'],ir),sha=sha(file(k)),file=k,probes=probes)
    print(old[:12],[(r['status'],r['cause']) for r in report['rows']],len(report['union']),flush=True)
    outputs[old]=report
 (V/'trial.json').write_text(js(outputs))

from longdoc import scope
from model import F
def design_record(k,tag):
 try:return result(k,tag)
 except ValueError:
    original=output(k,tag)
    s=re.sub(r'\],("([a-zA-Z][a-zA-Z0-9_]*)","(?:=|>=|<=|>|<)",")',r'],[\1',original)
    s=re.sub(r'\],\[(\d{1,2})\],("(?=[^"]+",\[))',r'],[\1,\2',s)

    assert re.sub(r'[\[\]]','',s)==re.sub(r'[\[\]]','',original)
    o=json.loads(s);seal(A/f'{k}-{tag}.brackets',s);return o
def normalize_claims(proposal):
 import copy
 out=copy.deepcopy(proposal)
 for row in out.get('claims',[]):
    if len(row)==5 and isinstance(row[-1],str) and isinstance(row[3],list):
        row.insert(4,[])
    if len(row)!=6:continue
    if row[4] in ('',None):row[4]=[]
    elif type(row[4]) is int or isinstance(row[4],str) and row[4].isdigit():row[4]=[int(row[4])]
 for row in out.get('tests',[])+out.get('claims',[]):
    if row and isinstance(row[0],list) and len(row[0])==1:row[0]=row[0][0]
 return out
def build(k):
 d=D/k
 assert sha(file(k))==doc(k)['source']
 tag='design2' if (A/(k+'-design2.json')).exists() else 'design'
 proposal=design_record(k,tag)
 assert proposal['eligible'] is True
 model.units['USDtn']=(1,0,12)
 rows=doc(k)['blocks'];orig=model.make(k,normalize_claims(proposal))
 w=precision8.load(k);work=precision8.evidence(w) if w else None
 raw,conversions,warnings=replay.normalize(k,orig)
 ir,info,risks=precision8.apply(k,raw,w,work)
 probes=basis8.probes(rows)
 conditions,held=basis8.qualified(ir,proposal,probes,warnings+risks)
 if not ir['vars'] or not ir['rules']+ir['tests']:raise ValueError('No admitted relationships')
 if work:seal(d/'book.json',work)
 audit=dict(probes=probes,guards=conditions,conditional=held,observations=proposal.get('observations',[]),precision=info,risks=risks+warnings,normalization=conversions)
 seal(d/'frozen8.json',dict(ir=ir,details=audit,design=sha(A/f'{k}-{tag}.json'),input=sha(d/'input.json'),book=sha(d/'book.json') if work else None))
 freeze=sha(d/'frozen8.json')
 print(k,[len(ir[t]) for t in ['claims','vars','rules','tests','errors']],len(held),'conditional',flush=True)
 ar=model.local(ir)
 g=read(d/'global8.json') if (d/'global8.json').exists() else solve.solve(ir,timeout=85,strict=True)
 seal(d/'global8.json',g)
 assert sha(d/'frozen8.json')==freeze
 kernel=cert.run(k,ir,ar,g)
 extras=causes8.prove(d,probes)
 # Test precision-sensitive extraction on the NEW formulas as well as the original matched experiment.
 unrounded=precision8.copy.deepcopy(raw)
 unrounded['rules']=ir['rules'];unrounded['tests']=ir['tests']
 if work:
    before=read(d/'cache8.json') if (d/'cache8.json').exists() else solve.solve(unrounded,timeout=52,strict=True)
    seal(d/'cache8.json',before)
 else:before=g
 diagnosis=causes8.retest(unrounded,ir,probes,work,info,before['all'])
 roots=causes8.groups(diagnosis,probes,g['catalog'],ir)
 counts=dict(claims=len(ir['claims']),vars=len(ir['vars']),rules=len(ir['rules']),tests=len(ir['tests']),blocked=len(ir['errors']),conditional=len(held),probes=len(probes),proved=kernel['count']+extras['count'],premises=g['premises'][0]['status'],joint=g['all'][0]['status'],goals=collections.Counter(t['status'] for t in g['queries'].values()))
 findings=dict(source=ir['source'],identity=ir['identity'],freeze=freeze,session=tag,receipt=kernel,evidence=extras,counts=counts,history=diagnosis,groups=roots,probes=probes)
 if work:findings.update(workbook={i:work[i] for i in ('count','counts','references','labels','different')})
 seal(d/'analysis8.json',findings)
 review_packet=dict(counts=counts,claims=ir['claims'],gaps=ir['gaps'],conditions=conditions,probes=[{n:v for n,v in r.items() if n not in ['prop','filings']} for r in probes],rules=ir['rules'],tests=ir['tests'],variables={n:[v['metric'],v['period'],v['unit'],[(x['block'],x['token']) for x in v['obs']]] for n,v in ir['vars'].items()},risks=audit['risks'],flags=findings.get('workbook',{}),cores=[r.get('core') for r in g['all']],blocked=[r[:3] for r in ir['errors']])
 emit(k,'check8',guide+"""Independent final audit of the proposed model and machine checks against the real source. Do not make new predictions. Reply ONLY compact JSON within 1400 tokens. Be economical. {"summary":"brief coverage judgment in Chinese","findings":[[original source issue,integer line IDs,attribution,impact or limit]],"checks":[[valueLine integer from probes,"supported/conditional/misread",brief reason]],"missed":[material issues with ids],"limitations":[important model limitations]}. Include each probe once; judge if scope and scale support the check. Distinguish active spreadsheet errors from dormant branches, rounding, label mismatches and missing assumptions. Never promote a mathematical contradiction alone to a source defect. No prose outside JSON.\n"""+js(review_packet)+'\nORIGINAL\n'+scope(k))
 print(counts)
def inspectdesign():
 for k in read(V/'map.json').values():
    if not (A/(k+'-design.json')).exists():continue
    try:
        x=design_record(k,'design');print(k,[(n,len(x.get(n,[]))) for n in ('vars','rules','tests','conditions')])
    except Exception as e:print(k,str(e)[:98])

def diag(k):
 o=design_record(k,'design')
 model.units['USDtn']=(1,0,12)
 x=model.make(k,normalize_claims(o))
 print([len(x[a]) for a in ['vars','claims','rules','tests','errors']])
 print(str(x['errors'][:2])[:640],[e[:3] for e in x['errors'][-7:]])
 y,b=basis8.qualified(x,o,[],[])
 print('conditional',str(y)[:650])
def updateKeys():
 import shutil
 updates={}
 for old,k in read(V/'map.json').items():
    frozen=D/k/'frozen8.json'
    if not frozen.exists():continue
    model.units['USDtn']=(1,0,12)
    previous=read(frozen)['ir'];new=model.make(k,normalize_claims(design_record(k,'design')))
    if len(new['claims'])==len(previous['claims']) and len(new['errors'])==len(previous['errors']):continue
    dest=k+'r';(D/dest).mkdir(exist_ok=True)
    for p in [file(k),D/k/'input.json',D/k/'scope.txt',D/k/'sections.json']:
        if p.exists() and not (D/dest/p.name).exists():shutil.copyfile(p,D/dest/p.name)
    for suffix in ['txt','json']:
        src=A/f'{k}-design.{suffix}';dst=A/f'{dest}-design.{suffix}'
        if not dst.exists():shutil.copyfile(src,dst)
        assert sha(dst)==sha(src)
    updates[k]=dest;print(k,len(previous['claims']),'->',len(new['claims']))
 seal(V/'updates.json',updates)
def law():
 src=(V/'Applicability.lean').read_text();log=cert.remote(src)
 assert 'sorry' not in log and 'error:' not in log and 'Applicability.aggregate_iff_same_shares' in log and sha(V/'Applicability.lean') in log
 seal(V/'Applicability.log',log)
 print(log[-240:])
def status():
 for k in sorted(A.glob('v8*-check8.json')):
    key=k.stem.split('-')[0]
    try:
        x=result(key,'check8');print(key,'review',len(x['findings']),len(x['checks']),str([(v[0],v[1]) for v in x['checks'] if len(v)>=2])[:126])
    except Exception as e:print(key,'FAILED',str(e)[:110])
def matched():
 regress()
 trial=read(V/'trial.json')
 for old,report in trial.items():
    if not report['combined']:continue
    k=report['file'];raw=read(D/old/'final.json')['ir']
    w=precision8.load(k)
    corrected,meta,problems=precision8.apply(k,raw,w,precision8.evidence(w) if w else None)
    _,_,_,_,reg=solve.symbolic(corrected)
    proof=[]
    for n in report['union']:
        if n in report['substitutions']:
            f=next(q for q in corrected['rules'] if q['id']==n)
            x=next(x for x in report['probes'] if x['valueLine'] in [o['block'] for o in corrected['vars'][f['a']]['obs']])
            denominator=f['b'].split('/')[1].strip(' ()')
            st='(w.v_'+denominator+' > 0 ∧ w.v_'+f['a']+' * w.v_'+denominator+' = '+model.rat(x['equivalentNumerator'])+')'
        else:st=reg[n]['lean']
        prop=re.sub(r'w\.v_([a-zA-Z][a-zA-Z0-9_]*)',lambda m:model.rat(report['combined']['values'][m[1]]),st)
        proof.append(dict(atom=n,prop=prop))
    report['jointProof']=causes8.prove(V/'consistency'/k,proof)
    report['atoms']=proof
 seal(V/'regression.json',trial)
 print('matched',sum(len(v['rows']) for v in trial.values()))
def ids8():
 updates=read(V/'updates.json')
 return {old:updates.get(k,k) for old,k in read(V/'map.json').items()}
def parse_review(k):
 s=output(k,'check8')
 try:raw=json.loads(s)
 except ValueError:
    # Grammar recovery of a redundant array opener. Never change numbers, labels or judgments.
    try:raw=json.loads(re.sub(r'\],\[\[(\d+,)"(conditional|misread|supported)"',r'],[\1"\2"',s))
    except ValueError:raw=result(k,'check8')
 if not isinstance(raw.get('summary'),str) or not isinstance(raw.get('checks'),list):raise ValueError('missing review fields')
 return raw
def summary(k,old=None):
 from review import usage
 d=D/k;r=read(d/'analysis8.json');f=read(d/'frozen8.json');g=read(d/'global8.json')
 assert sha(d/'frozen8.json')==r['freeze'] and f['input']==sha(d/'input.json') and sha(file(k))==r['source']
 assert f['design']==sha(A/(k+'-'+r['session']+'.json'))
 ir=f['ir'];extras=f['details'];cc=parse_review(k)
 sessions=[usage(k,q) for q in (r['session'],'check8')]
 assert len(set(x['session'] for x in sessions))==2
 assert r['receipt']==cert.run(k,ir,model.local(ir),g)
 assert r['evidence']==causes8.prove(d,r['probes'])
 book=r.get('workbook',{})
 if book:assert f['book']==sha(d/'book.json')
 # Preserve historical hypotheses separately from new model findings.
 regression=read(V/'regression.json').get(old) if old else None
 if regression:assert regression['sha']==r['source']
 checks={str(z[0]):z[1:] for z in cc['checks'] if isinstance(z,list) and len(z)==3}
 for x in r['probes']:x['assessment']=checks.get(str(x['valueLine']),['unknown','未单独复核'])
 clusters=causes8.groups(r['history'],r['probes'],g['catalog'],ir)
 for core in r['history']['rows']:
    if core['cause']:continue
    variables={n for i in core['core'] for n in g['catalog'][i]['names']}
    if len(variables)==1 and all(t.startswith('o_') for t in core['core']):
        clusters.pop('pending:'+str(core['index']),None)
        key='identity:'+next(iter(variables))
        clusters.setdefault(key,dict(type='identity',direct=[],linked=[],effects=[]))['linked'].append(core['index'])
        core.update(cause=[key],note='同名变量的观测值冲突，需区分日期、版本和场景')
 # Detect original references that can be rejoined by page and exact quote after a new extraction.
 refs=doc(k)['blocks'];links={}
 if old:
    prior=doc(old)['blocks'];by=collections.defaultdict(list)
    for i,(p,box,t) in enumerate(prior):by[(p,t)].append(i)
    for i,(p,box,t) in enumerate(refs):
        c=by.get((p,t),[])
        if len(c)==1:links[i]=c[0]
        elif c and i<len(prior) and prior[i]==refs[i]:links[i]=i
 evidence=dict(**r,review=cc,uniqueCauses=clusters,regression=regression,originalKey=old,run=k,reviewSessions=sessions,guards=extras['guards'],conditional=extras['conditional'],precision=extras['precision'],limits=extras['risks'],blocked=ir['errors'],claims=ir['claims'],newRules=ir['rules'],newTests=ir['tests'],gaps=ir['gaps'],sourceMapping=links)
 seal(d/'outcome8.json',evidence)
 print(k,r['counts']['proved'],len(r['probes']),len(cc['findings']),len(links),flush=True)
def pending():
 for old,k in ids8().items():
    if not (A/(k+'-check8.json')).exists():print('waiting',k);continue
    try:summary(k,old)
    except Exception as e:print('FAILED',k,str(e)[:180])

def publish(k):
 d=D/k
 packet=read(d/'outcome8.json')
 assert sha(file(k))==packet['source'] and packet['freeze']==sha(d/'frozen8.json')
 assert packet['receipt']['sha']==sha(d/'Audit.lean') and packet['receipt']['log']==sha(d/'Audit.log')
 spec=read(d/'frozen8.json')
 packet['variables']=spec['ir']['vars']
 packet['lean']=dict(model=(d/'Audit.lean').read_text(),evidence=(d/'Evidence.lean').read_text() if (d/'Evidence.lean').exists() else None)
 packet['solver']=read(d/'global8.json')
 packet['index']=read(d/'index.json')
 packet['controls']=[dict(id=i,level=t['status'],message=t['note']) for i,t in enumerate(packet['history']['rows'],1)]
 out=V/'reports'/(packet['source']+'.json')
 seal(out,packet);print('published',k,sha(out)[:12])
def verifyone(k):
 f=V/'reports'/(sha(file(k))+'.json');packet=read(f)
 assert packet['source']==sha(file(k))
 publish(packet['run'])
def production(k):
 summary(k)
 publish(k)
def allready():
 pending()
 for k in ids8().values():
    if (D/k/'outcome8.json').exists():publish(k)
def browser(which='all'):
 proc=subprocess.run(['node','tests/basis.cjs',which],cwd=ROOT/'workbench',env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},capture_output=True,text=True,timeout=240)
 (V/('browser'+which+'.log')).write_text(proc.stdout+proc.stderr)
 print(proc.stdout,proc.stderr);proc.check_returncode()
def accept():
 import accept8
 accept8.check()
