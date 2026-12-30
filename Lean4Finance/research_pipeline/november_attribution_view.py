"""Self-contained reading note linked to the frozen report and certified joint model."""
from fractions import Fraction as F
from html import escape
from .store import Store,PROJECT
from .verify_november_attribution import current,MODEL,CERT

NOTES=[
('yoyCAPEX2025','旧基数','5 月表列 FY24 为 1,068，用它可算得 202.9963%。11 月列 1,069，与 10-K 一致。较像金额刷新、增速沿用旧值。两份表头月份不同，只能作为线索。','历史资本开支，未进入目标 P/E。'),
('yoyEBITDA2026','混合口径','若 FY26 金额扣回 6,386 股权激励，得到 133,756。相对表内 FY25 为 50.8776%。若两年都按新口径调整，结果不再是 50.9%。','与下一项共享基数问题，不能算两次盈利冲击。'),
('rateEBITDA2026','混合口径','同一 133,756 除以 215,938 得 61.9419%。5 月表按 140,141 给出 64.9%。这支持金额与比例采用不同调整口径的解释。','历史利润率会影响可比性，不直接改变 CY27F EPS。'),
('yoyGrossProfit2027','待核','FY26 的 153,994 正好等于旧非 GAAP 毛利。只把 261 的股权激励计回成本，增速变为 103.8255%，仍无法解释 102.8%。','若沿增速改金额，会影响下一年毛利率推导。'),
('yoyEBITDA2027','待核','由 102.0% 反算本期 283,086.84。若沿用上面的 133,756 作基数，增速反而变成 110.71%。没有统一解。','影响盈利质量和经营杠杆判断。'),
('rateEBITDA2027','精度线索','66.44772% 直接舍入为 66.4%。先到 66.45%，再按半入到一位可得 66.5%。比普通舍入门槛只差 0.00228 个百分点。','未直接进入目标 P/E。'),
('yoyNetProfit2027','待核','若沿用 99.0%，FY27 归一化比较值为 232,822.04。FY26 的 116,996 接近英伟达当年旧非 GAAP 116,997，不能直接换成 GAAP。','可能进入 EPS。单改这项且保留 FY28 金额，模型价格下降约 0.04 美元。'),
('rateNetProfit2027','待核','55.0% 反算净利润 233,284.15，与金额、增速两条路径都不同。其舍入区间与同比隐含利润区间不相交。','可能进入 EPS。单改这项且保留 FY28 金额，价格下降约 0.02 美元。'),
('yoyFCF2027','待核','英伟达公布的 FY26 FCF 是 96,575，表中为 96,677。换成公司口径，增速变为 87.54%，仍非 88.3%。','现金转化判断需核实。该报告没有使用 DCF 作为目标价公式。'),
('yoyCAPEX2027','待核','6,042 与 10-K 采购支出相同。103.7% 隐含 12,307.554，与 12,285 差 22.554。','影响投资强度和现金流，不直接乘入 EPS。'),
('yoyGrossProfit2028','精度线索','69.25804% 直接舍入为 69.3%，截断得到 69.2%。仅凭这一处无法认定整表采用截断。','金额对应毛利率 72.2634%，落在 72%–73% 内。'),
('rateEBITDA2028','待核','印刷利润率要求 EBITDA 为 482,927.914。表内 478,562 与 69.8% 同比却相容，优先检查利润率的分母或更新时点。','利润率趋势影响业务解释，没有直接估值系数。'),
('yoyNetProfit2028','待核','按表内 FY27 金额及 70.2% 推得 397,781.228，比原金额高 190.228。','可能进入 EPS。单改这项，价格上升约 0.10 美元。'),
('rateNetProfit2028','待核','54.3% 反算 398,525.619，比金额高 934.619。两年净利率连同销售额共同隐含的同比也排除了 70.2%。','可能进入 EPS。单改这项，价格上升约 0.47 美元。'),
('yoyFCF2028','待核','89.6% 反算 343,394.04。以首页市值作参考，原金额的 FCF 收益率约为 11.29%，可舍入到表内的 11.3%。这只是旁证。','影响对现金流预测的信心，不直接改变 13 倍估值。'),
('yoyCAPEX2028','待核','30.1% 反算 15,982.785，比表内值高 177.785。即使采用上年印刷增速重建基数，也不能消除差异。','影响资本开支路径，不单独推导评级。')]
def fmt(x,n=3):return f'{float(F(x)):,.{n}f}'
def build(s):
    c=current(s);d=c['payload'];rows=[]
    for i,(entry,(key,tag,note,effect)) in enumerate(zip(d['checks'],NOTES),1):
        if entry['key']!=key:raise ValueError(key)
        x,y,p=entry['inputs']
        expr=x+' → '+y if key.startswith('yoy') else y+' ÷ '+x
        css='earn' if 'NetProfit' in key else ''
        delta=F(entry['delta'])
        rows.append(f"""<tr class="{css}" data-group="{tag}"><td>{i:02}</td><td><a href="source_lean.html?report=dbs-nov#{key}">{entry['title']} ↗</a><small>{expr}</small></td><td>{p}%</td><td>{fmt(entry['derived'],4)}%<small>{float(delta):+.4f} pp</small></td><td><b>{tag}</b> {note}<small>允许范围 {fmt(entry['low'],5)}% 至 {fmt(entry['high'],5)}%</small></td><td>{effect}</td></tr>""")
    matrix=[]
    labels=['原金额','用同比','用净利率']
    for k in d['cases']:
        x=F(k['boundary_pct']);passed=x>10
        matrix.append(f"""<tr><td>{labels[k['i']]}</td><td>{labels[k['j']]}</td><td>{fmt(k['profit27'],2)}</td><td>{fmt(k['profit28'],2)}</td><td>{fmt(k['price'],4)}</td><td>{fmt(k['pct'],3)}%</td><td>{fmt(x,4)}% <b class="{'yes' if passed else 'no'}">{'通过' if passed else '未通过'}</b></td></tr>""")
    text=PAGE.replace('__ROWS__',''.join(rows)).replace('__MATRIX__',''.join(matrix)).replace('__CODE__',escape((PROJECT/MODEL).read_text()))
    out=s.root/'november_attribution.html';out.write_text(text)
    print(out,len(rows),len(matrix))

