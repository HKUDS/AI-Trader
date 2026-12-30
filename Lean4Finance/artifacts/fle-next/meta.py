from collect import *
names=['Revenue','Income from operations','Income before','tax','Net income']
codes='ROPTN'
def extract(p):
 for n,rows in tables(p):
    data={};prior=[]
    for j,r in rows:
        label=r[0].lower()
        if label=='revenue':f='R'
        elif label in ('income from operations','operating income'):f='O'
        elif label.startswith('income before') and 'tax' in label:f='P'
        elif 'income tax' in label and ('benefit' in label or 'provision' in label or 'expense' in label):f='T'
        elif label=='net income':f='N'
        else:
            if not data:prior+=r
            continue
        data[f]=(j,r)
    if {'R','O','P','N'}<=data.keys():
        assert 'T' in data,(p,n,[r for j,r in rows if 'tax' in r[0].lower()])
        break
 else:raise ValueError(p)
 rel='_8-K_' in p.name;isK='_10-K_' in p.name
 title=' '.join(prior);mon=re.search(r'(March|June|September|December)\s+(?:30|31)',title)[1];q=['March','June','September','December'].index(mon)+1
 y=int(re.search(r'20\d\d',title)[0]);assert y==int(p.name[:4])-(q==4) and isK==(q==4 and not rel),(p,title)
 obs=[]
 assert q==4 if isK else 'Three Months' in title,(p,title)
 for f in codes:
    j,r=data[f];nums=' '.join(i for i in r[1:] if i!='$').replace(' )',')').replace('( ','(')
    vals=[int(v.replace(',','').replace('(','-').replace(')','').replace('−','-')) for v in nums.split()]
    assert len(vals) in ([3] if isK else [2,4]),(p,r)
    if len(vals)==4:assert re.search(['','Three','Six','Nine','Year|Twelve'][q],title),(p,title)
    for index,scope in ([(0,'Y')] if isK else [(0,'Q')]+([(2,'Y')] if len(vals)==4 else [])):
        obs.append(dict(id=f'{y}Q{q}-{"release" if rel else "filing"}-{scope}-{f}',doc=p.name,year=y,quarter=q,period=scope,metric=f,value=vals[index],raw=r,table=n,row=j,column=index+1,header=title))
 return obs
def dataset():
 reg=read(R/'registered.json');assert len(reg)==34
 allrows=[]
 for item in reg:
    p=S/item['key'];assert sha(p)==item['sha256']
    if p.suffix=='.htm':allrows+=extract(p)
 assert len({x['id'] for x in allrows})==len(allrows)
 assert len({x['doc'] for x in allrows})==28
 seal(R/'holdout.json',allrows)
 brief="""You are an independent text-only financial data reviewer. No tools, no code, no external sources. These are actual FLE Meta financial statement rows extracted from 28 primary reports, current-year amounts only, USD millions. The first column is the period, next source and scope Q for standalone quarter or Y cumulative Jan through quarter-end. R revenue O operating income P pretax T income tax (negative is a benefit) N net income. Test same-period pairs, pretax-tax=net and quarters vs cumulative within each year. Distinguish apparent differences at displayed precision from contradiction after rounding. Identify concrete observed nonzero discrepancies only, never invent or impute a fact. Return ONLY JSON {"observations":[{"year":2023,"q":1,"metric":"R","kind":"pair|profit|sum","evidence":"brief numbers and reasoning"}],"limits":"string"}. For profit use metric N. Use actual years and quarters only. No Markdown.\n"""
 block=defaultdict(dict)
 for x in allrows:block[x['id'][:-2]][x['metric']]=x['value']
 lines=['id R O P T N']+[k+' '+' '.join(str(row[i]) for i in codes) for k,row in sorted(block.items())]
 path=A/'blind.txt'
 text=brief+'\n'.join(lines)
 if path.exists():assert path.read_text()==text
 else:path.write_text(text);path.chmod(0o400)
 print('sealed',len(allrows),len(block),sha(path),'protocol',sha('protocol.json'))
 print('quarters and reporting scopes',list(block))


