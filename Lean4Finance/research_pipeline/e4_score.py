"""Post-commit audit. Never imported by the Claude Code runtime; no scores fed back."""
from .e4_host import *
from .verification_helpers import ALLOWED_AXIOMS
from collections import Counter
from fractions import Fraction as F
OUT=ROOT/'holdout'
LABEL={'alba':('ABCG Research','2025-06-16',8,'178','DCF 与市盈率混合估值'),
       'henry':('Henry Fund','2025-04-17',33,'152','优先采用 DCF，比较股利折现与同业估值'),
       'sigma':('6Σ Research','2025-06-20',71,'223','盈利增速、PEG 重估与多种退出价格'),
       'iowa':('Krause Fund 课程报告','2025-11-16',28,'198.22','DCF 与经济利润法，对比股利折现和相对估值')}
def indexed(rows,ids):
    d={int(x[0]):x for x in rows if str(x[0]).isdigit()}
    ensure(set(d)==set(ids) and len([x for x in rows if str(x[0]).isdigit()])==len(d),'ambiguous row ID')
    return d
def gather():
    from .e4_session import profile
    ensure(digest(REF/'registration.json')==read(REF/'gold.lock')['registration'],'registration changed')
    ensure(digest(REF/'gold.lock')==read(RUN/'submission.lock')['gold'],'gold changed')
    reg=read(REF/'registration.json')
    ensure(reg['prompts']==digest(Path(__file__).with_name('e4_prompts.py')),'rubric changed')
    assert digest(B/'shadow-public.pem')=='94bbc136dfc4928516c56d02d6f4f0b6d47be9991ee039ebe94d868ee56d73ee'
    ensure(all(digest(PROJECT/f)==h for f,h in read(ROOT/'dynamic/delivery.json')['digests'].items()),'C4 changed')
    ensure(all(digest(PROJECT/f)==h for f,h in read(ROOT/'frozen/delivery.json')['files'].items()),'D4 changed')
    sessions=[];by={};strict=[];cases=[]
    for k in CASES:
        item=reg['inputs'][k];name,day,pages,price,thesis=LABEL[k]
        ensure(item['pages']==pages and digest(SRC/(k+'.pdf'))==item['sha']==read(B/'intake'/k/'result.json')['source'],'wrong PDF')
        ensure(item['independent']==digest(REF/(k+'.pages')) and item['packet']==digest(Path(read(B/'intake'/k/'result.json')['packet'])),'different extraction')
        ensure(digest(REF/(k+'.key'))==read(REF/'gold.lock')['keys'][k]['reference'],'rubric changed')
        assert all(digest(RUN/n)==v for n,v in read(RUN/'submission.lock')['submissions'][k]['work'].items())
        sub=read(RUN/(k+'.submission'));assert sub==submission(k)
        ensure((RUN/(k+'.draft.prompt')).read_text()==AUTHOR+'\n'+original(k),'generator contamination')
        for directory in (RUN,REF):
            for filepath in directory.glob(k+'.*.json'):
                event=read(filepath)
                if event.get('host')!='Claude Code':continue
                phase=filepath.name.split('.')[1]
                prompt=directory/(k+('.prompt' if phase=='gold' else '.'+phase+'.prompt'))
                assert digest(prompt)==event['packet']
                assert event['profile']==hashlib.sha256(profile().encode()).hexdigest()
                sessions.append(dict(k=k,phase=phase,model=event['model'],elapsed=event['elapsed'],idHash=hashlib.sha256(event['session'].encode()).hexdigest(),packet=event['packet'],sha=digest(filepath),finished=event['finished'],work=event['workdir']))
        a,b,loc,ma=[result(REF/(k+'.'+s+'.json')) for s in ['judge','check','loc','reviewmath']]
        qa,qb,links=[indexed(v,range(1,13)) for v in (a['topics'],b['topics'],ma['links'])]
        narrative=sub['narrative'];ids=range(1,len(narrative)+1)
        c1,c2,l=[indexed(v,ids) for v in (a['claims'],b['claims'],loc['rows'])]
        assert len(loc['inputs'])==len(sub['model'].get('inputs',{})) and len(a['goals'])==len(sub['goals'])==len(b['goals'])
        flagged=[];claims=[]
        for i,t,anchors in narrative:
            flag=t.startswith('疑点')
            assert all(q[i][1] in ('F','P','X') for q in (c1,c2,l))
            if flag:flagged.append(i)
            claims.append(dict(id=i,text=t,anchors=anchors,flag=flag,a=c1[i][1:],b=c2[i][1:],loc=l[i][1:]))
        r,env=diagnostic(k)
        ensure(r['complete'] and r['spec']['model']==read(RUN/f'{k}.model2'),'edited report')
        assert r['spec']['published']==day,(k,r['spec']['published'])
        assert all(set(a['axioms'])<=ALLOWED_AXIOMS for a in r['history'] if a['result'] in ('proved','refuted'))
        assert set(r['states'])=={x['id'] for x in sub['firstClaims']} and len(ma['goals'])==len(r['states']),'goal change'
        proofids=set(r['states'])
        assert all(x=='proved' for x in r['states'].values())
        results=[]
        for n,pg,quote,gold in read(REF/(k+'.key')):
            assert norm(quote) in norm(read(REF/(k+'.pages'))[pg-1])
            m=links[n]
            ensure(qa[n][1] in ['F','P','M','X'] and qb[n][1] in ['F','P','M','X'] and m[1] in ['D','R','B','N'],'grade')
            ensure(set(m[2])<=proofids,'unknown formal goal')
            formal=m[1] if sub['goals'] else 'N'
            results.append(dict(id=n,name=TOPICS[n-1],page=pg,gold=gold,a=qa[n][1],b=qb[n][1],
                reasonA=qa[n][-1],reasonB=next((x for x in reversed(qb[n][3:]) if isinstance(x,str) and len(x)>1),''),
                refs=[int(z) for z in qa[n][2]],official=formal,diagnostic=m[1],mapping=m[2],why=m[3]))
        for i,c in enumerate(results):
            if c['official']=='D':assert qb[i+1][3]=='D' and c['mapping']
        # Preserve both reviewers' scores. Use the signed final state for mathematical coverage;
        # freezeStatus refers only to initial admission and is intentionally not a proof verdict.
        faults=[read(f) for f in sorted(RUN.glob(k+'.freeze*')) if 'run_id' not in read(f)]
        for f in faults:
            if f['status']=='format_error':continue
            aenv=read(B/'intake'/k/'diagnostics'/next(x.name for x in (B/'intake'/k/'diagnostics').glob('*.json') if read(x)['data']['result'].get('requestHash')==f['requestHash']))
            verifier=runpy.run_path(str(PROJECT/'finlean-plugin-1.3/plugins/finlean/scripts/sealed.py'))['check_envelope']
            ensure(verifier(aenv)['requestHash']==f['requestHash'],'unsigned rejection')
        verify=runpy.run_path(str(PROJECT/'finlean-plugin-1.3/plugins/finlean/scripts/sealed.py'))
        summary=dict(k=k,name=name,date=day,pages=pages,price=price,thesis=thesis,url=item['url'],source=item['sha'],
          claimed=len(sub['firstClaims']),certified=len(sub['goals']),grade=results,claims=claims,flags=flagged,inputs=loc['inputs'],
          faults=[dict(status=x['status'],reason=x['error'][:230]) for x in faults],full=not not sub['spec_hash'],
          conditional=ma['limit'],proofs=ma['goals'],questions=r['spec']['model']['question'],scope=r['spec']['model']['scope'],
          complete=all(y['a']=='F' for y in results) and all(results[z-1]['official']=='D' for z in [6,7,8,9,10,11]) and all(y['a'][0]!='X' for y in claims))
        cases.append(summary)
        write_json(OUT/(k+'.receipt.json'),env)
        write_json(OUT/(k+'.rejections.json'),faults)
        write_json(OUT/(k+'.original.json'),read(sorted(RUN.glob(k+'.model*'))[0]))
        write_json(OUT/(k+'.model.json'),r['spec']['model'])
        (OUT/(k+'.html')).write_text(verify['html']([r]))
        print(k,dict(Counter(x['a'] for x in results)),dict(Counter(x['a'][0] for x in claims)),dict(Counter(x['loc'][0] for x in claims)),len(flagged),len(sub['goals']),len(proofids))
    assert len(set(x['idHash'] for x in sessions))==len(sessions) and len(set(x['work'] for x in sessions))==len(sessions)
    assert max(x['finished'] for x in sessions if x['phase'] in ('gold','review'))<min(x['finished'] for x in sessions if x['phase']=='draft')
    assert max(x['finished'] for x in sessions if x['phase'] in ('draft','fix','fixnext','proof','retry','retrylast'))<min(x['finished'] for x in sessions if x['phase'] in ('judge','check','loc'))
    topics=[x for r in cases for x in r['grade']];claims=[x for r in cases for x in r['claims']];flags=[x for x in claims if x['flag']]
    assert len(topics)==48 and len(claims)==80 and len(flags)==14 and sum(c['certified'] for c in cases)==2
    totals=dict(topicA=Counter(t['a'] for t in topics),topicB=Counter(t['b'] for t in topics),bothTopic=sum(t['a']==t['b']=='F' for t in topics),
        claimA=Counter(t['a'][0] for t in claims),claimB=Counter(t['b'][0] for t in claims),bothClaim=sum(t['a'][0]==t['b'][0]=='F' for t in claims),
        loc=Counter(t['loc'][0] for t in claims),allThree=sum(t['a'][0]==t['b'][0]==t['loc'][0]=='F' for t in claims),
        flagA=Counter(t['a'][0] for t in flags),flagB=Counter(t['b'][0] for t in flags),bothFlag=sum(t['a'][0]==t['b'][0]=='F' for t in flags),
        signedFormal=Counter(t['official'] for t in topics),withReplay=Counter(t['diagnostic'] for t in topics),complete=sum(c['complete'] for c in cases))
    print(json.dumps(totals,ensure_ascii=False),len(sessions),'isolated sessions')
    summary=dict(stats=totals,registration=digest(REF/'registration.json'),gold=digest(REF/'gold.lock'),submission=digest(RUN/'submission.lock'),cases=cases)
    write_json(OUT/'results.json',summary);write_json(OUT/'sessions.json',sessions)
    write_json(OUT/'registration.json',reg)
    write_json(OUT/'gold.commit.json',read(REF/'gold.lock'));write_json(OUT/'submission.commit.json',read(RUN/'submission.lock'))
    return summary
if __name__=='__main__':gather()
