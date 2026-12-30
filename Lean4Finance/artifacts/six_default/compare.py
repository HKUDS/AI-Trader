from accept import *
import csv
stages=('judge','check','loc','formal')
def index(rows,ids):
 out={}
 for r in rows:
    if isinstance(r,list) and isinstance(r[0],list) and len(r[0])==1:r[0]=r[0][0]
    key=int(r[0]) if str(r[0]).isdigit() else r[0]
    need(key not in out,'duplicate '+str(key));out[key]=r
 need(set(out)==set(ids),'missing '+str(set(ids)-set(out))+' unexpected '+str(set(out)-set(ids)))
 return out
def parse(k,s):
 d=read(O/(k+'.json'));m=d['math'];names=m['goals']
 if s=='formal' and (A/f'{k}-formalids.json').exists():s0='formalids'
 else:s0=s
 g=result(k,s0)
 if s=='check':
    for r in g['topics']:
        if len(r)>6 and isinstance(r[4],str) and r[-2] in ('N','R','B'):
            r[:]=r[:3]+[r[-2],[],r[4]+' / '+r[-1]]
 if s=='loc':
    a=index(g['rows'],range(1,21));b=index(g['inputs'],m['inputs'])
    need(all(z[1] in ('F','P','X') for z in [*a.values(),*b.values()]),'loc label')
    return a,b
 a=index(g['links' if s=='formal' else 'topics'],range(1,13));b=index(g['goals'],names)
 for i,row in a.items():
    t=1 if s=='formal' else 3
    need(row[t] in ('D','N','R','B') and set(row[t+1])<=set(names),'unknown grade or proof ID '+str(row))
    if row[t]=='D':need(bool(row[t+1]),'D without formula')
    if s!='formal':need(row[1] in ['F','P','M','X'] and all(1<=int(j)<=20 for j in row[2]),'unknown topic or row '+str(row))
 need(all(z[1] in ('F','P','X','B') for z in b.values()),'goal label')
 if s=='formal':return a,b
 c=index(g['claims'],range(1,21))
 need(all(z[1] in ('F','P','X') for z in c.values()),'claim label')
 return a,b,c
def diagnose():
 for k in CASES:
    for s in stages:
        if not (A/f'{k}-{s}.json').exists():print(k,s,'pending');continue
        try:print(k,s,'ok',list(map(len,parse(k,s))))
        except Exception as e:print(k,s,'failure',str(e)[:400])
