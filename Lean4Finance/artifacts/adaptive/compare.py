from accept import *
from collections import Counter
import csv
PRIMARY=['judge','check','inputs','formal']
PREV=BASE.parent/'six_default'
def grade_config(k):
 return read(O/f'{k}-review.json')
def flow(k):
 return PRIMARY+[z['label'] for z in grade_config(k)['chunks']]
def claims(k,tag):
 chunk=next(t for t in grade_config(k)['chunks'] if t['label']==tag)
 out={};bad=[]
 for suffix in ['','retry','extra']:
    if not valid(k,tag+suffix):continue
    for j,row in lines(k,tag+suffix):
        try:
            z,v,s=[t.strip() for t in row.split('|',2)]
            i=int(z);assert i in chunk['ids'] and v in ('F','P','X') and s
            if i not in out:out[i]=[i,v,s]
        except Exception:bad.append((j,row[:100]))
 return out,sorted(set(chunk['ids'])-set(out)),bad
def specs(k,tag):
 r=grade_config(k);a=read(O/(k+'.json'))['math']
 if tag=='inputs':return {'inputs':list(a['inputs'])}
 return {'goals':list(a['goals']),('links' if tag=='formal' else 'topics'):list(range(1,13))}
def judgment(k,tag):
 want=specs(k,tag);out={t:{} for t in want};bad=[];notes=''
 meta=grade_config(k)
 for suffix in ('','retry','extra'):
    if not valid(k,tag+suffix):continue
    try:d=result(k,tag+suffix)
    except Exception as ex:bad.append(str(ex));continue
    if not isinstance(d,dict):bad.append('object required');continue
    if not notes:notes=d.get('overall',d.get('limit',''))
    for t,expected in want.items():
        for r in d.get(t,[]) or []:
            try:
                assert isinstance(r,list) and len(r)>=3
                if isinstance(r[0],list) and len(r[0])==1:r[0]=r[0][0]
                i=int(r[0]) if t in ('links','topics') else str(r[0])
                assert i in expected
                if t in ('links','topics'):
                    pos=1 if t=='links' else 3
                    assert len(r)>=pos+3 and r[pos] in ('D','R','N','B')
                    if t=='topics':
                        assert r[1] in ('F','P','X','M')
                        r[2]=ids(r[2])
                        assert all(1<=j<=meta['narrative'] for j in r[2])
                    if isinstance(r[pos+1],str):r[pos+1]=[x.strip() for x in r[pos+1].split(',') if x.strip()]
                    assert isinstance(r[pos+1],list) and set(r[pos+1])<=set(meta['goals'])
                    assert r[pos]!='D' or r[pos+1]
                else:assert r[1] in ('F','P','X','B')
                if i not in out[t]:out[t][i]=r
            except Exception:bad.append(str(r)[:100])
 missing={t:[i for i in want[t] if i not in out[t]] for t in want}
 return out,{t:z for t,z in missing.items() if z},notes,bad
def prepare_gaps():
 requests=[]
 for k in CASES:
    for tag in flow(k):
        if not valid(k,tag):continue
        suffix='extra' if valid(k,tag+'retry') else 'retry'
        if tag in PRIMARY:
            wanted=judgment(k,tag)[1]
            if not wanted:continue
            hint='Return a valid compact JSON object. Include EXACT required IDs, never give a topic ID as a goal ID. Use arrays even for single references. Mandatory fields and missing IDs are '+compact(wanted)+' . Grade every missing entry, not a placeholder. Use the precise requested schema, including the arrays for links. Do not invent unsupported matches.'
        else:
            wanted=claims(k,tag)[1]
            if not wanted:continue
            hint='Only grade these row IDs previously missing or malformed: '+compact(wanted)+'. One verdict per row. Format integer|F or P or X|short Chinese reason. No other text.'
        if valid(k,tag+'extra'):print('residual',k,tag,str(wanted)[:155]);continue
        emit(k,tag+suffix,(A/f'{k}-{tag}.txt').read_text()+'\nFORMAT COMPLETION: '+hint)
        requests.append(k+'-'+tag+suffix)
 print('Format completions needed',len(requests),requests)
