from stage import *
def build():
 raw=read(R/'overview.json');assert not read(R/'errors.json')
 first={};rows=[]
 for t in sorted(raw,key=lambda t:t['pub']):
    co,period,k=t['company'],t['period'],t['key']
    yr=int(period[:4]);fy=period.endswith('FY')
    seq=list(map(D,t['values']))
    if t['flag']:
        if co in ['贵州茅台','山西汾酒']:
            fields=[(0,'当期'),(1,'调整后'),(1,'调整前'),(2,'调整后'),(2,'调整前')] if len(seq)==5 else [(0,'当期'),(1,'同期'),(2,'调整后'),(2,'调整前')]
        else:fields=[(0,'当期'),(1,'调整前'),(1,'调整后'),(2,'调整前'),(2,'调整后')][:len(seq)]
    else:fields=[(0,'当期'),(1,'同期'),(2,'同期')][:len(seq)]
    for pos,(d,tag) in enumerate(fields):
        target=str(yr-d)+('FY' if fy or d and k in ('归母权益','资产总计') else 'H1')
        key=(co,target,k);val=seq[pos]
        if d==0:
            if key in first:tag='更正后'
            else:first[key]=val
        rows.append(dict(co=co,report=period,pub=t['pub'],key=k,file=t['file'],page=t['page'],period=target,tag=tag,amt=val))
 anomalies=[];hist=defaultdict(list)
 for x in rows:
    target=x['co'],x['period'],x['key'];orig=first.get(target)
    x.update(original=orig,delta=x['amt']-orig if orig!=None else None)
    if orig!=None and x['tag']=='调整前' and x['amt']!=orig:anomalies.append(('pre',x))
    if orig!=None and x['amt']!=orig and x['tag']=='同期' and not any(m['amt']==x['amt'] and m['tag'] in ['调整后','更正后'] for m in hist[target]):anomalies.append(('other',x))
    hist[target].append(x)
 distinct={str(k):sorted(set(v['amt'] for v in vs)) for k,vs in hist.items() if len(set(v['amt'] for v in vs))>1}
 evidence=defaultdict(dict);flags=[]
 for x in rows:
    p=(x['co'],x['report'],x['pub'],x['period'],x['tag']);evidence[p][x['key']]=x['amt']
 for p,vals in evidence.items():
    if '归母权益' in vals and vals['归母权益']>vals['资产总计']:flags.append([p,vals])
 save(R/'history.json',rows);save(R/'review.json',dict(distinct=distinct,anomalies=anomalies,flags=flags))
 print('records',len(rows),'changed',len(distinct),'unexplained',len(anomalies),'asset conflicts',len(flags))
 for tag,x in anomalies[:12]:print(tag,x['co'],x['report'],x['period'],x['key'],x['amt'],x['original'])
 for z in flags:print(z)
 print('non-unique by firm',Counter((k[0],k[1]) for k,vs in hist.items() if len(set(v['amt'] for v in vs))>1))
if __name__=='__main__':tables();build()

