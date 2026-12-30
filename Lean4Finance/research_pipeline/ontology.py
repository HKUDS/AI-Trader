"""Versioned concept and operator catalogue. Reading-only access to the real evidence.
Exact aliases yield candidates. Unknown scope is not proof of compatibility."""
from __future__ import annotations
import csv,hashlib,json,re,unicodedata,argparse
from fractions import Fraction as F
from .store import PROJECT

DIR=PROJECT/'research_v2/ontology'
VERSION='1.0.0'
ART=PROJECT/'corpus/nvidia/ontology'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ensure(test,msg):
    if not test:raise ValueError(msg)
def norm(s):
    s=unicodedata.normalize('NFKC',s).casefold().replace('’',"'")
    return re.sub(r'[\s._-]+',' ',s).strip()
def rows(name):
    with (DIR/(name+'.tsv')).open() as fp:
        for row in csv.reader(fp,delimiter='\t'):
            if row and row[0]!='id':yield row

PARENT={'finance':'财务报表','market':'市场与比较对象','ratio':'财务比率','change':'变化与达成率',
        'business':'业务机制与风险','meta':'来源与日期','rating':'评级与收益','valuation':'估值',
        'evidence':'证据','logic':'逻辑','model':'算子参数'}
TYPES={'model.amount':{'USDm'},'model.profit':{'finance.net_profit','finance.patmi','finance.adjusted_patmi'},
       'model.rate':{'pct'},'model.price':{'USD/share'},'model.multiple':{'multiple'}}
MARGINS={'finance.net_profit':'ratio.net_margin','finance.patmi':'ratio.patmi_margin',
         'finance.gross_profit':'ratio.gross_margin','finance.ebitda':'ratio.ebitda_margin'}
def catalogue():
    c={};a={};ops={};names={}
    for cid,unit,label,syn,definition in rows('concepts'):
        group=cid.split('.')[0]
        ensure(group in PARENT and re.fullmatch('[a-z]+[.][a-z_]+',cid) and cid not in c,'duplicate/invalid '+cid)
        aliases=list(dict.fromkeys(syn.split('|')))
        c[cid]=dict(id=cid,group=group,label=label,aliases=aliases,unit=unit,definition=definition)
        for phrase in [cid,label,*aliases]:
            a.setdefault(norm(phrase),set()).add(cid)
    for key,label,syn,sig,output,symbol,rule,domain in rows('operators'):
        ensure(key not in ops and re.fullmatch('[a-z]+[.][a-z_]+',key),'operator ID '+key)
        arg=[dict(zip(('name','type'),s.split(':'))) for s in sig.split()]
        ensure(output in c and all(x['type'] in c for x in arg) and len({x['name'] for x in arg})==len(arg),key+' signature')
        module,name=symbol.split('.')
        path='ResearchCore/'+module+'.lean'
        src=(PROJECT/path).read_text().splitlines()
        ix=[i+1 for i,s in enumerate(src) if re.match(r'^def '+re.escape(name)+r'\b',s)]
        ensure(len(ix)==1,'Lean symbol '+symbol)
        ops[key]=dict(id=key,label=label,aliases=syn.split('|'),inputs=arg,output=output,
            lean='ResearchCore.'+symbol,path=path,line=ix[0],domain=domain,rule=rule,
            mode='lean' if rule in ['typed','both','either'] else 'numeric',version=VERSION)
        for phrase in [key,*syn.split('|')]:
            k=norm(phrase)
            ensure(k not in names,'ambiguous operator '+phrase);names[k]=key
    return dict(version=VERSION,groups=PARENT,concepts=c,operators=ops,
                aliases={k:sorted(v) for k,v in sorted(a.items())},operatorAliases=names)

def lookup(catalog,text,*,role=None,unit=None,group=None):
    ids=catalog['aliases'].get(norm(text),[])
    if role is not None:
        ensure(role in ('trading','peer','peg','implied'),'unsupported alias role')
        allowed={'trading':{'market.pe','market.pb'},'peer':{'market.peer_pe'},
                 'peg':{'valuation.pe_multiple','valuation.pb_multiple'},'implied':{'valuation.implied_pe'}}[role]
        ids=[x for x in ids if x in allowed]
    items=[catalog['concepts'][x] for x in ids]
    items=[x for x in items if (not unit or x['unit']==unit) and (not group or group==x['group'])]
    return dict(status='resolved' if len(items)==1 else 'ambiguous' if items else 'unresolved',candidates=items)

def operator(catalog,text):
    key=catalog['operatorAliases'].get(norm(text))
    if not key:raise ValueError('Unregistered operator '+text)
    return catalog['operators'][key]

