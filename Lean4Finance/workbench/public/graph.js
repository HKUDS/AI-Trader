import {S,$,e,I,icon,button as B,label,chip,roles,notice,num,split,unit,val} from './common.js'
import {goalOf,format} from './models.js'
let zoom=1,ox=0,oy=0,w=0,h=0,fit=1,drag=null,panning=false,real={width:0,height:0},moving=null
let position={}
const edgesDefault=[
 ['cloud','rev','driver'],['chip','rev','driver'],['chip','income','story'],['moat','income','story'],['moat','eps','story'],
 ['rev','dcf','story'],['income','dcf','story'],['income','pe','story'],['eps','pe','story'],
 ['dcf','target','gap'],['pe','target','gap']
]
const labels={driver:'业务依据',story:'阅读关联 · 未证明推导',gap:'条件待补',calc:'数值关系',actual:'陈述支持',check:'对照检验'}
export function graphHeader(){
 const parts=[['overview','GitFork','投资主线'],['network','Network','陈述网络'],['formula','SquareFunction','公式依赖']]
 return '<div class="graphBar"><div class="modeTabs">'+parts.map(([k,i,name])=>B('graph:'+k,I(i,15)+name,'',S.map===k?'active':'')).join('')+'</div><div class="barActions">'+icon('arrange','RotateCcw','还原节点布局',16)+icon('structure','ListTree','全部主题',17)+icon('focus',S.focus?'Minimize':'Maximize',S.focus?'退出全屏':'全屏画布',17)+'</div></div>'
}
export function graph(){
 return '<div class="graphArea" id="graphArea">'+graphHeader()+'<div id="canvas"><div id="world"></div><div id="graphName"></div><div class="tools">'+icon('pan','Hand','拖拽画布',16)+'<i></i>'+icon('out','Minus','缩小',15)+B('reset','100%','恢复默认比例','','id="scale"')+icon('in','Plus','放大',15)+'<i></i>'+icon('fit','Scan','适应画布',16)+'</div><div class="legend" id="legend"></div></div></div>'
}
function series(x){
 let min=Math.min(...x.series),max=Math.max(...x.series)
 const pts=x.series.map((v,i)=>[2+94*i/(x.series.length-1),36-32*(v-min)/(max-min)])
 const segs=pts.map((p,j)=>j?'L'+p.join(' '):'M'+p.join(' ')).join(' ')
 const id='fill'+x.id
 let arr=x.series.map((s,n)=>(x.year+n)+(x.year+n<=2025?'A':'E')+' '+num(s)).join(' · ')
 return '<svg class="spark" viewBox="0 0 100 43"><title>'+e(arr)+'</title><defs><linearGradient id="'+id+'" x1="0%" y1="0%" x2="0%" y2="100%"><stop stop-color="currentColor" stop-opacity=".22"/><stop stop-color="currentColor" offset="1" stop-opacity="0"/></linearGradient></defs><path d="'+segs+' L96 42 H2Z" fill="url(#'+id+')"/><path d="'+segs+'" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.6"/><circle cx="96" cy="4" r="3.4" fill="currentColor"/></svg>'
}
function dot(x){return '<i class="mark '+(x.g?(S.c.goals[x.g].direction==='prove'?'green':'red'):'grey')+'"></i>'}
function card(x){
 let c=S.c,r=c.byId[x.row],g=c.goals[x.g],k=x.idx
 let content='<div class="nodeTop">'+chip(x.icon,x.tone,16)+'<b>'+e(x.title)+'</b>'+(g?'<span class="stateIcon '+(g.direction==='prove'?'ok':'no')+'" title="'+(g.direction==='prove'?'相关数值命题成立':'相关数值命题被反证')+'">'+I(g.direction==='prove'?'CircleCheck':'CircleX',15)+'</span>':'')+'</div>'
 if(k<3)content+='<div class="nodeSub"><span>'+e(x.text)+'</span><span class="pageNo">p.'+r.pages[0]+'</span></div>'
 else if(k<6)content+='<div class="metric"><strong>'+e(x.text)+'</strong>'+series(x)+'</div><div class="nodeSub"><span>'+x.period+'</span><span class="pageNo">p.'+c.blocks[c.inputs[x.key].block][0]+'</span></div>'
 else if(k<8)content+='<div class="nodeVal"><strong>'+e(x.text)+'</strong><small>'+e(x.sub)+'</small></div>'
 else content='<div class="endTitle">'+chip('Target','ink',19)+'<div><div>报告目标价</div><strong>'+e(x.text)+'</strong></div></div><div class="endGrade"><b>BUY</b><small>'+e(c.market.upside)+' 空间</small></div>'
 return content
}
function primary(W,H){
 // Fit a readable branching overview. All relationships other than exact data bindings are labeled.
 let totalW=Math.max(646,Math.min(944,W-84)),bw=Math.min(242,Math.round(totalW*.293))
 totalW=Math.min(totalW,bw*3+210)
 let gap=Math.round(Math.min(78,Math.max(35,(H-456)/3))),heights=[82,106,90,78],y0=0,ys=[y0]
 for(let i=0;i<3;i++)ys.push(ys[i]+heights[i]+gap)
 let centers=[bw/2,totalW/2,totalW-bw/2]
 if(W<610){totalW=Math.max(328,W-26);bw=Math.floor((totalW-22)/3);heights=[86,98,86,76];gap=Math.min(64,Math.max(32,Math.floor((H-453)/3)));ys=[0,heights[0]+gap,heights[0]+heights[1]+gap*2,heights[0]+heights[1]+heights[2]+gap*3];centers=[bw/2,totalW/2,totalW-bw/2]}
 const nodes=Object.values(S.c.nodes).map(x=>{
   let i=x.idx,line=i<3?0:i<6?1:i<8?2:3,width=line===3?Math.max(W<610?237:260,bw+46):line===2?bw+(W<610?2:18):bw
   let cx=line<2?centers[i%3]:line===2?totalW*(i===6?.295:.705):centers[1]
   return {id:x.id,x:cx-width/2,y:ys[line],w:width,h:heights[line],cls:'mainNode r'+line,body:card(x),item:'node:'+x.id,title:x.title}
 })
 const edges=edgesDefault.map(arr=>[...arr])
 if(S.c.key==='alba'){edges.find(x=>x[0]==='eps'&&x[1]==='pe')[2]='calc'}
 if(S.c.key==='henry'||S.c.key==='iowa'){edges.find(x=>x[0]==='eps'&&x[1]==='pe')[2]='calc';edges.find(x=>x[0]==='pe'&&x[1]==='target')[2]='story'}
 if(S.c.key==='sigma')edges.find(x=>x[0]==='eps'&&x[1]==='pe')[2]='calc'
 return {nodes,edges,width:totalW,height:ys[3]+heights[3],vertical:true}
}
function excerpt(r){return '<div class="minor">'+e(roles[r.kind]||r.kind)+'<span>#'+r.id+' · p.'+r.pages[0]+'</span></div><div class="excerpt">'+e(r.claim)+'</div>'}
function around(W,H){
 const c=S.c;let root=c.byId[S.anchor]||c.byId[c.nodes.rev.row]
 let nodes=[],edges=[],width=760,cols=[0,270,540],before=root.parents,after=root.children
 function part(xs,col){
    let offset=S.page[col]||0
    if(offset>=xs.length)offset=0
    let group=xs.slice(offset,offset+5)
    group.forEach((id,i)=>{
        let r=c.byId[id],cx=cols[col],cy=246+(i-(group.length-1)/2)*112
        nodes.push({id:'r'+id,item:'row:'+id,x:cx,y:cy,w:220,h:98,body:excerpt(r),cls:'smallNode',title:r.claim})
        if(col===0)edges.push(['r'+id,'r'+root.id,'actual'])
        if(col===2)edges.push(['r'+root.id,'r'+id,'actual'])
    })
    if(col===1)return
    let cap=col?'下游陈述':'上游陈述'
    nodes.push({x:cols[col],y:0,w:220,h:26,id:'cap'+col,cls:'caption',body:cap+' · '+xs.length+(xs.length>5?B('more:'+col,I('ChevronRight',14)+' '+(offset/5+1)+' / '+Math.ceil(xs.length/5),'换一组','micro'):'')})
    if(!xs.length)nodes.push({x:cols[col],y:270,w:220,h:52,id:'null'+col,cls:'caption null',body:'未登记'+cap})
 }
 part(before,0);part([root.id],1);part(after,2)
 return {nodes,edges,width,height:568,vertical:false}
}
function numeric(){
 let c=S.c,g=c.goals[S.anchor]||c.goals[c.nodes.rev.g]
 let nodes=[],edges=[],max=Math.max(g.depends.length,g.against.length),height=Math.max(360,104*max)
 for(let col of [0,2]){
    let ids=col?g.against:g.depends
    ids.forEach((n,i)=>{
      let v=c.inputs[n]
      nodes.push({id:n,item:'input:'+n,x:col?570:0,y:height/2-29+(i-(ids.length-1)/2)*102,w:208,h:90,cls:'miniInput',title:v.label,body:'<div class="minor">'+e(n)+'<span>p.'+c.blocks[v.block][0]+'</span></div><div class="truncate">'+e(v.label)+'</div><strong>'+e(v.token)+' <small>'+e(unit[v.unit]||v.unit)+'</small></strong>'})
      edges.push(col?['formula',n,'check']:[n,'formula','calc'])
    })
    nodes.push({x:col?570:0,y:0,w:208,h:22,id:'hd'+col,cls:'caption',body:col?'对照值':'原始输入'})
 }
 nodes.push({x:262,y:height/2-61,w:252,h:154,id:'formula',item:'goal:'+g.id,body:label(g.direction==='prove'?'成立':'被反证',g.direction==='prove'?'green':'red')+'<div class="exp">'+e(g.expr)+'</div><small>左式 = '+num(val(g.lhs),6)+'</small>',title:g.meaning,cls:'formulaNode'})
 return {nodes,edges,width:778,height,vertical:false}
}
export function draw(fresh=true){
 const cv=$('canvas');if(!cv)return
 w=cv.clientWidth;h=cv.clientHeight
 let data=S.map==='overview'?primary(w,h):S.map==='network'?around(w,h):numeric()
 const {width,height,edges,nodes,vertical}=data;real=data
 for(const n of nodes)if(n.item){
    const pos=position[S.c.key+'|'+S.map+'|'+n.item]
    if(pos){n.x+=pos.x;n.y+=pos.y}
 }
 if(vertical&&['alba','henry','sigma'].includes(S.c.key))edges.push(['income','eps','calc'])
 let paths='',ports=''
 const get=id=>nodes.find(n=>n.id===id)
 const selected=nodes.find(n=>n.item===S.item)?.id
 edges.forEach(([a,b,t],i)=>{
    const A=get(a),B=get(b)
    if(!A||!B)return
    const pos=(arr,x)=>{let ar=arr.map(z=>z[0]),n=ar.indexOf(x);return (n-(ar.length-1)*.5)*Math.min(42,122/ar.length)}
    const dx=pos(edges.filter(x=>x[0]===a&&get(x[0]).cls!==get(x[1]).cls||!vertical&&x[0]===a).map(x=>[x[1]]),b),dy=pos(edges.filter(x=>x[1]===b&&(get(x[0]).cls!==get(x[1]).cls||!vertical)),a)
    let x=A.x+(vertical?A.w/2+dx:A.w),y=A.y+(vertical?A.h:A.h/2+dx*.41),u=B.x+(vertical?B.w/2+dy:0),v=B.y+(vertical?0:B.h/2+dy*.41)
    const lateral=vertical&&a==='income'&&b==='eps'
    if(lateral){x=A.x+A.w;y=A.y+A.h/2;u=B.x;v=B.y+B.h/2}
    const active=a===selected||b===selected
    const line=vertical&&!lateral?'M '+x+' '+y+' C '+x+' '+(y+(v-y)*.54)+' '+u+' '+(v-(v-y)*.54)+' '+u+' '+v:'M '+x+' '+y+' C '+((x+u)/2)+' '+y+' '+((x+u)/2)+' '+v+' '+u+' '+v
    paths+='<path class="edge '+t+(active?' hot':'')+'" d="'+line+'"><title>'+e(A.title+' → '+B.title+' · '+labels[t])+'</title></path>'
    ports+=[[x,y],[u,v]].map(([x,y])=>'<circle class="port '+t+(active?' hot':'')+'" cx="'+x+'" cy="'+y+'" r="3.4"/>').join('')
 })
 const layer=(n)=>'left:'+n.x+'px;top:'+n.y+'px;width:'+n.w+'px;height:'+n.h+'px'
 $('world').innerHTML='<svg class="wires" width="'+width+'" height="'+height+'">'+paths+'</svg>'+nodes.map(n=>n.item?B('select:'+n.item,n.body,n.title,'graphNode '+n.cls+(S.item===n.item?' selected':''),'style="'+layer(n)+'" data-item="'+n.item+'"'):'<div class="'+n.cls+'" style="'+layer(n)+'">'+n.body+'</div>').join('')+'<svg class="ports" width="'+width+'" height="'+height+'">'+ports+'</svg>'
 $('world').style.width=width+'px';$('world').style.height=height+'px'
 $('legend').innerHTML=(vertical?[['story','阅读关联'],['calc','公式引用'],['gap','推导缺口']]:S.map==='network'?[['actual','支持方向 →']]:[['calc','数值输入'],['gap','披露对照']]).map(([t,l])=>'<span><i class="'+t+'"></i>'+l+'</span>').join('')
 $('graphName').innerHTML=vertical?'':S.map==='network'?B('chooseRow',I('Search',14)+' 定位陈述','搜索全部陈述','soft')+'<small>点选切换中心</small>':B('chooseFormula',I('Braces',15)+e((S.c.goals[S.anchor]||S.c.goals[S.c.nodes.rev.g]).id)+I('ChevronDown',14),'切换公式','soft')
 fit=Math.min((w-(w<610?24:38))/width,(h-(w<610?74:92))/height,1.16)
 if(fresh){zoom=Math.max(.46,fit>.98?1:fit);center()}
 else transform()
}
function center(){ox=Math.round((w-real.width*zoom)/2);oy=Math.round((h-real.height*zoom)/2)-16;transform()}
function transform(){
 if(!$('world'))return
 $('world').style.transform='translate('+ox+'px,'+oy+'px) scale('+zoom+')';$('scale').textContent=Math.round(zoom*100)+'%';$('canvas').style.backgroundPosition=ox+'px '+oy+'px'
}
function scaleTo(k,x=w/2,y=h/2){
 k=Math.min(2.4,Math.max(.32,k));ox=x-(x-ox)*k/zoom;oy=y-(y-oy)*k/zoom;zoom=k;transform()
}
export function bindCanvas(){
 let cv=$('canvas');if(!cv)return
 cv.classList.toggle('dragMode',panning);cv.querySelector('[data-action=pan]').classList.toggle('active',panning)
 cv.onwheel=ev=>{ev.preventDefault();let r=cv.getBoundingClientRect();scaleTo(zoom*Math.exp(-ev.deltaY*.0016),ev.clientX-r.left,ev.clientY-r.top)}
 cv.onpointerdown=ev=>{const cardEl=ev.target.closest('.graphNode')
 if(cardEl&&!panning&&ev.button===0){
    const key=S.c.key+'|'+S.map+'|'+cardEl.dataset.item
    moving={first:cardEl,x:ev.clientX,y:ev.clientY,key,start:position[key]||{x:0,y:0},did:false}
    return
 }
 if(ev.target.closest('button')&&!panning||ev.target.closest('.tools,.legend,#graphName'))return
 if(ev.button>1)return
 drag={x:ev.clientX,y:ev.clientY,ox,oy};cv.setPointerCapture(ev.pointerId);cv.classList.add('grab')}
 cv.onpointermove=ev=>{
 if(moving){
    let dx=ev.clientX-moving.x,dy=ev.clientY-moving.y
    if(!moving.did&&Math.hypot(dx,dy)<6)return
    if(!moving.did){moving.did=true;cv.setPointerCapture(ev.pointerId);cv.classList.add('grab')}
    position[moving.key]={x:moving.start.x+dx/zoom,y:moving.start.y+dy/zoom}
    draw(false);return
 }
 if(drag){ox=drag.ox+ev.clientX-drag.x;oy=drag.oy+ev.clientY-drag.y;transform()}}
 cv.onlostpointercapture=cv.onpointercancel=cv.onpointerup=()=>{drag=null;moving=null;cv.classList.remove('grab')}
 cv.onpointerleave=()=>{if(moving&&!moving.did)moving=null}
 cv.ondblclick=ev=>{if(!ev.target.closest('button')){zoom=fit;center()}}
 draw()
}
export function graphAction(a,n){
 if(a==='arrange'){position={};panning=false;let cv=$('canvas');cv.classList.remove('dragMode');cv.querySelector('[data-action=pan]').classList.remove('active');draw(true);return true}
 if(![ 'pan','in','out','fit','reset','more'].includes(a))return false
 if(a==='pan'){panning=!panning;$('canvas').classList.toggle('dragMode',panning);$('canvas').querySelector('[data-action="pan"]').classList.toggle('active',panning)}
 else if(a==='more'){let ids=S.c.byId[S.anchor][+n===0?'parents':'children'];S.page[n]=(S.page[n]+5>=ids.length)?0:S.page[n]+5;draw()}
 else if(a==='in'||a==='out')scaleTo(zoom*(a==='in'?1.17:1/1.17))
 else{zoom=a==='reset'?1:fit;center()}
 return true
}