PAGE="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,"><title>DBS · 16 处数字差异复核</title><style>
*{box-sizing:border-box}body{margin:0;background:#f4f6f6;color:#173543;font:15px/1.65 system-ui,"PingFang SC",sans-serif;font-variant-numeric:tabular-nums}
main,nav{width:min(94%,1400px);margin:auto}header{background:#153641}nav{display:flex;align-items:center;gap:20px;min-height:55px;color:white;font-size:14px}nav strong{letter-spacing:.14em;margin-right:auto}nav a{color:white}a{color:#006b60;text-decoration:none}a:hover{text-decoration:underline}h1{font-size:clamp(25px,2.4vw,34px);margin:26px 0 6px}h2{font-size:20px;margin:0 0 10px}p{margin:7px 0 12px}section,.fact{background:white;border:1px solid #d8e2e3;border-radius:11px;padding:19px 23px;margin:15px 0}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.grid p{margin:0}.grid strong{display:block;font-size:17px;color:#006659;margin-bottom:5px}small,.muted{display:block;color:#516972;font-size:13px}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;text-align:left;font-size:14px;min-width:950px}td,th{padding:12px 10px;vertical-align:top;border-bottom:1px solid #e2e9ea}th{background:#eff4f4;font-size:13px}#checks td:nth-child(-n+4){white-space:nowrap}#checks td:nth-child(5){width:34%}#checks td:nth-child(6){width:22%}.earn{background:#fff9eb}td b{font-size:12px;padding:2px 5px;color:#0a6056;background:#dff1ed;border-radius:4px}td small{margin-top:6px}tr:hover{background:#eff7f7}.no{background:#faeadd;color:#8a3823}button{font:inherit;border:1px solid #d4e3e3;border-radius:6px;background:white;padding:5px 10px;color:#254a54;cursor:pointer;margin:3px}button[aria-pressed=true]{background:#0f5b53;color:white}summary{cursor:pointer}pre{overflow:auto;background:#122f40;color:#fff;padding:18px;border-radius:7px}footer{padding:0 4px 30px;font-size:13px}footer a{margin-right:12px;display:inline-block}
@media(max-width:800px){.grid{display:block}.grid .fact,section{padding:15px}nav{gap:10px;font-size:12px}#checks,#checks tbody,#checks tr,#checks td{display:block;min-width:0;width:100%!important;white-space:normal}#checks thead{display:none}#checks td{padding:4px;border:0}#checks tr{border-top:1px solid #cfdbde;padding:12px 0}#checks td:first-child{float:right;width:auto!important}#checks td:nth-child(3):before{content:'印刷比例　'}#checks td:nth-child(4):before{content:'复算比例　'}#checks tr[hidden]{display:none}}
@media print{nav,button{display:none}section{padding:0}body{background:white;font-size:11pt}.scroll{overflow:visible}table{font-size:9pt;min-width:0}tr{break-inside:avoid}td,th{padding:4px}}
</style></head><body><header><nav><strong>FINLEAN</strong><a href="november_global.html">全局模型</a><a href="#impact">评级影响</a><a href="#references">来源</a></nav></header><main>
<h1>DBS 英伟达研报 · 16 处数字差异</h1>
<p>2026 年 11 月 18 日版　/　第 2 页 Financial Summary　/　FY Jan　/　金额均为百万美元</p>
<div class="grid"><div class="fact"><strong>3 处有具体的基数或口径线索</strong><p>一个历史资本开支增速可从旧表复现。两项 EBITDA 差异可由同一笔股权激励费用解释。</p></div><div class="fact"><strong>2 处对精度规则敏感</strong><p>二次舍入或截断可以分别重现。其余 11 处的确切原因仍待核实。原表没有列出逐行算法。</p></div><div class="fact"><strong>4 处最接近估值分子</strong><p>浅黄色标出净利润同比与净利率。固定其他条件，九种均匀分摊组合都通过 BUY，但临界点附近存在翻转。</p></div></div>
<section><h2>逐行对照</h2><p class="muted">点击指标打开 PDF 高亮与原先的 Lean 证明。同比按上期 → 本期排列，利润率按利润 ÷ 收入列示。差值为复算减印刷，单位为百分点。允许范围仅放宽金额 ±0.5，另将印刷比例放宽 ±0.05 个百分点后，两区间仍不相交。A 表示实际列，F 表示预测列。</p>
<div id="filter"><button aria-pressed="true">全部 16</button><button>旧基数</button><button>混合口径</button><button>精度线索</button><button>待核</button><button>净利润 4</button></div>
<div class="scroll"><table id="checks"><thead><tr><th>序号</th><th>原表项目和金额</th><th>印刷比例</th><th>复算与差额</th><th>归因与核对结果</th><th>投资影响</th></tr></thead><tbody>__ROWS__</tbody></table></div></section>
<section><h2>哪些解释有证据？</h2>
<p><b>历史资本开支。</b>英伟达 10-K 的财产、设备及无形资产采购为 1,069 和 3,236。11 月表的金额有公司披露支持。<a href="source_lean.html?report=dbs-may#yoyCAPEX2025">5 月表</a>的 1,068 → 3,236 正好给出 203.0%。两份表头分别是 FY Apr 和 FY Jan，版本残留只是一种解释。</p>
<p><b>EBITDA。</b>英伟达 FY26 对账表中，收入成本和经营费用内的股权激励分别为 261 和 6,125。自 FY27 起，公司不再从非 GAAP 口径剔除这项费用。FY26 报告金额 140,142 减 6,386 正好使两个比例相容。没有原文依据将这笔调整认定为 DBS 的实际计算方法。若 FY25 也调整 4,737，则同比约 59.39%，无法复现 50.9%。因此线索是两种基准并存，不能证明同比本身已可比。</p>
<p><b>净利润。</b>即使暂不采用两年的净利润金额，改由销售额和印刷净利率重建，考虑两边舍入后隐含同比仍在 70.52%–71.15% 左右，完全高于 70.2% 允许的上界 70.25%。同一口径下，只改净利润金额无法消除全部冲突。</p>
<p><b>利润率与现金流。</b>按两年毛利增速连算，FY28 毛利率约 71.9972%，非常接近 72% 下沿，考虑舍入后可以跨过下沿。英伟达计算 FCF 还扣除相关本金偿付，不能默认 FCF + 表内 CAPEX 就是公司披露的 CFO。以上都不能单独换算为 EPS 冲击。</p></section>
<section id="impact"><h2>哪些差异会改变 BUY？</h2><p>原文目标价采用 13 × CY27F EPS。直接接受 200 美元时，相对 125.53 美元的涨幅为 59.32%，仅修订第 2 页的展示比例不会改变这个判定。以下试验考察改用不同比例重建利润的影响。</p>
<p>每个财年分别选择原金额、按同比推算、按净利率推算。FY28 同比以上一步选出的 FY27 数值为基数。沿用上次补充模型的固定股数 23,792.148 百万股。均匀分摊下 CY27 利润 = (FY27 利润 + 11 × FY28 利润) / 12，股息取零，收益均超过 15%。这不是 DBS 未公开底稿。</p>
<div class="scroll"><table><thead><tr><th>FY27 路径</th><th>FY28 路径</th><th>FY27 利润</th><th>FY28 利润</th><th>均匀分摊价格 $</th><th>零股息回报</th><th>临界情景下大盘回报</th></tr></thead><tbody>__MATRIX__</tbody></table></div>
<p class="muted">末列是另一个条件试验。沿用<a href="november_global.html#witness">前次大盘临界见证</a>，固定 2028 年 1 月利润为 164,421.3873 百万美元，2027 年 1 月仍为本次 FY27 利润的 1/12，股息为 0.037659 美元。基准刚好 10%，不通过严格门槛。此时有 4 组会通过，不能据此估计发生概率。九种替换没有同时修复其余等式，也不构成满足全部原始前提的反例。</p></section>
<section><h2>计算与证明</h2><p>新增 10 条 Lean 定理与 18 项精确价格对照。验证数字关系，不认定券商实际使用某个调整口径。原始财务约束和此前证书保持不变。</p><details><summary>展开 Lean 源码</summary><pre>__CODE__</pre></details><a href="verification/november_attribution_result.json">核验记录与逐项精确数值 ↗</a></section>
<footer id="references"><p>资料对照</p><a href="https://www.dbs.com.sg/treasures-private-client/aics/investment-strategy/templatedata/article/generic/data/en/GR/US/NVDA_US.xml">DBS 投资概览</a>
<a href="https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm">NVIDIA FY26 10-K</a>
<a href="https://www.sec.gov/Archives/edgar/data/1045810/000104581026000019/q4fy26pr.htm">FY26 GAAP 与非 GAAP 对账</a>
<a href="https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-Announces-Financial-Results-for-Third-Quarter-Fiscal-2027/default.aspx">FY27 新口径说明</a></footer>
</main><script>
const buttons=[...document.querySelectorAll('#filter button')];
buttons.forEach((b,i)=>b.onclick=()=>{buttons.forEach(x=>x.setAttribute('aria-pressed',x===b));for(const r of document.querySelectorAll('#checks tbody tr'))r.hidden=!(i===0||r.dataset.group===b.textContent||i===5&&r.classList.contains('earn'))});
</script></body></html>"""

if __name__=='__main__':
    s=Store()
    try:build(s)
    finally:s.close()