def counted(arr):return sum(1 for t in arr if t)
def compare(k,old):
 d=read(O/(k+'.json'));m=d['math'];text=d['text']
 assert old['source']==d['original']['source']
 a,ga,ca=parse(k,'judge');b,gb,cb=parse(k,'check');e,ie=parse(k,'loc');z,gz=parse(k,'formal')
 allclaims=[]
 for r in text['rows']:
    i=r['id']
    f=ca[i][1]==cb[i][1]=='F';c=e[i][1]=='F'
    allclaims.append(dict(**r,a=ca[i][1:],b=cb[i][1:],loc=e[i][1:],both=f,cited=c,all=f and c))
 claims=old['claims'];math={}
 for n,x in m['goals'].items():
    anchored=all(ie[j][1]=='F' for j in x['depends']+x['against'])
    aligned=ga[n][1]==gb[n][1]==gz[n][1]=='F'
    math[n]=dict(**x,anchored=anchored,aligned=aligned,strict=anchored and aligned,a=ga[n][1:],b=gb[n][1:],formal=gz[n][1:])
 topics=[]
 for orig in old['grade']:
    i=orig['id'];F=orig['a']==orig['b']=='F';T=a[i][1]==b[i][1]=='F'
    refs=[int(v) for v in a[i][2]];br=[int(v) for v in b[i][2]]
    direct=z[i][1]=='D';common=set(z[i][2])&set(b[i][4])
    match=direct and b[i][3]=='D' and bool(common)
    strict=match and a[i][3]=='D' and bool([n for n in common & set(a[i][4]) if math[n]['strict']])
    topics.append(dict(id=i,topic=orig['name'],page=orig['page'],old=F,current=T,oldDirect=orig['official'],shadow=orig['diagnostic'],a=a[i],b=b[i],math=z[i],direct=direct,confirmed=match,strict=strict,change='新增完整' if T and not F else '退步' if F and not T else '保留' if F else '仍不完整',citedTopic=T and bool(refs and br) and all(allclaims[x-1]['all'] for x in refs+br)))
 complete=all(x['a'][1]=='F' for x in topics) and all(topics[i-1]['confirmed'] for i in (6,7,8,9,10,11)) and all(x['a'][0]!='X' for x in allclaims) and not m['blocked']
 before=dict(rows=len(claims),both=counted(x['a'][0]==x['b'][0]=='F' for x in claims),loc=counted(x['loc'][0]=='F' for x in claims),joint=counted(x['a'][0]==x['b'][0]==x['loc'][0]=='F' for x in claims),topics=counted(x['old'] for x in topics),direct=counted(x['oldDirect']=='D' for x in topics),shadow=counted(x['shadow']=='D' for x in topics),complete=int(old['complete']))
 now=dict(rows=len(allclaims),both=counted(x['both'] for x in allclaims),loc=counted(x['cited'] for x in allclaims),joint=counted(x['all'] for x in allclaims),topics=counted(x['current'] for x in topics),direct=counted(x['direct'] for x in topics),confirmed=counted(x['confirmed'] for x in topics),strict=counted(x['strict'] for x in topics),gains=counted(x['change']=='新增完整' for x in topics),losses=counted(x['change']=='退步' for x in topics),complete=int(complete),tests=len(m['submitted']),kernel=len(math),proved=counted(y['direction']=='prove' for y in math.values()),refuted=counted(y['direction']=='refute' for y in math.values()),aligned=counted(y['aligned'] for y in math.values()),grounded=counted(y['strict'] for y in math.values()),inputs=len(ie),supported=counted(v[1]=='F' for v in ie.values()))
 return dict(key=k,name=old['name'],url=old['url'],before=before,now=now,topics=topics,rows=allclaims,goals=math,inputs=m['inputs'],inputChecks=ie,blocked=m['blocked'],formatNotes=text['format_notes'],notes=[result(k,'judge')['overall'],result(k,'check')['overall'],result(k,'formalids' if (A/f'{k}-formalids.json').exists() else 'formal')['limit']],gaps=[text['gaps'],m['gaps']])


def provenance():
 files={};sessions={}
 for k in CASES:
    for s in ['read','math','edit','refine','final','finish',*stages]+(['formalids'] if (A/f'{k}-formalids.json').exists() else []):
        f=A/f'{k}-{s}.json';v=read(f)
        assert v['host']=='Claude Code' and v['prompt']==sha(f.with_suffix('.txt'))
        assert len(v['model'])==1 and v['session'] not in sessions
        assert 'PRECOMMITTED REFERENCE' not in f.with_suffix('.txt').read_text() or s in stages
        if s not in stages and s!='formalids':
            assert 'SEALED REFERENCE TOPICS' not in f.with_suffix('.txt').read_text()
            assert f.with_suffix('.txt').read_text().endswith(source(k))
        sessions[v['session']]=dict(report=k,stage=s,model=v['model'],started=v['start'],ended=v['finish'],packet=v['prompt'],result=sha(f),policy=v['profile'])
        files[f.stem]=sha(f)
    assert sha(file(k))==read(O/(k+'.json'))['original']['source']
 assert len(sessions)>=40 and max(v['ended'] for v in sessions.values() if v['stage'] not in stages and v['stage']!='formalids')<min(v['started'] for v in sessions.values() if v['stage'] in stages)
 assert (O/'submission.json').stat().st_mtime<=min(v['started'] for v in sessions.values() if v['stage'] in stages)
 assert sha(H/'ledger.csv')==read('protocol.json')['oldledger'] and sha(H/'results.json')==read('protocol.json')['prior']
 assert all(sha(V/(k+'.key'))==read(H/'gold.commit.json')['keys'][k]['reference'] for k in CASES)
 return sessions
