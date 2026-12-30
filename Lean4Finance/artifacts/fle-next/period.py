from audit import *
from sourcecheck import dense,page,dec
def dates():
 from pypdf import PdfReader
 docs=[];rows=[]
 q1=(S/'ctx_q1_instruction.md').read_text()
 assert '估值基准日就是今天' in q1 and '2026年9月30日' in q1 and '终值从2032E' in q1 and '哪些算净现金、哪些不算' in q1
 for k,url in [('mt_h1','https://static.cninfo.com.cn/finalpage/2026-08-15/1225475868.PDF'),('mt_after','https://www.moutaichina.com/mtgf/articleFileDir/2026-11/10/ad52ec07cef046609c25ac217defade9.pdf')]:
    item=fetch(dict(key=k+'.pdf',url=url));docs.append(item)
    path=S/(k+'.pdf')
    text='\f'.join(p.extract_text() for p in PdfReader(path).pages)
    (R/(k+'.txt')).write_text(text)
    lines=[s for s in text.splitlines() if ('实收资本（或股本）' in s or '股份总数' in s) and '1,250' in s]
    print(k,lines[:4])
    assert lines
    v=dec(re.search(r'1,250,[0-9,]+',lines[0])[0])
    assert v==D(read(R/'sources.json')['moutai']['buybacks'][1]['end'])
    rows.append(dict(key=k,page=page(k,'1,250,081,601'),line=lines[0],shares=int(v),status='at-cutoff' if k=='mt_h1' else 'retrospective-only'))
 main=read(MA/'evidence/925735adf.graph.json')['cells']
 assert abs(D(str(main['资产负债表!J40']['raw']))*10**6-v)<50000
 bridge={}
 for col in ['H','J']:
    values=[D(str(main[f'利润表!{col}{i}']['raw'])) for i in [4,5,6]]
    assert abs(values[0]-values[1]-values[2])<=D('0.15')
    bridge[col]=values
 print('Revenue',bridge)
 balances={k:main[k.replace('!A','!J')]['raw'] for k,x in main.items() if k.startswith('资产负债表!A') and re.search('现金|货币资金|拆出资金|吸收存款|借款',str(x['raw'])) and k.replace('!A','!J') in main}
 print('balance items',[(main[k]['raw'],v) for k,v in balances.items()])
 save(R/'period.json',dict(docs=docs,dates=rows,bridge=bridge,balances=[dict(label=main[k]['raw'],key=k.replace('!A','!J'),amount=n) for k,n in balances.items()]))

