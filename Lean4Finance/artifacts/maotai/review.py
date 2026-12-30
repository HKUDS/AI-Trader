"""Review layers; locations in this file are after parsing and blind model creation."""
from maotai import *
from excel_ir import Work,Parser,walk,closure,same,Stop,rect
def response(label):
 e=read('sessions/'+label+'.json')
 assert e['prompt']==sha(Path('sessions')/(label+'.txt'))
 return json.loads(re.sub(r'^\s*\x60{3}(?:json)?\s*|\s*\x60{3}$','',e['result'].strip()))
def clean(x):return float(x) if isinstance(x,F) else x
def normalized(ast):
 t=ast[0]
 if t=='cell':return ('cell',ast[1],ast[2])
 if t=='num':return ('num',str(F(ast[1])))
 if t=='range':return tuple(tuple(row) for row in rect(ast[1],ast[2]))
 if t=='fn' and ast[1]=='SUM':
    items=[]
    for a in ast[2:]:
        if a[0]=='range':
            items.extend(('cell',a[1],k.rsplit('!',1)[1]) for row in rect(a[1],a[2]) for k in row)
        else:items.append(normalized(a))
    if items:
        expr=items[0]
        for i in items[1:]:expr=('op','+',expr,i)
        return expr
 return tuple(normalized(y) if isinstance(y,list) else y for y in ast)
def grade(w,s,model):
 out=[]
 for rule in model['rules']:
    addr=s+'!'+rule['cell'];obj=w.cells[addr]
    impl=obj['ast']
    spec=Parser(s,rule['formula']).parse()
    exact=normalized(impl)==normalized(spec)
    try:val=w.calc(spec,'@review/'+addr);error=''
    except Stop as e:val=None;error=str(e)
    got=obj.get('value')
    state=('相同表达' if exact else '输入受阻' if val is None or got is None else '本次取值相同' if same(val,got) else '数值不同')
    out.append(dict(**rule,key=addr,impl=obj['raw'],actual=got,expected=val,status=state,error=error or obj.get('blocked',''),specAST=spec,implAST=impl))
 return dict(scope=model['scope'],limits=model['limits'],rules=out)
def issuer():
 pages=read(OUT/'annual.json');match=[]
 long=read(OUT/'925735adf.graph.json')['cells']
 for sh,coords in [('利润表',[(4,61,'一、营业总收入'),(5,61,'其中：营业收入'),(9,61,'其中：营业成本'),(29,62,'五、净利润'),(30,6,'归属于上市公司股东的净利润')]),
 ('资产负债表',[(27,57,'资产总计'),(39,58,'负债合计'),(40,58,'实收资本（或股本）'),(48,59,'益）合计')]),
 ('现金流量表',[(6,65,'量净额',0),(7,65,'量净额',1),(8,66,'量净额'),(9,66,'物的影响'),(10,66,'五、现金及现金等价物净增加额'),(11,66,'额 169,'),(12,66,'六、期末现金及现金等价物余额')])]:
    for row,pg,prefix,*which in coords:
        line=[r for r in pages[pg-1].splitlines() if r.startswith(prefix)][which[0] if which else 0]
        vals=re.findall(r'-?\d{1,3}(?:,\d{3})+\.\d{2}',line)
        assert len(vals)>=2,(sh,prefix,line)
        for i,letter in enumerate(['H','G']):
            amount=F(vals[i].replace(',',''))/1000000
            key=sh+'!'+letter+str(row)
            cell=long[key]['raw'];delta=F(str(cell))-amount
            assert long[sh+'!'+letter+'3']['raw'].startswith(str(2025-i))
            match.append(dict(key=key,year=2025-i,label=long[sh+'!A'+str(row)]['raw'],amount=vals[i],page=pg,cell=cell,delta=float(delta),ok=abs(delta)<=F('0.05')))
 return match
def audits():
    inventory=read(OUT/'all.json')
    for k,v in inventory.items():
        assert v['sha']==sha(files()[v['sha']])
    assert len(inventory)==23
    public=Work(Path('public/Nvidia2024.xlsx'))
    legacy=Work(next(SRC.glob('600519*202605工作稿.xlsx')))
    main=read(OUT/'925735adf.graph.json')['cells']
    controls=[]
    for col in 'BCDEFGHIJ':
        for sh,name,pos,neg in [('资产负债表','资产与负债权益',[27],[39,48]),('资产负债表','负债权益总计',[49],[39,48]),
                ('利润表','净利润与归属',[29],[30,31]),('利润表','税前及税费',[27],[29,28]),('现金流量表','净变动',[10],[6,7,8,9]),('现金流量表','期末余额',[12],[11,10])]:
            addrs=[sh+'!'+col+str(n) for n in pos+neg]
            vals=[main.get(n,{}).get('raw') for n in addrs]
            if any(v is None for v in vals):delta=None
            else:delta=F(str(vals[0]))-sum(F(str(y)) for y in vals[1:])
            limit=len(vals)*F('0.05')
            controls.append(dict(name=name,period=main[sh+'!'+col+'3']['raw'],cells=addrs,values=vals,difference=clean(delta),halfWidth=float(limit),state='空值待核' if delta is None else '舍入相容' if abs(delta)<=limit else '超出显示精度'))
    series=read(OUT/'a905089af.graph.json')['cells'];versions=[]
    for ac,bc in zip('DEFGHIJ',['E','I','M','Q','U','V','W']):
        for ar,br in [(4,4),(5,5),(9,6),(12,7),(30,8)]:
            u='利润表!'+ac+str(ar);v='利润表!'+bc+str(br)
            va,vb=main[u]['raw'],series[v]['raw']
            versions.append(dict(metric=main['利润表!A'+str(ar)]['raw'],period=main['利润表!'+ac+'3']['raw'],first=u,second=v,left=va,right=vb,ok=va==vb))
    iss=issuer()
    out=dict(public=grade(public,'Valuation output',response('public')),legacy=grade(legacy,'模型',response('legacy')),issuer=iss,controls=controls,versions=versions)
    for w,k,focus in [(public,'public',['Valuation output!B52','Valuation output!M59','Valuation output!C28','Summary Sheet!H28','Input sheet!B59','Input sheet!B60','Input sheet!B68']), (legacy,'legacy',['模型!F5','模型!H8','模型!B27','模型!B29','模型!B30','模型!B32','模型!B15','模型!B16'])]:
        g=out[k]
        g['impact']={i:w.impact(i) for i in focus}
        target=focus[0] if k=='public' else '模型!B30'
        g['upstream']=dict(static=sorted(closure(w.deps,target)),active=sorted(closure(w.active,target)))
        g['activeCycles']=__import__('excel_ir').cycles({i:w.active[i] for i in w.deps})
        g['hidden']=len([s for s in w.sheets if s['state']!='visible'])
        g['affected']={i:sorted(set(w.impact(i)['static']) & {target}) for i in focus}
        print(k,'rules',Counter(x['status'] for x in g['rules']),'affected',g['affected'],'active cycles',len(g['activeCycles']))
        print('nonidentity',[(x['cell'],x['status'],x['actual'],x['expected']) for x in g['rules'] if x['status']!='相同表达'][:16])
    print('issuer',len(iss),[x['key'] for x in iss if not x['ok']],'controls',Counter(x['state'] for x in controls),'versions',sum(x['ok'] for x in versions))
    print('control exceptions',[(x['period'],x['cells'][0],x['difference']) for x in controls if x['state']!='舍入相容'])
    print('CAGR', (174144.1/109464.3)**(1/3)-1,'EPS historical',82320.1/1256.2)
    save(OUT/'audit.json',out)
if __name__=='__main__':audits()