def compatibility(x,y):
    """Safe substitution only; intentional cross-version comparisons use named operations."""
    keys=['concept','entity','period','base','currency','unit','role','broker','basis','shareBasis','version','qualifier','precision','asOf']
    diff=[k for k in keys if x[k]!=y[k]]
    uncertain=[k for k in keys if 'unknown' in (x[k],y[k])]
    return {'interchangeable':not diff and not uncertain and x['precision']=='printed' and x['value']==y['value'],
            'different':diff+(['value'] if x['value']!=y['value'] else []),'unresolved':uncertain}

def result_type(catalog,key,concepts):
    op=operator(catalog,key);cs=catalog['concepts']
    ensure(len(concepts)==len(op['inputs']),'arity '+key)
    for a,t in zip(concepts,op['inputs']):
        b=t['type'];others=TYPES.get(b,set())
        if op['rule']=='margin' and t['name']=='profit':others=set(MARGINS)
        ensure(a in cs and (a==b or a in others or cs[a]['unit'] in others),'type '+a+' / '+b)
    if op['id']=='accounting.growth':ensure(concepts[0]==concepts[1],'same metric required')
    if op['rule']=='margin':
        ensure(concepts[0] in MARGINS,'specific profit measure required')
        return MARGINS[concepts[0]]
    if op['id'] in ('unit.usdb_to_usdm','forecast.revise','forecast.increment','math.scale','math.delta'):return concepts[0]
    return op['output']

def arguments(catalog,key,obs,asof=None):
    op=operator(catalog,key);key=op['id']
    output=result_type(catalog,key,[x['concept'] for x in obs])
    if key=='valuation.implied_book':
        ensure(obs[1]['role']=='market' and obs[0]['asOf']==obs[1]['asOf'],'explicit market snapshot required')
    if key=='valuation.spread':
        ensure(obs[0]['qualifier']==obs[1]['qualifier'] and obs[0]['period']!='unknown','model vintage')
    if key=='forecast.margin_factor':
        ensure(all(a['role']=='revision' for a in obs),'revision role')
    if key in ('math.ratio','math.delta','accounting.attainment'):
        ensure(obs[0]['concept']==obs[1]['concept'],'matching measure required')
    if key=='rating.barrier':
        ensure(obs[1]['role']=='policy' and obs[1]['qualifier'] in ('large','small'),'issuer threshold')
    if key=='valuation.pe' or key=='valuation.pb':
        ensure(obs[1]['role']=='assumption' and obs[0]['period']!='unknown','independent base and peg')
    if any(x['role']=='conflict' for x in obs):raise ValueError('unresolved conflict')
    for x in obs:
        ensure(x['value'] is not None and x['precision']=='printed' and x['channel']!='sidebar','not an exact input')
        if asof:
            from datetime import date
            day=date.fromisoformat(asof)
            ensure(max(date.fromisoformat(x['asOf']),date.fromisoformat(catalog['reports'][x['report']]['date']))<=day,'future observation')
        ensure(x['unit']==catalog['concepts'][x['concept']]['unit'],'unit')
        ensure(x['role']!='goal' or key.startswith(('market.','rating.')),'conclusion leakage')
    ensure(len({x['version'] for x in obs})==1,'cross-version join requires an explicit bridge')
    if key!='valuation.discount':ensure(len({x['entity'] for x in obs})==1,'entity mismatch')
    else:ensure(obs[0]['entity']=='NVDA' and obs[1]['entity']=='peers','benchmark')
    ensure(len({x['base'] for x in obs})==1 or key=='forecast.margin_factor','incompatible base measure')
    if key in ('accounting.growth','accounting.margin'):
        ensure(all(x['role'] in ['forecast','historical'] for x in obs),'no guidance or segment substitution')
    if key=='accounting.growth':
        x,y=obs
        ensure(x['period'].startswith('FY') and x['period'][:-4]==y['period'][:-4] and
               int(y['period'][-4:])==int(x['period'][-4:])+1,'nonadjacent fiscal periods')
    elif key=='market.target_change':
        ensure([x['qualifier'] for x in obs]==['previous','current'] and obs[0]['shareBasis']==obs[1]['shareBasis']!='unknown','share basis')
    elif key=='forecast.margin_factor':
        ensure([x['base'] for x in obs]==['finance.revenue','finance.patmi'] and obs[0]['period']==obs[1]['period'],'revision pairing')
    elif key=='rating.barrier':
        ensure(obs[1]['broker']==obs[0]['broker']=='DBS' and obs[1]['period']=='12m','mandate mismatch')
    elif key not in ('rating.total_return','rating.lower_buy','rating.gap','valuation.implied_book'):
        ensure(len({x['period'] for x in obs})==1,'period bridge required')
    if key in ('accounting.growth','accounting.margin'):
        ensure(len({x['series'] for x in obs})==1,'different source table')
    elif key in ('valuation.pe','valuation.pb','accounting.eps','accounting.fcf','accounting.book_roll',
                 'accounting.calendar','rating.lower_buy','rating.total_return','rating.gap','forecast.revise','forecast.increment'):
        ensure(all(x['basis']!='unknown' and x['shareBasis']!='unknown' for x in obs),'unattested basis')
    values=[F(x['value']) for x in obs]
    if key in ('unit.usdb_to_usdm','market.proxy_shares'):
        ensure(obs[0]['rawUnit']=='USDbn','requires USDbn source');values[0]/=1000
    return output,values

