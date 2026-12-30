'use strict';
const el=id=>document.getElementById(id),D=JSON.parse(el('bundle').textContent),E=D.evidence,H=E.hidden,N=E.nodes,V=D.verified;
const esc=s=>String(s??'').replace(/[&<>"']/g,k=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[k]);
const num=s=>{const [n,d=1]=String(s).split('/');return Number(n)/Number(d)};
const fmt=(s,n=3)=>num(s).toLocaleString('en-US',{maximumFractionDigits:n});
const tag=(x,c='')=>'<span class="tag '+c+'">'+esc(x)+'</span>';
const pass=p=>p?tag('通过'):tag('未通过','bad');
const kpi=rows=>'<div class="kpi">'+rows.map(([a,b])=>'<div><span>'+a+'</span><strong>'+b+'</strong></div>').join('')+'</div>';
const table=(cols,rows)=>'<table><thead><tr>'+cols.map(a=>'<th>'+a+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(a=>'<td>'+a+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
const reader=(k,v)=>'<a href="source_lean.html?report=dbs-nov#'+k+'">'+esc(v)+' ↗</a>';
const pages={policy:'01 金融语义',evidence:'02 证据与隐含假设',business:'03 业务机制',robust:'04 跨模型检验',lean:'Lean 证明'};
el('tabs').innerHTML=Object.entries(pages).map(([k,v])=>'<button data-page="'+k+'">'+v+'</button>').join('');
el('stats').innerHTML=[[Object.keys(E.facts).length,'证据条目'],[Object.keys(H).length,'待核条件'],[D.repairs.length,'条件组合'],[Object.keys(V.proofs).length,'新增定理']].map(([k,v])=>'<div><b>'+k+'</b><span>'+v+'</span></div>').join('');
function tab(k){
 if(!Object.hasOwn(pages,k))k='evidence';
 for(const name in pages)el('page-'+name).hidden=k!==name;
 for(const b of el('tabs').children)b.setAttribute('aria-current',b.dataset.page===k);
 history.replaceState(null,'','#'+k);
}
window.addEventListener('hashchange',()=>tab(location.hash.slice(1)));
const source={adoption:'demand',industry:'backlog',execution:'conversion',executionRisk:'premium',supply:'supply',competition:'risks',rollout:'ramp',roadmap:'roadmap',util:'backlog',guidance:'guidance',premium:'premium',method:'uncertain',pricing:'margin',gm:'margin',base:'cell_90',peg:'peg',quote:'quote',policy:'buyRule',forward:'forward',capital:'capital',period:'finance',cash:'cell_139'};
const ref=k=>source[k].startsWith('cell_')?'ng'+source[k]:'ngref_'+source[k];
const fact=k=>{const c=E.facts[k];return '<div class="mini">'+reader(ref(k),c.label)+'<q lang="en">'+esc(c.quote)+'</q><p>'+esc(c.limit)+'</p></div>'};
el('allEvidence').innerHTML=Object.keys(E.facts).map(k=>'<details><summary>'+E.facts[k].label+'</summary>'+fact(k)+'</details>').join('');
const typ=D.typed;
function metrics(){
 const q=el('metricQuery').value.toLowerCase();
 el('metrics').innerHTML=table(['指标','期间','数值','单位','角色','口径','精度'],Object.values(typ.metrics).filter(m=>JSON.stringify(m).toLowerCase().includes(q)).map(m=>
 [reader(/^t[0-9]/.test(m.key)?'ngcell_'+m.key.slice(1):'ngref_'+({fw:'forward',industry:'backlog',guide:'guidance',quarter:'guidance',gm:'margin',gmQ:'margin',large:'buyRule',small:'buyRule',tp:'publishedTP'}[m.key]||m.key),m.metric),m.period,m.value==null?'nm':m.value.includes('–')?m.value:fmt(m.value),m.unit,m.role,m.basis,m.precision]));
}
el('metricQuery').oninput=metrics;metrics();
el('readings').innerHTML=typ.readings.map(x=>'<details class="review"><summary>'+x.label+'　'+tag(x.matched.length+' / 16','neutral')+'</summary>'+x.matched.map(k=>reader(k,typ.diagnostics.find(y=>y.id===k).title)).join('<br>')+'</details>').join('');
let goal='operatingBuy',inspect='fund';const active=new Set();
const list=keys=>keys.length?keys.map(x=>H[x].label).join('、'):'无';
el('factor').innerHTML=['realize','procure','capture','fund','ready'].map(x=>'<option value="'+x+'">'+H[x].label+'</option>').join('');
function inverse(){
 const k=el('factor').value,n=Number(el('complement').value);
 const required=n?12.3912/n:Infinity;
 el('inverse').innerHTML='<b>'+H[k].label+'　·　其余四项乘积 '+fmt(n,1)+'%</b><p>'+(required>1?'此组合无法覆盖收入缺口。':'所选比例至少需要 '+fmt(100*required,5)+'%。')+'</p>'+H[k].refs.map(x=>reader(ref(x),E.facts[x].label)).join('　');
}
el('factor').onchange=inverse;el('complement').oninput=inverse;inverse();
function inspectKey(k){
 inspect=k;const h=H[k];
 el('assumption').innerHTML='<small>核对依据</small><h2>'+h.label+'</h2>'+tag(h.relation,'gap')+'<p>'+h.check+'</p><p class="fine">本项需要独立核实。勾选不会改变来源状态。</p>';
 el('facts').innerHTML=h.refs.map(fact).join('');
 for(const row of document.querySelectorAll('.pathrow'))row.classList.toggle('active',row.dataset.row===k);
}
function drawGoal(){
 const g=N[goal];
 el('goals').innerHTML=Object.entries(N).map(([k,v])=>'<button data-goal="'+k+'" aria-pressed="'+(k===goal)+'">'+v.label+'</button>').join('');
 el('goalHint').innerHTML='当前检查 <b>'+g.label+'</b>。原文及语境　'+([...new Set([...g.rules.flat().filter(x=>E.facts[x]),...g.context])].map(k=>reader(ref(k),E.facts[k].label)).join('　')||'见下方条件的逐项依据');
 el('paths').innerHTML=g.minimal.map((keys,i)=>{
  const missing=keys.filter(x=>!active.has(x));
  return '<div class="path"><div class="line"><strong>路径 '+(i+1)+'　'+keys.length+' 项</strong>'+tag(missing.length?'还缺 '+missing.length+' 项':'条件已选齐',missing.length?'gap':'')+'<button data-fill="'+i+'">模拟补足</button></div>'+
  keys.map(k=>'<div class="pathrow" data-row="'+k+'"><input type="checkbox" data-key="'+k+'" aria-label="'+H[k].label+'" '+(active.has(k)?'checked':'')+'><button data-inspect="'+k+'">'+H[k].label+'</button>'+tag(g.necessary.includes(k)?'共需':'可替代','neutral')+'</div>').join('')+'</div>';
 }).join('');
 const ok=g.minimal.some(path=>path.every(k=>active.has(k)));
 el('reach').innerHTML='<b>'+(ok?'所选假设覆盖一条充分路径':'尚无完整的充分路径')+'</b><p class="fine">只检查所选路径。缺少依据不代表命题为假。</p>';el('reach').className='result';
 el('essential').innerHTML='<p>每条路径都需要　'+list(g.necessary)+'</p><p>可由其他路径替代　'+list(g.alternatives)+'</p><details><summary>未用于本结论的候选条件</summary>'+list(g.unused)+'</details>';
 inspectKey(g.minimal.flat().includes(inspect)?inspect:g.minimal[0][0]);
}
el('goals').onclick=e=>{if(e.target.dataset.goal){goal=e.target.dataset.goal;drawGoal()}};
el('paths').onchange=e=>{const k=e.target.dataset.key;if(!k)return;if(e.target.checked)active.add(k);else active.delete(k);inspect=k;drawGoal()};
el('paths').onclick=e=>{let k=e.target.dataset.inspect;if(k){inspectKey(k);if(innerWidth<851)el('inspector').scrollIntoView()}else if(e.target.dataset.fill!==undefined){for(const a of N[goal].minimal[Number(e.target.dataset.fill)])active.add(a);drawGoal()}};
el('reset').onclick=()=>{active.clear();drawGoal()};drawGoal();
const trialLabels=['校准基准','履约减半','采购占比减半','获取份额减半','融资减半','部署减半','存储减半','封装减半','售价降 10%','其他收入少 1','重叠 1','融资归零'];
const stages={released:'期间履约',procurement:'新增采购',awards:'公司获取',funded:'完成融资',eligible:'可兑现订单',units:'实际交付等值量',sales:'销售收入',gross:'毛利润',ebitda:'EBITDA',net:'净利润',cfo:'经营现金流',fcf:'自由现金流',cyProfit:'CY27 利润',eps:'CY27 EPS',target:'模型目标价',returnPct:'含息回报 %'};
function trial(i){
 const x=D.interventions[i],v=x.values,original=D.interventions[0].values;
 el('trials').innerHTML=trialLabels.map((t,j)=>'<button data-t="'+j+'" aria-pressed="'+(i===j)+'">'+t+'</button>').join('');
 el('trialNote').textContent='交付由可兑现订单、存储、封装三者中最小的一项决定。金额单位为百万美元，每股金额为美元。';
 el('pipeline').innerHTML=table(['步骤','基准','选定情景'],Object.keys(stages).map(k=>[stages[k],fmt(original[k]),'<span class="'+(original[k]===v[k]?'':'changed')+'">'+fmt(v[k])+'</span>']));
 el('rating').innerHTML=kpi([['价格','$'+fmt(v.target,2)],['总回报',fmt(v.returnPct,2)+'%']])+'<p>收入达标 '+pass(x.meets)+'　大盘 '+pass(x.large)+'　小盘 '+pass(x.small)+'</p><p class="fine">即使低于报告销售预测，评级门槛仍可能通过。这些干预用于检验机制，不能当作原文反例。</p>';
}
el('trials').onclick=e=>{if(e.target.dataset.t!==undefined)trial(Number(e.target.dataset.t))};trial(0);
function live(){
 const f=el('fund').value/100,volume=Math.min(309780,387225*f),sales=424153+volume,net=397591-.75*(309780-volume),tp=13*(net-397591/12+233714/12)/num(D.shares);
 el('live').innerHTML=kpi([['融资系数',fmt(f*100,2)+'%'],['价格','$'+fmt(tp,2)]])+'<p>销售 '+fmt(sales,1)+'　净利 '+fmt(net,1)+'</p><p>大盘 '+pass(f>num(D.cuts[0]))+'　小盘 '+pass(f>num(D.cuts[1]))+'</p><p class="fine">系数须严格高于 '+fmt(100*num(D.cuts[0]),4)+'% 或 '+fmt(100*num(D.cuts[1]),4)+'%。80% 后交付受产能限制。</p>';
}
el('fund').oninput=live;live();
el('assumptions').innerHTML='<p>行业积压 2,500,000 × 履约 80% × 新增采购 50% × 获取份额 50% × 融资 80% × 部署 77.445% = 309,780。上述五项系数属于校准示例，没有独立证据。保持其他收入 424,153、不重复计入、参考价格不变时，要达到报告收入预测，五项乘积至少需 12.3912%，两种产能各自不得低于 309,780。</p><p>收入 = 其他收入 − 重叠 + 交付 × 价格指数。成本 = 其他成本 + 单位成本 × 交付 + 放量成本 + 关税。基准其他成本 126,123，单位成本 0.25，后两项取零。固定经营扣减 51,803，再扣净负担 80,971。按原表倒算的残差不代表真实税额。</p><p>净利润加回折旧和其他非现金项，再减营运资金占用与投资得到 FCF。基准占用 39,441、投资 15,805，其余缺项取零，另验是否扣本金。按均匀分摊调整两个一月，固定股数 '+fmt(D.shares)+' 百万股及零股息。此处只测试公式的传导。</p>';
const basis=['金额','同比','净利率'],den=['基准','更新','市值代理'];
const uniform=D.repairs.map(x=>num(x.center));
el('worst').innerHTML='<p>若 2028 年 1 月利润为同一金额 J，大盘 BUY 在全部组合成立当且仅当 J 严格低于 '+fmt(D.worst[0],6)+' 百万美元。小盘需严格低于 '+fmt(D.worst[1],6)+' 百万美元。最严组合均采用两年同比、快照市值代理股数、零股息。</p><p>均匀分摊的模型目标价范围为 $'+fmt(Math.min(...uniform),2)+' 至 $'+fmt(Math.max(...uniform),2)+'。这只覆盖声明的解释集合。</p>';
function cross(point){
 const levels=[30,33,35,37,40,80];
 el('fundingCases').innerHTML=levels.map(x=>'<button data-x="'+x+'" aria-pressed="'+(x===point)+'">'+x+'%</button>').join('');
 const counts=[0,1].map(i=>D.repairs.filter(r=>num(r.funding[i])<point/100).length);
 const worst=[0,1].map(i=>Math.max(...D.repairs.map(r=>num(r.funding[i]))));
 el('cross').innerHTML=kpi([['大盘通过',counts[0]+' / 54'],['小盘通过',counts[1]+' / 54']])+
 '<p>融资系数在 0% 到 80% 之间时，要保证所有组合都通过，大盘需要严格超过 '+fmt(100*worst[0],5)+'%，小盘需要严格超过 '+fmt(100*worst[1],5)+'%。</p><p class="fine">这是校准示例中的数学边界，不能当作 DBS 的融资要求或市场概率。</p>';
}
el('fundingCases').onclick=e=>{if(e.target.dataset.x)cross(Number(e.target.dataset.x))};cross(35);
const seasons=['各自均匀分摊','小盘共同临界','大盘共同临界','一月利润 165,000'];
function matrix(i){
 el('seasons').innerHTML=seasons.map((a,j)=>'<button data-s="'+j+'" aria-pressed="'+(i===j)+'">'+a+'</button>').join('');
 let lc=0,sc=0;
 const rows=D.repairs.map(r=>{
  const [a,b,k,p]=r.id.split(''),month=[num(r.profit28)/12,num(D.worst[1]),num(D.worst[0]),165000][i];
  const price=13*(num(r.profit28)+num(r.profit27)/12-month)/num(r.shares);
  const l=month<num(r.bounds[0]),sm=month<num(r.bounds[1]);lc+=Number(l);sc+=Number(sm);
  return [basis[a],basis[b],den[k],p==='1'?'代理':'零',fmt(month),fmt(price),fmt(r.bounds[0]),fmt(r.bounds[1]),pass(l),pass(sm)];
 });
 el('split').textContent='大盘通过 '+lc+' / 54　 小盘通过 '+sc+' / 54　 金额单位为百万美元，临界点使用原始分数。';
 el('matrix').innerHTML=table(['FY27','FY28','股数','股息','1 月利润','价格 $','大盘临界','小盘临界','大盘','小盘'],rows);
}
el('seasons').onclick=e=>{if(e.target.dataset.s!==undefined)matrix(Number(e.target.dataset.s))};matrix(0);
el('certificate').textContent=V.time.slice(0,10)+' · '+V.outputs+' 项数值对照，'+V.type_rejections+' 项类型拒绝。计算结论以各条定理前提为限。';
function proofs(n=''){
 const q=el('proofQuery').value.toLowerCase();
 el('proofs').innerHTML=D.modules.map(m=>'<h3>'+esc(m.path)+'</h3>'+m.items.filter(e=>e.code.toLowerCase().includes(q)).map(e=>'<details '+(e.name===n?'open':'')+'><summary>'+esc(e.name)+'　'+tag(e.declaration_kind==='theorem'?'已核验':'定义','neutral')+'</summary><code>'+esc(e.id)+'</code><pre>'+esc(e.code)+'</pre></details>').join('')).join('');
}
el('proofQuery').oninput=()=>proofs();proofs();
document.addEventListener('click',e=>{
 const p=e.target.dataset.page,n=e.target.dataset.proof;
 if(p)tab(p);if(n){tab('lean');el('proofQuery').value=n;proofs(n)}
 if(p||n)el('tabs').scrollIntoView({block:'start'});
});tab(location.hash.slice(1));