def parse(k,s):
 tag='inputs' if s=='loc' else s
 table,missing,notes,errors=judgment(k,tag)
 assert not missing,(k,s,missing)
 if s=='formal':return table['links'],table['goals']
 role={'loc':'cite','judge':'first','check':'second'}[s]
 labels={}
 for packet in grade_config(k)['chunks']:
    if packet['role']==role:
        out,miss,bad=claims(k,packet['label'])
        assert not miss,(k,s,miss)
        assert not labels.keys()&out.keys()
        labels.update(out)
 assert set(labels)==set(range(1,grade_config(k)['narrative']+1))
 if s=='loc':return labels,table['inputs']
 return table['topics'],table['goals'],labels

def counted(arr):return sum(1 for t in arr if t)
def compare(k,old):
 d=read(O/(k+'.json'));m=d['math'];text=d['text']
 assert read(PREV/'output'/(k+'.json'))['original']['source']==d['original']['source']
 a,ga,ca=parse(k,'judge');b,gb,cb=parse(k,'check');e,ie=parse(k,'loc');z,gz=parse(k,'formal')
 allclaims=[]
 for r in text['rows']:
    i=r['id']
    f=ca[i][1]==cb[i][1]=='F';c=e[i][1]=='F'
    allclaims.append(dict(**r,a=ca[i][1:],b=cb[i][1:],loc=e[i][1:],both=f,cited=c,all=f and c))
 claims=old['rows'];math={}
 for n,x in m['goals'].items():
    anchored=all(ie[j][1]=='F' for j in x['depends']+x['against'])
    aligned=ga[n][1]==gb[n][1]==gz[n][1]=='F'
    math[n]=dict(**x,anchored=anchored,aligned=aligned,strict=anchored and aligned,a=ga[n][1:],b=gb[n][1:],formal=gz[n][1:])
 topics=[]
 for orig in old['topics']:
    i=orig['id'];F=orig['current'];T=a[i][1]==b[i][1]=='F'
    refs=[int(v) for v in a[i][2]];br=[int(v) for v in b[i][2]]
    direct=z[i][1]=='D';common=set(z[i][2])&set(b[i][4])
    match=direct and b[i][3]=='D' and bool(common)
    strict=match and a[i][3]=='D' and bool([n for n in common & set(a[i][4]) if math[n]['strict']])
    topics.append(dict(id=i,topic=orig['topic'],page=orig['page'],old=F,current=T,oldDirect=orig['confirmed'],shadow=orig['math'][1],previous=orig,a=a[i],b=b[i],math=z[i],direct=direct,confirmed=match,strict=strict,change='新增完整' if T and not F else '退步' if F and not T else '保留' if F else '仍不完整',citedTopic=T and bool(refs and br) and all(allclaims[x-1]['all'] for x in refs+br)))
 complete=all(x['a'][1]=='F' for x in topics) and all(topics[i-1]['confirmed'] for i in (6,7,8,9,10,11)) and all(x['a'][0]!='X' for x in allclaims) and not m['blocked']
 before=old['now']
 now=dict(rows=len(allclaims),both=counted(x['both'] for x in allclaims),loc=counted(x['cited'] for x in allclaims),joint=counted(x['all'] for x in allclaims),topics=counted(x['current'] for x in topics),direct=counted(x['direct'] for x in topics),confirmed=counted(x['confirmed'] for x in topics),strict=counted(x['strict'] for x in topics),gains=counted(x['change']=='新增完整' for x in topics),losses=counted(x['change']=='退步' for x in topics),complete=int(complete),tests=len(m['submitted']),kernel=len(math),proved=counted(y['direction']=='prove' for y in math.values()),refuted=counted(y['direction']=='refute' for y in math.values()),aligned=counted(y['aligned'] for y in math.values()),grounded=counted(y['strict'] for y in math.values()),inputs=len(ie),supported=counted(v[1]=='F' for v in ie.values()))
 return dict(key=k,name=old['name'],url=old['url'],before=before,now=now,topics=topics,rows=allclaims,goals=math,inputs=m['inputs'],inputChecks=ie,blocked=m['blocked'],formatNotes=text['format_notes'],notes=[judgment(k,s)[2] for s in ('judge','check','formal')],gaps=[text['gaps'],m['gaps']])

