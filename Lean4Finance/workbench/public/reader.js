import {S,$,I,icon,e,button as B,notice,label,split} from './common.js'
import {getRefs,goalOf,titleItem} from './models.js'
const cache=new Map()
let page=1,scale=1,active=null,rev=0,task=null,filename=null
export async function doc(key){
 if(!cache.has(key)){
   cache.set(key,(async()=>{
    let pdf=await import('./assets/pdf.min.mjs')
    pdf.GlobalWorkerOptions.workerSrc=new URL('./assets/pdf.worker.min.mjs',import.meta.url).href
    return await pdf.getDocument({url:'data/'+key+'.pdf',isEvalSupported:false,useSystemFonts:true}).promise
   })())
 }
 return cache.get(key)
}
export function resetPDF(){page=1;scale=1;active=null;filename=null}
export function point(n){
 if(filename!==S.c.key){scale=1;filename=S.c.key}
 if(n!=null&&S.c.blocks[n]){page=S.c.blocks[n][0];active=n}
}
const total=()=>S.c.counts.pages
export function reader(){
 return '<div class="reader" id="reader"><div class="readerBar"><div class="line">'+icon('prevPage','ChevronLeft','上一页')+'<input type="number" id="page" value="'+page+'" min="1" max="'+total()+'" aria-label="页码"><span>/ '+total()+'</span>'+icon('nextPage','ChevronRight','下一页')+'</div><div class="line">'+icon('pdfOut','Minus','缩小')+B('pdfFit',Math.round(scale*100)+'%','恢复适宽','zoomText','id="pdfScale"')+icon('pdfIn','Plus','放大')+icon('pdfFit','Scan','适合页宽')+'</div><div class="line">'+icon('marks',S.suppress?'EyeOff':'Highlighter',S.suppress?'显示标注':'隐藏标注',17,S.suppress?'':'active')+'<a class="btnIcon" href="data/'+S.c.key+'.pdf" target="_blank" title="打开原件">'+I('ExternalLink')+'</a></div></div>'+
 '<div id="evidenceNav"></div><div id="viewer"><div class="empty">加载原文…</div></div><div id="readerFoot"></div></div>'
}
function marked(){
 const r=new Set(getRefs());if(active!==null)r.add(active)
 return [...r].filter(v=>S.c.blocks[v]).sort((a,b)=>a-b)
}
function nav(){
 if(!$('reader'))return
 let refs=marked(),pages=[...new Set(refs.map(n=>S.c.blocks[n][0]))]
 $('page').value=page;$('pdfScale').textContent=Math.round(scale*100)+'%'
 $('evidenceNav').innerHTML=B('previousView',I('ArrowLeft',13)+' 返回','回到打开原文前的视图','mini')+'<b>'+I('Link2',15)+' 关联页</b>'+pages.map(p=>B('page:'+p,'P.'+p,'跳转至第 '+p+' 页','mini '+(page===p?'active':''))).join('')+'<span>'+refs.length+' 个引用块</span>'
 $('readerFoot').innerHTML='<span>第 '+page+' 页 · '+S.c.index.trace.filter(x=>x[1]===page).length+' 个文本块</span><span>点击文字反查陈述与公式</span>'
}
export async function renderPDF(align=true){
 if(!$('reader'))return
 const seq=++rev,key=S.c.key,p=page;nav()
 if(task){task.cancel();task=null}
 try{
 const pdf=await doc(key),pg=await pdf.getPage(p)
 if(seq!==rev||!$('reader'))return
 let area=$('viewer'),std=pg.getViewport({scale:1}),k=Math.max(230,area.clientWidth-(area.clientWidth>500?66:24))/std.width*scale
 const viewport=pg.getViewport({scale:k}),dpr=Math.min(2.6,Math.max(1.5,window.devicePixelRatio||1)),paper=document.createElement('div')
 paper.className='paper';paper.style.width=viewport.width+'px';paper.style.height=viewport.height+'px'
 const cv=document.createElement('canvas')
 cv.width=Math.round(viewport.width*dpr);cv.height=Math.round(viewport.height*dpr);cv.style.width='100%';cv.style.height='100%';paper.append(cv)
 task=pg.render({canvasContext:cv.getContext('2d'),viewport,transform:[dpr,0,0,dpr,0,0]});await task.promise;task=null
 if(seq!==rev||!$('reader'))return
 let refs=marked(),html=''
 for(const [i,pno] of S.c.index.trace){
    if(pno!==p)continue
    let [x,y,u,v]=S.c.blocks[i][1],selected=!S.suppress&&refs.includes(i),cls=selected?(active===i?'primaryHi':'secondaryHi'):''
    html+='<button data-action="block:'+i+'" id="b'+i+'" title="#'+i+' · '+e(S.c.blocks[i][2])+'" aria-label="原文块 '+i+'" class="pdfBlock '+cls+'" style="left:'+(x*k-1)+'px;top:'+(y*k-1)+'px;width:'+Math.max(3,(u-x)*k+2)+'px;height:'+((v-y)*k+2)+'px"></button>'
 }
 paper.insertAdjacentHTML('beforeend',html)
 const sx=area.scrollLeft,sy=area.scrollTop
 area.replaceChildren(paper)
 if(!align){area.scrollTo(sx,sy);return}
 const hit=active!==null&&$('b'+active)||paper.querySelector('.secondaryHi')
 if(hit){area.scrollTop=Math.max(0,hit.offsetTop-area.clientHeight*.32);area.scrollLeft=Math.max(0,hit.offsetLeft-area.clientWidth*.36)}
 else area.scrollTo(0,0)
 }catch(x){
    if(x.name==='RenderingCancelledException'||seq!==rev)return
    if($('viewer'))$('viewer').innerHTML='<div class="empty">无法加载本页。<a href="data/'+key+'.pdf" target="_blank">查看原始 PDF</a></div>'
 }
}
export function pdfAction(a,n){
 if(!['prevPage','nextPage','page','pdfIn','pdfOut','pdfFit','marks'].includes(a))return false
 if(a==='marks'){
    S.suppress=!S.suppress
    const b=$('reader').querySelector('[data-action=marks]');b.classList.toggle('active',!S.suppress)
    b.innerHTML=I(S.suppress?'EyeOff':'Highlighter');b.title=S.suppress?'显示标注':'隐藏标注';renderPDF(false);return true
 }
 if(['pdfIn','pdfOut','pdfFit'].includes(a))scale=a==='pdfFit'?1:Math.max(.5,Math.min(2.8,scale+(a==='pdfIn'?.2:-.2)))
 else{
    let r=a==='page'?Number(n):page+(a==='prevPage'?-1:1)
    if(!Number.isInteger(r)||r<1||r>total()){nav();notice('已到页码边界');return true}
    page=r;active=getRefs().find(i=>S.c.blocks[i][0]===r)??null
 }
 renderPDF();return true
}
