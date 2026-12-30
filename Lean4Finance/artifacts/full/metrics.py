from audit import *
from review import usage
fields=['topics','faith','discovery','direct','accuracy','cause','precision','recall','allDiscovery','reviewed']
def yes(x):return x is True or x=='true'
def key(x):return str(x).strip().upper()
def norm(ids):
 if not isinstance(ids,list):ids=[ids]
 return {key(i) for i in ids}
def measure(orig):
 k='pair'+orig;d=D/k
 registration=read(BASE/'registration.json')
 assert registration[orig][0]==sha(file(k)) and registration[orig][1]==sha(A/f'{orig}-gold.json')
 gold=result(orig,'gold');ref={key(r[0]):r for r in gold['properties']}
 assert len(ref)==len(gold['properties'])
 order=read(d/'blind.json');assert sorted(order)==list('abcd')
 judges={arm:result(k,'judge'+str(j)) for j,arm in enumerate(order)}
 exclusions=set()
 for j in judges.values():
    for rec in j['invalidReference']:
        exclusions.update(norm(rec[0] if isinstance(rec,list) else rec)&set(ref))
 valid=set(ref)-exclusions;defects={n for n in valid if yes(ref[n][-1])};rows=[];proof=read(d/'kernel.json')
 for arm in 'abcd':
    docu=result(k,arm);findings=docu['findings'];judge=judges[arm];marks={int(row[0]):row for row in judge['findings'] if len(row)>=8 and str(row[0]).isdigit()}
    assert set(marks)==set(range(1,len(findings)+1)) and len(judge['findings'])==len(findings)
    allSeen=set();matched=set();direct=set();confirmed=set();faith=right=cause=flags=hits=0
    hitsList=[]
    for i,f in enumerate(findings,1):
        flag=len(f)>6 and yes(f[6]);flags+=int(flag)
        if i not in marks:continue
        z=marks[i]
        if len(z)==9 and type(z[1])==int and z[1] in range(1,13):z=z[:1]+z[2:]
        a,t,ids,ok,att,calc,defect,reason=z
        assert t in ('F','P','X') and isinstance(ids,list) and all(type(y)==bool for y in (ok,att,calc,defect)),(k,arm,i,z[:7])
        assert len(f)==8 and (type(f[6])==bool or f[6] in ('true','false')),(k,arm,i,f[:7])
        same=norm(ids)&set(ref);m=same&valid
        allSeen.update(same);matched.update(m)
        faithful=t=='F'
        faith+=int(faithful);right+=int(yes(ok) and faithful);cause+=int(yes(att) and faithful)
        if faithful and yes(calc) and yes(ok):direct.update(m)
        if flag and faithful and yes(ok) and yes(defect) and m&defects:
            hits+=1;confirmed.update(m&defects);hitsList.append([i,sorted(m&defects),reason])
    sessions=[usage(k,q) for q in [('program' if arm=='a' else 'design'),arm]]
    assert all(s['model']==read(A/f'{orig}-gold.json')['model'] and s['seconds']<=1801 for s in sessions)
    t=read(d/('timeA.json' if arm=='a' else 'timeD.json'));wall=sum(v for n,v in t.items() if n in {'a':['free'],'b':['local'],'c':['local','global'],'d':['local','global','kernel']}[arm])
    assert wall<=300
    totalSeconds=round(sum(s['seconds'] for s in sessions)+wall,2)
    tokens=lambda n:sum(s['usage'].get(n,0) for s in sessions)
    count=len(findings)
    rows.append(dict(arm=arm.upper(),topics=[len({str(r[0]) for r in judge['topics'] if r[1]=='F'}),12],faith=[faith,count],discovery=[len(matched),len(valid)],direct=[len(direct),len(valid)],accuracy=[right,count],cause=[cause,count],precision=[hits,flags],recall=[len(confirmed),len(defects)],allDiscovery=[len(allSeen),len(ref)],reviewed=[len(set(marks)&set(range(1,count+1))),count],seconds=totalSeconds,computationSeconds=round(wall,3),input=tokens('input_tokens')+tokens('cache_read_input_tokens')+tokens('cache_creation_input_tokens'),output=tokens('output_tokens'),nominalUSD=round(sum(s.get('cost') or 0 for s in sessions),6),receipt=proof['count'] if arm=='d' else None,confirmed=hitsList,missing=sorted(valid-matched),programExit=read(d/'free.json')['exit'] if arm=='a' else None,judge=usage(k,'judge'+str(order.index(arm))),sessions=sessions))
 return dict(rows=rows,raw=len(ref),removed=sorted(exclusions),defects=sorted(defects),source=sha(file(k)),gold=registration[orig][1])
def compare():
 data={k:measure(k) for k in NEW};total=[]
 for i,a in enumerate('ABCD'):
    rows=[d['rows'][i] for d in data.values()]
    out={name:[sum(y) for y in zip(*(r[name] for r in rows))] for name in fields}
    for name in ['seconds','input','output','computationSeconds','nominalUSD']:out[name]=round(sum(r[name] for r in rows),4)
    total.append(dict(arm=a,**out))
 assert len({s['session'] for d in data.values() for r in d['rows'] for s in r['sessions']})==18
 seal(BASE/'comparison.json',dict(cases=data,total=total))
 for x in total:print(x)

