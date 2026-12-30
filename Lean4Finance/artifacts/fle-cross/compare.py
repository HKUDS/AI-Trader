from pathlib import Path
import json,zipfile,hashlib,html,urllib.parse,os,re
from decimal import Decimal as D
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=Path('results')
v=read('verified.json')
f=read(r/'revised.json')
for k,h in f['hashes'].items():assert sha(k)==h
assert sha('Recheck.lean')==v['lean'] and sha('Recheck.log')==v['log'] and sha(r/'revised.json')==v['source']
assert len(v['theorems'])==12
log=Path('Recheck.log').read_text()
assert log.endswith('exit 0\n') and log.count('does not depend on any axioms')==12
w=Path('../../../independent-fle-check/fresh')
a=read(w/'independent.json');cases=read(r/'pass1.json')
q=[x for x in cases['quarters'] if abs(D(x['delta']))>x['limit']]
assert len(q)==1 and D(q[0]['delta'])==D(a['gap']) and D(a['quarters'][-1])==D(q[0]['official'])
assert len(cases['quarters'])==40 and len(cases['seen'])==110
assert sha(w/'income.xlsx')==f['refs'][0]['sha']
assert D(a['shift'])+D(a['residual'])==D(a['gap']) and abs(D(a['residual']))<=100000
assert [D(x).quantize(D('.01')) for x in a['exactPercent']]==[D('94.79'),D('4.70'),D('.52')]
assert len(read(r/'parts.json'))==224 and sum(not i['match'] for i in read(r/'parts.json'))==1
assert all(x[-1] for x in read(r/'fund.json'))
links=[f['refs'][0]['link'],'https://www.moutaichina.com/mtgf/articleFileDir/2022-10/17/544575.pdf#page=1','https://www.moutaichina.com/mtgf/articleFileDir/2023-03/31/555219.pdf#page=6','https://www.moutaichina.com/mtgf/attachDir/2024/05/2024050717014512450.pdf#page=5','https://static.cninfo.com.cn/finalpage/2023-10-21/1218110141.PDF#page=9','https://disc.static.szse.cn/download/disc/disk03/finalpage/2024-04-26/6e9523c0-5b34-473a-96d3-e3fa5e3752ed.PDF#page=17',f['refs'][5]['link'],f['refs'][1]['link']]
def link(i,text):return '<a href="'+urllib.parse.quote(links[i],safe=':/#?=')+'">'+text+' ↗</a>'
body=f'''<!DOCTYPE html><html lang="zh"><meta charset="utf-8"><meta name=viewport content="width=device-width,initial-scale=1"><title>FLE 二次核查</title><style>body{{max-width:830px;margin:28px auto;padding:0 18px;font:16px/1.7 system-ui;color:#22373c}}h1,h2{{line-height:1.4}}h3{{margin-bottom:5px}}a{{color:#185ea1}}section{{border-top:2px solid #166857;margin-top:28px}}div{{overflow:auto}}table{{min-width:100%;white-space:nowrap;border-collapse:collapse}}td,th{{border-bottom:1px solid #d8e0e0;text-align:left;padding:8px}}th,aside{{background:#e8f4f0}}aside{{padding:14px}}small{{color:#526366}}pre{{white-space:pre-wrap;overflow-wrap:anywhere}}</style><small>FLE · 原始数据复审　 /　 先用系统筛查，再独立回到公开原件</small><h1>一处季度口径风险，一处百分比尾差</h1>
<p>本轮没有新增可以无条件认定的题包数值错误。以下列出能重复出现的差额及其解释。来源链接均为网络原件。</p>
<section><h2>01　茅台 2022 第四季度利润为何差 107.18 万元？</h2>
<p>{link(0,'FLE 按报告期利润表')}　工作表“利润表”，H3:I3 是期间，H8:I8 是归母净利润，H9:I9 是公告日期。单位为百万元。H8 为 44,399.8，I8 为 62,717.5，I9 为 2023-03-31。全年减前三季得到 18,317,700,000 元。</p>
<div><table><tr><th>原始披露</th><th>项目</th><th>金额（元）</th></tr>
<tr><td>{link(1,'2022 三季报第 1 页')}</td><td>前三季合计</td><td>44,399,815,583.54</td></tr>
<tr><td>{link(2,'2022 年报第 5–6 页')}</td><td>全年原数</td><td>62,716,443,738.27</td></tr>
<tr><td>同份年报第 6 页</td><td>第四季度原数</td><td>18,316,628,154.73</td></tr>
<tr><td>{link(4,'2023 三季报第 9 页')}</td><td>上年同期前三季</td><td>44,399,815,583.54</td></tr>
<tr><td>{link(3,'2023 年报第 5 页')}</td><td>重述后 2022 全年</td><td>62,717,467,870.12</td></tr></table></div>
<p>全年原数减前三季与官方第四季度完全相等。重述令全年增加 1,024,131.85 元。导出反推数比原第四季度多 1,071,845.27 元，减去追溯调整后剩 47,713.42 元，在两个显示数合计 100,000 元的舍入容差内。</p>
<aside>定性　I8 匹配重述后全年金额，I9 是原始公告日。按 2026 年数据截止日取重述值可以成立。若将 I9 视为 I8 当前值首次可知日期，或把两期相减当作当年首次披露的第四季度，就会出错。未找到将全年调整全分配给第四季度的独立凭证。</aside>
<p>专家可复核　公告日期代表原始披露日还是版本生效日？若要复原当期，取原年报单季数并另列追溯桥接；若采用统一重述口径，需补充季度分配依据。</p></section>
<section><h2>02　泸州老窖同一金额为何有两种占比？</h2>
<p>{link(6,'FLE 题包年报')}　{link(5,'深交所 2023 年报第 17 页')}　“营业收入构成”中，其他收入 156,022,528.68 元，按行业、产品列 0.52%，按销售模式列 0.51%。第 7 页营业收入合计 30,233,301,388.26 元。</p>
<p>精确占比为 0.51606183%。三项各自四舍五入，94.79% + 4.70% + 0.52% = 100.01%。若以剩余份额列示，100% − 94.79% − 4.70% = 0.51%。第 11 页两个渠道的收入加其他收入恰好等于全年总收入。</p>
<aside>定性　发布者的原件就有该差异，金额可勾稽。尾差解释成立，不确认抄录错误，也不推断公司的实际取整流程。</aside>
<p>另查{link(7,'题包可比公司导出')}“泸州老窖_分产品”D12，按产品从总成本中扣除两类酒的成本得 52,606,683.05 元，显示为 52.6 百万元。此处无需套用按主营与其他业务划分的成本。</p></section>
<section><h2>方法及局限</h2><p>第一轮由 Claude Code 调用已有 FinLean 资料解析与验证代码并扩展季度约束，110 个累计值做数字候选筛查，40 个单季收入和归母净利润与年报季度表核对，另筛查 224 个分项数字。数字近似命中不能证明每个科目语义正确。基金 20 只股票的 7 月 12 日换手率与披露流通市值相容。</p>
<p>首轮曾把两个占比读成成本，Lean 拒绝了该式。重新绑定金额后 12 条命题通过。独立复查另行下载 Excel 读底层 XML，以另一 PDF 库抽取发行人和交易所资料，不使用首轮计算输出。复核范围限于上述候选，不是对全部题目的正确性认证。</p>
<details><summary>查看 Lean 检查</summary><pre>{html.escape(Path('Recheck.lean').read_text())}</pre></details></section></html>'''
Path('index.html').write_text(body)
for u in links:assert u.startswith('https://')
files=[Path(n) for n in ['index.html','checks.py','parts.py','scan.py','phase1.py','Recheck.lean','Recheck.log','verified.json','results/pass1.json','results/parts.json','results/fund.json','results/revised.json','results/quarters.json','run_lean.py','compare.py']]
import zipfile
with zipfile.ZipFile('review.zip','w',zipfile.ZIP_DEFLATED) as b:
 for p in files:b.write(p)
 for name in ['sources.py','independent.json']:b.write(w/name,'independent/'+name)
with zipfile.ZipFile('review.zip') as b:assert b.testzip() is None and b.read('index.html')==Path('index.html').read_bytes()
print('PASS',len(files),'files',len(v['theorems']),'Lean claims; original and independent gap match',a['gap'],'ZIP',sha(Path('review.zip')))

