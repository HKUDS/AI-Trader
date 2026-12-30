'use strict';
const el=id=>document.getElementById(id),data=JSON.parse(el('bundle').textContent),R=data.reports;
const esc=s=>String(s??'').replace(/[&<>"']/g,k=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[k]);
const num=s=>{const [a,b=1]=String(s).split('/');return Number(a)/Number(b)};
const fmt=(v,n=3)=>num(v).toLocaleString('en-US',{maximumFractionDigits:n});
const tag=(x,c='')=>'<span class="tag '+c+'">'+esc(x)+'</span>';
const table=(head,rows)=>'<table><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
const button=(k,v)=>'<button data-proof="'+k+'">'+v+'</button>';
const stages={policy:'01 金融语义',evidence:'02 证据与隐含假设',business:'03 业务机制',robust:'04 多模型检验',lean:'Lean 证明'};
const labels={ops:'经营原因',earnings:'盈利预测',valuation:'估值复现',ratingCheck:'独立复核评级'};
const prefixes={'dbs-may':'may_','ai-guidance':'guidance_','blackwell':'blackwell_','inventory':'inventory_','roll-forward':'roll_'};
const selected=new Set();
let doc,slug,isMay,stage,goal,focus;
const url=id=>'source_lean.html?report='+slug+'#'+id;
const link=(id,v)=>'<a href="'+url(id)+'">'+esc(v)+' ↗</a>';
const src=k=>link('src_'+k,doc.metrics[k].metric);
const proofLink=(k,v)=>button(k,v);
function openStage(s,proof){
 stage=Object.hasOwn(stages,s)?s:'evidence';
 for(const id in stages)el('panel-'+id).hidden=id!==stage;
 for(const b of el('tabs').children)b.setAttribute('aria-current',b.dataset.stage===stage);
 const u=new URL(location.href);u.searchParams.set('report',slug);u.hash=stage;history.replaceState(null,'',u);
 if(stage==='lean')drawProofs(proof);
}
function showProof(key){
 openStage('lean',key);el('tabs').scrollIntoView({block:'start'});
}
function drawProofs(open){
 const names=Object.entries(data.code).filter(([name,e])=>e.declaration_kind==='theorem'&&(open==='*'||name===open||name.startsWith(prefixes[slug])||(!isMay&&name==='missing_phillip')||e.module==='ResearchCore.ReportRoutes'));
 el('proofs').innerHTML=names.sort(([x],[y])=>Number(y===open)-Number(x===open)).map(([name,e])=>'<details '+(name===open?'open':'')+'><summary>'+esc(name)+' '+tag('已核验')+'</summary><code>'+esc(e.id)+' · L'+e.start_line+'</code><pre>'+esc(e.code)+'</pre></details>').join('');
 el('proofStatus').textContent='新增 '+Object.keys(data.verified.proofs).length+' 条定理，'+data.verified.outputs+' 项精确数值对照，'+data.verified.rejected+' 个错误类型例均被拒绝。代码中调用的原报告常量可从指标登记表定位。';
}
function evidence(k){
 focus=k;
 const h=doc.hidden[k];
 el('inspect').innerHTML='<small>待核条件</small><h2>'+esc(h.label)+'</h2><p>'+esc(h.description)+'</p>'+tag('原文不足以独立确定','gap')+'<p class="fine">以下文字仅提供相关语境。原文提及驱动因素，并不保证数值条件满足。</p>';
 el('source').innerHTML=h.ref.map(x=>'<div class="mini">'+src(x)+'<q lang="en">'+esc(doc.evidence[x])+'</q></div>').join('');
 for(const a of document.querySelectorAll('[data-row]'))a.classList.toggle('active',a.dataset.row===k);
}
function paths(){
 const g=doc.nodes[goal];
 el('goals').innerHTML=Object.keys(labels).map(k=>'<button data-goal="'+k+'" aria-pressed="'+(goal===k)+'">'+labels[k]+'</button>').join('');
 el('method').textContent='已逐一检查 '+doc.checked.toLocaleString('en-US')+' 种条件组合。目标价和评级只用于对照。独立底稿可替代部分经营重建，但不能证明管理层或券商的因果解释。';
 el('paths').innerHTML=g.minimal.map((path,i)=>{
  const missing=path.filter(k=>!selected.has(k));
  return '<div class="path"><div class="line"><strong>路径 '+(i+1)+' · '+path.length+' 项</strong>'+tag(missing.length?'待核 '+missing.length+' 项':'已选齐',missing.length?'gap':'')+'<button data-fill="'+i+'">模拟补足</button></div>'+
   path.map(k=>'<div class="pathrow" data-row="'+k+'"><input type="checkbox" aria-label="'+doc.hidden[k].label+'" data-key="'+k+'" '+(selected.has(k)?'checked':'')+'><button data-inspect="'+k+'">'+doc.hidden[k].label+'</button>'+tag(g.common.includes(k)?'共同需要':'可替代','neutral')+'</div>').join('')+'</div>';
 }).join('');
 el('reach').textContent=g.minimal.some(p=>p.every(k=>selected.has(k)))?'所选条件覆盖一条证据路径。实际数值和政策仍须核实。':'尚未覆盖一条完整证据路径。';
 el('common').textContent=g.common.map(k=>doc.hidden[k].label).join('、')||'不同证据路径之间没有共同的待核条件。';
 el('branchProof').innerHTML=button('routes','共享路径逻辑')+button(isMay?'may_all_iff':'missing_phillip',isMay?'权益变动门槛':'缺失评级政策')+link('ref-mandate','原文评级');
 evidence(g.minimal.flat().includes(focus)?focus:g.minimal[0][0]);
}
function metrics(){
 const q=el('search').value.toLowerCase();
 const rows=Object.entries(doc.metrics).filter(([,m])=>JSON.stringify(m).toLowerCase().includes(q));
 el('metrics').innerHTML=table(['原文定位','数值 / 语境','适用期','单位','角色','精度'],rows.map(([k,m])=>{
  let cellLink=src(k);
  if(k.startsWith('cell'))cellLink=link('ref-metric-'+k,m.metric);
  return [cellLink,esc(m.quote),esc(m.period),esc(m.unit),esc(m.role),m.precision==='approximate'?tag('约数','gap'):esc(m.precision)];
 }));
}
function diagnostics(){
 el('limits').textContent=doc.spec.limit;
 el('diagnostics').innerHTML=(isMay?'<span class="tag gap">同口径冲突 '+doc.salesConflicts.length+' 组</span>'+link('yoySales2027','收入增速冲突')+link('largeBuy','评级复核'):link('marginEffect','利润率证明')+link('upsideGap','参考价缺口'))+button(doc.spec.proof,'本期定理');
 el('search').value='';metrics();
}
function trial(i){
 const base=doc.operating[0],a=doc.operating[i];
 el('trials').innerHTML=doc.operating.map((t,j)=>'<button data-trial="'+j+'" aria-pressed="'+(i===j)+'">'+esc(t.label)+'</button>').join('');
 const keys={sales:'销售收入',net:isMay?'净利润':'PATMI',fcf:'现金流代理',target:isMay?'模型价格 $':'模型价值指数',hurdle:isMay?'大盘价格门槛 $':'比较线指数'};
 el('trace').innerHTML=table(['计算步骤','基准','当前情景','变化'],Object.entries(keys).map(([k,v])=>[v,fmt(base.values[k]),fmt(a.values[k]),fmt(num(a.values[k])-num(base.values[k]))]));
 el('conclusion').innerHTML=tag(a.passes?'超过比较线':'未超过比较线',a.passes?'':'gap')+' '+esc(doc.rule)+'<br><span class="fine">'+(isMay?'原文目标价只作比较。':'比较线用于模型内的相对判断，不能推出券商评级。')+'</span>';
 el('parameters').innerHTML='<details><summary>输入数值与计算范围</summary><p>单位为'+esc(doc.unit)+'。'+esc(doc.assumptions)+'</p><code>'+esc(JSON.stringify(a.point))+'</code></details>';
}
function business(){
 el('mechanism').textContent=doc.spec.narrative;
 el('calib').textContent=doc.mechanism;
 el('opsEq').textContent=doc.spec.result;
 el('opsLinks').innerHTML=button(doc.spec.ops,'本期经营判据')+button('profit_revision_iff','利润条件')+button('orders_for_sales','交付条件')+link('make','经营方程与原文')+'<a href="review.html?report='+slug+'#thesis">完整压力网格 · '+doc.grid+' 组 ↗</a>';
 trial(0);
}
function robust(){
 const v=doc.variants;
 el('vtitle').textContent=isMay?'20 倍 P/B 与账面价值':'终值分支对现金流假设的敏感性';
 el('result').innerHTML='<p>'+esc(doc.spec.result)+'</p><p class="fine">'+esc(doc.spec.limit)+'</p>';
 el('variantLinks').innerHTML=button(doc.spec.proof,'本期判据')+(isMay?button('may_forward_rounding','显示精度')+button('may_equity_iff','权益变动边界'):button('cash_needed','现金流临界值')+button('unknown_cash','两种相反情形'));
 if(isMay){
  el('rule').textContent='用报价除以上期表内 P/B 代理期初 BVPS。加入净利润除以快照股数，减去年度 DPS，再加其他权益变动 U。按 20 倍估值，U 取零。12 个月股息分别取零和年度 DPS 代理，保留大盘和小盘两个分支。';
  const name={printed:'表列净利润',salesMargin:'表列销售 × 利润率',growthMargin:'基期 × 增速因子 × 利润率'};
  el('variantTable').innerHTML=table(['净利润路径','同期股息','净利润 / 百万美元','BVPS','价格 $','回报','大盘 U 下界','小盘 U 下界'],v.rows.map(x=>[name[x.basis],x.paid?'0.70':'0',fmt(x.profit),fmt(x.book),fmt(x.target),fmt(x.total)+'%',...x.cuts.map(k=>fmt(k,5))]));
  el('note').textContent='U 为每股其他权益变动，严格超过临界值方可达标。以相同 BVPS 解释 18 倍的分支不使用期初 BVPS 代理，两条路径不能合并。';
  el('boundTitle').textContent='每股其他权益变动会改变评级吗？';
  el('bounds').innerHTML='<p>在 6 种滚动组合中全部通过，大盘需要 U 严格高于 '+fmt(v.worst[0],6)+' 美元，小盘需要 U 严格高于 '+fmt(v.worst[1],6)+' 美元。250 美元对应的 12.50 美元每股账面值只能作逆向核对。</p><input id="sensitivity" aria-label="其他权益变动" type="range" min="-4" max="1" step=".01" value="0"><div class="result" id="sensitivityResult"></div>';
 }else{
  el('rule').textContent='只对照同一估值时点的永续现金流部分。终值倍数 = 下期现金流倍数 × 旧折现差 ÷ 新折现差。现金变化取持平或跟随 PATMI 修订，再乘假定展期系数。g 为假设或披露的长期增长率。';
  el('variantTable').innerHTML=table(['新 g','展期系数','利润映射','现金流倍数','终值倍数','方向','持平所需现金倍数','跟随目标价所需倍数'],v.rows.map(x=>[fmt(x.g)+'%',fmt(x.carry),x.adjust?(slug==='inventory'?'名义约 −3%':'按修订'):'现金持平',fmt(x.cash,4),fmt(x.multiple,5),tag(({up:'上升',down:'下降',flat:'持平'})[x.state],x.state==='up'?'':'neutral'),fmt(x.cut,5),fmt(x.comparisonOnly,5)]));
  el('note').textContent='最后一列反推终值变化若要与目标价变化同幅，现金流需达到的倍数。仅作比较，不能由此复现目标价。现金转换、期限、股数和评级政策仍有缺口。';
  el('boundTitle').textContent='目标价变化是否足以说明潜在涨幅改善？';
  el('bounds').innerHTML='<p>可比口径、忽略股息时，参考价倍率低于 '+fmt(doc.comparison,6)+' 才能改善潜在涨幅。该临界值等于新旧目标价之比。公开正文未给完整参考价和评级政策。</p><input aria-label="参考价倍率" type="range" id="sensitivity" min=".4" max="2" step=".001" value="1"><div class="result" id="sensitivityResult"></div>';
 }
 function sensitivity(){
  const x=Number(el('sensitivity').value);
  el('sensitivityResult').textContent=isMay?'U = '+x+' 美元　大盘通过 '+v.rows.filter(r=>num(r.cuts[0])<x).length+' / 6　小盘通过 '+v.rows.filter(r=>num(r.cuts[1])<x).length+' / 6':'参考价倍率 '+x+'　潜在涨幅'+(x<num(doc.comparison)?'改善':'不改善')+'　·　实际评级无法由此确定';
 }
 el('sensitivity').oninput=sensitivity;sensitivity();
}
function openReport(k,s){
 slug=Object.hasOwn(R,k)?k:'dbs-may';doc=R[slug];isMay=slug==='dbs-may';
 goal='ratingCheck';focus=isMay?'basis':slug==='inventory'?'shield':slug==='roll-forward'?'roll':'adjustment';selected.clear();
 el('reports').innerHTML='<a href="november_p0.html"><span>DBS · 2026-11-18</span><b>市盈率与跨年盈利 ↗</b></a>'+Object.entries(R).map(([id,d])=>'<button data-report="'+id+'" aria-pressed="'+(id===slug)+'"><span>'+d.publisher+' · '+d.date+'</span><b>'+esc(d.spec.focus)+'</b></button>').join('');
 el('stats').innerHTML=[[Object.keys(doc.metrics).length,'输入与记录'],[Object.keys(doc.hidden).length,'待核条件'],[doc.operating.length,'经营情景'],[doc.variants.rows.length,'估值组合']].map(([n,t])=>'<div><b>'+n+'</b><span>'+t+'</span></div>').join('');
 el('meta').textContent=doc.publisher+'　/　'+doc.period+'　/　'+(isMay?'英文 PDF':'英文公开正文');
 el('question').textContent=doc.spec.title;el('summary').textContent=doc.spec.narrative;
 el('local').href='source_audit.html?report='+slug;el('reader').href=url('src_target');el('driver').href=url('src_driver');
 paths();diagnostics();business();robust();openStage(s);
}
el('tabs').innerHTML=Object.entries(stages).map(([k,v])=>'<button data-stage="'+k+'">'+v+'</button>').join('');
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;const a=b.dataset;
 if(a.report)openReport(a.report,stage);
 if(a.stage)openStage(a.stage);
 if(a.proof)showProof(a.proof);
 if(a.goal){goal=a.goal;paths()}
 if(a.fill!==undefined){for(const k of doc.nodes[goal].minimal[+a.fill])selected.add(k);paths()}
 if(a.inspect){evidence(a.inspect);if(innerWidth<851)el('inspector').scrollIntoView()}
 if(a.trial!==undefined)trial(+a.trial);
});
el('paths').onchange=e=>{const k=e.target.dataset.key;if(!k)return;if(e.target.checked)selected.add(k);else selected.delete(k);focus=k;paths()};
el('reset').onclick=()=>{selected.clear();paths()};
el('search').oninput=metrics;el('expandAll').onclick=()=>drawProofs('*');
const start=()=>openReport(new URL(location.href).searchParams.get('report'),location.hash.slice(1));start();window.addEventListener('hashchange',start);

