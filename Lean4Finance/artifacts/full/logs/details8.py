import json,collections as c,re,html
from pathlib import Path as P
data=json.load(open("logs/why8.json"))["items"]
counts=c.Counter();refs=c.Counter();cat=c.Counter();rows=[]
def e(x):return html.escape(str(x))
def reason(t,n,tag,msg,o):
 if tag=='numeric':
    a=msg[15:]
    label='括号金额' if '(' in a else '百分号' if '%' in a else '数量级后缀' if re.search('[TMBK]$',a) else '其他格式'
    counts[label]+=1;return '数字格式 · '+label
 if tag in ('blocked lhs','blocked name'):
    dep=o[0] if tag=='blocked lhs' else msg[1:-1];refs[k,dep]+=1;return '依赖受阻 · '+dep
 return {'token':'原文位置未能唯一匹配','claim edges':'主题编号或依赖关系未通过','conclusion reused':'结论使用方向','backsolving':'结论反向使用','unit suffix mismatch':'量纲与原文不一致','metadata':'变量字段不合规','ambiguous sign':'正负号不明确','rule lhs':'左侧变量未登记','other name':'引用未登记变量','unsafe expression':'算式超出支持范围'}.get(tag,'记录字段数量不合规')
for k,t,n,tag,msg,o,txt in data:
 a=reason(t,n,tag,msg,o);cat[a.split(' · ')[0]]+=1
 if tag in ('blocked name','blocked lhs'):
    assert any(p[0]==k and p[1]=='variable' and p[2]==a.split(' · ')[1] for p in data)
 name={'alba':'ABCG','sigma2':'6Σ','henry':'Henry Fund','iowa':'Krause Fund','pairbirling':'Birling','pairzacks':'Zacks','pairmorning':'Morningstar','excel':'Excel'}.get(k,'DBS' if k.startswith('uaa') else 'Phillip')
 ob={'variable':'变量','claim':'陈述','rules':'规则','tests':'检验'}[t]
 rows.append('<tr>'+''.join('<td>'+e(s)+'</td>' for s in [name,ob,n,a,msg,json.dumps(o,ensure_ascii=False)])+'</tr>')
print(cat,counts,len(refs),refs.most_common(4))
for k,t,n,tag,msg,o,txt in data:
 if k=='pairbirling' and tag in ('blocked name','blocked lhs') and ('Rev_TTM' in msg or 'MktCap' in msg): print(n,str(o)[:86])
assert len(rows)==272 and sum(refs.values())==134
doc='''<!doctype html><meta charset=utf-8><title>FinLean · P0-8 拦截明细</title><style>body{font:14px/1.6 system-ui;color:#172f3c;margin:3%}table{border-collapse:collapse;text-align:left;width:100%}th,td{padding:9px;vertical-align:top;border-bottom:1px solid #dde6ed;overflow-wrap:anywhere}th{position:sticky;top:0;background:#172f3c;color:white}tr:nth-child(even){background:#f3f7f9}td:nth-child(6){width:42%}td:nth-child(4),td:nth-child(5){width:15%}input{font:inherit;padding:6px 10px;width:40%}</style><h1>FinLean · P0-8 建模拦截明细</h1><p>106 条变量、69 条规则、85 条检验、12 条陈述。每行只列首次触发的原因。依赖受阻可按同篇变量名回查。原始候选来自模型，内容可能有误，不能当作原文结论。</p><input type=search placeholder="搜索报告、变量或拦截原因" id=q>　<span id=count>272 条</span><table><thead><tr><th>材料</th><th>对象</th><th>编号或变量</th><th>原因</th><th>程序诊断</th><th>原始候选记录</th></tr></thead><tbody>'''+''.join(rows)+'''</tbody></table><script>document.querySelector('input').oninput=function(){let n=0;for(const row of document.querySelectorAll('tbody tr')){row.hidden=!row.textContent.toLowerCase().includes(this.value.toLowerCase());if(!row.hidden)n++}document.querySelector('#count').textContent=n+' 条'}</script>'''
P('v8/blocked-details.html').write_text(doc)

