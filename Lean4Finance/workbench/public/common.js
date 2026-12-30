export const $=id=>document.getElementById(id)
export const e=x=>String(x??'').replace(/[&<>"']/g,k=>'&#'+k.charCodeAt(0)+';')
export const I=(name,n=17,attrs='')=>'<svg width="'+n+'" height="'+n+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" '+attrs+'>'+(window.icons[name]||window.icons.CircleHelp)+'</svg>'
export const button=(action,content,title='',cls='',args='')=>'<button class="'+cls+'" data-action="'+action+'" '+(title?'title="'+e(title)+'" aria-label="'+e(title)+'"':'')+' '+args+'>'+content+'</button>'
export const icon=(a,i,t,n=17,cls='')=>button(a,I(i,n),t,'btnIcon '+cls)
export const label=(txt,tone='grey',ic='')=>'<span class="badge '+tone+'">'+(ic?I(ic,13):'')+e(txt)+'</span>'
export const kv=(a,b)=>'<div class="kv"><span>'+e(a)+'</span><b>'+e(b)+'</b></div>'
export const path=(a,b='')=>a+':'+b
export const split=a=>{let n=a.indexOf(':');return n<0?[a,'']:[a.slice(0,n),a.slice(n+1)]}
export const getJSON=async url=>{const r=await fetch(url);if(!r.ok)throw Error('读取失败 '+r.status);return r.json()}
export const roles={fact:'披露事实',forecast:'预测',assumption:'假设',inference:'推论',mechanism:'业务机制',method:'方法',conclusion:'结论',risk:'风险',reported:'披露值',target:'目标价',return:'回报',quote:'参考价',input:'输入'}
export const pct=(n,d)=>d?(100*n/d).toFixed(1)+'%':'—'
export const val=s=>{const [a,b]=String(s).split('/');return +a/(b===undefined?1:+b)}
export const num=(v,max=4)=>Number.isFinite(+v)?Number(v).toLocaleString('en-US',{maximumFractionDigits:max}):String(v)
export const unit={USDm:'百万美元',USDbn:'十亿美元',USD:'美元',pct:'%',multiple:'倍',sharesM:'百万股',sharesBn:'十亿股',bps:'bps',ratio:'比率',units:''}
export const verdict=z=>label(({F:'完整支持',P:'部分支持',X:'实质错配',M:'遗漏',N:'未表达',R:'局部旁证',B:'口径错配',D:'直接核验'})[z]||z,['F','D'].includes(z)?'green':['X','B'].includes(z)?'red':z==='N'?'grey':'amber')
export const chip=(ic,tone,size=17)=>'<span class="chip '+tone+'">'+I(ic,size)+'</span>'
export const hashshort=s=>s.slice(0,9)+'…'+s.slice(-6)
export const status=g=>g.direction==='prove'?label('命题成立','green','CircleCheck'):label('命题被反证','red','CircleX')
export const safeRead=(k,d)=>{try{return JSON.parse(localStorage.getItem('finlean:'+k))??d}catch{return d}}
export const save=(k,v)=>{try{localStorage.setItem('finlean:'+k,JSON.stringify(v))}catch{notice('浏览器未允许本地存储')}}
let timer
export function notice(text){$('toast').textContent=text;$('toast').classList.add('show');clearTimeout(timer);timer=setTimeout(()=>$('toast').classList.remove('show'),2600)}
export async function copy(text){
 try{await navigator.clipboard.writeText(text);notice('已复制到剪贴板')}catch{
 const ta=document.createElement('textarea');ta.value=text;($('modal').open?$('modal'):document.body).append(ta);ta.select()
 const ok=document.execCommand('copy');ta.remove();notice(ok?'已复制':'请手动选择并复制')
 }}
export function download(name,body,mime='application/json'){
 const url=URL.createObjectURL(new Blob([body],{type:mime})),a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),3000)
}
export function dialog(title,body,width=600){
 const m=$('modal');m.style.setProperty('--width',width+'px')
 m.innerHTML='<div class="modalHeader"><h2>'+e(title)+'</h2>'+icon('close','X','关闭')+'</div><div class="modalBody">'+body+'</div>'
 if(!m.open)m.showModal()
 m.querySelector('.modalBody').scrollTop=0
}
export function leanColor(s){
 return s.split(/(--.*$|\b(?:import|namespace|end|theorem|def|by|decide|Rat|axioms|Init|kernel|set_option)\b|#print|\b\d+\b|[≤≥¬∧]|v_[a-zA-Z0-9_]+|(?:verify_|reject_)[a-zA-Z0-9_]+)/gm).map((x,i)=>i%2?'<span class="'+(x.startsWith('--')?'rem':x.startsWith('v_')?'variable':/^\d/.test(x)?'number':x.startsWith('verify_')||x.startsWith('reject_')?'ident':'key')+'">'+e(x)+'</span>':e(x)).join('')
}
export const S={db:null,c:null,mode:'map',map:'overview',item:'node:rev',goal:null,selected:null,reference:0,collapsed:safeRead('collapsed',false),night:safeRead('night',false),drawer:false,hide:false,focus:false,tab:'detail',search:'',filter:'all',review:safeRead('review',{}),api:{},theme:'',last:{},sourceFrom:'map',topic:0}
export const saved=id=>S.review[S.c.key+'|'+id]||{}
export const star=id=>icon('mark:'+id,'Bookmark',saved(id).star?'移除收藏':'收藏',17,saved(id).star?'marked':'')
export const refLink=(n,title)=>button('pdf:'+n,I('FileText',13)+e(title||'第 '+S.c.blocks[n][0]+' 页')+I('ArrowUpRight',12),'在原始 PDF 中定位','ref')
export const empty=t=>'<div class="empty">'+I('Search',24)+'<span>'+e(t)+'</span></div>'
export const goRow=id=>button('row:'+id,'#'+id,'查看陈述 '+id,'mini')