def safe_csv(path,head,rows):
 with path.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(head)
    for row in rows:w.writerow(["'"+x if isinstance(x,str) and x.startswith(('=','@','+','-')) else x for x in row])
def provenance():
 submitted=read(O/'submission.json');baseline=read(PREV/'output/scores.json')
 assert sha(PREV/'output/scores.json')==read('protocol.json')['baseline'] and baseline['now']['topics']==34 and baseline['now']['joint']==39
 assert submitted['spec']==sha(O/'freeze.json') and sha('Verified.lean')==submitted['lean'] and sha('Verified.log')==submitted['log']
 assert lean()==(Path('Verified.lean').read_text(),submitted['verified'])
 stamp=(O/'submission.json').stat().st_mtime;events={}
 for k in CASES:
    assert sha(file(k))==read('protocol.json')['reports'][k]['sha']
    assert sha(V/(k+'.key'))==read(H/'gold.commit.json')['keys'][k]['reference']
    assert sha(A/f'{k}-math.txt')==sha(PREV/'sessions'/f'{k}-math.txt')
    d=read(O/(k+'.json'))
    assert d['original']==read(PREV/'output'/(k+'.json'))['original']
    assert d['text']==json.loads(json.dumps(textdoc(k))) and d['math']==numeric(k)
    for f in A.glob(k+'-*.json'):
        r=read(f);prompt=f.with_suffix('.txt')
        assert r['host']=='Claude Code' and sha(prompt)==r['prompt'] and r['session'] not in events
        phase=f.stem.split('-',1)[1];post=phase.removesuffix('retry').removesuffix('extra') in flow(k) or phase.startswith('missing')
        if post:assert stamp<=r['start']
        else:assert r['finish']<=stamp and 'SEALED REFERENCE TOPICS' not in prompt.read_text()
        events[r['session']]=dict(k=k,phase=phase,post=post,model=r['model'],start=r['start'],finish=r['finish'],prompt=r['prompt'],output=sha(f))
 assert len({tuple(s['model']) for s in events.values()})==1
 return events
def trace(k,case):
 doc=read(O/(k+'.json'));tree=doc['text']['trace'];rawdata=read(O/f'{k}-candidates.json');layout=read('layout.json')[k]
 assert len(tree['blocks'])==len(layout['blocks'])==len(blocks(k))
 rows=case['rows'];inputs=case['inputs'];checks=case['goals'];byId={};back=defaultdict(list);pages=defaultdict(list)
 for x in rows:
    for j,s in x['citations']:back[j].append(x['id'])
    byId[x['id']]=x
    assert x['citations'] and x['topic'] in range(1,13)
    for j in x['pages']:pages[j].append(x['id'])
 formula=defaultdict(list);tests=defaultdict(list)
 for name,t in checks.items():
    for arg in t['depends']+t['against']:
        bid=inputs[arg]['block']
        formula[bid].append(name)
        for r in back[bid]:
            if byId[r]['topic']==t['topic']:tests[r].append(name)
 for r in rows:r['formulaHints']=sorted(set(tests[r['id']]))
 details=[]
 for i,p,cands,rs in tree['blocks']:
    assert i==len(details) and sorted(rs)==sorted(back[i])
    details.append([i,p,cands,rs,sorted(set(formula[i]))])
 from missing import collect
 reasons=collect(k)
 for x in rawdata['candidates']:
    used=tree['candidates'][str(x['id'])]
    assert all(x['id'] in byId[v]['rawIds'] for v in used)
    x['mapped']=used
    x['disposition']=['linked','已登记的正文关联'] if used else reasons[x['id']]
 for r in rows:
    assert all(r['id'] in tree['candidates'][str(j)] for j in r['rawIds'])
 case['index']=dict(candidates=rawdata['candidates'],problems=rawdata['errors'],pages=pages,sections=rawdata['packets'],trace=details,corrections=tree['corrections'],merges=tree['merges'],edges=tree['edges'],diagnostics=layout['unread'])
 case['counts']=dict(pages=layout['pages'],sections=len(rawdata['packets']),sourceBlocks=len(details),sourceWithClaim=counted(c[3] for c in details),raw=len(rawdata['candidates']),rawUnlinked=counted(not r['mapped'] for r in rawdata['candidates']),invalidRaw=len(rawdata['errors']),unparsedFinal=len(doc['text']['errors']),directCitations=counted(r['formulaHints'] for r in rows),edges=tree['edges'],gaps=len(doc['text']['gaps']),mathStage=doc['math']['stage'])
