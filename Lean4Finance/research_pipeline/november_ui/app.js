'use strict';
const el=id=>document.getElementById(id),D=JSON.parse(el('data').textContent);
const esc=s=>String(s??'').replace(/[&<>"']/g,k=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[k]);
const f=s=>{const [a,b=1]=String(s).split('/');return Number(a)/Number(b)};
const fmt=(v,d=4)=>f(v).toLocaleString('en-US',{maximumFractionDigits:d});
const link=(id,label)=>'<a href="source_lean.html?report=dbs-nov#'+id+'">'+esc(label)+' ↗</a>';
const proof=(id,label)=>link('ng_'+id,label);
const tag=(t,c='')=>'<span class="tag '+c+'">'+esc(t)+'</span>';
const table=(head,rows)=>'<table><thead><tr>'+head.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
const tabs={result:'全局判定',accounting:'财务约束',witness:'联合见证',evidence:'原文账本',proof:'Lean 证明'};
el('tabs').innerHTML=Object.entries(tabs).map(([k,t])=>'<button data-tab="'+k+'">'+t+'</button>').join('');
function showTab(k){
 if(!Object.hasOwn(tabs,k))k='result';
 for(const id of Object.keys(tabs))el('panel-'+id).hidden=k!==id;
 for(const b of el('tabs').children)b.setAttribute('aria-current',b.dataset.tab===k);
 history.replaceState(null,'','#'+k);
}
el('tabs').onclick=e=>{if(e.target.dataset.tab)showTab(e.target.dataset.tab)};
window.addEventListener('hashchange',()=>showTab(location.hash.slice(1)));
el('stats').innerHTML=[[7,'原文页'],[34,'共用金额的关系'],[Object.keys(D.proofs).length,'新增 Lean 定理'],[D.outputs,'执行对照']].map(([v,k])=>'<div><b>'+v+'</b><span>'+k+'</span></div>').join('');
el('decisions').innerHTML=[
 ['保留全部同口径等式','前提无解','bad','每条冲突都能独立排除全量解。存在性检查失败，因此不能用矛盾推出任何评级。','no_original_counterexample'],
 ['隔离冲突，独立推估值','两种结果均可','gap','只锁定 13 倍和原文输入，不预设目标价。缺少 CY27F 每股盈利和跨年分配，能构造出通过与未通过 BUY 门槛的两组见证。','two_joint_models'],
 ['再假设远期 EPS 口径一致','两档 BUY 均通过','','125.53 ÷ 8.19 × 13 ≈ 199.254 美元。它能支持评级。固定 13 倍，即使考虑报价和 8.19 的显示精度，也达不到 199.50 美元。未披露目标价取整规则。','aligned_buy'],
 ['直接采用原文目标价','两档 BUY 均通过','','200 美元对应约 59.32% 的价格涨幅，股息非负即可超过两档门槛。此检验只覆盖目标价到评级。','accepting_target']
 ].map(([title,state,css,detail,p])=>'<div class="decide"><div><h3>'+title+'</h3>'+tag(state,css)+'</div><p>'+detail+'</p>'+proof(p,'查看证明')+'</div>').join('');
const steps=items=>items.map(([title,detail,id])=>'<div class="step"><b>'+title+'</b>'+link(id,'定位')+'<p>'+detail+'</p></div>').join('');
el('reasoning').innerHTML=steps([
 ['需求与订单','行业积压订单、Rubin 放量及 CPU 预期支持增长方向。没有给出公司可实现份额，不能从 2.5 万亿美元行业订单直接推算公司收入。','ngref_backlog'],
 ['交付与收入','供应、客户融资及部署共同影响交付。补充 min 模型可证明，订单与产能都必须超过基期销售额才会增长。','ng_delivery_necessary'],
 ['毛利、盈利与现金流','FY28 毛利率约 72.26%，在 72%–73% 区间内。净利润为 397,591 百万美元。若按 FCF = CFO − CAPEX，隐含 CFO 为 358,150 百万美元。','ng_actual_margin_and_cash'],
 ['预测与管理层指引','FY28 收入点值同比约 73.03%。管理层指引约 75%，没有把它写成精确的分析师预测。','ng_sales_vs_guidance']]);
el('valuation').innerHTML=steps([
 ['财年与日历年','表头 FY Jan。CY27F 盈利无法由两个财年总额唯一确定，且稀释股数与利润调整口径未独立给出。','ng_calendarBridge'],
 ['13 倍估值','若目标为 200 美元，恰好需要 EPS = 200/13。这只证明所需条件，不能倒推为独立输入。','ng_exact_target_iff'],
 ['12 个月含息门槛','大盘要求 13 × EPS + D &gt; 138.083 美元，小盘要求 &gt; 144.3595 美元。D 表示同期间每股股息，等号均不通过。','ng_joint_hurdle'],
 ['可达与必然','存在与 200 美元相容的补充方案，也存在其他价格。若令首页与 CY27F 盈利相同，200 美元反而不再可达。','ng_target_not_necessary']]);
el('repairLinks').innerHTML=proof('ratio_iff','必要与充分条件')+proof('sharp_repair','最弱下界证明')+proof('ratio_edge','等号处的反例')+proof('repair_feasible','修正后可行');
el('caveats').innerHTML=proof('quotation_after_header','时间核对')+proof('literal_overlap','评级重叠')+proof('aligned_rounded','同口径舍入证明')+proof('historical_rule','4 月历史评级');
el('accountLinks').innerHTML=proof('maximal_reconciliation','最大可行集合')+proof('centerJoint','共同见证')+proof('restated_pair','不同基数的补充读法');
function rules(){
 const mode=el('mode').value;
 el('rules').innerHTML=table(['财务关系','基数','结果','印刷比例','按金额反算','所需替代基数','判定'],D.rules.filter(r=>mode==='all'||r.keep===(mode==='ok')).map(r=>{
  const [x,y,c]=r.box.map(f),off=r.key.startsWith('yoy')?1:0;
  return [link(r.key,r.title),fmt(x),fmt(y),fmt(100*(c-off),1)+'%',fmt(100*(y/x-off),5)+'%',r.keep?'—':fmt(y/c),r.keep?tag('相容'):tag('冲突','bad')]}));
}
el('mode').onchange=rules;rules();
const W=D.worlds, presets={smooth:'均匀分摊',smallEdge:'小盘临界',edge:'大盘临界',forward:'盈利口径一致',published:'逆向可达测试'};
const pass=b=>b?tag('通过'):tag('未通过','bad');
el('models').innerHTML=table(['补充模型','1 月利润 / 百万美元','CY27 EPS','目标价','含息回报','大盘','小盘'],Object.keys(presets).map(k=>{
 const w=W[k];return [presets[k],fmt(w.jan28),fmt(w.eps,6),'$'+fmt(w.target,6),fmt(w.pct,5)+'%',pass(w.large),pass(w.small)];
}));
el('proofLinks').innerHTML=proof('controlled_pair','控制变量证明')+proof('preserved_evidence','可保留的补充条件')+proof('complete_ok','全区间可行性');
el('boundLinks').innerHTML=proof('continuous_boundary','两个精确临界值')+proof('repair_iff','两档成立的充要条件')+proof('below_boundary','严格低于临界回报');
el('presets').innerHTML=Object.entries(presets).map(([k,v])=>'<button data-case="'+k+'">'+v+'</button>').join('');
function simulate(k){
 const w=W[k]||null,sw=W.smooth;
 const j=w?f(w.jan28):Number(el('slider').value)/100*397591;
 if(w)el('slider').value=100*j/397591;
 for(const b of el('presets').children)b.setAttribute('aria-pressed',b.dataset.case===k);
 const eps=w?f(w.eps):(397591-j+f(sw.jan27))/f(sw.shares),t=eps*13;
 const pct=w?f(w.pct):((t+f(sw.dividend))/125.53-1)*100;
 const large=w?w.large:j<f(W.edge.jan28),small=w?w.small:j<f(W.smallEdge.jan28);
 el('output').innerHTML=[['1 月占比',fmt(j/397591*100,5)+'%'],['每股盈利','$'+fmt(eps,6)],['目标价','$'+fmt(t,6)],['含息回报',fmt(pct,6)+'%'],['大盘',pass(large)],['小盘',pass(small)]].map(([a,b])=>'<div>'+a+'<b>'+b+'</b></div>').join('');
}
el('slider').oninput=()=>simulate(null);el('presets').onclick=e=>{if(e.target.dataset.case)simulate(e.target.dataset.case)};simulate('edge');
el('pages').innerHTML=Array.from({length:7},(_,i)=>'<button data-page="'+(i+1)+'">第 '+(i+1)+' 页</button>').join('');
function ledger(page){
 for(const b of el('pages').children)b.setAttribute('aria-pressed',Number(b.dataset.page)===page);
 const groups=D.claims.filter(c=>c.blocks.some(j=>D.blocks[j].page===page));
 const rows=groups.map(c=>'<details><summary>'+tag(D.roles[c.role],c.role==='gap'?'gap':'neutral')+'　'+esc(c.label)+'</summary><p>'+esc(c.note)+'</p>'+
 (c.parents.length?'<p class="fine">关联陈述　'+c.parents.map(k=>esc(D.claims.find(a=>a.id===k).label)).join(' · ')+'</p>':'')+
 '<p class="text" lang="en">'+esc(c.blocks.filter(i=>D.blocks[i].page===page).map(i=>D.blocks[i].text).join(' '))+'</p>'+link('ngref_'+c.id,'在原始 PDF 核对')+'</details>').join('');
 let s='<div class="panel"><h3>第 '+page+' 页 · '+D.blocks.filter(x=>x.page===page).length+' 个文本块</h3><p class="fine">以下文字按已存档的 PDF 文本层显示。重叠印刷标题可能出现双字，以 PDF 为准。</p>'+rows+'</div>';
 if(page===2)s+='<div class="panel"><h3>FY Jan　·　点击单元格定位原文</h3><div class="scroll">'+table(['指标','FY24 A','FY25 A','FY26 A','FY27 F','FY28 F','用途'],D.rows.map(r=>[esc(r.label),...r.raw.map((v,j)=>link('ngcell_'+(r.head+1+j),v)),r.use]))+'</div><p class="fine">FY24 的同比缺上期基数。其余未进入价格推导的财务、信用与估值指标保留原值，未强行建立同口径关系。</p></div>';
 el('ledger').innerHTML=s;
}
el('pages').onclick=e=>{if(e.target.dataset.page)ledger(Number(e.target.dataset.page))};ledger(1);
el('proofStatus').textContent=D.at.slice(0,10)+' 核验 · '+Object.keys(D.proofs).length+' 条新增定理通过公理审计，'+D.outputs+' 项 Lean 执行输出与独立分数程序一致。复用此前的局部最小冲突证明。';
function listProofs(){
 const q=el('search').value.trim().toLowerCase();
 el('proofList').innerHTML=D.decls.filter(e=>e.declaration_kind==='theorem'&&[e.label,e.code,e.note].join(' ').toLowerCase().includes(q)).map(e=>
 '<details><summary>'+esc(e.label)+'</summary><p>'+esc(e.note)+'</p><p class="fine">'+esc(e.file)+' · L'+e.start_line+' · '+esc(D.proofs[e.id].join(', ')||'无附加公理')+'</p><pre>'+esc(e.code)+'</pre>'+link(e.novKey,'在分屏页查看')+'</details>').join('')||'<p>没有匹配的定理。</p>';
}
el('search').oninput=listProofs;listProofs();
el('digest').textContent='PDF SHA-256　'+D.pdf;showTab(location.hash.slice(1));
