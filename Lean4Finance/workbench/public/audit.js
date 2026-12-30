import {basisTab} from './basis.js'
const $=n=>document.getElementById(n),esc=s=>String(s??'').replace(/[<>&"']/g,c=>'&#'+c.charCodeAt(0)+';'),json=o=>JSON.stringify(o,null,2),p=s=>'<p>'+esc(s)+'</p>',code=o=>'<code>'+esc(typeof o==='string'?o:json(o))+'</code>',fold=(s,b)=>'<details><summary>'+esc(s)+'</summary>'+b+'</details>'
const labels={strictlyIncreasing:'严格递增',strictlyDecreasing:'严格递减',notStrict:'未证严格单调',Verified:'已核实',Refuted:'不成立',Inconsistent:'不相容',Ambiguous:'含义有歧义',Unsupported:'缺少依据',Underdetermined:'条件不足',Unknown:'待复核',FormalizationError:'建模问题',sat:'可同时成立',unsat:'存在冲突',unknown:'求解未决',F:'充分',P:'部分',X:'有误',M:'缺失',CalculationError:'计算问题',SourceError:'来源问题',LogicalError:'推理问题',VerificationLimitation:'验证限制',Inconsistency:'不相容',Underdetermination:'欠定',Ambiguity:'歧义',None:'无'}
const label=s=>labels[s]||s,tag=t=>'<span class="tag '+(['Verified','sat','F'].includes(t)?'ok':['Refuted','Inconsistent','X','unsat'].includes(t)?'fail':['Ambiguous','Unsupported','Underdetermined','FormalizationError','P'].includes(t)?'warn':'')+'">'+esc(label(t))+'</span>'
const topics=['','业务驱动','竞争优势','收入预测','盈利能力','现金流','估值方法','估值参数','估值传导','目标价','价格与回报','评级','风险']
let token,key,db,d,g,rows,chosen=0,tab=0,focus,mode='pdf',pdf,epoch=0,paperNo=0
const api=async(path='',opt={})=>{let r=await fetch('/api/full'+path,{...opt,headers:{'X-FinLean':token}});if(!r.ok)throw Error((await r.json().catch(()=>({}))).message||'无法读取 '+r.status);return r}
function banner(s){$('state').hidden=!s;$('state').textContent=s}
const fail=e=>banner(e.message)
function save(name,text){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text]));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)}
function modal(s){$('content').innerHTML=s;$('dialog').showModal()}
function refs(ids){if(!Array.isArray(ids))return '';return [...new Set(ids||[])].filter(x=>d.input.blocks[x]).map(i=>'<button class="ref" data-id="'+Number(i)+'">#'+Number(i)+' · '+esc(d.input.blocks[i][0])+'</button>').join('')}
function bundles(n){
 let all=Object.entries(d.index.bundles).filter(([s])=>s===n||s.startsWith(n+'.'))
 return all.map(([s,v])=>fold((s.endsWith('violated')?'反向见证':s.endsWith('holds')?'正向见证':s.endsWith('different')?'第二组取值':'约束复查')+' · '+s+' · '+Object.keys(v.proofs).length+' 项',code(g.worlds[v.world])+Object.entries(v.proofs).map(([a,b])=>esc(a)+' · '+esc(b)+'<pre>'+esc(d.index.statements[b])+'</pre>').join(''))).join('')
}
function arithmetic(z){
 if(z.blocked)return p('无法复算 · '+z.blocked)
 function show(x){if(!x)return '—';let [n,v]=x.split('/');return (Number(n)/Number(v||1)).toLocaleString('en-US',{maximumSignificantDigits:10})}
 return '<div class="calc">'+[['公式值',z.left],['对照值',z.right],['差额',z.delta]].map(([a,x])=>'<div><small>'+a+'</small><b>'+esc(show(x))+'</b></div>').join('')+'</div><small>采用基础单位 · 百分数转为小数</small>'+p(z.value?'中心值关系成立':z.displayFit?'中心值有差异，在右侧显示精度内。':'中心值关系不成立，仍需检查舍入和口径。')+fold('精确有理数与表达式',code(z))
}
function directions(b){return d.properties.directions.filter(x=>b.dependencies.includes(x.id)).map(x=>'<div class="line">'+esc(x.driver)+' → '+esc(x.outcome)+tag(x.status)+'</div>').join('')+p('在初始入模前提内比较两个可行状态。只给出方向，没有新增经营情景。')}
function groups(){
 let groups=[],push=(name,items)=>groups.push({name,items})
 let overview=[{title:'本篇审计边界',meta:'独立复核',status:'范围',html:()=>p(d.scope?.summary||d.review.summary)+p(d.finalReview?.note||'')+p('计算只使用已绑定的原文数字与模型规则。屏幕中的可满足性和反例只覆盖已接纳的约束。目标价与评级没有经过独立推导的部分维持未证。')+fold('来源、规格与内核回执',code(d.freeze)+code(d.receipt)+code(d.sessions))+p('原件标识 '+d.input.source)+p('原文抽取 '+d.input.pages+' 页或工作表 · '+d.input.blocks.length+' 行')+(d.sections?p('长文已分 '+d.sections.length+' 段选取关键证据。未入选行不参与最终推导。'):'')+p('未复核的命题编号 '+(d.metrics.reviewMissing.join('、')||'无'))}]
 if(d.omissions)overview.push({title:'独立补充复核',meta:'保留首次评审',status:'补审',html:()=>p('首次评审缺失的字段单列，未回填实验分数。')+Object.entries(d.omissions).map(([n,x])=>'<h3>'+esc(n)+' '+tag(x[0])+'</h3>'+p(x[1])).join('')})
 if(d.periods){
    const z=d.periods
    overview.unshift({title:'数据中心收入的 29% 复合增速能否复算？',meta:'第 7 页 · 盲评后复核',status:'Ambiguous',ids:[601,599,600,596],html:()=>p('按 FY2026 末至 FY2028 末计算，183 到 249 跨两个年度，年化增速为 '+z.from26+'%。即使对收入和增速同时允许半个末位单位的舍入，两年口径仍无法得到 29%。')+p('若 FY2026 指第一年增长，基数为 FY2025 的 115。三年复合增速为 '+z.from25+'%，与 29% 相容。这里需要明确基期，无法据此否定估值或评级。')+fold('Lean 证明与原件指纹','<pre>'+esc(z.code)+'</pre>'+code(z.source))})
 }
 if(d.checks){
 const c=d.checks
 overview.push({title:'单位与前提复查',meta:'提交后复算',status:c.after,ids:c.changes.map(x=>x.block),html:()=>p('以本次重放作为全局求解结果。独立评分保留首次提交。原模型补回 '+c.additional.length+' 项输入约束，按原件修正 '+c.changes.length+' 个单位。')+fold('单位修正与风险',code(c.changes)+code(c.flags))+fold('补回输入与变化的判断',code(c.additional)+code(c.changed))+p(d.scope?.summary||'')+p('补回输入后若前提不相容，立即停止对结论的判断。')})
 }
 for(let [group,title] of [['premises','独立前提'],['all','纳入披露结果']]){
    g[group].forEach((r,i)=>{
      const ids=(r.core||[]).flatMap(x=>g.catalog[x].ids)
      overview.push({title:title+(r.core?' · 冲突 '+(i+1):''),meta:r.core?(r.minimal?'逐项删减已通过':'最小性未证'):'联合求解',status:r.status,ids,html:()=>p(group==='all'?'加入所有已绑定的披露值，检查是否存在同时满足它们的状态。':'剔除结论和计算结果，仅保留模型输入、显式假设及建模规则。')+(r.core?(r.adjudication?p('复核意见 · '+label(r.adjudication[1]))+p(r.adjudication[2])+p(r.adjudication[4])+refs(r.adjudication[3]):'')+(r.certificate?fold('Lean 已证此组约束不相容','<pre>'+esc(r.certificate.statement)+'</pre>'):'')+p('冲突涉及 '+r.core.length+' 条约束，可能影响的目标价或回报变量为 '+(r.priceOrReturn.join('、')||'未连通'))+p(r.interpretationFlags?.length?'口径待复核 · '+r.interpretationFlags.join('、'):'数学不相容仍需核对原文含义。')+p('最小性按集合包含关系判断。删除检查只针对该冲突集合。搜索有界，结果可能不穷尽。')+r.core.map(n=>'<h3>'+esc(n)+' · '+esc(g.catalog[n].desc)+'</h3>'+code(g.catalog[n].lean)+refs(g.catalog[n].ids)+p('移除后 '+label(r.removals[n][0]))+bundles(group+'.'+i+'.drop.'+n)).join(''):bundles(group))+fold('完整约束编号',code(group==='all'?g.disclosures:g.base))})
    })
 }
 overview.push(...d.review.topics.map(([i,t,why,ids])=>({title:topics[i]||i,status:t,meta:'主题 '+i,ids,html:()=>p(why)+code(d.findings.topics.find(r=>r[0]==i)?.[1]||'待评')})))
 push('全局结论',overview)
 push('核查发现',d.findings.findings.map(([i,s,ids,t,a,why,certain,checks])=>({title:s,status:t,meta:topics[i],ids,html:()=>p('以下是首次提交的候选核查结果，修正单位和输入后的判定见全局结论与命题页。')+p(why)+p('归因 · '+label(a))+p('这是审计会话的判断，需与右侧原文和独立复核相互印证。')+fold('引用的计算与依据',code(checks))})))
 const tests=[...d.ir.rules,...d.ir.tests],checkRows=[]
 for(let [n,z] of Object.entries(d.records)){
    if(n.startsWith('blocked'))continue
    let r=tests.find(x=>x.id===n),q=g.queries[n],j=z.review,ids=[...(r?.ids||q?.ids||[]),...(Array.isArray(j?.[5])?j[5]:[])]
    let names=r?.names||q?.names||[]
    names.forEach(x=>d.ir.vars[x]?.obs.forEach(v=>ids.push(v.block)))
    checkRows.push({title:(n.startsWith('leave_')?'单独移除后 · ':'')+(r?.title||q?.desc||n),status:z.status==='Unknown'&&q?.status?'模型 · '+label(q.status):z.status,meta:n,ids,html:()=> (r?code(r.a+' '+r.op+' '+r.b)+p(r.limit):'')+'<h3>原文忠实性</h3>'+tag(z.grade||'M')+(j?p('原规格复核 · '+j[4]):p('尚无独立语义确认'))+(z.basisChanged?p('重放改变了条件或结论。原语义意见不自动延用。'):'')+p('归因 · '+label(z.cause))+(z.variablesPending.length?p('输入待核对 · '+z.variablesPending.join(', ')):'')+(q?'<h3>原始前提下的求解</h3>'+tag(q.status)+(q.reviewPending?p('仅限当前约束。语义或完整性仍待核对，不能据此断言研报有误。'):'')+(q.scopeWarnings?.length?p('共同前提含待审规则 · '+q.scopeWarnings.join('、')):'')+p(q.reason||'')+code(q.goal)+(q.unique!=null?p(q.unique?'该变量在模型内唯一':'同一前提下存在不同取值'):'')+fold('约束范围与双向求解',code(q))+bundles(n):'')+(d.ar[n]?'<h3>披露中心值复算</h3>'+arithmetic(d.ar[n]):'')+(d.index.local[n]||[]).map(x=>'<pre>'+esc(x)+'\n'+esc(d.index.statements[x])+'</pre>').join('')+fold('关联变量',code(names.map(x=>d.ir.vars[x])))})
 }
 push('命题与 Lean',checkRows)
 if(d.properties?.properties?.length)push('充要条件',d.properties.properties.map(b=>{
 let q=g.queries[b.subject]
 return {title:q?.desc||b.subject,meta:b.subject,ids:q?.ids||[],status:b.historical?'初稿口径':'Lean',html:()=> (b.historical?p('单位已更正，本证明仅适用于初始数据。'):'')+p('在下列模型等式及分母条件下，披露值处于原文精度范围，当且仅当右侧展开式落在同一区间。模型等式仍需原文支持。')+'<pre>'+esc(b.statement)+'</pre>'+fold('依赖的规则',code(b.dependencies.map(n=>g.catalog[n])))+fold('双状态方向检查 · 求解器',directions(b))}
 }))
 push('金融变量',Object.entries(d.ir.vars).map(([n,r])=>({title:r.metric+' · '+r.period,meta:n,status:r.unit,ids:r.obs.flatMap(v=>[v.block,...v.support]),html:()=>p('口径复核 · '+(d.review.variables.find(x=>x[0]==n)?.[2]||'未审'))+code(d.properties?.registry[n]||r.identity)+p('模型角色 · '+r.role)+code(r.obs)+fold('进入的公式',code(tests.filter(t=>t.names.includes(n))))})))
 push('论证依赖',d.ir.claims.map(r=>({title:r.text,meta:topics[r.area]+' · '+r.id,status:r.kind,ids:r.ids,html:()=>p(r.limit)+code(d.review.claims.find(v=>v[0]==r.id)||'未审')+'<h3>上游依据</h3>'+r.parents.map(j=>p('#'+j+' '+(d.ir.claims.find(v=>v.id==j)?.text||'未能绑定'))).join('')})))
 push('缺口与拦截',[...d.ir.gaps.map(r=>({title:r[1],status:'Unsupported',meta:topics[r[0]],ids:r[2],html:()=>p('原文解读中的缺口，需要结合证据复核。')})),...d.ir.errors.map(([type,n,reason,x])=>({title:n+' · '+reason,meta:type,status:'FormalizationError',html:()=>p('此记录被排除在已接纳模型之外，不能据此认定原文有误。')+code(x)}))])
 if(d.links.length)push('旧稿映射',d.links.map(r=>({title:r.claim,meta:'#'+r.id,status:r.candidates.length?'共用引文':'未连接',ids:r.ids,html:()=>p('仅逐行对照证据重合，不表示数学蕴含。')+code(r)})))
 if(d.input.imageOnly?.length)overview.push({title:'没有可提取文字的页面',meta:'抽取范围',status:'Unknown',html:()=>p(d.input.imageOnly.join('、'))})
 const w=d.input.workbook
 if(w)push('工作簿',Object.entries(w.edges).map(([a,edges])=>{let issue=w.issues.find(x=>x[0]===a);return {title:a,meta:'单元格',status:issue?.[1]||'缓存一致',ids:[d.input.blocks.findIndex(x=>x[2].startsWith(a+' '))],html:()=>p('依赖树只读解析，按公式缓存核对。')+code(issue||'一致')+code(edges)}}))
 if(d.basis)groups.splice(1,0,{name:'口径与根因',items:basisTab(d,{p,fold,code,esc,tag,refs})})
 return groups
}
function showTabs(){
 const latest=rows[tab].name==='口径与根因'
 if(latest){
   const v=d.basis,c=v.counts,x=v.regression
   $('overview').innerHTML=[['本轮独立前提',c.premises],['新模型与披露值',c.joint],['已绑定变量',c.vars],['规则 / 检验',c.rules+' / '+c.tests],['条件未满足',c.conditional],['旧冲突 / 已排除',x?x.rows.length+' / '+x.rows.filter(t=>t.status==='excluded').length:'—'],['Lean 算术项',c.proved]].map(([a,b])=>'<div>'+esc(a)+'<b class="'+(b==='sat'?'good':b==='unsat'?'bad':'')+'">'+esc(label(b))+'</b></div>').join('')
 }else if($('overview').dataset.first)$('overview').innerHTML=$('overview').dataset.first
 $('overview').title=latest?'本轮新模型与历史回归分开计数':'初次验收数据，最新判断请查看口径与根因'

 $('tabs').innerHTML=rows.map((x,i)=>'<button data-tab="'+i+'" class="'+(i===tab?'selected':'')+'">'+esc(x.name)+' '+x.items.length+'</button>').join('')
 showList()
}
function showList(){
 let q=$('query').value.trim().toLowerCase(),items=rows[tab].items.map((r,i)=>({...r,i})).filter(r=>(r.title+' '+r.meta+' '+label(r.status)).toLowerCase().includes(q))
 if(!items.some(v=>v.i===chosen))chosen=items[0]?.i
 $('rows').innerHTML=items.map(r=>'<button data-row="'+r.i+'" class="'+(r.i===chosen?'selected':'')+'"><span class="line"><small>'+esc(r.meta)+'</small>'+tag(r.status)+'</span><span class="title">'+esc(r.title)+'</span></button>').join('')
 $('number').textContent=items.length
 const r=rows[tab].items[chosen]
 $('detail').innerHTML=r?'<div class="line"><small>'+esc(r.meta)+'</small>'+tag(r.status)+'</div><h2>'+esc(r.title)+'</h2>'+refs(r.ids)+r.html():'<p>没有符合条件的记录</p>'
 $('detail').scrollTop=0
 evidence(r?.ids?.[0]??0).catch(fail)
}
async function evidence(i){
 let seq=++paperNo,b=d.input.blocks[i]
 if(!b)return
 focus=i;document.querySelectorAll('.ref').forEach(x=>x.classList.toggle('active',Number(x.dataset.id)===i))
 $('evidence').scrollTop=0
 $('controls').innerHTML='<small>'+esc(b[0])+' · #'+i+'</small>'+(d.format==='.pdf'?'<button id="switch">'+(mode==='pdf'?'文字':'PDF')+'</button>':'')
 if($('switch'))$('switch').onclick=()=>{mode=mode==='pdf'?'text':'pdf';evidence(focus).catch(fail)}
 const text='<p class="hit">'+esc(b[2])+'</p>'
 if(d.format!=='.pdf'||mode==='text'){
   $('paper').innerHTML=d.input.blocks.slice(Math.max(0,i-3),i+6).map((v,j)=>'<p class="'+(v===b?'hit':'')+'"><small>#'+(Math.max(0,i-3)+j)+'</small><br>'+esc(v[2])+'</p>').join('');return
 }
 $('paper').innerHTML=text
 if(!pdf)pdf=(async()=>{let lib=await import('./assets/pdf.min.mjs');lib.GlobalWorkerOptions.workerSrc=new URL('./assets/pdf.worker.min.mjs',location.href).href;return lib.getDocument({data:new Uint8Array(await (await api('/'+key+'/source.pdf')).arrayBuffer()),isEvalSupported:false,useSystemFonts:true}).promise})()
 let page=await (await pdf).getPage(b[0]),canvas=document.createElement('canvas'),ctx=canvas.getContext('2d'),vp=page.getViewport({scale:1.8})
 canvas.width=vp.width;canvas.height=vp.height
 await page.render({canvasContext:ctx,viewport:vp}).promise
 if(seq!==paperNo)return
 ctx.fillStyle='rgba(255,194,15,.43)';let [x,y,x2,y2]=b[1]
 ctx.fillRect(x*1.8,y*1.8,(x2-x)*1.8,(y2-y)*1.8)
 $('paper').appendChild(canvas)
}
async function load(id){
 let seq=++epoch
 let item=db.cases.find(x=>x.id===id)||db.cases.find(x=>x.id===id+'2')||db.cases[0]
 if(!item){$('detail').innerHTML=p('导入原始英文研报或工作簿，开始审计。');return}
 key=item.id;$('cases').value=key
 let data=await (await api('/'+key+'/report.json')).json()
 if(seq!==epoch)return
 d=data;g=d.solver;pdf=null;tab=chosen=0;$('query').value='';rows=groups();if(d.basis&&new URLSearchParams(location.search).has('basis'))tab=1
 let m=d.metrics
 $('overview').innerHTML=[['独立前提',g.premises[0].status],['加入披露结果',g.all[0].status],['模型变量',m.variables],['规则 / 待验证性质',m.rules+' / '+m.tests],['Lean 算术 / 条件 / 冲突',d.receipt.count+' / '+m.bridges+' / '+m.contradictions],['完整主题',m.complete+' / 12'],['建模拦截',m.errors]].map(([a,b])=>'<div>'+esc(a)+'<b class="'+(b==='sat'?'good':b==='unsat'?'bad':'')+'">'+esc(label(b))+'</b></div>').join('')
 $('overview').dataset.first=$('overview').innerHTML
 $('list').scrollTop=0;showTabs()
}

