from stage import *
aliases={'归母权益':'归属于母公司所有者权益合计|归属于母公司股东权益合计','股本':r'实收资本（或股本）|股本','筹资活动现金流量净额':'筹资活动产生的现金流量净额','经营现金流净额':'经营活动产生的现金流量净额','投资活动现金流量净额':'投资活动产生的现金流量净额','经营活动现金流量净额':'经营活动产生的现金流量净额','归母净利润':r'归属于母公司股东的净利润|归属于母公司所有者的净利润|归属于母公司股东的净亏损','总股本':'股本','净利润':r'[五六]、净利润','库存股':'减：库存股','财务费用_利息收入':'利息收入','财务费用_利息费用':'利息费用','其他应付款合计':'其他应付款','应付票据及应付账款':'应付账款','可供出售金融资产':'可供出售金融资产','现金及现金等价物净增加额':'现金及现金等价物净增加额','吸收存款及同业存放':'吸收存款及同业存放','分配股利利润或偿付利息支付的现金':'分配股利、利润或偿付利息支付的现金','购建固定资产无形资产和其他长期资产支付的现金':'购建固定资产、无形资产和其他长期资产支付的现金'}
aliases.update({'负债合计':'(?<!流动)负债合计','所有者权益合计':'(?<!母公司)所有者权益(?:（或股东权益）)?合计','负债和所有者权益总计':'负债和所有者权益(?:（或股东权益）)?总计','归母权益':'归属于母公司所有者权益(?:（或股东权益）)?合计|归属于母公司股东权益合计','流动负债合计':'(?<!非)流动负债合计','流动资产合计':'(?<!非)流动资产合计'})
def sections(text):
 text=text.replace('合并 ','合并').replace('母公司 ','母公司')
 out={}
 for label in ['资产负债表','利润表','现金流量表']:
    start=re.search(r'(?m)^[ \t]*(?:\d+[、.]\s*)?合并'+label+r'[ \t]*\n',text)
    if not start:continue
    tail=text[start.end():]
    end=re.search('母公司'+label,tail)
    seg=tail[:end.start()] if end else tail[:5200]
    out[label]=(seg,text[:start.end()].count('\f')+1)
 return out
def parse(seg,k):
 s,page=seg
 matches=[]
 for j,g in enumerate(s.split('\f')):
    part=re.sub(r'(?<=\d)\s+(?=-?\d{1,3},)', '|',g)
    part=clean(part).replace('−','-')
    for a in re.finditer(aliases.get(k,re.escape(k)),part):
        if k=='营业收入' and '营业总收入' in a[0]:continue
        area=part[a.end():]
        middle=re.split(r'[\u4e00-\u9fff]{2,}',area,1)[0]
        starter=re.match(r'(?:[（(][^）)]{0,35}[）)])?(?:(?:注释|注|附注)?[0-9一二三四五六七八九十、.（）()]*?\|)?',area)[0]
        hit=re.match(r'(?:[（(][^）)]{0,35}[）)])?(?:(?:注释|注|附注)?[0-9一二三四五六七八九十、.（）()]*?\|)?(-?\d{1,3}(?:,\d{3})+\.\d\d)\|?(-?\d{1,3}(?:,\d{3})+\.\d\d)',area)
        if hit:matches.append((raw(hit[1]),raw(hit[2]),page+j,part[max(0,a.start()-4):a.end()+len(hit[0])]))
 if not matches:return
 return matches[-1] if k.startswith('财务费用_') else matches[0]
def cols():
 s=book('600519_贵州茅台_财务*20260930')
 by={k:[c.value for c in v['A'][3:]] for k,v in [(x.title,x) for x in list(s)[:3]]}
 peer={'资产负债表':['货币资金','合同负债','存货','股本','归母权益','资产总计'],'利润表':['营业总收入','营业收入','营业成本','税金及附加','销售费用','管理费用','归母净利润'],'现金流量表':['经营活动现金流量净额']}
 data=[];miss=Counter()
 for r in read(R/'reports.json'):
    period=r['period'];co=r['company']
    if not period.endswith(('FY','H1')):continue
    sec=sections(report(r))
    if len(sec)<3:print('missing stmt',co,period,list(sec))
    for table,keys in (by if co==mt else peer).items():
        if table not in sec:continue
        for k in keys:
            if not k or k in ('扣非归母净利润','应付票据及应付账款','应收票据及应收账款'):continue
            m=parse(sec[table],k)
            if m:data.append(dict(co=co,period=period,file=r['n'],date=r['day'],table=table,metric=k,actual=m[0],compare=m[1],page=m[2],evidence=m[3],prior=str(int(period[:4])-1)+('FY' if table=='资产负债表' else period[4:])))
            else:miss[k]+=1
 save(R/'statement.json',data)
 orig={};diff=[]
 for d in sorted(data,key=lambda x:x['date']):
    co,period,k=d['co'],d['period'],d['metric']
    orig[(co,period,k)]=d['actual']
    if (co,d['prior'],k) in orig and orig[(co,d['prior'],k)]!=d['compare']:diff.append([co,d['period'],d['prior'],k,str(orig[(co,d['prior'],k)]),str(d['compare'])])
 print('stmt rows',len(data),'miss',miss.most_common(15),'changes',len(diff),Counter(x[0] for x in diff))
 print(diff[:8]);save(R/'diff.json',diff)
if __name__=='__main__':cols()

