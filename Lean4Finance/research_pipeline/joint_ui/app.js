'use strict';
const el=k=>document.getElementById(k),D=JSON.parse(el('bundle').textContent),P=D.phillip,B=D.dbs,A=D.official.revenue,M=D.metrics;
const esc=x=>String(x??'').replace(/[&<>"']/g,k=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[k]);
const f=x=>{const [u,v=1]=String(x).split('/');return Number(u)/Number(v)};
const fmt=(x,n=3)=>f(x).toLocaleString('en-US',{maximumFractionDigits:n});
const tag=(x,w=false)=>'<span class="badge '+(w?'amber':'')+'">'+esc(x)+'</span>';
const link=(url,v)=>'<a href="'+esc(url)+'" target="_blank" rel="noopener">'+esc(v)+' ↗</a>';
const table=(head,rows)=>'<table><thead><tr>'+head.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
const stats=items=>'<div class="statsrow">'+items.map(([k,v])=>'<div><span>'+k+'</span><b>'+v+'</b></div>').join('')+'</div>';
const titles={compare:'跨机构比较',history:'目标价与评级',alignment:'达成率勾稽',drivers:'修订与估值',matrix:'15 组配对',proof:'Lean 证明'};
el('tabs').innerHTML=Object.entries(titles).map(([k,v])=>'<button data-page="'+k+'">'+v+'</button>').join('');
el('stats').innerHTML=[[6,'主样本'],[13,'补充报告'],[7,'官方收入记录'],[Object.keys(D.proofs).length,'新增定理']].map(([k,v])=>'<div><b>'+k+'</b><span>'+v+'</span></div>').join('');
function tab(t){
 if(!Object.hasOwn(titles,t))t='compare';
 for(const k in titles)el('p-'+k).hidden=t!==k;
 for(const b of el('tabs').children)b.setAttribute('aria-current',b.dataset.page===t);
 history.replaceState(null,'','#'+t);
}
const proof=(k,label)=>'<button data-proof="'+k+'">'+label+'</button>';
const jump=(i,label)=>'<button data-note="'+i+'" class="openBtn">'+esc(label)+'</button>';
const caseLink=x=>x.main?link('source_lean.html?report='+x.main+'#'+(x.main==='dbs-nov'?'src_reportedTarget':'src_target'),x.broker+' '+x.day):jump(P.indexOf(x),x.day);
el('matches').innerHTML=B.map((x,i)=>{
 const p=P.find(y=>y.id===x.peer);
 const bar=(n,alt)=>'<div class="side"><div class="name">'+n.broker+'　'+n.day+'　'+tag(n.rating)+'</div><strong>$'+n.target+'</strong></div><div class="track"><span class="'+(alt?'alt':'')+'" style="width:'+100*n.target/300+'%"></span></div>';
 return '<div class="panel"><div class="line"><h3>'+(i?'11 月 · 邻近发布':'5 月 · 同日发布')+'</h3>'+tag('Phillip 高 $'+(p.target-x.target))+'</div><div class="topgap">'+bar(x,false)+bar(p,true)+'</div><p class="fine">'+(i?'DBS 以 13 倍 CY27F P/E 定价。Phillip 的 13.6 倍 FY28e P/E 是目标价隐含值。不能解释成同一 EPS 的 0.6 倍溢价。':'DBS 以 20 倍 FY27F P/B 定价。Phillip 上调盈利预测和 WACC，未披露完整底稿。35 美元价差不能唯一分解。')+'</p><div class="links">'+caseLink(x)+jump(P.indexOf(p),'Phillip 当期依据')+'</div></div>';
}).join('');
el('compareSales').innerHTML=table(['时点','DBS 表头','DBS FY27','Phillip 达成率','隐含预测上界','最低差额'],B.map((x,i)=>[x.day.slice(0,7),x.period,fmt(x.sales),A[4+2*i].rate+'%',fmt(x.maxRevenue),fmt(f(x.sales)-.5-f(x.maxRevenue))]));
el('dbs').innerHTML='<div class="scroll">'+table(['标题日','报价日','报价','目标价','价格涨幅','方法','评级'],B.map((x,i)=>[x.day,x.quoteDay,'$'+fmt(x.price),'$'+x.target,fmt(i?M.novUpside:M.mayUpside,2)+'%',x.method,x.rating]))+'</div><p>目标价下降 20%，报价降幅更大，所以零股息下的目标涨幅从 13.89% 提高到 59.32%。两者都超过原文的大盘门槛。表内 FY27 收入、利润分别提高约 8.16% 和 7.62%，仅在两期定义相同时才可解释为预测上调。</p>';
function spot(){
 const v=+el('spot').value;
 el('spotResult').innerHTML=stats([['共同参考价','$'+fmt(v,2)],['DBS 目标隐含涨幅',fmt(100*(250/v-1),2)+'%'],['Phillip 目标隐含涨幅',fmt(100*(285/v-1),2)+'%']])+'<p>参考价落在 [2500/11, 2850/11) 美元时，仅较高的目标超过统一的 10% 检验线。当前 '+(11*v<2500?'两份均超过':11*v<2850?'仅 285 美元超过':'均未超过')+'。</p>';
}
el('spot').oninput=spot;spot();
const cutoffs=['2024-05-30','2025-06-02','2026-03-02','2026-05-25','2026-11-23'];
let count=P.length,idx=10;
function historyView(){
 const rows=P.slice(0,count);
 el('cutButtons').innerHTML=cutoffs.map(t=>'<button data-cut="'+t+'" class="'+(rows.at(-1).day===t?'selected':'')+'">截至 '+t+'</button>').join('');
 const xy=rows.map((r,i)=>[44+1030*i/(rows.length-1),210-178*f(r.adjusted)/300]);
 el('chart').innerHTML='<svg viewBox="0 0 1120 255" aria-label="逐期调整后目标价，单位美元">'+[0,100,200,300].map(v=>'<path d="M40 '+(210-v*178/300)+'h1057" stroke="#d9e3e4"/><text x="3" y="'+(215-v*178/300)+'">'+v+'</text>').join('')+'<polyline points="'+xy.map(p=>p.join(',')).join(' ')+'" stroke="#0c8074" fill="none" stroke-width="3"/>'+xy.map(([x,y],i)=>'<g data-note="'+i+'" role="button" tabindex="0" aria-label="'+rows[i].day+' 目标 '+fmt(rows[i].adjusted)+'"><circle cx="'+x+'" cy="'+y+'" r="'+(i===idx?8:5)+'" fill="'+(i===idx?'#de8742':rows[i].main?'#123341':'#0e8c78')+'"/><text class="price" text-anchor="middle" x="'+x+'" y="'+(y-13)+'">'+fmt(rows[i].adjusted)+'</text><text text-anchor="middle" x="'+x+'" y="234">'+rows[i].day.slice(2,7)+'</text></g>').join('')+'</svg>';
 const p=P[idx];
 el('selected').innerHTML='<div class="line"><h3>'+p.day+' · '+p.rating+'</h3>'+tag(p.main?'主样本':'补充记录')+'</div><q>'+esc(p.fragment)+'</q>'+(p.progress?'<q>'+esc(p.progress)+'</q>':'')+'<p>正文目标 $'+p.target+'　侧栏 $'+fmt(p.header)+'　折算 $'+fmt(p.adjusted)+'　'+(p.prev?'引用前值 $'+p.prev:'首次覆盖')+'</p><p class="fine">'+(idx===3?'侧栏 6685 与正文冲突，下一期引用 685。本时间链采用正文值。':idx===5?'拆股前正文 1400 与侧栏 140 相差 10 倍，按公司拆股比例可衔接。':idx===8?'正文称目标不变，未直接列前值。':p.waccMatch?'本期引用的旧 WACC 与上一期数值相同。':'该项只校验记录和字段，不推定所有预测口径延续。')+'</p><div class="links">'+link(p.url,'发布页')+(p.main?caseLink(p):'')+'</div><details><summary>版本与证据编号</summary><code>'+esc(p.bodyBlock)+' · '+p.sha+'</code></details>';
 el('history').innerHTML=table(['发布日期','正文 $','折算 $','前值 / 沿用','变动','评级','评级动作','WACC','g','衔接'],rows.map((r,i)=>[jump(i,r.day),r.target,fmt(r.adjusted),r.prev||'—',i?fmt(r.change,2)+'%':'—',r.rating,({Maintained:'维持',Initiation:'首次',Upgraded:'上调',Downgraded:'下调'})[r.status],r.wacc?r.wacc+'%':'—',r.g?r.g+'%':'—',i===0?'起点':tag(i===8?'沿用':i===6?'拆股折算':'一致')]));
 el('history').querySelectorAll('tbody tr')[idx].classList.add('picked');
}
el('paths').innerHTML='<div class="compare-row"><strong>两次提价同时下调评级</strong>2023 年 5 月与 2024 年 11 月，目标价上调，评级均从 BUY 降至 ACCUMULATE。报告提及股价表现。缺少同口径参考价和评级规则，无法从提价单独判定评级矛盾。</div><div class="compare-row"><strong>2025 年两期缺口</strong>6 月 145 → 9 月 185 → 11 月 200 → 次年 3 月 220。后一期的旧目标 200 并非 6 月的 145。9 月维持 FY26 预测，却上调 FY27 预测，不能将价格变化全归于 FY26 盈利。</div><div class="compare-row"><strong>两处侧栏差异</strong>2023 年 11 月侧栏为 6685，正文与下期前值均为 685。2024 年 5 月 1400 与侧栏 140 可用拆股换算解释。'+link(D.official.splitConfirmation,'公司 10-K')+'</div>';
historyView();
el('actuals').innerHTML=table(['期间','公司公告','收入','报告日','达成率','点值反推','可行区间'],A.map((r,i)=>[r.period,link(r.source,r.asOf),fmt(r.usdMillion),jump(10+i,r.day),r.rate+'%',fmt(r.implied),fmt(r.low)+' – '+fmt(r.high)]));
el('fy26').innerHTML='<p>6 月的 21%、9 月的 44% 和 11 月的 72% 可以共同指向约 '+fmt(M.old)+' 的旧年度预测。若 11 月上调 4%，新预测为 213,800，与下一年 3 月报告披露的实际达成率 101% 相容。这是可行见证，尚未证实内部底稿。</p><p class="resultline">若把 44% 当作单季收入 46,743 的完成率，就无法与首季共用分母。若 72% 是上调后比率且其后分母不变，也无法同时解释 101%。</p>';
function chooseBasis(pre){
 const b=D.bridges[pre?6:7],y=A[6];
 el('options').innerHTML=['按上调前分母','按上调后分母'].map((t,i)=>'<button data-pre="'+(1-i)+'" class="'+(+pre===1-i?'selected':'')+'">'+t+'</button>').join('');
 el('comparison').innerHTML=stats([['半年数据推导的后续预测',fmt(b.left)+' – '+fmt(b.right)],['九个月数据隐含预测',fmt(y.low)+' – '+fmt(y.high)],['最小间隔 · 百万美元',fmt(b.gap,5)]])+'<p class="resultline warnline">'+(pre?'即使 11% 上调取允许下界 10.5%，上调后的最低预测也高于九个月数据允许的最高分母。':'若 46% 已经使用上调后的分母，且之后没有调整，九个月隐含分母又过高。')+'</p>';
}
chooseBasis(true);
el('repairs').innerHTML='<p>两种读法都无法同时维持原假设。以下两项分别放开一个条件，单独即可构造解。</p><div class="columns"><div class="compare-row"><strong>允许 11 月使用新分母</strong>5 月前 345,000 → 上调 11% 至 382,950 → 8 月再上调至 425,074.5 → 11 月按 70% 反推 '+fmt(M.alternative)+'。后一步只是假设的更新。</div><div class="compare-row"><strong>允许稍宽的显示误差</strong>半年分母 382,447，8 月增幅 10.501%，九个月实际比例约 69.493%。把该比率误差由 ±0.50 放宽到 ±0.51 个百分点即可相容。未确认采用该精度。</div></div>';
el('q4').innerHTML='<p>DBS 11 月 FY27 销售预测 424,153 减去官方前三季度 293,681，隐含第四季度收入 '+fmt(M.q4)+'，位于公司 130,000 ±3% 的指引区间内。这项检查无需使用 Phillip 的 70% 分母。</p>'+link(D.official.guidance.source,'英伟达第三季度公告');
el('changes').innerHTML='<div class="scroll">'+table(['复合区间','收入指数','PATMI 指数','利润率相对变化'],[['FY26e · 2025 年 3–11 月',fmt(f(M.fy26sales)*100),fmt(f(M.fy26nominal)*100,4),fmt(100*(f(M.fy26nominal)/f(M.fy26sales)-1),3)+'%'],['FY27e · 2026 年 3–8 月',fmt(f(M.fy27sales)*100,4),fmt(f(M.fy27profit)*100,4),fmt(100*(f(M.fy27profit)/f(M.fy27sales)-1),3)+'%']])+'</div><p>FY26 收入依次修订 +5%、持平、持平、+4%。利润依次为 −3%、约 −3%、持平、+10%。表中用名义 3% 示意。只要 6 月降幅非负，利润增幅就低于收入增幅。利润能否高于原基准取决于降幅是否严格小于约 6.2793%。</p><p>FY27 收入修订为 +12%、+11%、+11%，利润为 +4%、+17%、+11%。年度内利润率按比值复合。不能用这组上调幅度反推唯一的销售额。</p>';
function wacc(){
 const g=+el('growth').value,r=(8.4-g)/(10-g);
 el('wacc').innerHTML=stats([['共同增长率',fmt(g)+'%'],['现金不变时的模拟价格','$'+fmt(300*r,2)],['匹配 225 所需现金倍率',fmt(.75/r,5)]])+'<p>只有 g = 3.6% 时，现金流不变的简化模型才恰好产生 25% 的降幅。4.2% 来自 3 月，不能自动沿用到 11 月。该结果不能确定 DBS 与 Phillip 价差的原因。</p>';
}
el('growth').oninput=wacc;wacc();
const by=Object.fromEntries([...P,...B].map(r=>[r.id,r]));
const notes={broker:'不同机构，非同一预测的修订',method:'估值方法与表头变化，分开重建',sameFY:'同为 FY26e，旧目标与旧 WACC 均接上',period:'跨预测年度，不连乘盈利变化'};
el('matrix').innerHTML=table(['主样本 A','主样本 B','间隔 / 天','调整后目标 A → B','差额 $','可比性限制'],D.pairs.map(pair=>{
 const a=by[pair.a],b=by[pair.b];
 return [caseLink(a),caseLink(b),pair.days,fmt(a.adjusted)+' → '+fmt(b.adjusted),fmt(pair.delta),notes[pair.status]];
}));
el('cert').innerHTML='<p>'+D.verified.slice(0,10)+' · '+Object.keys(D.proofs).length+' 条定理通过公理审计，'+D.outputs+' 项 Lean 执行结果与独立程序一致。原文含义与经济解释需独立复核。公司收入数字及列号由公告人工选录，来源链接见达成率页。</p><div class="links"><a href="verification/joint_result.json">公理记录</a><a href="joint_validation.json">数据与来源</a><a href="verification/joint_execution.log">执行结果</a></div>';
function proofs(name){
 const q=el('search').value.toLowerCase();
 el('proofs').innerHTML=D.code.filter(e=>e.declaration_kind==='theorem'&&(e.name+' '+e.code).toLowerCase().includes(q)).map(e=>'<details '+(name===e.name?'open':'')+'><summary>'+esc(e.name)+' '+tag('已核验')+'</summary><p class="fine">'+esc(e.id)+'　L'+e.start_line+'　'+esc(D.proofs[e.id].join(', '))+'</p><pre>'+esc(e.code)+'</pre></details>').join('');
}
el('search').oninput=()=>proofs();proofs();
document.addEventListener('click',e=>{
 const elx=e.target.closest('button,[data-note]');if(!elx)return;
 const h=elx.dataset;
 if(h.page){tab(h.page);el('tabs').scrollIntoView()}
 if(h.proof){tab('proof');el('search').value=h.proof;proofs(h.proof);el('tabs').scrollIntoView()}
 if(h.pre!==undefined)chooseBasis(Number(h.pre)===1);
 if(h.cut){count=P.filter(n=>n.day<=h.cut).length;idx=count-1;historyView()}
 if(h.note!==undefined){tab('history');idx=Number(h.note);count=Math.max(count,idx+1);historyView();el('selected').scrollIntoView({block:'center'})}
});
el('chart').onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();e.target.dispatchEvent(new MouseEvent('click',{bubbles:true}))}};
tab(location.hash.slice(1));window.addEventListener('hashchange',()=>tab(location.hash.slice(1)));
