import {S,$,e,I,button as B,icon,label,kv,chip,hashshort,dialog,download,copy,notice,safeRead,save,roles,val,num,unit,verdict,status,pct,empty,getJSON,saved,split} from './common.js'
import {configure,titleOf,logoOf,getRefs,goalOf,titleItem,kinds} from './models.js'
import {graph,bindCanvas,graphAction,draw} from './graph.js'
import {inspect,expanded,leanSingle,heading,goalsHTML,checksHTML} from './inspect.js'
import {reader,point,resetPDF,renderPDF,pdfAction} from './reader.js'
const modes={map:['Workflow','论证图谱'],pdf:['BookOpen','原文对照'],evidence:['Layers','证据台账'],proof:['SquareTerminal','Lean 命题'],coverage:['ChartPie','覆盖分析'],notes:['Bookmark','收藏与笔记'],library:['Library','研报库']}
const cache=new Map()
let loading=0,obs=null,jobTimer,modalKind='',searchId=0
let returnTo=null
let docList='rows'
const toggleTheme=()=>{document.documentElement.dataset.theme=S.night?'dark':'light'}
function shell(){
 $('app').className=[S.collapsed?'slim':'', S.drawer?'drawer':'',S.focus?'focus':'',S.hide?'hiddenDetail':''].join(' ')
 toggleTheme()
}
function side(){
 const c=S.c
 const link=k=>B('mode:'+k,I(modes[k][0],18)+'<span>'+modes[k][1]+'</span>'+(k==='notes'&&Object.keys(S.review).length?'<small>'+Object.keys(S.review).length+'</small>':''),modes[k][1],'railLink '+(S.mode===k?'active':''))
 $('sidebar').innerHTML='<div class="brand"><img src="assets/brand.svg" alt=""><span>FinLean</span>'+icon('menu','PanelLeft','收起侧栏',16)+'</div><div class="sideScroll">'+B('studio',I('Plus',18)+'<span>新建拆解</span>','新建拆解','newStudy')+'<div class="groupName"><span>工作空间</span></div><div class="railLinks">'+'<a href="native.html" class="railLink" style="text-decoration:none">'+I('ShieldCheck',18)+'<span>原生 Lean</span></a><a href="audit.html#'+c.key+'" class="railLink" style="text-decoration:none">'+I('Library',18)+'<span>历史审计</span></a>'+['map','pdf','evidence','proof','coverage','notes'].map(link).join('')+'</div><div class="sideLine"></div><div class="groupName library">'+B('mode:library','研报库 <small>'+S.db.cases.length+'</small>','查看研报库')+icon('mode:library','LayoutGrid','查看全部研报',15)+'</div><div class="reportList">'+S.db.cases.map(x=>B('report:'+x.key,'<span class="publisher '+x.key+'">'+logoOf(x.key)+'</span><span><b>'+e(titleOf(x.key))+'</b><small>'+x.date.replaceAll('-','.')+'</small></span>'+(x.key===c.key?'<i></i>':''),titleOf(x.key),'report '+(x.key===c.key?'current':''))).join('')+'</div></div>'+
 '<div class="sideFoot">'+B('help',I('CircleHelp',17)+'<span>使用指南</span><kbd>?</kbd>','使用指南','railLink')+B('engine','<i class="signal"></i><span>Lean 4.36.0</span>'+I('ChevronRight',14),'核验环境与回执','engine')+'</div>'
}
function top(){
 $('top').innerHTML='<div class="crumbs">'+icon('menu','PanelLeft','切换侧栏',18,'menuBtn')+'<span>研报工作台</span>'+I('ChevronRight',14)+'<strong>'+modes[S.mode][1]+'</strong></div><div class="actions">'+B('search',I('Search',16)+'<span>全局搜索</span><kbd>⌘ K</kbd>','全局搜索','searchBtn')+icon('theme',S.night?'Sun':'Moon',S.night?'浅色模式':'深色模式',17)+'<i class="lineSep"></i>'+B('export',I('Download',16)+'<span>导出</span>','导出研报与证据','flat')+B('run',I(S.api.status==='running'?'LoaderCircle':'Play',15)+'<span>'+(S.api.status==='running'?'核验中':'运行核验')+'</span>','运行 Lean 核验','strong')+'</div>'
 let c=S.c
 $('summary').innerHTML='<div class="company"><span class="nv"><img src="assets/nvidia.svg" alt="NVIDIA"></span><div><div class="line"><h1>NVIDIA Corporation</h1>'+label('NVDA','ticker')+'</div><div class="meta">'+B('pick',e(titleOf(c.key))+I('ChevronDown',13),'切换研报','plain')+'<i></i><span>'+c.summary.date+'</span><i></i><span>'+c.counts.pages+' 页</span></div></div></div><div class="quoteStats">'+[['参考价',c.market.quote],['目标价',c.market.target],['上行空间',c.market.upside],['报告评级',c.market.rating]].map(([t,x],i)=>'<div title="'+e(i===3?'作者披露的评级，不是本系统建议':i===1?c.spec.publicPrice:i===2?c.spec.boundary:'原始报告价格口径')+'"><span>'+t+'</span>'+(i===3?label(x,'green'):'<strong class="'+(i===2?'up':'')+'">'+e(x)+'</strong>')+'</div>').join('')+'</div>'
}
function foot(){
 let v=S.c.now
 $('foot').innerHTML='<div class="line">'+B('mode:evidence',I('Layers',14)+v.rows+' 条陈述','查看陈述','plain')+'<i class="lineSep"></i>'+B('mode:proof',I('Braces',14)+v.kernel+' 条命题','查看命题','plain')+'<i class="lineSep"></i>'+[['prove','成立',v.proved,'ok'],['refute','反证',v.refuted,'bad'],['blocked','阻断',v.tests-v.kernel,'wait']].map(([f,n,x,cls])=>B('filter:'+f,'<i class="bullet '+cls+'"></i>'+n+' '+x,n,'plain')).join('')+'</div><div class="line">'+B('engine',I('ShieldCheck',14)+'<span>规格已冻结</span> <code>'+S.db.spec.slice(0,8)+'</code>','查看冻结与核验记录','plain')+'</div>'
}
function openList(kind,title,content){modalKind=kind;dialog(title,content)}
function stateURL(replace=true){
 const url='#'+new URLSearchParams({r:S.c.key,v:S.mode,x:S.item,g:S.map,a:S.anchor||''})
 if(location.hash!==url)history[replace?'replaceState':'pushState']({},'',url)
}
function remember(){if(S.mode!=='pdf')returnTo={mode:S.mode==='library'?'map':S.mode,item:S.item,map:S.map,anchor:S.anchor,hide:S.hide,filter:S.filter,search:S.search,topic:S.topic,page:S.page}}
function initMode(m){
 if(m==='pdf')remember()
 let c=S.c
 S.filter='all';S.search='';S.topic=0;S.hide=innerWidth<760;S.drawer=false;S.focus=false;S.mode=m;S.page={0:0,2:0}
 if(m==='coverage'){let [t,i]=split(S.item);if(t!=='topic')S.item='topic:'+(t==='row'?c.byId[i].topic:goalOf()?.topic||3)}
 if(m==='proof'&&split(S.item)[0]!=='goal')S.item='goal:'+(goalOf()?.id||c.nodes.rev.g)
 if(m==='map'){S.map='overview';if(!S.item.startsWith('node:'))S.item='node:rev'}
 if(m==='evidence'){docList='rows';if(!S.item.startsWith('row:'))S.item='row:'+(c.nodes[S.item.split(':')[1]]?.row||1)}
 if(m==='pdf')point(getRefs()[0])
}
async function loadCase(k,params=null){
 const serial=++loading
 let c=cache.get(k)
 if(!c){c=configure(await getJSON('data/'+k+'.json'));cache.set(k,c)}
 if(serial!==loading)return
 returnTo=null;resetPDF();S.c=c;S.item='node:rev';S.anchor='';S.map='overview'
 initMode('map')
 if(params&&modes[params.get('v')]){
   try{
    const x=params.get('x'),[t,n]=split(x)
    if(!(t in kinds)||!titleItem(x))throw Error()
    S.item=x
    const m=params.get('v')
    S.mode=m
    if(m==='map'){
      let g=params.get('g'),a=params.get('a')
      if(g==='formula'&&c.goals[a]){S.map=g;S.anchor=a}
      else if(g==='network'&&c.byId[a]){S.map=g;S.anchor=+a}
      else if(t!=='node')S.item='node:rev'
    }
    if(m==='evidence')docList=t==='candidate'?'candidates':t==='block'?'blocks':'rows'
    if(m==='pdf')point(getRefs()[0])
   }catch{S.item='node:rev';initMode('map')}
 }
 render()
}
const head=(title,n)=>'<h2>'+e(title)+' <small>'+e(n)+'</small></h2>'
function filters(title,n,arr,tops=false){
 return '<div class="listHead">'+head(title,n)+'<div class="listTools"><label>'+I('Search',16)+'<input id="localFind" type="search" value="'+e(S.search)+'" placeholder="搜索编号、内容…" aria-label="搜索当前列表"></label>'+(tops?'<select id="topicFilter" aria-label="主题"><option value="0">所有主题</option>'+S.c.topics.map(t=>'<option value="'+t.id+'" '+(S.topic===t.id?'selected':'')+'>'+e(t.topic)+'</option>').join('')+'</select>':'')+
 (arr.length?'<select aria-label="状态" id="status">'+arr.map(([k,n])=>'<option '+(S.filter===k?'selected':'')+' value="'+k+'">'+n+'</option>').join('')+'</select>':'')+'</div></div>'
}
function match(t){return String(t).toLowerCase().includes(S.search.toLowerCase().trim())}
const matchTopic=t=>!S.topic||S.topic===t
function listed(item,top,text,bottom=''){
 return B('select:'+item,'<div class="listTop">'+top+'</div><div class="listContent">'+text+'</div>'+bottom,'','listed '+(S.item===item?'chosen':''),'data-item="'+e(item)+'"')
}
const tagTopic=t=>'<span class="category">'+e(S.c.topics[t-1].topic)+'</span>'
function tableRows(){
 let c=S.c,html='',arr=[],f=S.filter
 if(S.mode==='evidence'){
    if(docList==='rows')arr=c.rows.filter(r=>matchTopic(r.topic)&&match('#'+r.id+' '+r.claim+' '+r.kind)&&(f==='all'||(f==='good'?r.all:f==='open'?!r.all:!r.cited))).map(r=>listed('row:'+r.id,'<code>#'+r.id+'</code>'+tagTopic(r.topic)+label(roles[r.kind]||r.kind)+'<small>P.'+r.pages.join(' / ')+'</small>',e(r.claim),'<div class="listUnder">'+(r.all?label('语义与引文通过','green','CircleCheck'):label('需复核','amber','CircleAlert'))+'<span>'+r.citations.length+' 个原文块</span><span>'+r.parents.length+' 条上游支持</span></div>'))
    if(docList==='candidates')arr=c.index.candidates.filter(r=>matchTopic(r.topic)&&match('#'+r.id+' '+r.claim)&&(f==='all'||(f==='good'?r.mapped.length:!r.mapped.length))).map(r=>listed('candidate:'+r.id,'<code>#'+r.id+'</code>'+tagTopic(r.topic)+label(r.mapped.length?'已关联':'未关联',r.mapped.length?'green':'grey'),e(r.claim)))
    if(docList==='blocks')arr=c.index.trace.filter(([i,pg,cs,rs])=>match('p'+pg+' #'+i+' '+c.blocks[i][2])&&(f==='all'||(f==='good'?rs.length:!rs.length))).map(([i,pg,cs,rs,gs])=>listed('block:'+i,'<code>#'+i+'</code><span>P.'+pg+'</span><small>'+rs.length+' 条陈述 · '+gs.length+' 条命题</small>',e(c.blocks[i][2])))
 }else if(S.mode==='proof'){
    if(f==='blocked')arr=Object.entries(c.blocked).filter(([k,x])=>match(k+' '+x)).map(([n,x])=>'<div class="listed static"><div class="listTop">'+label('阻断','amber')+'<code>'+e(n)+'</code></div><p>'+e(x)+'</p></div>')
    else arr=Object.values(c.goals).filter(g=>matchTopic(g.topic)&&match([g.id,g.meaning,g.expr].join(' '))&&(f==='all'||g.direction===f||(f==='strict'&&g.strict)||(f==='open'&&!g.strict))).map(g=>listed('goal:'+g.id,'<code>'+e(g.id)+'</code>'+tagTopic(g.topic)+status(g),e(g.meaning),'<div class="listUnder"><code>'+e(g.expr)+'</code>'+label(g.strict?'语义与输入通过':'需复核',g.strict?'green':'amber')+'</div>'))
 }else if(S.mode==='coverage'){
    arr=c.topics.filter(t=>match(t.topic+' '+t.id)&&(f==='all'||(f==='strict'?t.strict:f==='missing'?!t.current:!t.strict))).map(t=>listed('topic:'+t.id,'<code>'+String(t.id).padStart(2,'0')+'</code><b>'+e(t.topic)+'</b>'+label(t.current?'主题完整':'部分覆盖',t.current?'green':'amber')+verdict(t.math[1]),e(t.math.at(-1)),'<div class="listUnder"><span>'+t.rows.length+' 条陈述</span><span>'+t.goals.length+' 条命题</span>'+label(t.strict?'严格直接核验':'未达严格覆盖',t.strict?'green':'grey')+'</div>'))
 }else if(S.mode==='notes'){
    arr=Object.entries(S.review).filter(([k,v])=>k.startsWith(c.key+'|')&&(v.note||v.star)&&match(titleItem(k.split('|')[1])+' '+(v.note||''))&&(f==='all'||(f==='star'?v.star:v.note))).map(([k,v])=>{let item=k.split('|')[1];return listed(item,(v.star?I('Bookmark',15):I('NotebookPen',15))+' '+kinds[split(item)[0]],e(titleItem(item)),v.note?'<div class="memo">'+e(v.note)+'</div>':'')})
 }
 $('results').innerHTML=arr.join('')||empty(S.mode==='notes'&&!S.search?'暂无记录。在详情栏中收藏节点或写笔记。':'未找到匹配项')
 $('found').textContent=arr.length+' 项'
}
function listPage(){
 let c=S.c,n=c.now,control=[['all','全部状态']],html='',tops=false,title=''
 if(S.mode==='evidence'){
  html='<div class="segment">'+[['rows','正式陈述',n.rows],['candidates','原始候选',c.counts.raw],['blocks','原文块',c.counts.sourceBlocks]].map(([k,t,n])=>B('list:'+k,t+' <span>'+n+'</span>','',docList===k?'active':'')).join('')+'</div>'
  control.push(['good',docList==='rows'?'三项通过':'已关联'],['open',docList==='rows'?'待复核':'未关联'])
  if(docList==='rows')control.push(['cite','引文待复核'])
  tops=docList!=='blocks';title='证据台账'
 }
 if(S.mode==='proof'){
  title='Lean 命题';tops=S.filter!=='blocked'
  control.push(['prove','命题成立'],['refute','命题被反证'],['strict','语义与输入通过'],['open','语义待复核'],['blocked','阻断项'])
  html='<div class="stats">'+[['提交',n.tests],['核验',n.kernel],['成立',n.proved],['反证',n.refuted],['阻断',n.tests-n.kernel]].map(([s,i])=>'<div><small>'+s+'</small><b>'+i+'</b></div>').join('')+'</div><div class="tip">'+I('Info',16)+'反证只否定指定口径下的算式。阻断列表包含输入和命题，统计只计算命题。</div>'
 }
 if(S.mode==='coverage'){
   title='覆盖分析';control.push(['strict','严格覆盖'],['missing','主题不完整'],['open','未达严格覆盖'])
   html='<div class="stats">'+[['语义和证据',pct(n.joint,n.rows)],['完整主题',n.topics+'/12'],['严格直接核验',n.strict+'/12'],['全篇论证',n.complete?'闭合':'未闭合']].map(([s,i])=>'<div><small>'+s+'</small><b>'+i+'</b></div>').join('')+'</div>'+B('gaps',I('TriangleAlert',15)+' 查看缺失前提与阻断记录 '+I('ChevronRight',14),'','alertBtn')
 }
 if(S.mode==='notes'){title='收藏与笔记';control.push(['star','收藏'],['note','有笔记']);html='<div class="tip">'+I('Info',15)+'仅显示当前研报的记录，保存在本浏览器。</div>'}
 return '<div class="listPage">'+filters(title,'',control,tops)+html+'<div class="countBar"><span id="found"></span>'+B('resetList',I('RotateCcw',13)+' 重置筛选','','inline')+'</div><div id="results"></div></div>'
}
function library(){
 return '<section class="libraryHome"><div class="pair"><h2>研报库</h2>'+B('studio',I('FileUp',16)+' 导入 PDF','','strong')+'</div><p class="note">本地工作区 · 4 份英伟达英文研报 · 140 页</p><div class="libraryGrid">'+S.db.cases.map(c=>'<article><button class="thumb" data-action="report:'+c.key+'"><img alt="'+e(c.name)+' 研报首页" src="assets/'+c.key+'.png"></button><div><h3>'+e(c.name)+'</h3><p class="note">'+c.date+' · '+c.pages+' 页</p>'+kv('正式陈述',c.now.rows)+kv('核验命题',c.now.kernel)+kv('完整主题',c.now.topics+' / 12')+B('report:'+c.key,'打开研报 '+I('ArrowRight',16),'','strong')+'</div></article>').join('')+'</div>'+heading('跨报告核验对照','GitCompareArrows')+overviewTable()+'</section>'
}
function overviewTable(){
 return '<div class="scroll"><table><thead><tr>'+['报告','页数','语义和引文','命题成立','命题反证','严格直接核验','完整论证'].map(t=>'<th>'+t+'</th>').join('')+'</tr></thead><tbody>'+S.db.cases.map(x=>'<tr><td>'+B('report:'+x.key,e(titleOf(x.key)),'','inline')+'</td><td>'+e(x.pages)+' 页</td><td>'+x.now.joint+'/'+x.now.rows+'</td><td>'+x.now.proved+'</td><td>'+x.now.refuted+'</td><td>'+x.now.strict+'/12</td><td>'+(x.now.complete?'完整':'未闭合')+'</td></tr>').join('')+'</tbody></table></div>'
}
function inspector(){
 let box=$('inspector');if(!box)return
 box.innerHTML=S.mode==='proof'&&S.filter==='blocked'?'<div class="inspectHead"><b>输入诊断</b>'+icon('hide','X','关闭')+'</div><div class="inspectBody"><p>未能可靠绑定输入的命题保留在这里，不计入内核通过结果。</p>'+B('gaps','查看全部缺口','','flat')+'</div>':inspect()
}
function render(){
 obs?.disconnect();shell();side();top();foot()
 if(S.mode==='library'){$('main').innerHTML=library();stateURL();return}
 $('main').innerHTML='<div class="viewport">'+(S.mode==='map'?graph():S.mode==='pdf'?reader():listPage())+icon('hide','PanelRight','打开详情',18,'reopen')+'</div><aside id="inspector"></aside>'
 inspector()
 if(S.mode==='map')bindCanvas()
 else if(S.mode==='pdf')renderPDF()
 else tableRows()
 let dims=''
 obs=new ResizeObserver(entries=>{let r=entries[0].contentRect,t=Math.round(r.width)+'_'+Math.round(r.height)
   if(dims&&dims!==t){if(S.mode==='map')draw();else if(S.mode==='pdf')renderPDF(false)}
   dims=t})
 obs.observe($('main').querySelector('.viewport'));stateURL()
}
function select(item){
 const [t,id]=split(item)
 S.item=item;S.hide=false;shell()
 if(S.mode==='map'){
    if(S.map==='network'&&t==='row'){S.anchor=+id;S.page={0:0,2:0}}
    draw(false)
 }else if(S.mode==='pdf'){point(getRefs()[0]);renderPDF(t!=='block')}
 else{for(const el of document.querySelectorAll('.listed[data-item]'))el.classList.toggle('chosen',el.dataset.item===item)}
 inspector();stateURL()
}
function go(m,item){
 if(S.mode!==m||S.filter==='blocked')initMode(m)
 if(item){S.item=item;S.hide=false;if(m==='pdf')point(getRefs()[0])}
 render()
 let target=[...document.querySelectorAll('.listed.chosen')][0]
 if(target)$('results').scrollTop=target.offsetTop-$('results').offsetTop
}
function mapMode(type,id){
 const c=S.c
 let g=goalOf(),[t,n]=split(S.item)
 if(type==='network'){let r=+id||+(t==='row'?n:c.nodes[n]?.row)||g?.mentions[0]||c.nodes.rev.row;S.anchor=r;S.item='row:'+r}
 else if(type==='formula'){S.anchor=id||g?.id||c.nodes.rev.g;S.item='goal:'+S.anchor}
 else if(t!=='node')S.item='node:'+(Object.values(c.nodes).find(x=>x.g===g?.id&&g||x.row===+n)?.id||'rev')
 S.map=type;S.mode='map';S.hide=innerWidth<760;S.page={0:0,2:0};render()
}