async function init(){
 token=(await (await fetch('/api/status')).json()).token
 db=await (await api()).json()
 $('cases').innerHTML=db.cases.map(x=>'<option value="'+esc(x.id)+'">'+esc((x.id==='zacks'?'[首轮] ':'')+x.name)+'</option>').join('')
 $('bench').disabled=!db.experiment;$('download').disabled=!db.cases.length
 await load(location.hash.slice(1))
 let job=db.jobs.find(j=>j.status==='running');if(job)wait(job.id)
}
async function wait(id){
 let data=await (await api()).json(),j=data.jobs.find(x=>x.id===id)
 if(!j||j.status==='error')return banner(j?.message||'任务不存在')
 if(j.status==='done'){banner('审计已完成，可下载完整记录。');location.hash=id;return init()}
 let stage=await api('/'+id+'/progress.json').then(r=>r.json()).catch(()=>({}))
 banner('正在审计 · '+({intake:'提取原文',read:'分段阅读',design:'自主建模',compute:'检查联合约束与 Lean 命题',review:'独立语义复核',seal:'汇总证据',basis:'复核口径、精度与根因'}[stage.stage]||'等待 Claude Code')+' · 关闭本页后任务会在本机继续')
 setTimeout(()=>wait(id).catch(fail),6000)
}
$('query').oninput=()=>{chosen=0;showList()}
$('tabs').onclick=e=>{if(e.target.dataset.tab==null)return;tab=+e.target.dataset.tab;chosen=0;$('list').scrollTop=0;$('query').value='';showTabs()}
$('rows').onclick=e=>{let b=e.target.closest('button');if(!b)return;chosen=+b.dataset.row;showList()}
$('detail').onclick=e=>{if(e.target.dataset.id!=null)evidence(+e.target.dataset.id).catch(fail)}
$('cases').onchange=e=>location.hash=e.target.value
window.onhashchange=()=>load(location.hash.slice(1)).catch(fail)
$('close').onclick=()=>$('dialog').close()
$('download').onclick=()=>{modal('<h2>下载审计记录</h2>'+p('JSON 包含原始文本、引用、变量、约束、每组见证、独立评审和回执。请按原件的使用范围保管。')+'<button id="json">完整 JSON</button> <button id="lean">Lean 文件</button> <button id="log">内核日志</button> <button id="prior">原始提交</button>'+ (d.properties?.sha?' <button id="br">充要条件</button>':''));$('prior').onclick=async()=>save('Original.json',await(await api('/'+key+'/original.json')).text());if(d.bounds?.receipt?.sha){const el=document.createElement('button');el.textContent='冲突证明';el.onclick=async()=>save('Bounds.lean',await(await api('/'+key+'/Bounds.lean')).text());$('content').append(el)};if($('br'))$('br').onclick=async()=>save('Bridges.lean',await(await api('/'+key+'/Bridges.lean')).text());$('json').onclick=()=>save(key+'.json',json(d));for(let k of ['lean','log'])$(k).onclick=async()=>save(key+'.'+k,await (await api('/'+key+'/Audit.'+k)).text())}
$('direct').onclick=()=>{location.href='native.html'}
$('upload').onclick=()=>{
 modal('<h2>旧版 DSL · 导入英文 NVIDIA 公司材料</h2>'+p('支持 PDF、HTML 和 XLSX，文件上限 24 MB。请只选择有权使用的真实研报或模型。工作簿只读解析，不执行宏。')+p('原件及结果保存在本机。文本和数值会发送给 Claude Code 当前配置的模型，生成的 Lean 算式会发送到已配置的内网服务器。相同原件优先打开已有审计。')+'<input id="file" type="file" accept=".pdf,.html,.xlsx"> <button id="start" class="primary">开始审计</button>')
 $('start').onclick=async()=>{let f=$('file').files[0];if(!f)return
 try{
   $('start').disabled=true
   let s=f.name.split('.').pop().toLowerCase()
   if(!['pdf','xlsx','html'].includes(s)||f.size>24*1024**2)throw Error('格式不支持或文件过大')
   let r=await (await api('/dsl-upload/'+s,{method:'POST',body:f})).json();$('dialog').close()
   if(r.cached){location.hash=r.id;banner('已按原件指纹打开现有结果。');await init()}else await wait(r.id)
 }catch(e){$('dialog').close();fail(e)}
 }
}
$('bench').onclick=async()=>{
 let o=await (await api('/results')).json()
 const cell=r=>r?.[1]?r.join('/'):'—'
 const table=rows=>'<table><thead><tr>'+['组别','完整主题','忠实','性质召回','直接计算','判断准确','归因准确','缺陷精度','缺陷召回','耗时 s'].map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr><td>'+esc(r.arm)+'</td>'+['topics','faith','discovery','direct','accuracy','cause','precision','recall'].map(x=>'<td>'+esc(cell(r[x]))+'</td>').join('')+'<td>'+Math.round(r.seconds)+'</td></tr>').join('')+'</tbody></table>'
 modal('<h2>三份新报告 · 配对实验</h2>'+p('A 自主编程　B 结构建模与复算　C 加全局求解　D 再加 Lean')+table(o.total)+p('分子 / 分母 · 无适用项显示 —。采用模型会话独立复核，样本少，不能推断普遍优势。')+Object.entries(o.cases).map(([k,x])=>fold(k,table(x.rows)+code(x))).join('')+'<button id="saveComparison">下载评测数据</button>');$('saveComparison').onclick=()=>save('comparison.json',json(o))
}
init().catch(fail)

