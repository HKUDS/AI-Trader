'use strict';
const el=k=>document.getElementById(k),d=JSON.parse(el('data').textContent),a=d.real,g=a.tasks;
const esc=s=>String(s??'').replace(/[&<>"']/g,k=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[k]);
const fmt=(v,n=4)=>{const [x,b=1]=String(v).split('/');return (Number(x)/Number(b)).toLocaleString('en-US',{maximumFractionDigits:n})};
const table=(head,rows)=>'<table><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
function tab(k){
 if(!['issues','blind','proofs','program'].includes(k))k='issues';
 for(const b of el('tabs').children){b.setAttribute('aria-current',b.dataset.tab===k);el('v-'+b.dataset.tab).hidden=b.dataset.tab!==k}
 history.replaceState(null,'','#'+k)
}
el('stats').innerHTML=[[a.audited,'分析材料'],[a.flags.length,'表内差异'],[g.total,'真实留出题']].map(([n,v])=>'<div><b>'+n+'</b><span>'+v+'</span></div>').join('');
const src=i=>'<a href="'+esc(a.inputs.observations[i].source)+'">英伟达 '+a.inputs.observations[i].quarter+' 公告 ↗</a>';
el('filing').href=a.inputs.fiscal;
const money=i=>fmt(a.quarterChanges[i]/100);
el('quarter').innerHTML=[
 ['5 月 25 日 · 指引与实际值',a.mayText,'780 亿美元 − 681.27 亿美元 = '+money(0)+' 亿美元','原文写 130 亿美元。即使取指引上限 795.6 亿，增量也仅 114.33 亿。5 月 20 日公布的实际收入为 816.15 亿，实际增量 '+money(1)+' 亿，更接近原文。无法确认是否混用了两者。',0,'dbs-may'],
 ['11 月 18 日 · 纪录判断',a.novText,'上季增加 '+money(2)+' 亿美元，本次指引中值增加 '+money(3)+' 亿美元','官方指引 1,300 亿美元 ±3%。即使达到上限，增量也只有 '+money(4)+' 亿，比上季少 15.67 亿。按收入绝对增量或环比增速，均未超过上季。',2,'dbs-nov']
].map(([heading,quote,m,n,i,k])=>'<div class="panel"><h3>'+heading+'</h3><p class="eq" lang="en">'+esc(quote)+'</p><p><b>'+m+'</b></p><p>'+n+'</p><div class="links"><a href="raw/'+d.docs.find(x=>x.slug===k).source.hash+'.pdf#page=1">PDF 第 1 页</a>'+src(i)+src(i+1)+'</div></div>').join('');
el('flags').innerHTML=table(['定位原表','原始金额','原文比例','复算比例','差值 / 百分点'],a.flags.map(r=>{
 const [x,y,p]=r.amounts,delta=Number(fmt(r.value,8).replaceAll(',',''))-Number(p);
 return ['<a href="source_lean.html?report='+r.issue+'#'+r.key+'">'+(r.issue==='dbs-nov'?'11 月':'5 月')+' · '+esc(r.title)+' ↗</a>',r.key.startsWith('rate')?y+' ÷ '+x:x+' → '+y,p+'%',fmt(r.value)+'%',(delta>0?'+':'')+fmt(delta)];
}));
el('pick').innerHTML=d.docs.map((x,i)=>'<option value="'+i+'">'+x.source.broker+' · '+x.source.date+'</option>').join('');
function show(){
 const r=d.docs[Number(el('pick').value)];
 el('inputs').innerHTML='<p>原文指纹　<code>'+r.source.hash+'</code></p><div class="scroll">'+table(['来源','金额或文字','期间','角色'],Object.entries(r.observations).filter(([k])=>!k.startsWith('claim:')).map(([k,v])=>['<a href="source_lean.html?report='+r.slug+'#src_'+k+'">'+esc(k)+'</a>',esc(v.quote),esc(v.period),esc(v.role)]))+'</div>';
}
el('pick').onchange=show;show();
function proofs(){
 const q=el('search').value.toLowerCase();
 el('proofList').innerHTML=d.proofs.slice().reverse().filter(p=>p.code.toLowerCase().includes(q)).map(p=>'<details><summary>'+esc(p.name)+'</summary><p>'+esc(p.file)+' · L'+p.line+'</p><pre>'+esc(p.code)+'</pre></details>').join('')
}
el('search').oninput=proofs;proofs();
el('score').textContent='真实报表增长率　'+g.correct+' / '+g.total+' 项复算一致';
el('results').innerHTML=table(['来源族','原始报告','有效问题','通过','缺答'],[[a.families,a.sources,g.total,g.correct,g.missing]]);
document.addEventListener('click',e=>{if(e.target.dataset.tab)tab(e.target.dataset.tab)});
window.addEventListener('hashchange',()=>tab(location.hash.slice(1)));tab(location.hash.slice(1));
