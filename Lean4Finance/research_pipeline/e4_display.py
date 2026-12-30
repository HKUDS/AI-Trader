"""Build the evidence-led reader. Calibrations here never change locked grades."""
from .e4_score import *
from .c4_document import key
from fractions import Fraction as R
def spot_checks():
    def find(k,page,*snips):
        t=' '.join(read(REF/(k+'.pages'))[page-1].split())
        for phrase in snips:ensure(phrase in t,k+str(page)+' '+phrase)
    find('alba',1,'>$30B free cash flow')
    find('alba',7,'107.34','217','178','2,528,805','2,662,552','133,748')
    find('henry',1,'$152')
    find('henry',27,'101.49')
    find('henry',28,'149.04','152.27','24,760')
    find('sigma',1,'$143.85','+52%','$223')
    find('sigma',60,'0.80','223','251')
    find('sigma',61,'$218','52%')
    find('iowa',12,'$2198.22','$198.22','15.22%')
    find('iowa',25,'5.00%','198.22')
    find('iowa',21,'71,998','2,296')
    find('iowa',24,'15.14%','4.02%','4.75%')
    # Calculations on the specific printed values under review, never proposed replacement premises.
    return dict(weightDCF=round(100*(217-178)/(217-107.34),3),weightPE=round(100*(178-107.34)/(217-107.34),3),
        EVGap=sum([99210,117618,136285,142883,143307,142643,1746859,133748])-2662552,
        upsideHenry=round(100*(152/101.49-1),4),upsideDCF=round(100*(152.27/101.49-1),4),
        epsValue=float(R('4.69')*R('0.8')*60),upsideSigma=round((223/143.85-1)*100,4),capm=float(R('4.02')+R('2.36')*R('4.75')),
        wacc=float((R('99.26')*R('15.22')+R('0.74')*R('3.84'))/100))
def build():
    d=gather()
    values=spot_checks()
    print('Independent arithmetic',values)
    sources=[]
    for case in d['cases']:
        k=case['k'];r,env=diagnostic(k)
        evidence=r['spec']['observed']
        case['targets']=[dict(id=z,meaning=v['meaning'],statement=v['statement'],mode=v['mode'],use=v['uses'],state=r['states'][z],
                     assessment=next(x[1:] for x in case['proofs'] if x[0]==z)) for z,v in r['spec']['obligations'].items()]
        case['defs']=r['spec']['model']['definitions']
        case['inputRows']=[dict(id=i,token=x['token'],period=x['period'],unit=x['rawUnit'],page=x['location']['page'],block=x['block']) for i,x in evidence.items()]
        for row in case['grade']:
            assert all(1<=i<=len(case['claims']) for i in row['refs'])
        for row in case['claims']:
            if k=='alba' and row['id']==9:row['correction']='原文明示自由现金流超过 30 billion 美元，即超过 300 亿美元。此处中文数量级少一位。'
            if k=='alba' and row['id']==16:row['correction']='按线性加权反推，DCF 权重约 %.2f%%、P/E 约 %.2f%%。生成稿对调了两项权重，B 轮也未识别。原文未明确披露权重。'%(values['weightDCF'],values['weightPE'])
            if k=='alba' and row['id']==12:row['correction']='2,528,805 是六项折现现金流及终值现值的小计，不能重复加总。与现金合计后和列示的 EV 差 1 百万美元，可能来自舍入。'
            if k=='henry' and row['id']==2:row['correction']='按 152 与 101.49 复算约 %.2f%%，并非生成稿的 49.66%%。若取 152.27，则约 %.2f%%。两名评分者均漏掉了这处细微算术错误。'%(values['upsideHenry'],values['upsideDCF'])
            if k=='sigma' and row['id']==15:row['correction']='原文块 3384、3388 属于下一年度，支撑运算的是 3383、3387。数值提案已另行绑定正确输入，但叙述引用仍然错位。'
            if k=='sigma' and row['id']==16:row['correction']='按 143.85 至 223 的展示值计算，上行应约 55.02%，并非 55.06%。同时存在 218 美元的保守情形，需单列。'
            if k=='sigma' and row['id']==2:row['correction']='表中 3540 的单位是十亿美元，即 3.54 万亿美元。A 轮理由把它写成 3540 亿，勿据此换算。'
            if k=='iowa' and row['id']==15:row['correction']='叙述提到了自由现金流端点。但未解释第 21 页的经营现金流、PPE 投入以及资本需求假设如何转入 DCF。'
            if k=='sigma' and row['id']==16:row['correction']='按印刷值重算为 %.2f%%，与 55%% 大致一致，偏离 52%%。原文另列 218 美元保守估值，应分开理解。'%values['upsideSigma']
        sources.append(dict(key=k,source=case['source'],url=case['url'],file='artifacts/e4/sources/'+k+'.pdf'))
    d['recalculation']=values
    write_json(OUT/'recheck.json',values)
    write_json(OUT/'sources.json',sources)
    with (OUT/'ledger.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        import csv
        w=csv.writer(fp)
        w.writerow(['报告','日期','类型','ID','内容','语义A','语义B','引文','原版形式覆盖','含复测形式覆盖','A理由','B理由','补充复核'])
        for c in d['cases']:
            for t in c['grade']:
                w.writerow([c['name'],c['date'],'主题',t['id'],t['gold'],t['a'],t['b'],'',t['official'],t['diagnostic'],t['reasonA'],t['reasonB'],t['why']])
            for x in c['claims']:
                w.writerow([c['name'],c['date'],'疑点' if x['flag'] else '陈述',x['id'],x['text'],x['a'][0],x['b'][0],x['loc'][0],'','',x['a'][1],x['b'][1],x.get('correction','') or x['loc'][1]])
    template=(PROJECT/'research_pipeline/e4_view.html').read_text()
    (ROOT/'holdout.html').write_text(template.replace('__SCORES__',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')))
if __name__=='__main__':build()
