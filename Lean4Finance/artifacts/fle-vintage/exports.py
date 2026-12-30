from stage import *
from datetime import datetime
def exports():
 index=defaultdict(list);docs=read(R/'reports.json')
 for o in read(R/'history.json'):
    index[o['co'],o['period'],o['key']].append((o['pub'],D(o['amt']),o['tag'],o['file'],o['page']))
 for o in read(R/'statement.json'):
    for p,k in [(o['period'],'actual'),(o['prior'],'compare')]:
        label={'经营活动现金流量净额':'经营现金流净额'}.get(o['metric'],o['metric'])
        key=o['co'],p,label
        if label in labels and index[key]:continue
        index[key].append((o['date'],D(o[k]),k,o['file'],o['page']))
 # Quarter values from previous source-level reconciliation; only use to cross-check age, not as labeled statement evidence
 qcontrols=read('../fle-cross/results/pass1.json')['seen']
 out=[];workbooks=[]
 for p in sorted((MA/'source').glob('*.xlsx')):
    if not ('财务数据' in p.name or '利润表_按报告期' in p.name):continue
    meta=blob(p) if '副本' not in p.name else dict(file=p.name,sha=sha(p))
    if meta['sha'] in [x['sha'] for x in workbooks]:continue
    if '副本' in p.name:continue
    workbooks.append(meta)
    b=book(p.stem);t=re.search(r'20\d{6}',p.name)[0]
    day=datetime.strptime(t,'%Y%m%d').date().isoformat()
    q='利润表_按报告期' in p.name
    for sh in b:
        if '分产品' in sh.title or sh.title in ['产销量与基酒','营业收入构成']:continue
        co=mt if p.name.startswith('600519') else sh.title
        assert co in C
        multi='人民币万元' in str(sh['A1'].value)
        for j in range(2,sh.max_column+1):
            v=str(sh.cell(3,j).value)
            period=v[:4]+('FY' if len(v)==4 or v.endswith(('年报','12-31')) and '半年报' not in v else 'H1' if v.endswith(('半年报','H1','06-30')) else 'Q1' if v.endswith(('一季报','Q1','03-31')) else 'Q3')
            date=str(sh.cell(9,j).value) if q else ''
            filings=[r for r in docs if r['period']==period and r['company']==co]
            assert filings,(period,v)
            firstday=min(r['day'] for r in filings)
            for i in range(4,9 if q else sh.max_row+1):
                a=sh.cell(i,j);nm=sh.cell(i,1).value
                if not isinstance(a.value,(int,float)):continue
                unit=10000 if multi else 1000000
                tol=5000 if nm.startswith('总股本') else 50000
                k={'经营活动现金流量净额':'经营现金流净额'}.get(nm,nm)
                if k.startswith('总股本'):k='股本'
                obs=DD(a.value).quantize(D('.00001'))*unit
                vals=sorted(set(index[co,period,k]))
                original=[z for z in vals if z[3] in [t['n'] for t in filings if t['day']==firstday] and z[2] in ['actual','当期']]
                old=original[0][1] if original else None
                ok=[z for z in vals if abs(z[1]-obs)<=tol]
                revised=[z for z in vals if z[2] in ['更正后','调整后','compare'] and old!=None and z[1]!=old]
                observed='未配对'
                if old!=None:
                    if revised:
                        hit=any(z[1]==old for z in ok);hit2=any(z in revised for z in ok)
                        observed=('两版相容' if hit and hit2 else '仅原值' if hit else '仅调整值' if hit2 else '均超界')
                    else:observed='原值相容' if ok else '原值超界'
                if q:
                    qrow=next(x for x in qcontrols if x['cell']==a.coordinate)
                    assert qrow['date']==date and DD(qrow['display'])==obs
                    if old==None:observed='数值检索命中' if abs(DD(qrow['diff']))<=tol else '数值检索未中'
                out.append(dict(co=co,period=period,key=k,file=p.name,sheet=sh.title,cell=a.coordinate,display=a.value,factor=unit,amount=obs,tol=tol,kind=observed,cutoff=day,ann=date,firstday=firstday,early=day<firstday,dateMismatch=bool(date and (date!=firstday or old!=None and abs(old-obs)>tol)),before=old,versions=sorted(set(x[1] for x in revised)),earliestMatch=min((z[0] for z in ok),default=''),evidence=vals))
 save(R/'cells.json',out);save(R/'books.json',workbooks)
 print('files',len(workbooks),'cells',len(out),'coverage',Counter(t['kind'] for t in out),'early',Counter((x['co'],x['period']) for x in out if x['early']),'ann',[(x['cell'],x['kind']) for x in out if x['dateMismatch']])
 z=defaultdict(dict)
 for x in out:
    if x['versions']:z[x['co'],x['period']][x['key']]=x['kind']
 print('changed',dict(z))
 print('miss',Counter((x['co'],x['key']) for x in out if x['kind'].endswith('超界')).most_common(16))
if __name__=='__main__':exports()

