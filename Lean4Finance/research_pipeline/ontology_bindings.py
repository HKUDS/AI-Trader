"""Bind published observations; no stress programs, hidden labels or model outputs."""
from __future__ import annotations
from fractions import Fraction as F
import json,re
from .ontology import (ART,PROJECT,VERSION,arithmetic,arguments,catalogue,digest,ensure,norm,operator)

# Stable concept selection for the relation rows, repeated across the two PDF layouts.
TABLE=['finance.revenue','finance.gross_profit','finance.ebitda','finance.net_profit','finance.fcf','finance.capex']
EXTRA=['ratio.ebitda_margin','ratio.net_margin','ratio.roa','ratio.roe','ratio.tax',
       'market.pe','market.pb','market.dividend_yield','market.ev_ebitda','market.fcf_yield']
CREDIT=['ratio.debt_equity','ratio.net_debt_equity','ratio.debt_assets','ratio.net_debt_assets',
        'ratio.interest_cover','ratio.st_debt_share','ratio.debt_ebitda','ratio.cash_cover','ratio.dso','ratio.dpo','ratio.dio']
LABELS=['Sales','Gross Profit','EBITDA','Net Profit','FCF','CAPEX']
RAW={'USDbn':1000,'USDtrn':1000000,'bps':F(1,100)}
def parse(x):
    if x in ('na','nm','Cash'):return None
    return F(x.replace(',','').replace('(','-').replace(')',''))
def read(root,k):return json.loads((root/k).read_text())