def arithmetic(op,v):
    """Exact arithmetic only. Call arguments first when working with observations."""
    k=op['rule'];x=v[0];y=v[1] if len(v)>1 else None
    if k in ('growth','attain','total'):ensure((y if k=='total' else x)>0,'invalid denominator')
    if k in ('margin','discount','div','proxy'):ensure(y>0,'invalid denominator')
    if k=='mfactor':ensure(x>-100,'invalid sales revision')
    if op['id'] in ('valuation.pe','valuation.pb'):ensure(x>0 and y>0,'positive base and peg')
    if k in ('hurdle','gap','buy'):ensure((y if k=='gap' else x)>0,'invalid quote')
    if k=='weighted':ensure(0<=v[2]<=1,'weight')
    if k=='flow':ensure(x>=0 and y>=0 and 0<=v[2]<=1 and 0<=v[3]<=1 and v[4]>0,'volume and rates')
    if k=='min':ensure(x>=0 and y>=0,'negative volume')
    if k=='complement':ensure(0<=x<=1,'rate')
    if k=='prior':ensure(-1<v[2]<y,'spread')
    if k=='growth':return 100*(y-x)/x
    if k=='margin':return 100*x/y
    if k=='attain':return 100*y/x
    if k=='discount':return 100*(y-x)/y
    if k=='factor':return (100+x)/100
    if k=='mfactor':return (100+y)/(100+x)
    if k=='fraction':return x/100
    if k=='increment':return x*y/100
    if k=='revision':return x*(100+y)/100
    if k=='hurdle':return x*(100+y)/100
    if k=='proxy':return x*1000/y
    if k=='sub':return x-y
    if k=='div':return x/y
    if k=='billion':return x*1000
    if k=='mul':return x*y
    if k=='identity':return x
    if k=='total':return (x+v[2]-y)*100/y
    if k=='gap':return x+v[2]-y*(1+v[3]/100)
    if k=='buy':return y+v[2]>x*(1+v[3]/100)
    if k=='min':return min(x,y)
    if k=='weighted':return x*v[2]+y*(1-v[2])
    if k=='book':return x+y-v[2]+v[3]
    if k=='flow':return min(x,y)*v[2]*v[3]*v[4]
    if k=='complement':return 1-x
    if k=='prior':return (x-10)/(y-v[2])
    if k=='pv':
        ensure(x>=0 and -100<v[2]<y,'invalid spread')
        return x*100/(y-v[2])
    if k=='dcf':
        g,roll,tail,shield,debt,shares=v[2:]
        ensure(-1<g<y and shares>0 and roll>0 and tail>=0 and 0<=shield<x,'invalid discounted route')
        return (roll*(x+(x-shield)*tail*(1+g)/(y-g))/(1+y)-debt)/shares
    raise ValueError('Lean-only rule '+op['id'])

def read_archive():
    cert=json.loads((ART/'receipt.json').read_text())
    ensure(digest(ART/'registry.json')==cert['registry'] and all(digest(PROJECT/k)==h for k,h in cert['files'].items()),'registry changed; rebuild first')
    data=json.loads((ART/'registry.json').read_text())
    ensure(data['version']==VERSION,'version')
    for path,h in {(op['path'],op['leanHash']) for op in data['operators'].values()}:
        ensure(digest(PROJECT/path)==h,'changed implementation '+path)
    return data

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=['lookup','op','compare','apply','sources'])
    ap.add_argument('values',nargs='+');ap.add_argument('--role',choices=['trading','peer','peg','implied'])
    ap.add_argument('--as-of')
    opt=ap.parse_args();v=opt.values;d=read_archive()
    if opt.action=='lookup':out=lookup(d,v[0],role=opt.role)
    elif opt.action=='op':out=operator(d,v[0])
    elif opt.action=='compare':out=compatibility(*(d['observations'][k] for k in v))
    elif opt.action=='sources':out=[k for k,x in d['observations'].items() if x['concept']==v[0]]
    else:
        op=operator(d,v[0]);obs=[d['observations'][k] for k in v[1:]]
        typ,vals=arguments(d,op['id'],obs,opt.as_of)
        out=dict(operator=op['id'],output=typ,value=str(arithmetic(op,vals)),inputs=v[1:],scope='conditional arithmetic only')
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