def reprompt():
 for k in CASES:
    try:parse(k,'formal')
    except Exception as e:
        print(k,str(e)[:145])
        m=read(O/(k+'.json'))['math']
        emit(k,'formalids',(A/(k+'-formal.txt')).read_text()+'\nFORMAT REQUIREMENT: the first array goals MUST be graded by these EXACT ASCII goal IDs: '+compact(list(m['goals']))+'. Grade each actual statement (not topic). The second array links MUST consist of exactly 12 items [integer topic ID, D/R/B/N, array of matching ASCII goal IDs or [], brief reason]. Never omit the goal ID array. No prose outside JSON.')
def summarize():
 runs=provenance()
 old=read(H/'results.json');cases=[compare(k,next(c for c in old['cases'] if c['k']==k)) for k in CASES]
 def total(section):return {field:sum(c[section][field] for c in cases) for field in cases[0][section]}
 prior=total('before');now=total('now')
 assert [prior[n] for n in ('rows','both','loc','joint','topics','direct','shadow','complete')]==[80,66,53,51,37,1,7,0],prior
 assert now['rows']==80 and now['topics']==prior['topics']+now['gains']-now['losses']
 assert now['kernel']==len(read(O/'submission.json')['verified'])==now['proved']+now['refuted']
 cases_out=dict(cases=cases,old=prior,now=now,run=sha(O/'submission.json'),baseline=sha(H/'results.json'))
 print('PRIOR',prior,'NOW',now)
 for c in cases:
    print(c['key'],c['before'],c['now'])
    print('direct',[(t['id'],t['math'][1],t['confirmed'],t['strict']) for t in c['topics'] if t['direct']],'gains/losses',[(t['id'],t['change']) for t in c['topics'] if t['old']!=t['current']])
 seal(O/'scores.json',cases_out);seal(O/'sessions.json',runs)
 for section,header,rows in [
 ('topics',['报告','主题ID','主题','参考页','上次共同完整','本次共同完整','变化','上次原版','上次技术复测','本次数学评审','二次确认D','三方严格D','A','B','A理由','B理由','形式评审理由','映射命题'],[[c['name'],t['id'],t['topic'],t['page'],t['old'],t['current'],t['change'],t['oldDirect'],t['shadow'],t['math'][1],t['confirmed'],t['strict'],t['a'][1],t['b'][1],t['a'][-1],t['b'][-1],t['math'][-1],','.join(t['math'][2])] for c in cases for t in c['topics']]),
 ('claims',['报告','行','主题','角色','陈述','引用块','上游行','边界','语义A','语义B','引文','交集','A理由','B理由','引文理由'],[[c['name'],r['id'],r['topic'],r['kind'],r['claim'],str([z[0] for z in r['citations']]),str(r['parents']),r['limit'],r['a'][0],r['b'][0],r['loc'][0],r['all'],r['a'][-1],r['b'][-1],r['loc'][-1]] for c in cases for r in c['rows']]),
 ('formal',['报告','ID','主题','问题','表达式','结果','左式','右式','容差','限制','三审忠实','所有引用充分','三审且来源','A理由','B理由','数学复核理由'],[[c['name'],n,r['topic'],r['meaning'],r['expr'],r['direction'],r['lhs'],r['rhs'],r['tolerance'],r['limits'],r['aligned'],r['anchored'],r['strict'],r['a'][-1],r['b'][-1],r['formal'][-1]] for c in cases for n,r in c['goals'].items()])]:
    with (O/(section+'.csv')).open('w',encoding='utf-8-sig',newline='') as handle:
        w=csv.writer(handle);w.writerow(header)
        for row in rows:w.writerow(["'"+x if isinstance(x,str) and x.startswith(('=','@','+','-')) else x for x in row])

