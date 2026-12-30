import {S,$,e,I,icon,button as B,label,chip,kv,saved,star,refLink,empty,roles,unit,num,val,status,verdict,leanColor,goRow,dialog,split} from './common.js'
import {getRefs,goalOf,titleItem,kinds} from './models.js'
export const heading=(name,iconName,side='')=>'<div class="sectionTitle"><b>'+I(iconName,16)+e(name)+'</b>'+side+'</div>'
export const rowsHTML=(ns)=>ns.length?ns.map(i=>{let r=S.c.byId[i];return B('row:'+i,'<div><em>#'+i+'</em> '+e(roles[r.kind]||r.kind)+'<span>p.'+r.pages.join(', ')+'</span></div><p>'+e(r.claim)+'</p>','查看陈述 '+i,'relation')}).join(''):empty('暂无对应陈述')
export const goalsHTML=(gs)=>gs.length?gs.map(g=>B('goal:'+g.id,'<div>'+status(g)+' <span>'+e(g.id)+'</span></div><p>'+e(g.meaning)+'</p>','查看命题','relation')).join(''):empty('未登记直接对应的数学命题')
export const evidenceHTML=ns=>ns.map(i=>{let [page,,text]=S.c.blocks[i];return '<div class="evBlock">'+refLink(i,'P.'+page+'　#'+i)+'<p>'+e(text)+'</p></div>'}).join('')
export const checksHTML=(pairs)=>pairs.map(([t,z])=>'<div class="checkLine"><div><b>'+e(t)+'</b>'+verdict(z[0])+'</div><p>'+e(z.at(-1))+'</p></div>').join('')
export function snippet(g){
 const a=g.code.at(-2)[1]
 let code=a.replace(' : ', ' :\n  ').replace(' := by decide +kernel',' := by\n  decide +kernel').replace(' ∧ ',' ∧\n   ')
 return '<div class="snippet"><div><span><b>λ</b> Lean 4</span>'+icon('copyCode:'+g.id,'Copy','复制核验代码',14)+icon('expandCode:'+g.id,'Maximize2','展开代码',14)+'</div><pre>'+leanColor(code)+'</pre></div>'
}
function fmt(x){return num(val(x),6)}
export function readable(g){
 let c=S.c;return g.expr.replace(/[a-zA-Z][a-zA-Z0-9_]*/g,n=>c.inputs[n]?.token||n).replaceAll('*',' × ').replaceAll('/',' ÷ ').replaceAll('~',' ≈ ').replace(/(?<=\d)-(?=\d)/g,' − ').replace(/\s+/g,' ')
}
function binding(g){
 let side=B('formula:'+g.id,'依赖图'+I('ArrowUpRight',13),'查看计算依赖','inline')
 return heading('计算口径','Calculator',side)+'<div class="mathBox"><div>'+e(readable(g))+'</div><div class="mathNumbers"><span>复算 <b>'+fmt(g.lhs)+'</b></span><span>对照 <b>'+fmt(g.rhs)+'</b></span><span>容差 <b>'+fmt(g.tolerance)+'</b></span></div></div>'
}
function proof(g,full=true){
 return heading('Lean 形式化','CodeXml',status(g))+snippet(g)+(full?'<div class="stack"><span>'+I('ShieldCheck',14)+' 内核记录</span>'+B('log:'+g.id,'查看日志'+I('ChevronRight',14),'打开核验回执','inline')+'</div>':'')
}
function verdictNote(g){
 return '<div class="blurb '+(g.strict?'ok':'')+'">'+I(g.strict?'CircleCheck':'CircleAlert',16)+'<span>'+e(g.formal[1])+'</span></div>'
}
function excerpt(n){
 const c=S.c,r=c.byId[n.row],isHero=n.id==='rev'&&c.key==='alba'
 const links=getRefs('node:'+n.id),idx=links[0],pg=c.blocks[idx][0]
 let text,cls=''
 if(isHero){
    let words=c.spec.quote.map(k=>c.blocks[k][2]).join(' ').split('NVIDIA’s')[0].trim()
    text='… '+e(words).replace('revenue to surge 70% Y/Y to $221bn','<mark>revenue to surge 70% Y/Y to $221bn</mark>')
 }else{
    let id=n.key?c.inputs[n.key]:null
    if(id){
        let original=c.blocks[id.block][2]
        text=e(original.slice(0,id.span[0]))+'<mark>'+e(original.slice(...id.span))+'</mark>'+e(original.slice(id.span[1]))
        if(original.length<20)text='<small>'+e(id.label)+' · '+e(unit[id.unit]||id.unit)+'</small><br>'+text
    }else text=r.citations.filter(n=>c.blocks[n][0]===pg).slice(0,3).map(i=>e(c.blocks[i][2])).join(' ')
 }
 return heading('原文证据','BookOpen',refLink(idx,'第 '+pg+' 页'))+'<button class="quote" data-action="pdf:'+idx+'">'+text+'</button>'
}
function chartDetail(x){
 let c=S.c,series=x.series,unit=x.id==='eps'?'美元':'十亿美元'
 return '<div class="periodTable">'+series.map((v,i)=>'<div class="kv"><span>FY'+(x.year+i)+(x.year+i>2025?'E':'A')+'</span><b>'+num(v,3)+' '+unit+'</b></div>').join('')+'</div>'
}
export function detailHeader(){
 const [t,id]=split(S.item),n=S.c.nodes[id]
 return '<div class="inspectHead"><b>'+I(t==='node'?'PanelRight':'TextSearch',16)+(t==='node'?'节点详情':kinds[t]||'详情')+'</b><span>'+star(S.item)+icon('note:'+S.item,'NotebookPen','添加或编辑笔记',17)+icon('hide','X','关闭详情',17)+'</span></div>'
}
function nodeIntro(x,g){
 const c=S.c,r=c.byId[x.row],growth=x.id==='rev',rev=growth&&g?.direction==='prove'
 let desc=rev?'以报告列示的两期收入复算同比增速，结果落在披露精度之内。':x.idx===8?x.sub:r.claim
 return '<div class="intro"><div class="nodeLabel">'+chip(x.icon,x.tone,19)+'<h2>'+e(x.title)+'</h2>'+(x.period?label(x.period):label(['经营假设','估值方法','投资结论'][x.idx<3?0:x.idx===8?2:1]))+'</div>'+
 (x.idx>2?'<div class="introVal"><strong>'+e(x.text)+'</strong>'+(rev?'<span class="delta">'+I('TrendingUp',16)+' '+num(val(g.lhs),1)+'% <small>YoY</small></span>':x.idx===8?label('BUY','green'):'')+'</div>':'')+'<p>'+e(desc)+'</p></div>'
}
export function inspect(){
 let c=S.c,[t,id]=split(S.item),g=goalOf(),html='',notes=saved(S.item)
 if(t==='node'){
    let x=c.nodes[id]
    html=nodeIntro(x,g)+excerpt(x)
    if(g)html+=proof(g)+binding(g)+'<div class="scope">'+e(g.meaning)+'</div>'+verdictNote(g)+'<p class="note">'+e(g.limits)+'</p>'+B('goal:'+g.id,I('SquareTerminal',15)+' 查看完整命题与输入','查看全部输入、复核和回执','flat full')
    else html+='<div class="blurb">'+I('CircleDashed',17)+'<span>这是报告中的定性依据。尚无直接核验该业务机制的 Lean 命题。</span></div>'
    html+=heading('相关陈述','GitBranch',B('network:'+x.row,'陈述网络'+I('ArrowUpRight',14),'查看上下游','inline'))+rowsHTML(x.related)
    if(x.series)html+=heading('图中数列','ChartLine')+chartDetail(x)
    if(x.idx===8)html+=heading('风险与制约','ShieldAlert')+rowsHTML([c.spec.risk])
 }else if(t==='row'){
    let r=c.byId[id]
    html='<div class="miniHd">#'+r.id+' '+label(roles[r.kind]||r.kind)+label(r.all?'三项通过':'需复核',r.all?'green':'amber')+'</div><p class="lead">'+e(r.claim)+'</p>'+
    '<div class="line">'+B('network:'+id,I('Network',15)+' 展开关系网络','','flat')+B('pdf:'+r.citations[0],I('BookOpen',15)+' 定位原文','','flat')+'</div>'+
    heading('独立复核','ShieldCheck')+checksHTML([['语义 A',r.a],['语义 B',r.b],['引用充分性',r.loc]])+heading('关联命题','CodeXml')+'<p class="note">下列命题与本条陈述共享主题和数字块，核验范围以命题原式为准。</p>'+goalsHTML(r.formulaHints.map(n=>c.goals[n]))+
    heading('上游支持 · '+r.parents.length,'ArrowUp')+rowsHTML(r.parents)+heading('下游影响 · '+r.children.length,'ArrowDown')+rowsHTML(r.children)+heading('原始引用','BookOpen')+evidenceHTML(r.citations)+heading('候选来源','Layers')+r.rawIds.map(n=>B('candidate:'+n,'候选 #'+n,'','mini')).join('')
 }else if(t==='goal'){
    html='<div class="identifier">'+e(g.id)+'</div><p class="lead">'+e(g.meaning)+'</p>'+binding(g)+proof(g)+verdictNote(g)+'<p class="note">'+e(g.limits)+'</p>'+heading('变量与来源','Database')+g.allInputs.map(name=>inputCard(name,g.against.includes(name))).join('')+
    heading('语义复核','ShieldCheck')+checksHTML([['语义 A',g.a],['语义 B',g.b],['数学评审',g.formal]])+heading('同源陈述','GitBranch')+rowsHTML(g.mentions)
 }else if(t==='input'){
    let v=c.inputs[id]
    html='<div class="identifier">'+e(v.name)+'</div><h2>'+e(v.label)+'</h2><div class="introVal"><strong>'+e(v.token)+'</strong>'+label(unit[v.unit]||v.unit)+'</div>'+kv('数据角色',roles[v.role])+kv('财务期间',v.period)+kv('有理数值',v.value)+kv('绑定方式',v.normalization||v.match||'原文定位')+heading('来源与上下文','BookOpen')+evidenceHTML(v.context.map(([n])=>n))+checksHTML([['引文审核',c.inputChecks[id]]])+heading('关联命题','CodeXml')+goalsHTML((c.uses[id]||[]).map(n=>c.goals[n]))
 }else if(t==='block'){
    const [i,p,cs,rs,gs]=c.index.trace[id]
    html='<div class="miniHd">'+label('P.'+p)+' #'+i+' '+refLink(i,'打开 PDF')+'</div><p class="quote static">'+e(c.blocks[i][2])+'</p>'+heading('引用本块的陈述 · '+rs.length,'GitBranch')+rowsHTML(rs)+heading('直接供数的命题','Braces')+goalsHTML(gs.map(n=>c.goals[n]))+heading('提取候选','Layers')+cs.map(n=>B('candidate:'+n,'#'+n,'','mini')).join('')
 }else if(t==='candidate'){
    const x=c.index.candidates[id-1]
    html='<div class="miniHd">候选 #'+id+' '+label(x.mapped.length?'已关联':'待确认')+'</div><p class="lead">'+e(x.claim)+'</p><p class="note">'+e(x.disposition[1])+'</p>'+heading('对应陈述','GitBranch')+rowsHTML(x.mapped)+heading('候选引用','BookOpen')+evidenceHTML(x.refs)
 }else if(t==='topic'){
    const x=c.topics[id-1]
    html='<h2>'+e(x.topic)+'</h2><div class="miniHd">'+label(x.current?'完整':'不完整',x.current?'green':'amber')+label(x.strict?'严格直接覆盖':'未达严格覆盖',x.strict?'green':'grey')+'</div>'+checksHTML([['全文 A',[x.a[1],x.a.at(-1)]],['全文 B',[x.b[1],x.b.at(-1)]],['数学覆盖',[x.math[1],x.math.at(-1)]]])+heading('审核命题','Braces')+goalsHTML(x.math[2].map(n=>c.goals[n]))+heading('主题内陈述 · '+x.rows.length,'GitBranch')+rowsHTML(x.rows)
 }
 if(notes.note)html='<button class="memo" data-action="note:'+e(S.item)+'">'+I('StickyNote',16)+e(notes.note)+'</button>'+html
 return detailHeader()+'<div class="inspectBody">'+html+'</div>'
}
function inputCard(name,against){
 const c=S.c,x=c.inputs[name]
 return '<div class="inputCard">'+B('input:'+name,'<b>'+e(x.label)+'</b>'+I('ChevronRight',14),'查看变量','inputName')+'<div class="rowVal"><code>'+e(x.token)+' '+e(unit[x.unit]||x.unit)+'</code>'+refLink(x.block)+'</div><small>'+e(name)+' · '+(against?'对照值':roles[x.role])+'</small></div>'
}
export const leanSingle=g=>'import Init\nnamespace Fidelity.'+S.c.key+'\n'+g.code.map(z=>z[1]).join('\n')+'\nend Fidelity.'+S.c.key+'\n'
export function expanded(g){
 dialog('Lean 4 · '+g.id,'<div class="miniHd">'+status(g)+label(g.strict?'语义与输入充分':'语义或输入待复核',g.strict?'green':'amber')+B('copyCode:'+g.id,I('Copy',14)+' 复制源码','','flat')+'</div><p>'+e(g.meaning)+'</p><pre class="editor">'+leanColor(leanSingle(g))+'</pre>'+heading('内核回执','ShieldCheck')+'<pre class="plain">'+e(g.receipt)+'</pre><p class="note">'+e(g.limits)+'</p>',850)
}
