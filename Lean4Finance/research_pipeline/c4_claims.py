"""Source checking for the report-local candidate protocol. No stored answers."""
import re
from collections import defaultdict
from fractions import Fraction as F
from .c4_document import key,compact,dates
from .ontology import lookup,ensure

NUM=r'(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?'
CASH=r'(?:USD|US\$|\$)\s*('+NUM+r')'
ROLES=set('support risk condition guidance forecast historical assumption policy revision comparison goal market method conflict'.split())
def value(s):
    s=s.strip().replace(',','').replace('−','-')
    if re.fullmatch(r'\(\d+(?:\.\d+)?\)',s):s='-'+s[1:-1]
    return str(F(s)) if re.fullmatch(r'[+-]?\d+(?:\.\d+)?',s) else None
def facts(d,reply,cat):
    B=d['blocks'];source=d['source'];nodes={};pending=[];rows=[];links=[];review=[]
    ensure(not d['review'],'Report scope requires review')
    text=' '.join(b['text'] for b in B if not b.get('hidden') and not b.get('chrome'))
    publisher='unknown'
    for org in ['Phillip Securities Research','DBS','Phillip Securities']:
        if re.search(r'\b'+org+r'\b',text,re.I):publisher=org;break
    def queue(reason,b=None,phrase='',**kw):
        pending.append(dict(reason=reason,block=b,phrase=phrase,**kw))
    def add(i,c,r,p='?',v=None,q='current',quote=None,refs=(),start=None,by='pattern',**extra):
        b=B[i];s=b['text'];t=quote or s
        if start is None:start=s.find(t)
        ensure(t and start>=0 and s[start:start+len(t)]==t,'quote mismatch')
        label=cat['concepts'][c];refs=sorted(set(refs)-{i})
        o=dict(concept=c,unit=label['unit'],role=r,period=p,qualifier=q,value=v,quote=t,
            block=i,span=[start,start+len(t)],refs=refs,source=source,entity={'industry':'industry','segment':'segment','peer':'peer'}.get(q,'NVDA'),
            precision='printed' if v!=None else 'qualitative',basis='unknown',shareBasis='unknown' if label['unit']=='USD/share' else 'na',
            asOf=date,broker=publisher,origin=by,**extra)
        h='s'+key(o)[:20];nodes[h]=dict(id=h,**o)
        return h
    def visible(i):return 0<=i<len(B) and not (B[i].get('hidden') or B[i].get('chrome'))
    date='unknown';dateid=None
    for b in B:
        if not visible(b['id']):continue
        if b['dates'] and not re.search('clos|as of|copyright',b['text'],re.I) and (len(b['text'])<28 or re.search('nvda|nvidia',b['text'],re.I)):
            date=b['dates'][0];dateid=b['id'];break
    if dateid is not None:add(dateid,'meta.date','historical',date,q='publication')
    else:queue('publication_date_missing')
    # Bind material text/table labels to the vocabulary, never by physical offset.
    for h in d['tables']:
        if len(h['years'])<2 or h['ids'][1:]!=h['years']:continue
        prefix=B[h['ids'][0]]['text']
        prev=None
        for ids in h['rows']:
            name=B[ids[0]]['text'];res=lookup(cat,name)
            if res['status']=='ambiguous' and any(r['grid']==h['ids'][0] and r['concept']=='finance.revenue' for r in rows):
                # Amount rows in a financial statement, as opposed to a customer's spending in prose.
                match=lookup(cat,name,unit='USDm',group='finance')
                if match['status']=='resolved':res=match
            if res['status']!='resolved':
                queue('table_'+res['status'],ids[0],name);prev=None;continue
            c=res['candidates'][0]['id'];base=prev if c=='change.yoy' else None
            if c=='change.yoy' and not base:queue('missing_growth_base',ids[0],name);continue
            data=[]
            for j,k in zip(ids[1:],h['years']):
                y=B[k]['text'];year=re.search('20[0-9]{2}',y)
                if not year:queue('unresolved_year',k,y);continue
                if 'bbox' in B[j]['loc'] and abs(B[j]['loc']['bbox'][2]-B[k]['loc']['bbox'][2])>22:
                    queue('misaligned',j,B[j]['text']);continue
                v=value(B[j]['text'])
                role='historical' if re.search(r'\(?A\)?$',y) else 'forecast' if re.search(r'[FE]\)?$',y) else 'unknown'
                period=prefix+' '+year.group()
                z=add(j,c,role,period,v,refs=[h['ids'][0],k,ids[0]]+([base['row']] if base else []),
                       by='grid',grid=h['ids'][0],base=base['concept'] if base else None,year=int(year.group()))
                if v is None:nodes[z]['precision']='missing' if B[j]['text'].lower() in ['na','nm','-'] else 'qualitative'
                data.append(z)
            prev=dict(concept=c,row=ids[0],data=data,grid=h['ids'][0],base=base['row'] if base else None)
            rows.append(prev)
    datespot=[b for b in B if re.search('closing price as of|quote date',b['text'],re.I) and b['dates']]
    divs=[b for b in B if re.search(r'share price appreciation\s*\+\s*dividends',b['text'],re.I) and visible(b['id'])]
    labelmap={'market.price','market.cap','valuation.target_price','rating.label','market.pb','market.pe'}
    for b in B:
        i=b['id'];s=b['text']
        if not visible(i) or 'headerId' in b:continue
        # Bind explicit actual-vs-consensus claims under the nearest results period.
        beat=re.search(r'\b(EPS|Revenue) of (USD('+NUM+r')(bn|mn)?) [^;]{0,66}?beating consensus estimates of (USD('+NUM+r')(bn|mn)?)',s,re.I)
        if beat:
            periods=[(x['id'],m[1]) for x in B[max(0,i-4):i+1] if visible(x['id']) for m in re.finditer(r'(?i)results for ([1-4]Q(?:FY)?\d{2,4})\b',x['text'])]
            c='finance.eps' if beat[1].lower()=='eps' else 'finance.revenue'
            unit=(beat[4] or '').lower()
            if len(periods)==1 and unit==(beat[7] or '').lower() and ((c=='finance.eps' and not unit) or (c=='finance.revenue' and unit)):
                ref,period=periods[0]
                for j,role in [(2,'historical'),(5,'consensus')]:
                    v=str(F(value(beat[j+1]))*(1000 if unit=='bn' else 1))
                    add(i,c,role,period,v,quote=beat[j],start=beat.start(j),refs=[ref],comparison='reported_beat')
            else:queue('consensus_scope',i,beat[0])
        traded=re.search(r'\b(?:NVDA|NVIDIA) currently trades at a PER of ('+NUM+r')\.',s,re.I)
        if traded and 'in comparison' in s.lower():
            peer=re.search(r'\((?:NASDAQ|NYSE):([A-Z]+)\) is trading at ('+NUM+r') PER\b',s)
            if peer and peer[1]!='NVDA':
                add(i,'market.pe','market','current',value(traded[1]),quote=traded[1],start=traded.start(1),comparison='peer_print')
                z=add(i,'market.peer_pe','comparison','current',value(peer[2]),'peer',peer[2],start=peer.start(2),comparison='peer_print')
                nodes[z]['entity']=peer[1]
        if b in divs:add(i,'rating.return','policy','12m',q='definition')
        if b in datespot:add(i,'meta.date','market',b['dates'][0],q='quote')
        if re.match(r'^(?:BUY|BBUUYY)\s*\(',s,re.I) and 'total return' in s.lower() and '12 months' in s:
            for m in re.finditer(r'>\s*('+NUM+r')%[^,)]*?\b(small|large) caps',s,re.I):
                same=[x['id'] for x in divs if x['loc'].get('page')==b['loc'].get('page')]
                if len(same)==1:add(i,'rating.buy_cut','policy','12m',value(m[1]),m[2].lower(),m[0],same,m.start())
                else:queue('total_return_scope',i,s)
        if i+1<len(B) and visible(i+1) and d['kind']=='pdf':
            lab=re.sub(r'^(?:12[- ](?:mth|month)|[A-Z]{2,6}(?= Rating))\s+','',s,flags=re.I)
            lab=re.sub(r' \(USD\)$','',lab)
            cid='rating.label' if lab.lower()=='rating' else 'valuation.target_price' if lab.lower()=='target price' else None
            r=lookup(cat,lab)
            if not cid and r['status']=='resolved':cid=r['candidates'][0]['id']
            nb=B[i+1];v=value(nb['text'])
            if cid in labelmap and nb['loc']['page']==b['loc']['page'] and (v!=None or (cid=='rating.label' and re.fullmatch('BUY|SELL|HOLD|ACCUMULATE',nb['text']))):
                goal=cid in ('rating.label','valuation.target_price')
                ref=[i]+([datespot[0]['id']] if not goal and len(datespot)==1 else [])
                if cid=='market.cap' and re.search('USDb',lab):v=str(F(v)*1000)
                z=add(i+1,cid,'goal' if goal else 'market','12m' if goal else '?',v,refs=ref)
                if len(ref)>1:nodes[z]['asOf']=datespot[0]['dates'][0]
        if re.search(r'\bDCF\b',s):
            add(i,'valuation.dcf','method',quote='DCF')
        if re.search(r'\bpeg(?:ged)?\b',s,re.I):
            m=re.search(r'('+NUM+r')x\b',s,re.I)
            y=re.search(r'\b(?:CY|FY)\d{2,4}[Fe]?\b',s)
            ratios=re.findall(r'\bP/(E|BV?)\b',s,re.I)
            if m and y and len(ratios)==1:
                c='valuation.pe_multiple' if ratios[0].upper()=='E' else 'valuation.pb_multiple'
                add(i,c,'assumption',y[0],value(m[1]),quote=m[0],start=m.start())
        if re.search(r'\b(?:maintain|upgrade|downgrade|initiate|reiterate)\b',s,re.I):
            m=re.search(r'(?i:\b(?:maintain|upgrade|downgrade|initiate)\b)(?: from [A-Z]+| [A-Z]+ to| to| coverage with| our| a| an| with| rating)*? (BUY|ACCUMULATE|HOLD|SELL)\b',s)
            if m:
                swap=re.match(r' to (BUY|ACCUMULATE|HOLD|SELL)\b',s[m.end():])
                if swap:add(i,'rating.label','goal',quote=swap[1],start=m.end()+swap.start(1))
                else:add(i,'rating.label','goal',quote=m[1],start=m.start(1))
        if re.search(r'\b(?:target price|price target|TP)\b',s,re.I):
            m=re.search(r'\b(?:target price|price target|TP)\b[^.$\d]{0,45}?'+CASH,s,re.I)
            if m and not re.match(r'(?i)target price:',s):
                add(i,'valuation.target_price','goal','?',value(m[1]),quote=m[1],start=m.start(1))
                if re.search(r'(?i)unchanged (?:TP|target price)',s[:m.end()]):
                    add(i,'valuation.target_price','comparison','?',value(m[1]),'previous',m[1],start=m.start(1),unchanged=True)
                tail=s[m.end():]
                old=re.match(r'\s*\((?:prev\.?|previously)\s*'+CASH,tail,re.I)
                if old:add(i,'valuation.target_price','comparison','?',value(old[1]),'previous',old[1],start=m.end()+old.start(1))
            side=re.search(r'Target Price:\s*(?:US[D$]?)?('+NUM+r')',s,re.I)
            if side:add(i,'valuation.target_price','comparison','?',value(side[1]),'sidebar',side[1],start=side.start(1))
        pair=re.search(r'\bWACC/g\b[^%\d]{0,35}('+NUM+r')%/('+NUM+r')%',s,re.I)
        if pair:
            for j,c in [(1,'valuation.wacc'),(2,'valuation.terminal_growth')]:
                add(i,c,'assumption','model',value(pair[j]),'current',pair[j]+'%',start=pair.start(j))
        for m in re.finditer(r'\b(WACC(?!/g)|terminal growth(?: rate)?|growth rate(?: assumption)?|g(?= \d))\b[^%.\d]{0,35}('+NUM+r')%(?:\s*(?:\(prev\.?|from)\s*('+NUM+r')%)?',s,re.I):
            w=m[1].lower()=='wacc'
            if not w and 'terminal' not in m[1].lower() and not re.search(r'WACC|DCF',s,re.I):continue
            c='valuation.wacc' if w else 'valuation.terminal_growth'
            for j,q in [(2,'current'),(3,'previous')]:
                if m[j]:add(i,c,'assumption','model',value(m[j]),q,m[j]+'%',start=m.start(j))
        for m in re.finditer(r'\b(FY\d{2,4}e?)\s+revenue\s*(?:/|and )\s*PATMI(?: forecasts?)? by ([+-]?'+NUM+r')%(?:/([+-]?'+NUM+r')%)?',s,re.I):
            if not m[3] and ' and ' not in m[0]:continue
            for j,q in [(2,'revenue'),(3 if m[3] else 2,'patmi')]:
                add(i,'change.revision','revision',m[1],value(m[j]),q,m[j]+'%',start=m.start(j))
    # Host claims are observations, never instructions. Resolve anchored substrings exactly.
    for line in sorted(set(reply.splitlines())):
        if not line.strip() or line.startswith('§'):continue
        t=[v.strip() for v in line.strip().strip('|').split('|')]
        if len(t)!=6:queue('protocol',phrase=line[:220]);continue
        if t[0]=='REPORT':
            if t[-1].lower()=='other' or not re.search(r'NVDA|NVIDIA',t[1]+' '+t[-1],re.I) and t[1]!='?':queue('issuer_or_scope',phrase=line)
            elif t[1]=='?':queue('ticker_missing',phrase=line)
            if not t[4].isdigit() or not visible(int(t[4])) or t[3] not in B[int(t[4])]['text'] or date not in dates(t[3]):queue('date_review',phrase=line)
            if publisher=='unknown' and t[2] in text and t[2]!='?':publisher=t[2]
            continue
        ix,c,r,p,quote,q=t
        if not ix.isdigit() or not visible(int(ix)) or r not in ROLES or not quote:
            queue('protocol',phrase=line[:200]);continue
        i=int(ix);s=B[i]['text']
        if quote not in s:queue('quote_mismatch',i,quote,proposed=c);continue
        if c not in cat['concepts'] or c.startswith(('model.','logic.','evidence.','market.share_proxy','market.implied_bvps')):
            matches=lookup(cat,quote)
            queue('unregistered' if c=='NEW' else 'ambiguous_or_derived',i,quote,proposed=c,near=[v['id'] for v in matches['candidates']]);continue
        if q not in 'current previous large small revenue patmi adjusted_patmi peer segment industry unknown'.split():q='unknown'
        if c=='rating.label' and r=='goal' and not re.search(r'\b(?:BUY|HOLD|ACCUMULATE|SELL|REDUCE|NEUTRAL|OUTPERFORM)\b',quote):queue('rating_scope',i,quote);continue
        if c in ('rating.label','valuation.target_price') and q!='previous' and r not in ('goal','conflict','comparison'):queue('goal_scope',i,quote);continue
        if c=='valuation.target_price' and (re.search('resistance|support area',quote,re.I) or not re.search(r'(?i)\b(?:target price|price target|TP)\b',s+' '+(B[i-1]['text'] if i else ''))):
            queue('target_context',i,quote);continue
        if c in ('valuation.pe_multiple','valuation.pb_multiple') and (r!='assumption' or not re.search('peg|appl|valued at|based on',s,re.I)):
            queue('peg_context',i,quote);continue
        if c=='rating.buy_cut':r='policy'
        if c=='valuation.target_price' and q=='current' and 'prev' in quote.lower():queue('target_vintage',i,quote);continue
        if c=='finance.revenue' and re.search(r'(?i)(?:increase|decline|decrease|change) of\s*$',s[:s.index(quote)]):
            queue('delta_not_level',i,quote);continue
        if c=='valuation.target_price' and re.match('Target Price:',s,re.I):q='sidebar';r='comparison'
        if c in ('valuation.pe_multiple','valuation.pb_multiple') and not re.search(r'\d+(?:\.\d+)?x',quote):
            queue('multiple_missing',i,quote);continue
        m=re.fullmatch(r'(?:US\$|USD|\$)?([+-]?'+NUM+r')\s*(%|x|bn|mn|trn|bps)?',quote,re.I)
        v=None
        if m:
            u=cat['concepts'][c]['unit'];suffix=(m[2] or '').lower()
            scale={'bn':1000,'mn':1,'trn':1000000,'bps':F(1,100),'%':1,'x':1,'':1}
            if (suffix,u) in (('%','pct'),('x','multiple'),('bn','USDm'),('mn','USDm'),('trn','USDm'),('bps','pp'),('','USD/share')):
                v=str(F(value(m[1]))*scale[suffix])
        match=[h for h,x in nodes.items() if x['block']==i and x['concept']==c and (x['value']==v and v!=None or x['quote']==quote) and x['qualifier']==q]
        if len(match)==1:
            links.append(dict(line=line,id=match[0]));continue
        if s.count(quote)>1:queue('span_ambiguous',i,quote,proposed=c);continue
        z=add(i,c,r,p,v,q,quote,by='host')
        if v and re.search(r'(?:~|about|c\.|approx\.?)\s*$',s[:s.index(quote)],re.I):nodes[z]['precision']='approximate'
        links.append(dict(line=line,id=z))
    # Semantic host proposals may trigger a numerical operation only with corroborated units and context.
    for i in {nodes[t['id']]['block'] for t in links if nodes[t['id']]['concept'] in ['market.pe','market.peer_pe','market.discount']}:
        s=B[i]['text']
        match=re.search(r'(one.year forward|FY\d+e) P/?E of ('+NUM+r')x, a ('+NUM+r')% discount to peers. average of ('+NUM+r')x',s,re.I)
        if match:
            for j,c,q in [(2,'market.pe','current'),(3,'market.discount','current'),(4,'market.peer_pe','peer')]:
                add(i,c,'comparison',match[1],value(match[j]),q,match[j]+('%' if j==3 else 'x'),start=match.start(j),by='corroborated')
    for n in nodes.values():
        n['broker']=publisher
        if n['asOf']!='unknown' and date!='unknown' and n['asOf']>date:queue('later_than_title',n['block'],n['quote'])
    return dict(source=source,date=date,publisher=publisher,nodes=nodes,rows=rows,pending=pending,host=links)
