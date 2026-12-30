'use strict';
const el=id=>document.getElementById(id),D=JSON.parse(el('data').textContent),C=D.concepts,O=D.operators,X=D.observations,R=D.reports;
const esc=s=>String(s??'').replace(/[&<>"']/g,k=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[k]);
const fmt=s=>{if(s==null)return '—';const [a,b=1]=String(s).split('/');return (Number(a)/Number(b)).toLocaleString('en-US',{maximumFractionDigits:5})};
const tbl=(head,rows)=>'<table><thead><tr>'+head.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
const tag=(x,w=false)=>'<span class="tag '+(w?'pending':'')+'">'+esc(x)+'</span>';
const go=(k,v)=>'<button data-concept="'+esc(k)+'" class="plain">'+esc(v||C[k].label)+'</button>';
const op=(k,v)=>'<button data-op="'+esc(k)+'">'+esc(v||O[k].label)+'</button>';
const rep=k=>esc(R[k].broker+' · '+R[k].date);
const tabs={concepts:'概念词典',operators:'算子注册表',scope:'口径差异',reports:'来源与 DSL',calls:'复用核验'};
const norm=s=>s.normalize('NFKC').toLowerCase().replaceAll('’',"'").replace(/[\s._-]+/g,' ').trim();
function tab(k){
 if(!Object.hasOwn(tabs,k))k='concepts';
 for(const t in tabs)el('part-'+t).hidden=k!==t;
 for(const b of el('tabs').children)b.setAttribute('aria-current',String(b.dataset.tab===k));
 history.replaceState(null,'','#'+k);
}
el('version').textContent='FINLEAN / ONTOLOGY　V'+D.version;
el('tabs').innerHTML=Object.entries(tabs).map(([k,t])=>'<button data-tab="'+k+'">'+t+'</button>').join('');
const n=D.counts;
el('stats').innerHTML=[[n.concepts,'概念'],[n.operators,'算子'],[n.observations,'来源观测'],[n.families,'报告族']].map(([v,t])=>'<div><b>'+v+'</b><span>'+t+'</span></div>').join('');
el('coverage').textContent=n.grounded+' 个有来源概念 · '+(n.concepts-n.grounded)+' 个共享库定义';
el('category').innerHTML='<option value="">全部类别</option>'+Object.entries(D.groups).map(([k,t])=>'<option value="'+k+'">'+t+'</option>').join('');
el('shortcuts').innerHTML=['Revenue','P/E','CAPEX','PATMI','growth','BUY',''].map(t=>'<button data-q="'+t+'">'+(t||'重置')+'</button>').join('');
function evidence(x){
 const r=R[x.report],loc=x.anchors.map(a=>a.bbox?'p.'+a.page+'　['+a.bbox.join(', ')+']':a.xpath).join(' / ');
 const link=x.anchors[0].bbox?'raw/'+r.version+'.pdf#page='+x.anchors[0].page:r.url;
 return '<div class="detail-row"><div class="line"><b>'+rep(x.report)+'</b>'+tag(x.period,x.period==='unknown')+'</div><p class="raw">'+esc(x.quote)+'</p><p>'+esc(x.entity)+' · '+esc(x.role)+' · '+esc(x.qualifier)+' · '+esc(x.precision)+'</p>'+
 (x.value==null?'':'<strong>'+fmt(x.value)+' '+esc(x.unit)+'</strong>')+
 '<details><summary>查看来源和口径</summary><p class="raw">'+esc([...x.referenceContext,x.context].join(' · '))+'</p><code>'+esc(x.id)+' · '+esc(loc)+'</code><p>原始单位 '+esc(x.rawUnit)+'，会计口径 '+esc(x.basis)+'，股本口径 '+esc(x.shareBasis)+'，日期 '+x.asOf+'</p><code>'+esc(x.version)+'</code><a target="_blank" rel="noopener" href="'+esc(link)+'">查看原文 ↗</a></details></div>';
}
let active='finance.revenue',opid='accounting.growth';
function menu(items,a,attr){
 return items.map(x=>'<button data-'+attr+'="'+x.id+'" aria-current="'+(x.id===a)+'">'+esc(x.label)+'<code>'+x.id+'</code></button>').join('')||'<p>未登记此项。</p>';
}
function concepts(){
 const query=norm(el('query').value),category=el('category').value,dep=el('depth').value,exact=Object.hasOwn(D.aliases,query)?D.aliases[query]:[];
 const options=Object.values(C).filter(x=>(!category||x.group===category)&&(dep==='all'||x.origin===dep)&&(exact.length?exact.includes(x.id):norm([x.id,x.label,...x.aliases].join(' ')).includes(query)));
 el('notice').textContent=exact.length>1?'该表达有 '+exact.length+' 个候选概念。下方仅预览定义，需根据语境确定用途。':'';
 if(!options.some(x=>x.id===active))active=options[0]?.id;
 el('conceptList').innerHTML=menu(options,active,'pick');
 if(!active){el('conceptCard').textContent='需要进一步辨认。未自动创建新标识。';return}
 const c=C[active],ops=Object.values(O).filter(x=>x.output===active||x.inputs.some(i=>i.type===active));
 el('conceptCard').innerHTML='<div class="line"><small>'+esc(active)+'</small>'+tag(D.groups[c.group])+'</div><h2>'+esc(c.label)+'</h2><p>'+esc(c.definition)+'</p><p class="tip">标准单位　'+esc(c.unit)+'</p><p class="marker">'+esc(c.aliases.join('　/　'))+'</p>'+
 (ops.length?'<h3>直接使用该标识的算子</h3><div class="links">'+ops.map(x=>op(x.id)).join('')+'</div>':'')+
 '<h3>'+c.examples.length+' 条观测，来自 '+c.coverage+' 个报告族</h3>'+
 (c.examples.length?c.examples.map(k=>evidence(X[k])).join(''):'<p class="fine">仅有共享库定义或模型形参，不宣称券商直接披露。</p>');
}
function operators(){
 const q=norm(el('opQuery').value),list=Object.values(O).filter(o=>norm([o.id,o.label,o.lean,...o.aliases].join(' ')).includes(q));
 if(!list.some(o=>o.id===opid))opid=list[0]?.id;
 el('opList').innerHTML=menu(list,opid,'use');
 if(!opid){el('opCard').textContent='无匹配算子';return}
 const o=O[opid];el('opCard').innerHTML='<small>'+o.id+'</small><h2>'+esc(o.label)+'</h2>'+tag(o.executions?o.executions+' 次真实数值对照':'已核对 Lean 签名，未做数值回放',!o.executions)+
 '<p class="marker">'+esc(o.domain)+'</p><h3>参数顺序</h3>'+o.inputs.map((i,j)=>'<p>'+(j+1)+'. '+esc(i.name)+' → '+go(i.type,i.type)+'</p>').join('')+'<p>输出　'+go(o.output,o.output)+'</p><p class="tip">可按分子或输入类型特化结果，实际输出见复用核验。</p><h3>共享实现</h3><pre>'+esc(o.lean)+'\n'+esc(o.path)+' · L'+o.line+'</pre><p>别名　'+esc(o.aliases.join(' / '))+'</p><p>既有配方直接引用　'+(o.dslReports.map(rep).join('、')||'无')+'</p>'+
 D.calls.filter(c=>c.op===opid).slice(0,6).map(c=>'<details><summary>'+esc(c.inputs.join(' + '))+' → '+fmt(c.value)+'</summary>'+c.inputs.map(x=>evidence(X[x])).join('')+'</details>').join('');
}
const fields={concept:'概念',entity:'主体',period:'期间',base:'基准指标',currency:'币种',unit:'单位',role:'角色',broker:'机构',basis:'会计口径',shareBasis:'每股尺度',version:'版本',qualifier:'用途',precision:'精度',asOf:'日期',value:'值'};
el('pairs').innerHTML=D.compatibility.map(p=>'<div class="detail-row"><div class="pairGrid">'+[p.a,p.b].map(id=>'<div>'+go(X[id].concept)+'<code>'+id+'</code>'+esc(X[id].quote)+'</div>').join('')+'</div><p>'+tag('不能直接互换',true)+'　差异　'+p.different.map(k=>fields[k]).join('、')+'</p><p class="tip">仍待核　'+(p.unresolved.map(k=>fields[k]).join('、')||'无')+'</p></div>').join('');
el('issue').innerHTML=Object.keys(D.dsl).map(k=>'<option value="'+k+'">'+rep(k)+'</option>').join('');
function map(){
 const doc=D.dsl[el('issue').value];el('mapping').innerHTML='<div class="links">'+doc.operators.map(k=>op(k)).join('')+'</div><div class="scroll">'+tbl(['原字段','标准概念','原值','期间'],Object.entries(doc.fields).map(([k,x])=>[esc(k),go(x.concept,x.concept),esc(X[x.id].quote),esc(X[x.id].period)]))+'</div>';
}
el('sources').innerHTML=tbl(['机构与日期','来源标识','用途','观测数'],Object.entries(R).map(([k,r])=>[rep(k),esc(r.id),({primary:'主报告',mirror:'镜像',linked:'时间链',context:'补充语境'})[r.depth],Object.values(X).filter(x=>x.report===k).length]));
function calls(){
 const m=el('callFilter').value,joined=new Map(D.relations.map(r=>[r.inputs.join('|'),r]));
 const rows=D.calls.map(c=>[c,joined.get(c.inputs.join('|'))]).filter(([c,r])=>m==='all'||(m==='joined'?r:r?.status==='conflict'));
 el('caption').textContent=n.numericOperators+' 个算子有真实调用，当前显示 '+rows.length+' / '+n.calls+' 项。';
 el('calls').innerHTML=tbl(['算子','输入 ID','计算结果','输出类型','既有表格审计'],rows.map(([c,r])=>[op(c.op,c.op),esc(c.inputs.join(' + ')),fmt(c.value),go(c.output,c.output),r?'<a href="source_lean.html?report='+r.report+'#'+r.check+'">'+tag(r.status==='conflict'?'条件冲突':'相容',r.status==='conflict')+'</a>':'—']));
}
el('issue').onchange=map;el('query').oninput=concepts;el('category').onchange=concepts;el('depth').onchange=concepts;el('opQuery').oninput=operators;el('callFilter').onchange=calls;
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;const x=b.dataset;
 if(x.tab)tab(x.tab);
 if(x.q!==undefined||x.concept){el('category').value='';el('depth').value='all';el('query').value=x.q||'';if(x.concept)active=x.concept;concepts();tab('concepts')}
 if(x.pick){active=x.pick;concepts()}
 if(x.op||x.use){opid=x.op||x.use;if(x.op)el('opQuery').value='';operators();tab('operators')}
 if(x.op||x.concept)el('tabs').scrollIntoView();
});
concepts();operators();map();calls();tab(location.hash.slice(1));window.addEventListener('hashchange',()=>tab(location.hash.slice(1)));
