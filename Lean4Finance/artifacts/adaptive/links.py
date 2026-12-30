"""Derived navigation hints. No automatic semantic credit for overlaps or missing links."""
from audit import *
def link(d):
 from compare import safe_csv
 rows=[];orig=[];formula=[]
 for c in d['cases']:
    trace=c['index']['trace']
    direct=collections.defaultdict(set)
    for t in c['topics']:
        if t['confirmed']:
            for n in set(t['math'][2])&set(t['b'][4]):direct[n].add(t['id'])
    for r in c['rows']:
        t=c['topics'][r['topic']-1]
        x=[n for n in r['formulaHints'] if t['id'] in direct[n]]
        if x:reason='有同源数字且主题经二审直接核验'
        elif r['formulaHints']:reason='有同源数字，仍需查证命题方向'
        elif t['confirmed']:reason='所属主题有直接核验，本行未建立数值对应'
        elif t['math'][1]=='R':reason='主题只有旁证'
        elif r['kind'] in ('risk','mechanism','assumption','inference'):reason='定性、假设或机制尚未独立验证'
        else:reason='未定位到同主题同源公式'
        r['reviewStatus']=reason
        rows.append([c['name'],r['id'],r['topic'],r['kind'],r['pages'],r['rawIds'],r['parents'],r['formulaHints'],x,reason,r['all']])
    for item in c['index']['candidates']:
        matched=[n for n in item['mapped'] if set(item['refs'])&{v[0] for v in c['rows'][n-1]['citations']}]
        item['sameSource']=matched
        orig.append([c['name'],item['id'],item['topic'],item['kind'],item['refs'],item['claim'],item['mapped'],matched,'同源' if matched else '需核对映射' if item['mapped'] else '未直接关联',*item['disposition']])
    for n,g in c['goals'].items():
        rowsFor=[r['id'] for r in c['rows'] if n in r['formulaHints']]
        for arg in g['depends']+g['against']:
            v=c['inputs'][arg]
            formula.append([c['name'],n,g['topic'],arg,v['role'],v['period'],v['unit'],v['token'],v['value'],v['block'],trace[v['block']][1],trace[v['block']][3],rowsFor,c['inputChecks'][arg][1]])
 safe_csv(O/'reverse.csv',['报告','陈述','主题','角色','来源页','上游候选','上游陈述','同主题同数字块','同时属于二审D','导航状态（非证明）','语义及引用'],rows)
 safe_csv(O/'candidates.csv',['报告','候选','主题','角色','原文编号','原始陈述','正文关联','具有共同引用的关联','状态','流向复核','原因'],orig)
 safe_csv(O/'inputs.csv',['报告','命题','主题','变量','角色','期间','单位','原始内容','精确数值','原文块','页','引用该块的所有陈述','同主题且同源数字的陈述','引文等级'],formula)
 return dict(total=len(orig),unmapped=sum(not x[6] for x in orig),disjoint=sum(bool(x[6]) and not x[7] for x in orig),linked=sum(bool(x[7]) for x in orig),matchedClaim=sum(bool(x[7]) for x in rows),supportEdges=sum(len(x[6]) for x in rows),formulaUses=len(formula))

