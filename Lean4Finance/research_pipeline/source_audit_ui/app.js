'use strict';
const el=id=>document.getElementById(id), doc=JSON.parse(el('auditData').textContent);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const frac=s=>{const [a,b=1]=String(s).split('/');return Number(a)/Number(b)};
const fmt=(n,d=6)=>frac(n).toLocaleString('en-US',{maximumFractionDigits:d});
const reports=doc.reports, ver=doc.verified, status=s=>'<span class="status '+s+'">'+doc.statuses[s]+'</span>';
const preferred={'dbs-may':'yoySales2027','dbs-nov':'valueGap','ai-guidance':'upsideGap','blackwell':'marginEffect','inventory':'marginEffect','roll-forward':'peerDiscount'};
const labels={'dbs-may':'市净率与收入预测','dbs-nov':'市盈率与评级','ai-guidance':'AI 指引与评级','blackwell':'Blackwell 放量','inventory':'H20 库存减记','roll-forward':'DCF 展期与折价'};
const stages=['业务证据','财务推论','财务勾稽','估值','评级'];
const units={USD_million:'百万美元',USD_billion:'十亿美元',USD_per_share:'美元 / 股',multiple:'倍',percent:'%'};
let report,selected;
el('totals').innerHTML=[[reports.length,'英文研报'],[Object.values(doc.totals).reduce((a,b)=>a+b),'局部问题'],[doc.totals.conflict,'条件冲突'],[ver.count,'Lean 定理']].map(([n,label])=>'<div><b>'+n+'</b><span>'+label+'</span></div>').join('');
el('build').textContent='Lean 4 · '+ver.at.slice(0,10)+' 核验 · 账本 '+ver.digest.slice(0,12);
function pickReport(slug,id){
 report=reports.find(d=>d.slug===slug)||reports.find(d=>d.slug==='dbs-may');
 el('reports').innerHTML=reports.map(d=>'<button data-report="'+d.slug+'" aria-pressed="'+(d===report)+'"><small>'+d.publisher+' · '+d.date+'</small><b>'+labels[d.slug]+'</b></button>').join('');
 el('stress').href='review.html?report='+report.slug+'#thesis';
 el('query').value='';
 el('filter').innerHTML='<option value="">全部判断</option>'+Object.entries(doc.statuses).map(([k,v])=>{
  const count=report.nodes.filter(n=>n.status===k).length;
  return count?'<option value="'+k+'">'+v+' · '+count+'</option>':'';
 }).join('');
 choose(id||preferred[report.slug],true);
}
function drawList(){
 const q=el('query').value.trim().toLowerCase(),f=el('filter').value;
 const nodes=report.nodes.filter(n=>(!f||n.status===f)&&[n.title,n.stage,n.result,n.rule,n.id,...n.inputs.map(k=>report.claims[k].quote)].join(' ').toLowerCase().includes(q));
 el('count').textContent=nodes.length+' / '+report.nodes.length;
 el('list').innerHTML=stages.map(t=>{
  const items=nodes.filter(n=>n.stage===t);
  return items.length?'<label>'+t+' · '+items.length+'</label>'+items.map(n=>'<button data-key="'+n.id+'" aria-current="'+(selected===n)+'"><span>'+esc(n.title)+'</span>'+status(n.status)+'</button>').join(''):'';
 }).join('')||'<p style="padding:16px">没有匹配项。请调整筛选条件。</p>';
 return nodes;
}
function evidence(keys){
 return '<div class="facts">'+keys.map(k=>{
  const c=report.claims[k],unit=units[c.unit]||'',raw=c.quote;
  return '<div class="fact"><small>'+esc(c.label)+'</small><b class="'+(raw.length>13?'long':'')+'">'+esc(raw)+'</b><i>'+esc(raw.includes('%')||raw.includes('x')||!unit?'':unit+' · ') + ''+(c.page?'原文第 '+c.page+' 页':'英文公开正文')+'</i></div>';
 }).join('')+'</div>';
}
function graph(z){
 const [a,b,c,da,db,dc]=z.box.map(frac),x=[b-db,b+db],y=[(a-da)*(c-dc),(a+da)*(c+dc)];
 const min=Math.min(x[0],y[0]),width=Math.max(x[1],y[1])-min;
 const unit=z.identity==='discount'?'倍':'百万美元';
 function track(label,v,cls){
  return '<div class="row"><b>'+label+'</b><span>'+fmt(v[0])+' — '+fmt(v[1])+'</span></div><div class="track"><span class="'+cls+'" style="left:'+(v[0]-min)*96/width+'%;width:'+(v[1]-v[0])*96/width+'%"></span></div>';
 }
 let body=track('原表允许区间',x,'')+track('按另两项推导',y,'calc');
 if(z.witness){
  const [u,v,k]=z.witness;
  body+='<p class="muted">两段区间有交集。相容见证约为 '+fmt(u)+' × '+fmt(k,8)+' = '+fmt(v)+'。</p>';
 }else{
  body+='<p class="muted">上下两条带共用局部刻度，单位为'+unit+'。最小间隔 '+fmt(z.gap,7)+'。</p>';
 }
 return '<div class="compare">'+body+'</div>';
}
function duo(z){
 return '<div class="compare"><div class="duo">'+[['yes','推论成立'],['no','推论不成立']].map(([k,v])=>'<div class="witness '+k+'">'+v+'<b>'+esc(z.axis)+' = '+fmt(z[k],7)+'</b><small>精确值 '+esc(z[k])+'</small></div>').join('')+'</div><p class="muted">'+esc(z.fixed)+' 仅对所列前提有效。</p></div>';
}
function relation(n){
 const parents=n.uses.map(k=>report.nodes.find(a=>a.id===k)),next=report.nodes.filter(a=>a.uses.includes(n.id));
 const links=rows=>'<div class="tags">'+rows.map(p=>'<button data-go="'+p.id+'">'+esc(p.title)+' '+status(p.status)+'</button>').join('')+'</div>';
 return (parents.length?'<h3>依赖的上游问题</h3>'+links(parents):'')+(next.length?'<h3>影响的下游判断</h3>'+links(next):'');
}
function detail(n){
 const d=report,z=n.data,proof=n.proofs.length>0;
 const source='source_lean.html?report='+d.slug+'#'+(n.proofs[0]||'ref-'+n.id);
 let text='<div class="badgebar">'+status(n.status)+'<span>'+d.publisher+' · '+d.date+' &nbsp;/&nbsp; '+esc(n.stage)+'</span><span class="spacer"></span><span>'+(proof?'Lean 已核验 · '+n.proofs.length+' 条定理':'未作形式证明')+'</span></div>';
 text+='<h2>'+esc(n.title)+'</h2><p class="verdict">'+esc(n.result)+'</p>';
 if(n.inputs.length)text+='<h3>本步锁定的原文输入</h3>'+evidence(n.inputs);
 if(n.context.length)text+='<h3>原文语境 <small class="muted">仅作定位</small></h3>'+evidence(n.context);
 text+='<div class="rule"><strong>'+(n.origin==='S5'?'项目补充模型　':n.origin==='S1'?'原文边界　':'适用条件　')+'</strong>'+esc(n.rule)+'</div>';
 if(z.box)text+=graph(z);
 if(n.status==='open')text+=duo(z);
 if(n.goal)text+='<p class="muted" style="margin-top:10px">待核对的原文结论　'+esc(d.claims[n.goal].quote)+'　·　不作为本步证明前提</p>';
 text+='<div class="footlinks"><a class="primary" href="'+source+'">'+(proof?'查看原文高亮与 Lean ↗':'定位原文依据 ↗')+'</a><a class="secondary" href="'+d.reading+'">来源记录</a></div>';
 if(z.buffer)text+='<details open><summary>两个价格约束在本分支内构成最小充分条件</summary><p>保持评级门槛、两价为正及同期股息非负。报价允许 ±0.005 美元，目标价允许 ±0.5 美元。即使报价取上界、目标价取下界，仍高于门槛 '+fmt(z.buffer,7)+' 美元。</p><p>移除任一价格约束，即可让目标价与报价相同且股息为零。最小性只针对这两个约束的子集，不代表只有这一条证明路径。</p></details>';
 if(z.removed)text+='<details><summary>最小冲突与修正演示</summary><p>三项显示区间与一条等式构成局部最小冲突。分别去掉基数、结果或因子约束，其他两个数固定在表中点值，可取 '+fmt(z.removed.base)+'、'+fmt(z.removed.output)+' 或 '+fmt(z.removed.factor,8)+'。去掉等式则三个点值自身可行。</p><p>若保留两项金额，用反算因子 '+esc(z.restored)+' 即可恢复相容。这只是一个数学修正方案，未推断哪项披露有误。</p></details>';
 if(d.slug==='dbs-nov')text+='<div class="footlinks"><a href="november_global.html">查看 34 条关系同时成立时的全局判定 →</a></div>';
 text+=relation(n);
 if(proof){
  text+='<details class="proofs"><summary>查看 Lean 证明与共享规则</summary><p><code>'+esc(d.file)+'</code></p>'+n.proofs.map(k=>'<pre>'+esc(d.code[k])+'</pre>').join('')+n.shared.map(k=>'<details><summary>共享规则 · '+esc(k)+'</summary><pre>'+esc(doc.common[k])+'</pre></details>').join('')+'</details>';
 }
 text+='<details><summary>前提来源与审计边界</summary><p>输入来自已冻结的英文材料。背景陈述、待证结论与研究者补充的机制均单独列示。情景压力测试不会进入本页的原文推论。</p><p>节点 <code>'+d.slug+'/'+n.id+'</code> · '+esc(d.period)+'</p><p>原文 SHA-256　<code>'+d.source_sha256+'</code></p></details>';
 el('detail').innerHTML=text;
 el('route').innerHTML='<span>论证环节</span>'+d.path.map(([label,k])=>{
  const node=d.nodes.find(it=>it.id===k);
  return '<button data-go="'+k+'" aria-current="'+(k===n.id)+'">'+esc(label)+status(node.status)+'</button>';
 }).join('<span aria-hidden="true">›</span>');

}
function choose(key,scroll){
 selected=report.nodes.find(n=>n.id===key)||report.nodes[0];
 drawList();detail(selected);
 const u=new URL(location.href);u.searchParams.set('report',report.slug);u.hash=selected.id;history.replaceState(null,'',u);
 if(scroll){
  const list=el('list'),active=list.querySelector('[aria-current=true]');
  if(active)list.scrollTop+=active.getBoundingClientRect().top-list.getBoundingClientRect().top-list.clientHeight/3;
 }
}
function filter(){
 const nodes=drawList();
 if(nodes.length&&!nodes.includes(selected))choose(nodes[0].id,true);
 if(!nodes.length)el('detail').innerHTML='<p class="muted">没有匹配的问题。</p>';
 else detail(selected);
}
el('filter').onchange=filter;el('query').oninput=filter;
el('reports').onclick=e=>{const b=e.target.closest('[data-report]');if(b)pickReport(b.dataset.report)};
el('list').onclick=e=>{const b=e.target.closest('[data-key]');if(b){choose(b.dataset.key,false);if(innerWidth<841)el('detail').scrollIntoView({block:'start'})}};
el('route').onclick=el('detail').onclick=e=>{const b=e.target.closest('[data-go]');if(b){el('query').value='';el('filter').value='';choose(b.dataset.go,true);if(el('detail').getBoundingClientRect().top<0)el('detail').scrollIntoView()}};
const start=()=>pickReport(new URL(location.href).searchParams.get('report'),location.hash.slice(1));
start();window.addEventListener('hashchange',start);
