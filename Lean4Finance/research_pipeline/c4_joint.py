"""Compare report-local disclosures. Never back-fill a missing policy or forecast."""
from .c4_document import key
from .c4_lean import day
from .ontology import ensure
from fractions import Fraction as F
from collections import defaultdict

def action():
    # Only a dated official issuer action can authorize a conditional scale comparison.
    import json
    from lxml import html
    from .store import DEFAULT_CORPUS
    from .ontology import digest
    import datetime
    evidence=[]
    for path in (DEFAULT_CORPUS/'official').glob('split_*_reading.json'):
        m=json.loads(path.read_text())
        if m.get('kind')!='announced_stock_split' or m['issuer']!='NVIDIA':continue
        raw=DEFAULT_CORPUS/'raw'/(m['source_sha256']+'.html')
        ensure(digest(raw)==m['source_sha256'],'issuer bytes')
        doc=html.fromstring(raw.read_bytes());ratio=m['ratio_new_shares_per_old_share']
        day=m['announced_split_adjusted_trading_date'];when=datetime.date.fromisoformat(day)
        a=m['anchors'][0];node,=doc.xpath(a['xpath']);t=' '.join(node.text_content().split())
        ensure(t==a['text'] and 'ten-for-one' in t and ratio==10 and when.strftime('%B %d, %Y') in t,'issuer action')
        evidence.append(dict(date=day,announced=m['announcement_date'],ratio=ratio,source=m['source_sha256'],anchor=a,limits=m['does_not_prove']))
    return evidence

def join(programs,documents,cutoff=None):
    actions=action()
    ds={f['source']:f for f in programs}
    rows=[];families={};compare={}
    def pick(f,c,q='current'):
        xs=[n for n in f['nodes'].values() if n.get('concept')==c and n['origin']=='pattern'
            and n['qualifier']==q and n['value']!=None]
        if len({n['value'] for n in xs})!=1:return None
        return min(xs,key=lambda x:x['block'])
    def group(f):
        t=pick(f,'valuation.target_price')
        text=documents[f['source']]['blocks'][t['block']]['text'] if t else ''
        # Duplicate only on the same publisher, date AND normalized material paragraph.
        return key([f['publisher'],f['date'],' '.join(text.split()).casefold() if len(text)>65 else f['source']])
    def link(u,v,kind,x=None,y=None,other=None):
        def scope(f,n):
            if n:
                c=n['concept'];unit=n['unit']
                if c=='valuation.wacc':return ['NVDA',c,'model','na',unit,'printed-percent','na',f['publisher']]
                if c=='valuation.target_price':return ['NVDA',c,'target','USD',unit,'reported',n['shareBasis'],f['publisher']]
                return [n['entity'],c,n['period'],'USD',unit,n['basis'],n['shareBasis'],f['publisher']]
            return ['NVDA','rating.label','12m','na','label','policy','na',f['publisher'] if f['rules'] else 'unknown']
        scopes=[scope(u,x),scope(v,y)]
        independent=families[u['source']]!=families[v['source']]
        dates=[day(u['date']),day(v['date']),day(cutoff or v['date'])]
        known=all('unknown' not in s and '?' not in s for s in scopes) and min(dates)>0
        reasons=[k for k,a,b in zip(['issuer','concept','period','currency','unit','basis','shares','policy'],*scopes) if a!=b]
        if not known:reasons.append('unknown_scope')
        if not independent:reasons.append('mirror')
        if dates[0]>=dates[1]:reasons.append('order')
        if dates[1]>dates[2]:reasons.append('cutoff')
        rec=dict(kind=kind,documents=[u['source'],v['source']],scopes=scopes,dates=dates,known=known,independent=independent,
                 reasons=reasons,allowed=not reasons,evidence=[a['id'] if a else None for a in (x,y)])
        if x and y:
            rec['values']=[x['value'],y['value']]
            rec['samePrinted']=F(x['value'])==F(y['value'])
            if other:rec.update(current=other['value'],currentId=other['id'])
        if kind=='valuation.target_price':
            for act in actions:
                if u['date']<act['date']<=v['date'] and act['announced']<=(cutoff or v['date']) and v['date']<=(cutoff or v['date']):
                    rec['conditionalSplit']=dict(**act,operator='market.split',adjusted=str(F(x['value'])/act['ratio']))
                    rec['conditionalSplit']['aligned']=F(rec['conditionalSplit']['adjusted'])==F(y['value'])
        rec['id']='b'+key(rec)[:20];rows.append(rec)
    unique={};by=defaultdict(list)
    for f in sorted(programs,key=lambda t:(t['date'],not bool(pick(t,'valuation.target_price','sidebar')),t['source'])):
        k=group(f);families[f['source']]=k
        if k in unique:
            orig=unique[k]
            link(orig,f,'mirror',pick(orig,'valuation.target_price'),pick(f,'valuation.target_price'));continue
        unique[k]=f;by[f['publisher']].append(f)
    for group_rows in by.values():
        for u,v in zip(group_rows,group_rows[1:]):
            for c in ['valuation.target_price','valuation.wacc']:
                x=pick(u,c);y=pick(v,c,'previous');z=pick(v,c)
                if x and y:link(u,v,c,x,y,z if c=='valuation.wacc' else None)
            old=[n for n in u['nodes'].values() if n.get('concept')=='finance.revenue' and n['origin']=='grid']
            for n in v['nodes'].values():
                if n.get('concept')!='finance.revenue' or n['origin']!='grid':continue
                for m in old:
                    if m['year']==n['year']:link(u,v,'financial_period',m,n)
    for f in unique.values():
        if f['rules']:continue
        eligible=[g for g in unique.values() if g['rules'] and g['date']<=f['date'] and g['publisher']!=f['publisher']]
        if eligible:link(eligible[-1],f,'policy_transfer')
    ensure(len({r['id'] for r in rows})==len(rows),'duplicate bridge')
    return dict(families=families,relations=rows)

def verify_bridge_inputs(joint,programs):
    by={f['source']:f for f in programs}
    for r in joint['relations']:
        for i,(s,h) in enumerate(zip(r['documents'],r['evidence'])):
            if h:ensure(by[s]['nodes'][h]['value']==r['values'][i],'detached bridge')
        if r['allowed']:
            ensure(r['kind']=='valuation.wacc' and r['known'] and r['independent'] and not r['reasons'],'unsafe join')
        if r.get('currentId'):ensure(by[r['documents'][1]]['nodes'][r['currentId']]['value']==r['current'],'prior link')
