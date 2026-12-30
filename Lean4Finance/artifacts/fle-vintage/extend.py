from stage import *
import bisect
def run():
 docs=read(R/'reports.json')
 data=read(R/'cells.json')
 cache={}
 for x in data:
    if x['kind'] not in ['未配对','数值检索命中']:continue
    d=next(r for r in docs if r['period']==x['period'] and r['company']==x['co'] and r['day']==x['firstday'])
    f=d['n']
    if f not in cache:
        s=report(d)
        numbers=[]
        for i,pg in enumerate(s.split('\f')):
            for m in re.finditer(r'(?<![\d,])-?\d{1,3}(?:,\d{3})+\.\d\d',pg):
                numbers.append((raw(m[0]),i+1,pg[max(m.start()-40,0):m.end()+24].replace('\n',' ')))
        cache[f]=sorted(numbers)
    v=D(x['amount']);nums=cache[f]
    loc=bisect.bisect_left(nums,(v,))
    options=[a for a in nums if abs(a[0]-v)<=x['tol']]
    x['candidates']=options[:5]
    if options:
        x['kind']='数值检索命中';continue
    if x['key']=='应收票据及应收账款':
        t=report(d)
        ar=[]
        for key in ('应收票据','应收账款'):
            m=re.search('(?m)^'+key+r'[ \t]+(?:[0-9]+[ \t]+)?([\d,]+\.\d\d)',t)
            if m:ar.append(raw(m[1]))
        if len(ar)==2 and abs(sum(ar)-v)<=x['tol']:
            x['kind']='两项合计相容';x['candidates']=ar
 # re-evaluate tolerance sensitivity for company-level summary values, preserve first-pass classifications
 for x in data:
    if x['before'] is None:continue
    amount=D(x['amount']);diff=abs(D(x['before'])-amount)
    x['delta']=amount-D(x['before'])
    x['wideOriginal']=diff<=D('55000')
    x['wideAdjusted']=any(abs(D(t)-amount)<=55000 for t in x['versions'])
 print('counts',Counter(x['kind'] for x in data))
 print('unmapped',[(x['cell'],x['period'],x['key'],x['amount']) for x in data if x['kind']=='未配对'][:20])
 print('restatement contrasts',[(x['co'],x['period'],x['key'],x['kind'],x['wideOriginal'],x['wideAdjusted']) for x in data if x.get('versions') and x['co']!=mt and x['file'].startswith('白酒')])
 save(R/'export.json',data)
if __name__=='__main__':run()

