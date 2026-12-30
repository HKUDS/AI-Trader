import {$,I,button as B,icon,e,unit,val,roles,num,chip,label,leanColor,notice,dialog,download,copy,safeRead,save,getJSON} from './common.js'
import {drafts,persist,remove} from './local.js'
import * as lib from './assets/pdf.min.mjs'
lib.GlobalWorkerOptions.workerSrc=new URL('./assets/pdf.worker.min.mjs',import.meta.url).href
let localPDF=null,files=[],original=null,pdf,name='',hash='',blocks=[],page=1,scale=1,tab='setup',result=null,job=null,timer,busy=false,scope='',refs=[],generation=0,currentId=null,info={},selectedClaim=0
const builtin=await getJSON('data/index.json')
const from=new URLSearchParams(location.search).get('from')
const href=builtin.cases.find(x=>x.key===from)?'/#r='+from:'/'
$('return').href=href
document.documentElement.dataset.theme=safeRead('night',false)?'dark':'light'
function renderHead(){
 $('studioNav').innerHTML=icon('theme',document.documentElement.dataset.theme==='dark'?'Sun':'Moon','切换配色')+B('pick',I('FileUp',15)+' 选择文件','打开 PDF','flat')+'<a class="flat" style="color:inherit;display:inline-flex;align-items:center" href="'+href+'">返回工作台</a>'
 $('fileTools').innerHTML=pdf?'<strong>'+e(name)+'</strong><div class="line">'+icon('prev','ChevronLeft','上一页')+'<input aria-label="页面" id="pg" type="number" min="1" max="'+pdf.numPages+'" value="'+page+'"><small>/ '+pdf.numPages+'</small>'+icon('next','ChevronRight','下一页')+icon('minus','Minus','缩小')+icon('plus','Plus','放大')+'</div>':'<strong>原始材料</strong>'
}
function title(){
 const tabs=[['setup','设置'],['graph','论证图'],['claims','陈述'],['lean','Lean'],['limits','缺口']]
 $('studyHead').innerHTML=tabs.filter(a=>a[0]==='setup'||result).map(([k,v])=>B('tab:'+k,v+(k==='claims'?' '+result.rows.length:k==='lean'?' '+Object.keys(result.tests).length:''),'',k===tab?'active':'')).join('')
}
function start(){
 renderHead();title();savedFiles()
 $('preview').innerHTML='<div class="dropzone">'+chip('FileUp','orange',24)+'<h2>拖入英文 NVIDIA 研报</h2><small>选择本机 PDF，或从工作台中选一份现有研报。文件在浏览器本地解析。</small>'+B('pick','选择 PDF','','strong')+'</div>'
 $('studyBody').innerHTML='<h2>从原文建立 Lean 命题</h2><p>先选择报告和页码，再由 Claude Code 默认模型生成带引用的工作草稿。</p>'+[
 ['ScanText','定位证据','按所选页提取文字与原始位置'],['GitFork','拆解论证','区分事实、经营假设、预测、结论与风险'],['ShieldCheck','核验数值关系','绑定原始数字，交给 Lean 检查可执行命题']
 ].map(([ic,t,l])=>'<div class="stage">'+chip(ic,'stone')+'<div><b>'+t+'</b><small>'+l+'</small></div></div>').join('')+'<h3>从研报库开始</h3>'+builtin.cases.map(c=>B('builtin:'+c.key,chip('FileText','stone')+'<div><b>'+e(c.name)+'</b><small>'+c.date+' · '+c.pages+' 页</small></div>'+I('ChevronRight'),'','modalOption')).join('')
}
async function savedFiles(){
 try{
 const saved=await drafts()
 if(!$('preview').querySelector('.dropzone'))return
 files=saved.sort((a,b)=>b.time-a.time)
 if(files.length)$('studyBody').insertAdjacentHTML('afterbegin','<h2>本机草稿</h2>'+files.map((f,i)=>'<div class="savedItem">'+B('recall:'+i,chip('NotebookPen','stone')+'<div><b>'+e(f.name)+'</b><small>第 '+e(f.scope)+' 页 · '+f.result.rows.length+' 条陈述 · '+new Date(f.time).toLocaleDateString()+'</small></div>','','modalOption')+icon('trash:'+i,'Trash2','删除本机草稿')+'</div>').join('')+'<br>')
 }catch{notice('本机存储不可用，仍可导出 JSON')}
}
function graph(){
 const r=result.rows.find(x=>x.id===selectedClaim)||result.rows.find(x=>x.parents.length)||result.rows[0]
 if(!r)return '<p>没有可展示的陈述。</p>'
 const parents=result.rows.filter(x=>r.parents.includes(x.id)),children=result.rows.filter(x=>x.parents.includes(r.id))
 function lane(t,xs){return '<div class="lane"><small>'+t+' · '+xs.length+'</small>'+xs.map(x=>B('center:'+x.id,'<span>#'+x.id+' · '+e(roles[x.role]||x.role)+'</span>'+e(x.claim),'','point')).join('')+(!xs.length?'<small>没有登记</small>':'')+'</div>'}
 return '<select aria-label="选择陈述" id="selClaim">'+result.rows.map(x=>'<option '+(x.id===r.id?'selected':'')+' value="'+x.id+'">#'+x.id+'　'+e(x.claim.slice(0,44))+'</option>').join('')+'</select><div class="draftGraph">'+lane('上游证据',parents)+I('ArrowRight',15)+'<div class="lane"><small>当前陈述</small><div class="point center"><span>#'+r.id+' · '+e(roles[r.role]||r.role)+'</span>'+e(r.claim)+'</div></div>'+I('ArrowRight',15)+lane('下游陈述',children)+'</div><h3>引用原文</h3><div class="draftFooter">'+blockBtns(r.cites)+'</div><p>箭头为 Claude Code 提取的支持关系，未自动证明逻辑蕴含。</p>'
}
function config(){
 return '<h2>选择拆解范围</h2><div class="fileInfo">'+chip('FileText','red')+'<div><b>'+e(name)+'</b><small>'+pdf.numPages+' 页 · '+hash.slice(0,12)+'</small></div>'+B('replace','更换','','inline')+'</div><h3>页码范围</h3><input id="scope" value="'+e(scope)+'" placeholder="例如 1-3, 7"><div class="line">'+B('range:page','当前页','','mini')+B('range:all','全部页面','','mini')+'</div><p class="note">'+(original?'原件指纹匹配，使用已有的原文坐标。':'')+'以 PDF 物理页为准，图形与扫描页可能无法提取。长报告建议按章节分批处理。</p><div class="blurb">'+I('Info',16)+'<span>点击下方按钮后，所选页的提取文本会发送给 Claude Code 当前配置的模型。通过输入检查的数值定义会交给已配置的内网 Lean 端。原 PDF 保留在本机。</span></div><div class="studyBtns">'+B('analyze',I('Play',16)+(result?'重新拆解':'开始拆解与核验'),'','strong')+B('extract','预览待发送文本','','flat')+'</div><p>生成结果属于探索性草稿，没有独立语义复评，不改写已封存的正式报告。离开页面前请导出需要的草稿。</p>'
}
function controls(){
 return '<div class="studyBtns">'+B('persist',I('Save',15)+' 保存到本机','','flat')+B('download',I('Download',15)+' 导出草稿 JSON','','flat')+(Object.keys(result.tests).length?B('code',I('CodeXml',15)+' 下载 Lean','','flat'):'')+'</div>'
}
function blockBtns(ns){
 return [...new Set(ns)].map(n=>B('locate:'+n,'P.'+blocks[n][0]+' · #'+n,'原文定位','mini')).join('')
}
function body(){
 title();let html=''
 if(busy){
    html='<div class="stage"><span class="dotSpin"></span><div><b>'+(job?.stage==='lean'?'正在调用 Lean 内核':'正在准备或拆解原文')+'</b><small>'+e(scope)+' 页 · 有效文本块 '+blocks.length+'</small></div></div><p>生成过程可能需要几分钟。请保持页面打开。若中途离开，用同一浏览器重新打开同一文件可以继续读取最近一次任务。</p>'
    if(job?.doc)html+=job.doc.rows.map(r=>'<p>'+e(r.claim)+'</p>').join('')
 }else if(!result||tab==='setup')html=config()
 else{
  html='<div class="line">'+label('独立草稿','amber')+label(result.model||'Claude Code')+label('页码 '+activeScope())+'</div>'+controls()
  if(tab==='graph')html+=graph()
  else if(tab==='claims'){
    html+='<p>点击编号跳转到支持它的上游陈述，点击页码回到原文。</p>'+result.rows.map(r=>'<article id="r'+r.id+'" class="draftRow"><div class="nodeHead"><code>#'+r.id+'</code>'+label(roles[r.role]||r.role,'violet')+(r.parents.length?I('ArrowLeft',14)+r.parents.map(i=>B('jump:'+i,'#'+i,'','mini')).join(''):'')+'</div><p>'+e(r.claim)+'</p><div class="draftFooter">'+blockBtns(r.cites)+'</div></article>').join('')
    if(!result.rows.length)html+='<p>没有足够的可定位陈述。</p>'
  }else if(tab==='lean'){
    let verified=result.receipt&&result.receipt.sha===result.sha
    html+='<p>'+e(result.failure||'仅验证基于所选输入的算式。公式和口径仍需复核。')+'</p>'
    if(!Object.keys(result.tests).length)html+='<div class="blurb">未获得可执行关系。请查看缺口，或选择包含计算依据的相关页面。</div>'
    for(const [n,g] of Object.entries(result.tests)){
        const line=result.code.split('\n').find(t=>t.startsWith('theorem '+(g.direction==='prove'?'verify_':'reject_')+n+' : '))
        html+='<article class="draftRow"><div class="nodeHead">'+label(verified?(g.direction==='prove'?'内核确认成立':'内核确认反证'):'未核验',verified?(g.direction==='prove'?'green':'red'):'amber')+'<code>'+e(n)+'</code></div><p>'+e(g.meaning)+'</p><pre class="plain">'+e(g.expr)+'\n左式 '+num(val(g.lhs),6)+' · 右式 '+num(val(g.rhs),6)+'</pre><p>'+e(g.limits)+'</p>'+g.depends.concat(g.against).map(v=>{let x=result.inputs[v];return '<div class="keyline"><b>'+e(x.label)+'</b> · '+e(x.token)+' '+e(unit[x.unit]||x.unit)+' '+blockBtns([x.block])+'</div>'}).join('')+'<pre class="editor">'+leanColor(line||'')+'</pre></article>'
    }
    if(verified)html+='<details><summary>内核回执</summary><pre class="editor">'+e(result.receipt.log)+'</pre></details>'
  }else html+='<h3>未解决条件</h3>'+result.gaps.map(x=>'<p class="gap">'+e(x)+'</p>').join('')+'<h3>输入或格式未通过</h3>'+result.errors.map(x=>'<pre class="plain">'+e(x)+'</pre>').join('')+(!result.errors.length&&!result.gaps.length?'<p>当前未登记额外诊断。仍需人工复核。</p>':'')
 }
 $('studyBody').innerHTML=html;$('studyBody').scrollTop=0
}
async function open(data,labelText,key){
 if(busy)return
 const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',data))].map(x=>x.toString(16).padStart(2,'0')).join('')
 const cached=new Blob([data],{type:'application/pdf'})
 const handle=await lib.getDocument({data,isEvalSupported:false,useSystemFonts:true}).promise
 if(pdf)await pdf.destroy()
 const known=builtin.cases.find(c=>c.hash===digest)
 original=known?(await getJSON('data/'+known.key+'.json')).blocks:null
 selectedClaim=0;localPDF=cached;pdf=handle;name=labelText;page=1;hash=digest;result=null;tab='setup';blocks=[];job=null;refs=[];scale=1
 scope=pdf.numPages>10?'1-3':'1-'+pdf.numPages
 const prev=safeRead('pending',null)
 if(prev?.hash===hash&&key!=='saved'){
    try{
     const t=await getJSON('api/status')
     const req=await fetch('/api/draft/'+prev.id,{headers:{'X-FinLean':t.token}})
     if(req.ok){
        scope=prev.scope;job=await req.json();blocks=await collect();busy=true;setTimeout(poll,250)
     }
    }catch{}
 }
 renderHead();body();await draw()
}
async function loadLocal(f){
 if(!f)return
 if(f.size>50*1024*1024)throw Error('请选择小于 50 MB 的 PDF')
 const bytes=new Uint8Array(await f.arrayBuffer())
 if(!new TextDecoder().decode(bytes.subarray(0,1024)).includes('%PDF'))throw Error('这不是可读取的 PDF')
 await open(bytes,f.name)
}
async function extract(p){
 if(original)return original.filter(x=>x[0]===p).map(([pg,[x,y,w,h],txt])=>[pg,txt,[x,y,w-x,h-y]])
 let pg=await pdf.getPage(p),v=pg.getViewport({scale:1}),out=[]
 for(const item of (await pg.getTextContent()).items){
    if(!item.str?.trim())continue
    const m=lib.Util.transform(v.transform,item.transform),h=Math.max(1,Math.hypot(m[2],m[3]))
    out.push([p,item.str.trim(),[m[4],m[5]-h*.85,item.width,h]])
 }
 return out
}
async function collect(){
 const ids=new Set()
 for(const piece of scope.trim().split(/[,，]/)){
    const m=piece.trim().match(/^(\d+)(?:\s*[-–]\s*(\d+))?$/)
    if(!m)throw Error('请填写有效的 PDF 页码或页码范围。')
    const a=+m[1],b=+(m[2]||a)
    if(!a||b>pdf.numPages||a>b)throw Error('所选页码不在原文范围内。')
    for(let p=a;p<=b;p++)ids.add(p)
 }
 const rows=[]
 for(const p of [...ids].sort((a,b)=>a-b)){
    rows.push(...await extract(p))
    if(rows.length>9000)throw Error('超过单批文本容量，请按章节分批选择。')
 }
 const size=rows.reduce((s,x)=>s+x[1].length+20,0)
 if(size>250000)throw Error('文字较多，请按章节分批选择。')
 if(!rows.length)throw Error('所选页没有可读取的文本层。')
 return rows
}
async function draw(){
 if(!pdf)return
 let id=++generation,pg=await pdf.getPage(page),box=$('preview')
 const k=(box.clientWidth-(innerWidth>860?52:24))/pg.getViewport({scale:1}).width*scale,v=pg.getViewport({scale:k})
 const paper=document.createElement('div');paper.className='paper';paper.style.width=v.width+'px';paper.style.height=v.height+'px'
 const canvas=document.createElement('canvas');canvas.width=v.width*2;canvas.height=v.height*2;paper.append(canvas)
 await pg.render({canvasContext:canvas.getContext('2d'),viewport:v,transform:[2,0,0,2,0,0]}).promise
 if(generation!==id)return
 for(let i of refs){
    const [p,t,[x,y,w,h]]=blocks[i];if(p!==page)continue
    let mark=document.createElement('div');mark.className='pdfBlock primaryHi';mark.style.cssText='left:'+x*k+'px;top:'+y*k+'px;width:'+w*k+'px;height:'+h*k+'px';paper.append(mark)
 }
 box.replaceChildren(paper);box.scrollTop=0;box.scrollLeft=0
 let hit=paper.querySelector('.primaryHi')
 if(hit){box.scrollTop=Math.max(0,hit.offsetTop-box.clientHeight*.32);box.scrollLeft=Math.max(0,hit.offsetLeft-box.clientWidth*.3)}
 if($('pg'))$('pg').value=page
}
async function poll(){
 try{
 const api=await getJSON('/api/status')
 const r=await fetch('/api/draft/'+job.id,{headers:{'X-FinLean':api.token}})
 if(!r.ok)throw Error('任务记录已失效')
 job=await r.json()
 if(job.stage==='error')throw Error(job.why)
 if(job.stage==='done'){busy=false;result=job.doc;tab=result.rows.length?'claims':'lean';body();return}
 body();timer=setTimeout(poll,2500)
 }catch(x){busy=false;body();notice(x.message)}
}
async function act(a){
 const [k,n]=a.split(':')
 if(k==='close'){$('modal').close();return}
 if(k==='theme'){const mode=document.documentElement.dataset.theme!=='dark';save('night',mode);document.documentElement.dataset.theme=mode?'dark':'light';renderHead();return}
 if(k==='prev'||k==='next'||k==='page'){
    const z=k==='page'?Number(n):page+(k==='prev'?-1:1)
    if(z>=1&&z<=pdf.numPages&&Number.isInteger(z)){page=z;await draw()}else $('pg').value=page
    return
 }
 if(k==='minus'||k==='plus'){scale=Math.max(.5,Math.min(2.4,scale+(k==='plus'?.2:-.2)));await draw();return}
 if(busy)return notice('请等当前任务完成')
 if(k==='persist'){
    const key=hash+'-'+result.promptHash
    await persist({name,scope:activeScope(),blocks,key,hash,result,file:localPDF,time:Date.now()});notice('已将 PDF 和草稿保存在本浏览器')
 }
 if(k==='center'){selectedClaim=Number(n);body()}
 if(k==='recall'){
    const f=files[n];await open(new Uint8Array(await f.file.arrayBuffer()),f.name,'saved')
    if(f.hash!==hash)throw Error('草稿指纹与文件不一致')
    blocks=f.blocks;scope=f.scope;result=f.result;tab='claims';body()
 }
 if(k==='trash'){
    if(confirm('从本浏览器删除这份草稿和保存的 PDF 副本？')){await remove(files[n].key);start()}
 }
 if(k==='pick')$('upload').click()
 if(k==='replace'){pdf?.destroy();pdf=null;start()}
 if(k==='builtin')await open(new Uint8Array(await (await fetch('data/'+n+'.pdf')).arrayBuffer()),builtin.cases.find(c=>c.key===n).name+'.pdf',n)
 if(k==='tab'){tab=n;body()}
 if(k==='range'){scope=n==='page'?String(page):'1-'+pdf.numPages;$('scope').value=scope}
 if(k==='extract'){const rows=await collect();dialog('所选文本 · '+rows.length+' 块','<p class="note">仅在本机预览。提交时包含以下文字、页码和编号。</p><pre class="plain">'+e(rows.map(([p,s],i)=>'#'+i+' P.'+p+'  '+s).join('\n'))+'</pre>',820)}
 if(k==='analyze'){
    const at=await collect()
    const api=await getJSON('/api/status')
    if(!api.available)throw Error('请先在本机配置 Claude Code 和 FinLean')
    const r=await fetch('/api/draft',{method:'POST',headers:{'Content-Type':'application/json','X-FinLean':api.token},body:JSON.stringify({rows:at.map(([p,s],idx)=>[idx,p,s])})})
    const data=await r.json()
    if(!r.ok)throw Error(data.message)
    blocks=at;refs=[];result=null;busy=true;job=data;save('pending',{id:job.id,scope,hash});body();poll()
 }
 if(k==='locate'){refs=[+n];page=blocks[+n][0];await draw()}
 if(k==='jump'){$('r'+n)?.scrollIntoView({block:'center'});document.querySelectorAll('.draftRow').forEach(u=>u.classList.toggle('target',u.id==='r'+n))}
 if(k==='download')download('FinLean-draft.json',JSON.stringify({document:name,hash,scope:activeScope(),blocks,result},null,2))
 if(k==='code')download('Draft.lean',result.code,'text/plain')
}
function activeScope(){return [...new Set(blocks.map(x=>x[0]))].join(', ')}
const fail=x=>notice(x.message||'无法处理当前文件')
document.addEventListener('click',ev=>{let b=ev.target.closest('[data-action]');if(b)act(b.dataset.action).catch(fail)})
$('upload').onchange=ev=>{loadLocal(ev.target.files[0]).catch(fail);ev.target.value=''}
$('preview').ondragover=ev=>{ev.preventDefault();$('preview').classList.add('drop')}
$('preview').ondragleave=()=>$('preview').classList.remove('drop')
$('preview').ondrop=ev=>{ev.preventDefault();$('preview').classList.remove('drop');if(!busy)loadLocal(ev.dataTransfer.files[0]).catch(fail)}
document.addEventListener('input',ev=>{if(ev.target.id==='scope')scope=ev.target.value})
document.addEventListener('change',ev=>{if(ev.target.id==='selClaim')act('center:'+ev.target.value).catch(fail);if(ev.target.id==='pg')act('page:'+ev.target.value).catch(fail)})
let delay;window.onresize=()=>{clearTimeout(delay);delay=setTimeout(()=>draw().catch(fail),100)}
start()