function listDialog(kind){
 const c=S.c
 if(kind==='pick'){openList('pick','选择研报',S.db.cases.map(x=>B('report:'+x.key,'<span class="publisher '+x.key+'">'+logoOf(x.key)+'</span><div><b>'+e(x.name)+'</b><small>'+x.date+'　·　'+x.pages+' 页</small></div>'+I(c.key===x.key?'Check':'ChevronRight',17),'','modalOption')).join(''));return}
 if(kind==='structure'){openList(kind,'论证主题',c.topics.map(x=>B('topic:'+x.id,'<code>'+String(x.id).padStart(2,'0')+'</code><div><b>'+e(x.topic)+'</b><small>'+x.rows.length+' 条陈述 · '+x.goals.length+' 条命题</small></div>'+verdict(x.math[1]),'','modalOption')).join(''));return}
 if(kind==='gaps'){openList(kind,'缺失前提与诊断','<p class="note">未解决的解释和核验阻断不会被自动补齐。</p>'+heading('全文审读缺口','TriangleAlert')+c.gaps.flatMap(g=>Array.isArray(g)?g:[['',g.unparsed||'']]).map(x=>'<p class="gap">'+(c.topics[Number(x[0])-1]?B('topic:'+Number(x[0]),e(c.topics[Number(x[0])-1].topic),'','mini'):'')+e(x[1])+'</p>').join('')+heading('受阻的命题与输入','CircleAlert')+'<pre class="plain">'+e(JSON.stringify(c.blocked,null,2))+'</pre><details><summary>格式及依赖诊断</summary><pre class="plain">'+e(JSON.stringify(c.formatNotes,null,2))+'</pre></details>');return}
 if(kind==='help'){openList(kind,'使用指南',[
   ['投资主线','主线为人工编排，阅读连线不代表已证明因果。单击查看来源与关联命题，拖动改变位置，用还原按钮重排。'],
   ['陈述网络','从任意陈述展开上游支持与下游影响。连线取自已登记的支持边，切换中心继续追踪。'],
   ['公式依赖','从命题查看输入和对照值，点击变量可追踪相同输入的其他命题。“≈”只放宽右值的半个末位。'],
   ['原文对照','点击页码打开 PDF 并定位。切换关联页查看其他依据。点击文字块反查陈述和直接供数的公式。'],
   ['Lean 与语义','成立与反证都是内核完成的核验。反证只否定本次形式化的命题，可能源于公式口径。完整覆盖需要另外审查语义和证据。'],
   ['新建拆解','默认使用原生 Lean。导入真实英文 NVIDIA 研报或工作簿，查看证明和独立复核。'],
   ['本地工作区','收藏和笔记仅保存在本浏览器，可导出。封存的四份 PDF 与模型只读。使用 ⌘ K 或 Ctrl K 搜索，按 Esc 退出全屏。']
 ].map(([t,d])=>'<h3>'+t+'</h3><p>'+d+'</p>').join(''));return}
}
function search(type){
 modalKind=type
 dialog(type==='chooseRow'?'切换中心陈述':type==='chooseFormula'?'选择命题':'搜索当前研报','<label class="globalFind">'+I('Search',18)+'<input autocomplete="off" id="q" placeholder="输入关键词、陈述编号或公式变量…" /></label><div id="hits"></div>',660)
 $('q').focus();find('')
}
function find(q){
 const c=S.c,results=[]
 q=q.trim().toLowerCase()
 function add(act,t,desc,extra=''){
 if(!q||(t+desc+extra).toLowerCase().includes(q))results.push([act,t,desc])
 }
 if(modalKind==='search')for(const x of Object.values(c.nodes))add('homeNode:'+x.id,'主线节点',x.title+' · '+x.text)
 if(modalKind!=='chooseRow')for(const [n,g] of Object.entries(c.goals))add((modalKind==='chooseFormula'?'formula:':'goal:')+n,'命题 · '+n,g.meaning,g.expr)
 if(modalKind!=='chooseFormula')for(const r of c.rows)add((modalKind==='chooseRow'?'network:':'row:')+r.id,'陈述 #'+r.id,r.claim)
 if(modalKind==='search'&&q)for(const [i,p] of c.index.trace)add('jumpblock:'+i,'P.'+p+' #'+i,c.blocks[i][2])
 $('hits').innerHTML=results.length?'<small>匹配 '+results.length+' 项</small>'+results.slice(0,120).map(([a,t,d])=>B(a,'<div><small>'+e(t)+'</small><b>'+e(d)+'</b></div>'+I('ChevronRight',16),'','modalOption')).join('')+(results.length>120?'<p class="note">显示前 120 项，请缩小搜索范围。</p>':''):empty('没有匹配的内容')
}
function note(id){
 openList('note','研究笔记','<p class="lead">'+e(titleItem(id))+'</p><textarea autofocus rows="6" id="noteContent" placeholder="记录对假设、证据或公式的判断…">'+e(saved(id).note)+'</textarea><div class="modalActions">'+B('deleteNote:'+id,'删除笔记','','flat')+B('saveNote:'+id,'保存笔记','','strong')+'</div>')
}
function updateItem(id,v){
 const k=S.c.key+'|'+id,record={...saved(id),...v,edited:new Date().toISOString()}
 if(record.note||record.star)S.review[k]=record;else delete S.review[k]
 save('review',S.review);side();inspector()
 if(S.mode==='notes')tableRows()
}
function exportsMenu(){
 openList('export','导出当前研报',[
 ['source','FileText','原始 PDF','原件与原始页码'],['lean','CodeXml','Lean 源码','当前研报可独立运行的 .lean 文件'],['receipt','ShieldCheck','完整核验日志','冻结批次 · 103 个内核结果'],['claim','Table2','陈述台账 CSV',S.c.rows.length+' 条正文 · 证据与依赖'],['archive','FileJson','完整报告 JSON','正文、原文块、输入、命题和评审'],['my','Bookmark','本地标注 JSON','四份报告中的全部收藏与笔记']
 ].map(([k,ic,t,d])=>B('file:'+k,chip(ic,'stone')+'<div><b>'+t+'</b><small>'+d+'</small></div>'+I('Download',15),'','modalOption')).join(''))
}
async function exportFile(k){
 const c=S.c,a=c.key,f=titleOf(a)+'-NVDA'
 if(k==='source'||k==='receipt'){
   const link=document.createElement('a');link.href='data/'+(k==='source'?a+'.pdf':'Verified.log');link.download=k==='source'?f+'.pdf':'FinLean-Verified.log';link.click()
 }else if(k==='lean'){
   const text=await(await fetch('data/Verified.lean')).text()
   download(f+'.lean',text.slice(0,text.indexOf('namespace alba'))+text.slice(text.indexOf('namespace '+a+'\n'),text.indexOf('end '+a+'\n'))+'end '+a+'\nend Fidelity\n','text/plain')
 }else if(k==='archive')download(f+'.json',await(await fetch('data/'+a+'.json')).text())
 else if(k==='my')download('FinLean-notes.json',JSON.stringify(S.review,null,2))
 else if(k==='claim'){
    let rows=[['ID','主题','角色','陈述','页码','上游','原文块','语义 A','语义 B','证据','关联命题'],...c.rows.map(r=>[r.id,c.topics[r.topic-1].topic,r.kind,r.claim,r.pages,r.parents,r.citations,r.a[0],r.b[0],r.loc[0],r.formulaHints])]
    download(f+'.csv','\ufeff'+rows.map(r=>r.map(x=>'"'+String(x).replace(/^[=@+-]/,"'$&").replaceAll('"','""')+'"').join(',')).join('\r\n'),'text/csv')
 }
 notice('已生成导出文件')
}
async function engine(open=false){
 try{const r=await fetch('/api/status');if(!r.ok)throw Error();S.api=await r.json()}catch{S.api={status:'offline'}}
 top()
 if(open||modalKind==='run'&&$('modal').open){
    modalKind='run'
    const a=S.api,ok=a.status==='ok',busy=a.status==='running'
    let body='<div class="line">'+chip('ShieldCheck','teal',20)+'<b>'+e(S.db.engine)+'</b>'+label(a.available?'已配置验证端':'只读回放',a.available?'green':'grey')+'</div><p>重新核验四份报告的 103 条冻结命题，包含当前报告的 '+S.c.now.kernel+' 条。Claude Code 使用默认模型，只将固定 Lean 源码发送到已配置的验证服务器。</p>'+
     kv('冻结规格',hashshort(S.db.spec))+kv('源码摘要',hashshort(S.db.hash))+kv('原始核验','68 成立 · 35 反证')+'<p class="note">本次操作不重新生成模型，也不会更改原始评审。服务器须已配置并在线。</p>'
    if(ok)body+='<div class="blurb ok">'+I('CircleCheck',16)+'<span>最新复跑完成 · '+a.count+' 项与冻结记录一致<br>'+e(new Date(a.finished*1000).toLocaleString())+'</span></div>'
    if(busy)body+='<div class="blurb">'+I('LoaderCircle',17)+' 正在运行 Claude Code 与 Lean 内核…</div>'
    if(a.status==='error')body+='<div class="blurb">'+e(a.message)+'</div>'
    body+='<div class="modalActions">'+B('log:',I('ScrollText',16)+' 查看回执','','flat')+(a.available&&!busy?B('confirmRun',I('Play',15)+(ok?'再次核验':'开始核验'),'','strong'):'')+'</div>'
    dialog('Lean 核验',body)
 }
 clearTimeout(jobTimer)
 if(S.api.status==='running')jobTimer=setTimeout(()=>engine(),2500)
}
async function run(){
 try{
 const r=await fetch('/api/verify',{method:'POST',headers:{'X-FinLean':S.api.token}})
 if(!r.ok)throw Error()
 await engine(true)
 }catch{notice('核验端不可用，请刷新后重试')}
}
async function act(action){
 const [a,n]=split(action),c=S.c,main=$('modal')
 if(a==='close'){main.close();modalKind='';return}
 if(a==='copyCode'){await copy(leanSingle(c.goals[n]));return}
 if(a==='copyHash'){await copy(S.db.hash);return}
 if(a==='confirmRun'){await run();return}
 if(a==='deleteNote'||a==='saveNote'){updateItem(n,{note:a==='deleteNote'?'':$('noteContent').value.trim()});main.close();notice(a==='deleteNote'?'笔记已删除':'笔记已保存');return}
 if(main.open)main.close();modalKind=''
 if(a==='studio'){location.href='native.html?upload=1';return}
 if(a==='menu'){if(innerWidth<940)S.drawer=!S.drawer;else{S.collapsed=!S.collapsed;save('collapsed',S.collapsed)}shell();return}
 if(a==='theme'){S.night=!S.night;save('night',S.night);shell();top();return}
 if(a==='mode'){initMode(n);render();return}
 if(a==='report'){await loadCase(n);return}
 if(a==='graph'){mapMode(n);return}
 if(a==='homeNode'){S.item='node:'+n;mapMode('overview');return}
 if(a==='network'){mapMode('network',n);return}
 if(a==='formula'){mapMode('formula',n);return}
 if(a==='focus'){S.focus=!S.focus;if(S.focus)S.hide=true;else S.hide=false;shell();render();return}
 if(a==='hide'){S.hide=!S.hide;shell();return}
 if(a==='select'){select(n);return}
 if(a==='row'){S.filter='all';S.topic=0;S.search='';docList='rows';go('evidence','row:'+n);return}
 if(a==='goal'){S.filter='all';S.topic=0;S.search='';go('proof','goal:'+n);return}
 if(a==='topic'){S.filter='all';S.search='';go('coverage','topic:'+n);return}
 if(a==='candidate'||a==='jumpblock'){initMode('evidence');docList=a==='candidate'?'candidates':'blocks';go('evidence',(a==='candidate'?'candidate:':'block:')+n);return}
 if(a==='list'){docList=n;S.search='';S.topic=0;S.filter='all';S.item=n==='rows'?'row:1':n==='blocks'?'block:0':'candidate:1';S.hide=innerWidth<760;render();return}
 if(a==='block'||a==='input'){select(a+':'+n);return}
 if(a==='resetList'){S.search='';S.filter='all';S.topic=0;render();return}
 if(a==='filter'){initMode('proof');S.filter=n;S.item='goal:'+(Object.values(c.goals).find(x=>x.direction===n)?.id||c.nodes.rev.g);render();return}
 if(a==='previousView'){if(returnTo){Object.assign(S,returnTo);returnTo=null;render()}else{initMode('map');render()}return}
 if(a==='pdf'){remember();S.mode='pdf';S.focus=false;S.drawer=false;S.hide=innerWidth<760;S.suppress=false;point(+n);render();return}
 if(a==='mark'){updateItem(n,{star:!saved(n).star});notice(saved(n).star?'已收藏':'已取消收藏');return}
 if(a==='note'){note(n);return}
 if(a==='expandCode'){expanded(c.goals[n]);return}
 if(a==='log'){
   let log=S.api.receipt||await(await fetch('data/Verified.log')).text()
   dialog('Lean 内核回执','<div class="line">'+label(S.db.engine,'green','ShieldCheck')+label(S.api.receipt?'本机复跑':'原始记录')+icon('copyHash','Copy','复制源码哈希',15)+'</div><pre class="plain">'+e(S.db.hash)+'</pre>'+(n?'<pre class="editor">'+e(c.goals[n].receipt)+'</pre>':'')+'<pre class="editor">'+e(log)+'</pre>',840);return
 }
 if(['run','engine'].includes(a)){await engine(true);return}
 if(['chooseRow','chooseFormula','search'].includes(a)){search(a);return}
 if(a==='export'){exportsMenu();return}
 if(a==='file'){await exportFile(n);return}
 if(graphAction(a,n)||pdfAction(a,n))return
 listDialog(a)
}
document.addEventListener('click',ev=>{let el=ev.target.closest('[data-action]');if(!el)return;act(el.dataset.action).catch(x=>{console.error(x);notice('操作失败，请重试')})})
function updateResults(){
 tableRows()
 const first=$('results').querySelector('.listed[data-item]')
 if(first&&!$('results').querySelector('.chosen')){S.item=first.dataset.item;first.classList.add('chosen');if(innerWidth>=760)inspector();stateURL()}
 else if(!first&&S.filter!=='blocked')$('inspector').innerHTML=detailHeaderFallback()
}
function detailHeaderFallback(){return '<div class="inspectHead"><b>详情</b>'+icon('hide','X','关闭')+'</div>'+empty('请选择一条记录')}
document.addEventListener('input',ev=>{if(ev.target.id==='q')find(ev.target.value)
 if(ev.target.id==='localFind'){S.search=ev.target.value;clearTimeout(searchId);searchId=setTimeout(()=>{if($('results'))updateResults()},90)}})