def check():
 sys.path.insert(0,str(Path('../fleLogs/solver').resolve()))
 import z3
 dataset()
 data=read(R/'holdout.json');blind=read(A/'blind.json')
 assert blind['prompt']==sha(A/'blind.txt')
 raw=json.loads(blind['result']);buckets=defaultdict(list)
 for x in data:buckets[x['id'][:6]+x['period']+x['metric']].append(x)
 pairs=[];profit=[];sums=[];seen=set();witness={};bound=[]
 for k,rows in sorted(buckets.items()):
    if len(rows)==2:
        pairs.append(dict(key=k,ids=[r['id'] for r in rows],diff=rows[0]['value']-rows[1]['value']))
    else:assert k[5:7]=='4Q' and len(rows)==1
    if k[-1]=='N':
        ids=[k[:-1]+f for f in 'PTN'];v=[buckets[i][0]['value'] for i in ids]
        profit.append(dict(key=k,ids=ids,values=v,diff=v[0]-v[1]-v[2]))
    if k[6]=='Y':
        ids=[k[:5]+str(q)+'Q'+k[7] for q in range(1,int(k[5])+1)]
        inputs=[buckets[i][0]['value'] for i in ids]
        sums.append(dict(key=k,ids=ids,values=inputs,ytd=rows[0]['value'],diff=rows[0]['value']-sum(inputs),within=2*abs(rows[0]['value']-sum(inputs))<=len(inputs)+1))
 assert not any(x['diff'] for x in pairs)
 def pos(k,kind):return f"{k[:6]}-{kind}-{k[-1]}"
 exact={pos(x['key'],name) for name,lst in [('pair',pairs),('profit',profit),('sum',sums)] for x in lst if x['diff']}
 mentions={f"{x['year']}Q{x['q']}-{x['kind']}-{x['metric']}" for x in raw['observations']}
 # All facts share a single set of quarterly latent dollar amounts.
 solver=z3.Solver();solver.set(timeout=30000)
 keys=sorted(k for k in buckets if k[6]=='Q')
 v={k:z3.Int(k) for k in keys}
 for k in keys:
    if k[-1]=='N':solver.add(v[k]==v[k[:-1]+'P']-v[k[:-1]+'T'])
 for x in data:
    k=x['id'][:6]+x['period']+x['metric']
    terms=[k] if k[6]=='Q' else [k[:5]+str(i)+'Q'+k[-1] for i in range(1,int(k[5])+1)]
    d=sum(v[a] for a in terms)-x['value']*10**6
    solver.add(d<500000,d> -500000)
    bound.append(dict(id=x['id'],keys=terms,usd=x['value']*10**6))
 answer=solver.check()
 assert answer==z3.sat,answer
 m=solver.model()
 assignment={k:m.eval(v[k]).as_long() for k in keys}
 for x in bound:
    x['delta']=sum(assignment[k] for k in x['keys'])-x['usd']
    assert abs(x['delta'])<500000
 for k in keys:
    if k[-1]=='N':assert assignment[k]==assignment[k[:-1]+'P']-assignment[k[:-1]+'T']
 summary=dict(rows=len(data),variables=len(keys),paired=len(pairs),profit=len(profit),sums=len(sums),sumDiff=sum(bool(x['diff']) for x in sums),profitDiff=sum(bool(x['diff']) for x in profit),reported=len(mentions),shared=sorted(exact&mentions),added=sorted(exact-mentions),unmatched=sorted(mentions-exact),solver=z3.get_version_string(),status='sat',verifiedDefects=0)
 res=dict(summary=summary,exact=dict(pairs=pairs,profit=profit,sums=sums),bounds=bound,witness=assignment,protocol=sha('protocol.json'),facts=sha(R/'holdout.json'),blind=sha(A/'blind.json'))
 save(R/'meta.json',res)
 print(summary)
 print('nonzero',[(x['key'],x['diff']) for x in sums if x['diff']])