def score():
 events=provenance();sub=read(O/'submission.json')
 prev=read(PREV/'output/scores.json')
 cases=[compare(k,next(c for c in prev['cases'] if c['key']==k)) for k in CASES]
 for c in cases:
    trace(c['key'],c)
 totals={n:sum(c['now'][n] for c in cases) for n in cases[0]['now']}
 fields=['both','loc','joint','topics','confirmed','strict','aligned','grounded']
 def macro(bucket):
    return {n:sum(c[bucket][n]/(c[bucket]['rows'] if n in ('both','loc','joint') else c[bucket]['kernel'] if n in ('aligned','grounded') else 12) for c in cases)/len(cases) for n in fields}
 totals['modelFaithful']=sum(g['formal'][0]=='F' for c in cases for g in c['goals'].values())
 totals['targetDirect']=sum(t['confirmed'] for c in cases for t in c['topics'] if t['id']==9)
 totals['ratingDirect']=sum(t['confirmed'] for c in cases for t in c['topics'] if t['id']==11)
 totals['citedTopics']=sum(t['citedTopic'] for c in cases for t in c['topics'])
 assert totals['topics']==34+totals['gains']-totals['losses']
 assert totals['kernel']==len(sub['verified'])==totals['proved']+totals['refuted']
 book=dict(cases=cases,old=prev['now'],now=totals,macro=dict(old=macro('before'),now=macro('now')),host='Claude Code',model=next(iter(events.values()))['model'],run=sha(O/'submission.json'),baseline=sha(PREV/'output/scores.json'))
 print('ADAPTIVE',totals,'macro',book['macro'])
 for c in cases:print(c['name'],c['now'],c['counts'])
 seal(O/'scores.json',book);seal(O/'sessions.json',events)
 safe_csv(O/'topics.csv',['报告','主题编号','主题','原参考页','基准完整','自适应完整','变化','旧二审D','新二审D','新严格D','语义A','语义B','数学覆盖','核验关系','A原因','B原因','数学评语'],[[c['name'],t['id'],t['topic'],t['page'],t['old'],t['current'],t['change'],t['oldDirect'],t['confirmed'],t['strict'],t['a'][1],t['b'][1],t['math'][1],','.join(t['math'][2]),t['a'][-1],t['b'][-1],t['math'][-1]] for c in cases for t in c['topics']])
 safe_csv(O/'claims.csv',['报告','行','主题','角色','内容','页码','原文块','原始候选','上游行','语义A','语义B','引文','共同通过','A理由','B理由','引文理由','相关公式（仅供追踪）'],[[c['name'],r['id'],r['topic'],r['kind'],r['claim'],r['pages'],[n for n,_ in r['citations']],r['rawIds'],r['parents'],r['a'][0],r['b'][0],r['loc'][0],r['all'],r['a'][-1],r['b'][-1],r['loc'][-1],r['formulaHints']] for c in cases for r in c['rows']])
 safe_csv(O/'formal.csv',['报告','ID','主题','含义','式子','方向','左值','右值','容差','局限','三审忠实','全部输入有据','二者兼备','语义A','语义B','数学审查意见'],[[c['name'],n,g['topic'],g['meaning'],g['expr'],g['direction'],g['lhs'],g['rhs'],g['tolerance'],g['limits'],g['aligned'],g['anchored'],g['strict'],g['a'][-1],g['b'][-1],g['formal'][-1]] for c in cases for n,g in c['goals'].items()])
 safe_csv(O/'coverage.csv',['报告','块','页','原始候选ID','正文陈述ID','命题ID','是否未进入陈述'],[[c['name'],i,pg,x,y,z,not y] for c in cases for i,pg,x,y,z in c['index']['trace']])

