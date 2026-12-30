import {catalog,reuse} from './reuse.js'
const $=id=>document.getElementById(id),e=x=>String(x??'').replace(/[&<>"']/g,a=>'&#'+a.charCodeAt(0)+';')
const prose=x=>'<p class="reading">'+e(x)+'</p>',hint=x=>'<p class="hint">'+e(x)+'</p>',code=x=>'<pre>'+e(x).replace(/(^|\n)( *--[^\n]*)/g,'$1<i>$2</i>')+'</pre>',json=x=>JSON.stringify(x,null,2)
const status={checked:'内核通过',failed:'验证失败',partial:'部分完成',instance:'实例证明',compiled:'仅编译',proved:'已证明',refuted:'已证否定',unproved:'未匹配'}
const badge=x=>'<span class="tag '+(['checked','proved'].includes(x)?'ok':['failed','refuted'].includes(x)?'fail':'warn')+'">'+e(status[x]||x)+'</span>'
let token,db,d,key,pdf,view=0,current=0,tabs=[],epoch=0,revision=0,timer,showText=false,selected
const api=async(s='',opts={})=>{const r=await fetch('/api/native'+s,{...opts,headers:{'X-FinLean':token,...opts.headers}});if(!r.ok)throw Error((await r.json().catch(()=>({}))).message||'读取失败 '+r.status);return r}
function banner(s){$('state').hidden=!s;$('state').textContent=s}
function modal(s){$('content').innerHTML=s;$('dialog').showModal()}
function error(x){banner(x.message||String(x))}
function save(file,body){let a=document.createElement('a');a.download=file;a.href=URL.createObjectURL(new Blob([body]));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2500)}
function chips(ids){return ids.map(i=>'<button class="ref" data-id="'+Number(i)+'">#'+Number(i)+' · '+e(d.input.blocks[i][0])+'</button>').join('')}
function facts(){
 const s=d.summary,lines=d.code.split('\n'),decls=[],source=new Map(d.links)
 let ids=[]
 lines.forEach((line,i)=>{
    if(source.has(i+1))ids=source.get(i+1)
    const match=line.match(/^\s*(?:(?:noncomputable|private|protected|partial|unsafe)\s+)*(def|theorem|lemma|abbrev|structure|inductive|example|opaque)\s+([^\s(:]+)/u)
    if(match)decls.push({kind:match[1],name:match[2],i,ids})
 })
 for(const [idx,c] of decls.entries()){
    const stop=decls[idx+1]?.i??lines.length
    const excerpt=lines.slice(c.i,stop)
    while(excerpt.length>1&&(!excerpt.at(-1).trim()||excerpt.at(-1).trimStart().startsWith('--')))excerpt.pop()
    c.text=excerpt.join('\n').split('\n-- @source')[0].trim()
 }
 const snippet=n=>decls.find(x=>x.name===n)||decls.find(x=>n.endsWith('.'+x.name))
 const goals=s.goals.map(n=>{
    const z=snippet(n)
    const proofs=d.receipt.result.declarations.filter(a=>s.theorems.includes(a.name)&&(a.proves.includes(n)||a.disproves.includes(n)||s.instances?.[n]?.includes(a.name)))
    let state=s.proved.includes(n)?'proved':s.refuted.includes(n)?'refuted':s.instances?.[n]?.length?'instance':'unproved'
    return {title:n.split('.').pop(),meta:z?'L'+(z.i+1):'Prop',state,ids:z?.ids||[],text:z?.text,html:()=>(state==='instance'?hint('只证明了特定输入或附加条件下的结论，没有证明整个参数化定义。'):'')+'<h3>冻结定义</h3>'+code(z?.text||n)+'<h3>Lean 证明</h3>'+(proofs.length?proofs.map(a=>code(snippet(a.name)?.text||a.name)+hint('公理依赖 · '+(a.axioms.join('、')||'无'))).join(''):prose('没有找到直接证明或否定这一声明的定理。含参数的辅助定义可能只用于其他命题。'))+hint('内核只检查给定定义下的数学命题。引文取声明前最近的来源标注，供回查使用。')}
 }).sort((a,b)=>parseInt(a.meta.slice(1))-parseInt(b.meta.slice(1)))
 const all=[{title:'完整 Lean 源码',meta:d.selected,state:d.status,html:()=>code(d.code)},...decls.map(z=>({title:z.name,meta:'L'+(z.i+1)+' · '+z.kind,text:z.text,ids:z.ids,html:()=>code(z.text)}))]
 const attempts=Object.entries(d.attempts).map(([n,x])=>({title:n+'.lean',meta:'UID '+x.uid,state:x.compiled?'compiled':'failed',html:()=>prose(x.diagnostics.join('\n')||'本版无编译诊断。')+hint('SHA-256 · '+x.sha)+code(x.code)}))
 const review=[{title:'原文忠实性与遗漏',meta:'独立 Claude Code 会话',html:()=>hint('以下是独立复核意见，需结合原文判断。')+prose(d.review)}]
 const evidence=d.links.map(([line,refs])=>({title:'源码第 '+line+' 行',meta:refs.map(i=>'#'+i).join(' '),ids:refs,html:()=>code(lines.slice(line-1,line+7).join('\n'))+refs.map(i=>prose(d.input.blocks[i][2])).join('')}))
 const receipt=[{title:'编译与公理依赖',meta:d.receipt.toolchain,state:d.status,html:()=>hint('未证项不会按通过处理。附加公理或占位证明会使整次验收失败。')+code(json(d.receipt))},{title:'原件与规格指纹',meta:d.source.slice(0,14),html:()=>code(json({source:d.source,spec:d.freeze,missing:d.missing,sectionSelection:d.sectionSelection}))},{title:'独立会话',meta:'Claude Code',html:()=>code(json(d.sessions))}]
 tabs=[['命题',goals],['源码',all],['原文复核',review],['证据',evidence],['编译记录',attempts],['回执',receipt]]
 if(!goals.length)tabs.shift()
 if(d.library)tabs.splice(2,0,['共享依赖',reuse(d.library,{prose,code,hint,snippet})])
}
function draw(){
 $('tabs').innerHTML=tabs.map(([n,rs],i)=>'<button class="'+(view===i?'selected':'')+'" data-tab="'+i+'">'+n+' '+rs.length+'</button>').join('')
 const items=tabs[view][1],q=$('query').value.trim().toLowerCase()
 const list=items.map((r,i)=>({...r,i})).filter(r=>[r.title,r.text,r.meta,r.ids?.join(' ')].join(' ').toLowerCase().includes(q))
 if(!list.some(x=>x.i===current))current=list[0]?.i
 $('number').textContent=list.length
 $('rows').innerHTML=list.map(x=>'<button data-item="'+x.i+'" class="'+(current===x.i?'selected':'')+'"><span class="line"><small>'+e(x.meta)+'</small>'+(x.state?badge(x.state):'')+'</span><span class="title">'+e(x.title)+'</span></button>').join('')||'<p class="gap">暂无记录</p>'
 const x=items[current];$('detail').innerHTML=x?'<div class="line"><small>'+e(x.meta)+'</small>'+(x.state?badge(x.state):'')+'</div><h2>'+e(x.title)+'</h2>'+chips(x.ids||[])+x.html():hint('没有匹配的记录。')
 $('detail').scrollTop=0
 point(x?.ids?.[0]??null).catch(error)
}
async function point(i){
 const seq=++revision;selected=i
 const b=d.input.blocks[i??0];if(!b)return
 $('evidence').scrollTop=0
 document.querySelectorAll('.ref').forEach(el=>el.classList.toggle('active',Number(el.dataset.id)===i))
 $('controls').innerHTML='<small>'+e(i==null?'浏览原件':b[0]+' · #'+i)+'</small>'+(d.format==='.pdf'?'<button id="toggle">'+(showText?'PDF':'文字')+'</button>':'')
 if($('toggle'))$('toggle').onclick=()=>{showText=!showText;point(selected).catch(error)}
 $('paper').innerHTML=i==null?hint('此处没有直接行号标注。可在证据页选择其他片段。'):'<p class="hit">'+e(b[2])+'</p>'
 if(d.format!=='.pdf'||showText){
    const first=Math.max(0,(i??0)-3)
    $('paper').innerHTML+=d.input.blocks.slice(first,first+11).map((t,j)=>first+j===i?'':'<p><small>#'+(first+j)+' · '+e(t[0])+'</small><br>'+e(t[2])+'</p>').join('')
    return
 }
 if(!pdf)pdf=(async()=>{const lib=await import('./assets/pdf.min.mjs');lib.GlobalWorkerOptions.workerSrc=new URL('./assets/pdf.worker.min.mjs',location.href).href;return lib.getDocument({data:new Uint8Array(await (await api('/'+key+'/source.pdf')).arrayBuffer()),isEvalSupported:false,useSystemFonts:true}).promise})()
 const page=await(await pdf).getPage(b[0]),canvas=document.createElement('canvas'),ctx=canvas.getContext('2d'),vp=page.getViewport({scale:2})
 canvas.width=vp.width;canvas.height=vp.height
 await page.render({canvasContext:ctx,viewport:vp}).promise
 if(seq!==revision)return
 if(i!=null){let [a,y,c,f]=b[1];ctx.fillStyle='rgba(255,196,14,.44)';ctx.fillRect(2*a,2*y,2*(c-a),2*(f-y))}
 $('paper').appendChild(canvas)
}
async function load(id){
 const run=++epoch,item=db.items.find(x=>x.id===id)||db.items[0]
 if(!item){$('detail').innerHTML='<h2>导入一份英文 NVIDIA 研报</h2>'+prose('可选择 PDF、HTML 或 Excel 模型。Claude Code 将直接生成 Lean 定义和证明。');return}
 key=item.id;$('cases').value=key
 const record=await(await api('/'+key+'/native.json')).json()
 if(run!==epoch)return
 d=record;pdf=null;view=0;current=0;$('query').value='';$('list').scrollTop=0
 const s=d.summary
 $('overview').innerHTML=[['原生 Lean',status[d.status]],['核验定理',s.theorems.length],['命题成立',s.proved.length],['命题否定',s.refuted.length],['实例证明',Object.keys(s.instances||{}).length],['未匹配声明',s.unproved.length-Object.keys(s.instances||{}).length],['证据标注',d.links.length],['共享声明',d.library?d.library.symbols.length:'—']].map(([a,b])=>'<div>'+a+'<b>'+e(b)+'</b></div>').join('')
 facts();draw()
}
async function init(){
 token=(await (await fetch('/api/status')).json()).token
 db=await(await api()).json()
 $('cases').innerHTML=db.items.map(x=>'<option value="'+e(x.id)+'">'+e((x.manual?'自带源码 · ':'')+x.title+' · '+(x.version?'库 '+x.version.slice(0,7):'独立')+' · '+x.source.slice(0,7))+'</option>').join('')
 $('catalog').disabled=!db.version; $('save').disabled=!db.items.length
 await load(location.hash.slice(1))
 let running=db.jobs.find(x=>x.status==='running')
 if(running)watch(running.id)
}
async function watch(id){
 clearTimeout(timer)
 let j=(await(await api()).json()).jobs.find(x=>x.id===id)
 if(!j||j.status==='error'){banner(j?.message||'未取得结果');return}
 if(j.status==='done'){location.hash=id;banner('处理结束。请查看内核与语义复核结果。');return init()}
 const stage=await api('/'+id+'/progress.json').then(x=>x.json()).catch(()=>({}))
 banner('处理中 · '+({intake:'读取原件',design:'编写 Lean 规格',lookup:'检索共享金融库',compile:'编译',prove:'编写证明',repair:'依据诊断修复',review:'独立复核'}[stage.stage]||'启动 Claude Code'))
 timer=setTimeout(()=>watch(id).catch(error),4500)
}
$('cases').onchange=x=>location.hash=x.target.value
window.onhashchange=()=>load(location.hash.slice(1)).catch(error)
$('query').oninput=()=>{current=0;draw()}
$('tabs').onclick=x=>{if(x.target.dataset.tab==null)return;view=+x.target.dataset.tab;current=0;$('list').scrollTop=0;$('query').value='';draw()}
$('rows').onclick=x=>{const t=x.target.closest('button');if(!t)return;current=+t.dataset.item;draw()}
$('detail').onclick=x=>{if(x.target.dataset.id!=null)point(+x.target.dataset.id).catch(error)}
$('save').onclick=()=>{modal('<h2>导出本轮结果</h2>'+prose('完整记录含原文、各版代码、诊断与语义复核。请按原件使用范围保管。')+'<button id="lean">Lean 源码</button><button id="log">内核回执</button><button id="record">完整记录</button>');$('lean').onclick=()=>save('Audit.lean',d.code);$('log').onclick=()=>save('Audit.log',json(d.receipt));$('record').onclick=()=>save('Native.json',json(d))}
$('upload').onclick=()=>{
 modal('<h2>直接生成 Lean</h2>'+prose('选择真实英文 NVIDIA 公司研报或模型。原件留在本机，文本与数字会提交给 Claude Code 默认模型。生成的 Lean 代码将在隔离的内网环境编译。')+hint('支持有文字层的 PDF、HTML 和 XLSX，最大 24 MB。相同文件可打开已有原生结果。')+'<p><label><input id="share" type="checkbox" '+(db.version?'checked':'disabled')+'> 允许 Claude Code 自主检索和使用共享金融库</label></p><input id="file" type="file"  accept=".pdf,.html,.xlsx"> <button id="start" class="primary">开始审计</button>')
 $('start').onclick=async()=>{let f=$('file').files[0];if(!f)return
 try{
    const ext=f.name.split('.').pop().toLowerCase()
    if(!['pdf','html','xlsx'].includes(ext)||f.size>24*1024**2)throw Error('文件格式不支持或文件过大')
    $('start').disabled=true
    const j=await(await api('/upload/'+ext,{method:'POST',body:f,headers:{'X-FinLean-Mode':$('share').checked?'library':'stdlib'}})).json()
    $('dialog').close()
    if(j.cached){location.hash=j.id;banner('已打开同一原件的原生 Lean 结果。');await init()}else await watch(j.id)
 }catch(x){$('dialog').close();error(x)}}
}
$('catalog').onclick=async()=>{try{catalog(await(await api('/library')).json(),{modal,e,code})}catch(x){error(x)}}
$('close').onclick=()=>$('dialog').close()
init().then(()=>{if(location.search.includes('upload=1'))$('upload').click()}).catch(error)