document.addEventListener('change',ev=>{
 const t=ev.target;if(t.id==='page')pdfAction('page',t.value)
 if(t.id==='topicFilter'){S.topic=+t.value;updateResults()}
 if(t.id==='status'){const was=S.filter;S.filter=t.value
 if(was==='blocked'||S.filter==='blocked'){S.topic=0;render()}
 updateResults()}
})
document.addEventListener('keydown',ev=>{
 if((ev.metaKey||ev.ctrlKey)&&ev.key.toLowerCase()==='k'){ev.preventDefault();search('search');return}
 if(ev.key==='Escape'&&!$('modal').open){if(S.focus)act('focus');else if(S.drawer)act('menu');else if(innerWidth<760&&!S.hide)act('hide')}
 if(ev.target.id==='q'&&ev.key==='Enter')$('hits').querySelector('button')?.click()
 if(ev.target.id==='page'&&ev.key==='Enter')ev.target.blur()
 if(ev.key==='?'&&!$('modal').open&&!ev.target.matches('input,textarea'))listDialog('help')
})
$('modal').addEventListener('click',ev=>{if(ev.target===$('modal')){let r=$('modal').getBoundingClientRect();if(ev.clientX<r.left||ev.clientX>r.right||ev.clientY<r.top||ev.clientY>r.bottom)$('modal').close()}})
async function boot(){
 S.db=await getJSON('data/index.json')
 const parse=()=>{let q=new URLSearchParams(location.hash.slice(1)),k=q.get('r');return loadCase(S.db.cases.some(x=>x.key===k)?k:'alba',q)}
 await parse()
 window.onhashchange=parse
 engine()
}
matchMedia('(max-width:759px)').addEventListener('change',e=>{S.hide=e.matches;S.drawer=false;shell()})
boot().catch(x=>{$('main').innerHTML=empty('加载失败。请用本地工作台服务打开。');console.error(x)})

