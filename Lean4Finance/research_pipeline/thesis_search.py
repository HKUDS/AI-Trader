"""Exact reference evaluator, independent of the Lean expression generator."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
from .store import PROJECT
import json

PROTOCOL=PROJECT/'research_v2/thesis_protocol.json'
STAGES=['delivered','sales','costChange','grossChange','pretaxChange','taxChange','net','cfo','fcf','target','hurdle','gap']
def evaluate(slug,x,k):
    one=F(1);zero=F(0)
    fund=k.get('funding',one);deploy=k.get('deployment',one)
    price=k.get('price',one);ramp=k.get('ramp',zero);saving=k.get('saving',zero)
    tax=k.get('tax',F(1,5));charge=zero
    wc=k.get('working',zero);capex=k.get('capex',F(10))
    if slug=='dbs-nov':
        r=x['revenue27'];n=x['profit27'];d=r*x['managementGrowth']/100
        capacity=x['revenue28']-r
        unitCost=1-(x['profit28']-n)/capacity;tax=zero
        capex=x['capex28'];wc=x['profit28']-x['fcf28']-capex
    elif slug=='dbs-may':
        r=x['salesBase'];n=r*x['margin']/100;d=r*x['growth']/100
        capacity=d*k['capacity'];unitCost=1-x['margin']/100;tax=zero;capex=zero
    else:
        r=F(200 if slug=='inventory' else 100)
        n=F({'ai-guidance':30,'inventory':100}.get(slug,40))
        d=r*x['salesDelta']/100;capacity=d
        unitCost=F(45,100) if slug=='ai-guidance' else F(1,2)
        if slug=='inventory':charge=x['charge']
    quantity=min(capacity,d)*fund*deploy
    revenue=r+quantity*price
    cost=quantity*unitCost+charge
    gross=quantity*(price-unitCost)-charge
    pretax=gross+saving-ramp
    earnings=n+pretax*(1-tax)
    cfo=earnings+charge-wc
    fcf=cfo-capex
    if slug=='dbs-nov':
        shares=x['marketCap']*1000*k['dilution']/x['price']
        value=(n+11*earnings)*k['multiple']/(12*shares)
        hurdle=x['price']*(100+x['largeThreshold'])/100
    elif slug=='dbs-may':
        shares=x['marketCap']*1000/x['quote']
        value=k['multiple']*(x['quote']/x['openingPB']+earnings/shares-x['dps']+k['other'])
        hurdle=x['quote']*(100+x['large'])/100-x['dps']
    else:
        w=x['wacc']/100;w0=x.get('oldWacc',x['wacc'])/100
        g=k['g'] if 'g' in k else x['growth']/100
        g0=x['oldGrowth']/100 if 'oldGrowth' in x else g
        # Present value as first flow and a separately discounted stream of normalized cash.
        first=fcf*k.get('roll',one)
        normalized=(n+(quantity*(price-unitCost)+saving-ramp)*(1-tax)-wc-capex)*k.get('roll',one)
        value=(first+normalized*k['tail']*(1+g)/(w-g))/(1+w)
        hurdle=(n-10)/(w0-g0)*k.get('priceMove',one)
    result=dict(zip(STAGES,[quantity,revenue,cost,gross,pretax,pretax*tax,earnings,cfo,fcf,value,hurdle,value-hurdle]))
    result['pass']=value>hurdle
    if slug.startswith('dbs'):
        comparison=x['reportedTarget' if slug=='dbs-nov' else 'target']
    else:
        comparison=(n-10)/(w0-g0)*x['target']/x['oldTarget']
    result['meetsReport']=value>=comparison
    result['reportHurdle']=comparison
    result['premise']=(revenue==r if slug=='inventory' else revenue>r) and (
        earnings<n if slug in ['inventory','blackwell'] else earnings>n)
    return result

def specs():
    return json.loads(PROTOCOL.read_text())['cases']
def point(spec,index):
    return {name:F(levels[i]) for (name,_,levels),i in zip(spec['axes'],index,strict=True)}
def order(index):
    return (sum(i!=0 for i in index),sum(index),index)
def encode(row):
    return {k:str(v) if type(v)!=bool else v for k,v in row.items()}
def search(slug,x,spec):
    levels=spec['axes']
    if len(levels)!=6 or len({a[0] for a in levels})!=6 or any(len(set(map(F,a[2])))!=len(a[2]) for a in levels):
        raise ValueError('Invalid stress dimensions')
    rows={i:evaluate(slug,x,point(spec,i)) for i in product(*(range(len(a[2])) for a in levels))}
    ref=(0,)*6; baseline=rows[ref]
    if not baseline['premise']:raise ValueError('Base case violates disclosed direction')
    flips=[i for i,r in rows.items() if r['pass']!=baseline['pass']]
    preserved=sorted((i for i in flips if rows[i]['premise']),key=order)
    if not preserved:raise ValueError('No qualifying flip '+slug)
    def alone(i,j):return tuple(v if k==j else 0 for k,v in enumerate(i))
    joint=[i for i in preserved if order(i)[0]>=2 and all(
        rows[alone(i,j)]['premise'] and rows[alone(i,j)]['pass']==baseline['pass'] for j in range(6))]
    def sample(i):
        return dict(index=list(i),values={k:str(v) for k,v in point(spec,i).items()},
            changed=order(i)[0],steps=order(i)[1],trace=encode(rows[i]))
    # Select one minimum witness for each subset of perturbed dimensions.
    frontier={}
    for idx in preserved:
        key=','.join(levels[j][0] for j,i in enumerate(idx) if i)
        if key not in frontier:frontier[key]=sample(idx)
    same=[i for i in rows if rows[i]['premise']]
    second=sorted((i for i in same if rows[i]['meetsReport']!=baseline['meetsReport']),key=order)
    if not second:raise ValueError('No counterexample to report-price comparison '+slug)
    matched=[i for i in preserved if all(rows[i][k]==baseline[k] for k in ['sales','net'])]
    axis={'dbs-nov':0,'dbs-may':4,'blackwell':5,'inventory':1,'ai-guidance':4,'roll-forward':4}[slug]
    driver=levels[axis][0]
    base=point(spec,ref)
    intercept=evaluate(slug,x,{**base,driver:F(0)})['gap']
    slope=evaluate(slug,x,{**base,driver:F(1)})['gap']-intercept
    root=-intercept/slope
    if evaluate(slug,x,{**base,driver:root})['gap']!=0:raise ValueError('Incorrect analytical boundary')
    def proper(i):
        return [u for u in product(*[([0,z] if z else [0]) for z in i]) if u!=i and u!=ref]
    irreducible=[i for i in joint if all(rows[u]['premise'] and rows[u]['pass']==baseline['pass'] for u in proper(i))]
    if not irreducible or not matched:raise ValueError('Missing same-earnings or joint counterexample '+slug)
    joint=irreducible
    return dict(total=len(rows),premise_count=len(same),all_flips=len(flips),
        preserved_flips=len(preserved),joint_count=len(joint),by_arity=dict(sorted(Counter(str(order(i)[0]) for i in preserved).items())),
        reference=sample(ref),nearest=sample(preserved[0]),joint=sample(joint[0]) if joint else None,
        joint_controls=[sample(i) for i in proper(joint[0])],
        matched_count=len(matched),matched=sample(matched[0]),
        report_flips=len(second),reportWitness=sample(second[0]),
        cutoff=dict(axis=axis,driver=driver,root=str(root),slope=str(slope),intercept=str(intercept),operator='>' if slope>0 else '<'),
        frontier=frontier),rows