def bind(store):
    root=store.root;reg=store.registry['sources'];d=catalogue();obs={};docs={};calls=[];mapping={}
    published=read(root,'source_audit.json')
    joint=read(root,'joint_validation.json')
    for fname,cert,field in [('source_audit','source_audit','ledger_sha256'),('joint_validation','joint','digest')]:
        ensure(digest(root/(fname+'.json'))==read(root,'verification/'+cert+'_result.json')[field],fname)
    focus={v['source_id']:v for v in published['reports']}
    ps={v['id']:v for v in joint['phillip']}
    excluded=[]
    for sid,r in sorted(reg.items()):
        if r.get('kind')!='report':continue
        if not r.get('logical'):
            excluded.append(dict(id=sid,reason='无可用原文分块'));continue
        ensure(r['language']=='en' and r['subject_scope']=='nvidia_company','out of scope')
        snap=store.active_snapshot(sid)
        ensure(digest(root/snap['file'])==r['active_sha256']==snap['sha256'] and
               digest(root/r['logical']['file'])==r['logical']['sha256'],'source changed '+sid)
        blocks=read(root,r['logical']['file'])['blocks']
        day=r.get('published') or r['catalog_metadata']['published_candidate']
        src=focus.get(sid);slug=src['slug'] if src else sid
        if src:ensure(src['source_sha256']==r['active_sha256'],'reviewed hash')
        pdf=snap['kind']=='pdf';broker='DBS' if pdf else 'Phillip'
        docs[slug]=dict(id=sid,version=r['active_sha256'],logical=r['logical']['sha256'],date=day,broker=broker,
            url=r['url'],family='psr-a403d3c6e067' if sid=='PSR25' else sid,
            depth='primary' if src else 'mirror' if sid=='PSR25' else 'linked' if sid in ps else 'context')
        def add(k,concept,idx,period='unknown',value=None,role='reported',*,qual='current',base=None,
                precision='printed',unit=None,entity='NVDA',quote=None,span=None,
                series=None,share=None,basis='unknown',asof=None,refs=()):
            oid=slug+'/'+k
            ensure(oid not in obs,'duplicate '+oid)
            desc=d['concepts'][concept];original=unit or desc['unit']
            ix=idx if isinstance(idx,list) else [idx]
            positions=[]
            for j in ix:
                x=blocks[j];a=x['source_anchor']
                positions.append(dict(block=x['id'],**{key:a[key] for key in ['page','bbox','xpath'] if key in a}))
            raw=' '.join(blocks[j]['text'] for j in ix)
            if span is not None:
                ensure(raw[span[0]:span[1]]==quote,'span '+oid);positions[0]['span']=span
            if quote is not None:ensure(quote in raw,'quote '+oid)
            if value is not None:
                ensure(original==desc['unit'] or (original in ['USDbn','USDtrn'] and desc['unit']=='USDm') or
                       (original=='bps' and desc['unit']=='pp'),'unit '+oid)
            if concept=='finance.eps' and not share:share='unknown'
            if not share:
                share=('pre-June-2024' if day<'2024-06-10' else 'post-June-2024') if desc['unit']=='USD/share' else 'na'
            obs[oid]=dict(id=oid,report=slug,concept=concept,entity=entity,broker=broker,version=r['active_sha256'],
             period=period,base=base or 'na',role=role,qualifier=qual,precision=precision,
             basis=basis,shareBasis=share,asOf=asof or day,series=series or slug,
             currency='USD' if desc['unit'].startswith('USD') else 'na',unit=desc['unit'],rawUnit=original,
             value=str(F(value)*RAW.get(original,1)) if value is not None else None,
             rawValue=str(value) if value is not None else None,quote=quote or raw,context=raw,anchors=positions,
             referenceBlocks=[blocks[j]['id'] for j in refs],referenceContext=[blocks[j]['text'] for j in refs],
             channel='sidebar' if k=='sidebar' else 'table' if series else 'body')
            return oid
        def calc(op,*keys):
            ids=[slug+'/'+k for k in keys];signature=operator(d,op)
            out,values=arguments(d,op,[obs[i] for i in ids])
            calls.append(dict(op=signature['id'],inputs=ids,output=out,args=list(map(str,values)),value=str(arithmetic(signature,values))))
        if pdf:
            nov=slug=='dbs-nov'
            ensure(nov or slug=='dbs-may','unmapped PDF')
            label='FY Jan' if nov else 'FY Apr';count=5 if nov else 4
            t0=[80,190,228] if nov else [88,180,217]
            def table_cell(k,concept,head,year,header,base=None):
                offset=year-2024;pos=head+1+offset;token=blocks[pos]['text']
                expected=label+' '+str(year)
                fiscal='FY'+str(year)+('(A)' if year<=2026 else '(F)')
                ensure(blocks[header]['text']==label and blocks[header+offset+1]['text']==fiscal,'financial period')
                ensure(blocks[pos]['source_anchor']['page']==2,'table page')
                title=blocks[head]['text']
                ensure(concept in d['aliases'].get(norm(title),[]),'table meaning '+title)
                add(k,concept,pos,expected,parse(token),'historical' if year<=2026 else 'forecast',
                    precision='missing' if token in ('na','nm') else 'qualitative' if token=='Cash' else 'printed',base=base,series=slug+'/p2',
                    refs=[header,header+1+offset,head]+([head-count-1] if base else []))
            j=t0[0]+count+1
            for n,c in enumerate(TABLE):
                short=c.split('.')[1]
                ensure(blocks[j]['text']==LABELS[n],'series')
                for y in range(2024,2024+count):
                    table_cell(f'{short}.{y}',c,j,y,t0[0])
                    table_cell(f'yoy.{short}.{y}','change.yoy',j+count+1,y,t0[0],c)
                    if y>2024:calc('accounting.growth',f'{short}.{y-1}',f'{short}.{y}')
                j+=2*(count+1)
            for group,start,header in [(EXTRA[:5],j,t0[0]),(EXTRA[5:]+([] if nov else ['finance.dps']),t0[1]+count+1,t0[1]),(CREDIT,t0[2]+count+1,t0[2])]:
                for n,c in enumerate(group):
                    for y in range(2024,2024+count):
                        table_cell(c.split('.')[1]+'.'+str(y),c,start+n*(count+1),y,header)
            for y in range(2024,2024+count):
                for k in ['net_profit','ebitda','gross_profit']:
                    calc('accounting.margin',k+'.'+str(y),'revenue.'+str(y))
            close='2026-11-20' if nov else '2026-05-21'
            shift=0 if nov else 1
            for k,c,j in [('spot','market.price',22),('capital','market.cap',33),('volume','market.volume',36),
                          ('float','market.float',39),('yield','market.dividend_yield',43),('netDebt','ratio.net_debt_equity_pct',46),
                          ('forwardPE','market.pe',48),('bookSnapshot','market.pb',52),('roeSnapshot','ratio.roe',55)]:
                j=j if nov else dict(zip([22,33,36,39,43,46,48,52,55],[23,34,37,40,44,48,51,55,58]))[j]
                token=blocks[j]['text'];v=parse(token)
                add(k,c,j,close if k in ['spot','capital','volume','float'] else 'unknown',v,'market',
                    unit='USDbn' if k=='capital' else None,refs=[j-1,57 if nov else 60],asof=close,
                    precision='qualitative' if token=='Cash' else 'missing' if v is None else 'printed')
            add('titleDate','meta.date',2+shift,day,role='title')
            add('priceDate','meta.date',57 if nov else 60,close,role='quoteDate',asof=close)
            add('target','valuation.target_price',28 if nov else 30,'12m',parse(blocks[28 if nov else 30]['text']),'goal',refs=[27 if nov else 29])
            add('rating','rating.label',25+shift,'12m',role='goal')
            add('peg','valuation.pe_multiple' if nov else 'valuation.pb_multiple',64 if nov else 61,
                'CY 2027' if nov else 'FY27F unknown end',13 if nov else 20,'assumption',quote='13x' if nov else '20x')
            for cap,pct in [('large',10),('small',15)]:
                add(cap,'rating.buy_cut',324 if nov else 288,'12m',pct,'policy',qual=cap,quote='>'+str(pct)+'%')
                calc('rating.barrier','spot',cap)
            add('return','rating.return',328 if nov else 292,'12m',role='definition')
            calc('market.proxy_shares','capital','spot')
            calc('unit.usdb_to_usdm','capital')
            calc('valuation.implied_book','spot','bookSnapshot')
            add('demand','business.ai_demand',26 if nov else [24,27],role='support')
            if not nov:
                add('near_margin_outlook','ratio.gross_margin',[46,49],period='coming quarter',value=75,role='forecast',precision='approximate',quote='75%')

            add('competition','business.competition',[71,72,74] if nov else [76,78],role='risk')
            if nov:
                add('backlog','business.cloud_backlog',58,value='2.5',unit='USDtrn',entity='industry.cloud',quote='USD2.5trn')
                add('capacity','business.capacity',[56,58],role='support')
                add('execution','business.execution',[60,61],role='condition')
                add('engagement','business.execution',[68,69],role='condition')
                add('ramp','business.rollout',[31,34,37],role='support')
                add('risk','business.risk',[67,68],role='risk')
                add('guide','change.yoy',[50,53,56],'FY28',75,'guidance',base='finance.revenue',precision='approximate',quote='c.75%')
                add('q4','finance.revenue',[50,53],'4QFY27',130,'guidance',unit='USDbn',quote='USD130bn')
                add('gm','ratio.gross_margin',[66,67],'FY28',role='forecast',precision='range',quote='72–73%')
                add('gmQ','ratio.gross_margin',[66,67],'4QFY27',role='comparison',precision='range',quote='71–72%')
                add('method','meta.disclosure',366,role='limitation')
                add('uncertainty','meta.disclosure',[347,348],role='limitation')
                fields=dict(revenue27='revenue.2027',revenue28='revenue.2028',profit27='net_profit.2027',profit28='net_profit.2028',fcf28='fcf.2028',capex28='capex.2028',printedMargin28='net_margin.2028',price='spot',multiple='peg',reportedTarget='target',managementGrowth='guide',largeThreshold='large',smallThreshold='small',marketCap='capital')
                fields.update({'claim:'+k:v for k,v in zip('structural_demand capacity backlog conversion_condition execution_condition pe_basis buy margin_recovery neocloud_risk competition price_date header_date total_return buy_threshold methodology forecast_uncertainty'.split(),'demand capacity backlog execution engagement peg rating gm risk competition priceDate titleDate return large method uncertainty'.split(),strict=True)})
            else:
                add('customerCapex','business.customer_capex',[63,64,66],role='support',entity='customers.hyperscalers')
                add('guide','finance.revenue',[42,45],'1QFY27',78,'guidance',unit='USDbn',quote='USD78bn')
                fields=dict(salesBase='revenue.2026',salesPlan='revenue.2027',growth='yoy.revenue.2027',margin='net_margin.2027',netPlan='net_profit.2027',dps='dps.2027',openingPB='pb.2026',forwardPB='pb.2027',quote='spot',marketCap='capital',driver='customerCapex',risk='competition',divRule='return',quoteDate='priceDate')
                fields.update({k:k for k in ('target','peg','large','small','rating')})
            mapping[slug]={k:slug+'/'+v for k,v in fields.items()}
            continue

        if sid=='PSR25':
            add('target','valuation.target_price',4,'unknown',185,'goal',quote='US$185')
            add('rating','rating.label',4,role='goal',quote='ACCUMULATE')
            continue
        if sid=='psr-1c896873b1ab':
            add('gaming','finance.revenue',7,'latest quarter',F('1.35'),'historical',unit='USDbn',entity='NVDA.gaming',quote='US$1.35 bn')
            add('marketPE','market.pe',14,'current',F('42.26'),'market',quote='42.26')
            continue
        if sid=='psr-483a679045a0':
            for key,c,i,v,q,role,u in [
              ('eps','finance.eps',11,'2.05','USD2.05','historical','USD/share'),
              ('consensusEPS','finance.eps',11,'1.66','USD1.66','consensus','USD/share'),
              ('sales','finance.revenue',12,'3.21','USD3.21bn','historical','USDbn'),
              ('consensusSales','finance.revenue',12,'2.91','USD2.91bn','consensus','USDbn')]:
                add(key,c,i,'1Q19',v,role,quote=q,unit=u)
            continue
        rec=ps[sid]
        ensure(rec['sha']==r['active_sha256'] and rec['day']==day,'link drift')
        index={v['id']:i for i,v in enumerate(blocks)}
        bi=index[rec['bodyBlock']]
        text=blocks[bi]['text']
        ensure(text==rec['fragment'],'body')
        def stated(key,c,idx,tok,value=None,**kw):
            lo=blocks[idx]['text'].index(tok)
            return add(key,c,idx,value=value,span=[lo,lo+len(tok)],quote=tok,**kw)
        stated('target','valuation.target_price',bi,'US$'+str(rec['target']),rec['target'],role='goal')
        stated('rating','rating.label',bi,rec['rating'],role='goal')
        if 'prev. US$' in text:
            stated('oldTarget','valuation.target_price',bi,'prev. US$'+str(rec['prev']),rec['prev'],role='comparison',qual='previous')
            calc('market.target_change','oldTarget','target')
        if rec['target']!=F(rec['header']):
            add('sidebar','valuation.target_price',1,value=rec['header'],role='conflict',share='unknown')
        for k,name,qual,field in [('wacc','valuation.wacc','current','wacc'),('oldWacc','valuation.wacc','previous','prevWacc'),('growth','valuation.terminal_growth','current','g')]:
            if rec[field] is not None:stated(k,name,bi,rec[field]+'%',rec[field],qual=qual,role='assumption',period='model '+qual)
        if rec['wacc'] and rec['g']:calc('valuation.spread','wacc','growth')
        if 'DCF' in text:stated('dcf','valuation.dcf',bi,'DCF',role='method')
        if sid=='psr-66e204c2ef4c':
            stated('implied','valuation.implied_pe',bi,'13.6x','13.6',role='comparison',period='FY28e')
            stated('index','market.peer_pe',bi,'18x','18',entity='S&P500',period='forward',role='comparison')
        if sid=='psr-97a098b2da17':stated('bps','change.points',bi,'50bps',50,unit='bps',base='ratio.gross_margin',period='FY26e',role='revision')
        if rec.get('progressBlock'):
            ii=index[rec['progressBlock']];raw=blocks[ii]['text']
            hit=re.search(r'(\d+)%/(\d+)%',raw)
            if hit:
                period='FY26e' if day<='2026-03-02' else 'FY27e'
                window={'2025-06-02':'1Q','2025-09-04':'2Q or 1H unresolved','2025-11-24':'9M','2026-03-02':'FY',
                        '2026-05-25':'1Q','2026-08-31':'1H','2026-11-23':'9M'}[day]
                for j,k,base in [(1,'revAttain','finance.revenue'),(2,'patAttain','finance.adjusted_patmi' if 'adj. PATMI' in raw else 'finance.patmi')]:
                    add(k,'change.attainment',ii,period,hit[j],'reported',base=base,qual=window,span=[hit.start(j),hit.end(j)+1],quote=hit[j]+'%')
        if src:
            rolemap={'driver':dict(blackwell='business.rollout',inventory='finance.inventory_charge',**{'ai-guidance':'business.cost_saving','roll-forward':'valuation.roll'})[slug],
                     'risk':'business.risk','salesDelta':'change.revision','profitDelta':'change.revision','priorRating':'rating.label',
                     'oldGrowth':'valuation.terminal_growth','guidance':'finance.revenue','tolerance':'change.tolerance','consensus':'finance.revenue',
                     'gameShare':'change.share','gameDrop':'change.yoy','charge':'finance.inventory_charge','pe':'market.pe','peers':'market.peer_pe','discount':'market.discount'}
            for k,x in src['claims'].items():
                if slug+'/'+k in obs:continue
                ix=index[x['anchor']['block_id']];v=x.get('value')
                per=src['period'];role='reported';ent='NVDA';base=None;qual='current'
                if k in ['driver','risk']:role='support' if k=='driver' else 'risk'
                if k in ('salesDelta','profitDelta'):
                    base='finance.revenue' if k=='salesDelta' else 'finance.patmi';role='revision'
                if k in ('guidance','consensus','tolerance'):per='2Q24';role='consensus' if k=='consensus' else 'guidance'
                if k in ('gameDrop','gameShare'):
                    ent='NVDA.gaming';base='finance.revenue';per='FY25' if k=='gameShare' else 'quarter not specified'
                if k in ('pe','peers','discount'):per='1y forward';role='comparison'
                if k=='peers':ent='peers'
                if k=='oldGrowth':per='model previous';qual='previous';role='assumption'
                if k=='charge':per='1Q26'
                if k=='priorRating':role='comparison';qual='previous';per='unknown'
                add(k,rolemap[k],ix,per,v,role,base=base,entity=ent,qual=qual,
                  precision='approximate' if '~' in x['quote'] else 'qualitative' if v is None else 'printed',
                  unit='USDbn' if x['unit']=='USD_billion' else None,quote=x['quote'],span=x['anchor']['span'])
            mapping[slug]={k:slug+'/'+k for k in src['claims']}
            if slug!='inventory':calc('forecast.margin_factor','salesDelta','profitDelta')
            if slug=='roll-forward':calc('valuation.discount','pe','peers')
        else:
            for year,match in re.findall(r'(FY\d{2}e) revenue/PATMI(?: forecasts?)? by ([+-]?\d+%/[+-]?\d+%)',text):
                for j,token in enumerate(match.split('/')):
                    key=['salesDelta','profitDelta'][j];base=['finance.revenue','finance.patmi'][j]
                    add(key,'change.revision',bi,year,token[:-1],'revision',base=base,quote=token)
                calc('forecast.margin_factor','salesDelta','profitDelta')
            if sid=='psr-2738337cf82a':
                for key,base in [('salesDelta','finance.revenue'),('profitDelta','finance.patmi')]:
                    stated(key,'change.revision',bi,'11%',11,base=base,period='FY27e',role='revision')
                calc('forecast.margin_factor','salesDelta','profitDelta')
    d.update(reports=docs,observations=obs,bindings=mapping,calls=calls,excluded=excluded)
    return d

