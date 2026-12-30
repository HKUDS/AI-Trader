const ORIGINAL_DOCUMENT = "<!doctype html>\n" + document.documentElement.outerHTML;
const BUNDLE = JSON.parse(document.getElementById('bundle').textContent);
const reports = new Map([['dbs-nov', BUNDLE], ...Object.entries(BUNDLE.cases || {})]);
const requested = new URLSearchParams(location.search).get('report');
const slug = reports.has(requested) ? requested : 'dbs-nov';
const activeReport = reports.get(slug), DATA = activeReport.data;
const webSource = DATA.kind === 'html', extra = slug !== 'dbs-nov';
const el = id => document.getElementById(id);
const esc = text => String(text ?? '').replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const reportPicker = el('reportPicker');
for (const [id, report] of reports) {
 const d=report.data;
 reportPicker.add(new Option((d.kind==='html'?'Phillip':'DBS')+' · '+d.source_date+' · '+(d.theme||'市盈率与评级'),id));
}
reportPicker.value=slug;
reportPicker.onchange=()=>{const u=new URL(location.href);u.searchParams.set('report',reportPicker.value);u.hash='';location.assign(u.href);};
el('reportMeta').textContent='NVIDIA · '+(webSource?'Phillip':'DBS')+' · '+DATA.source_date;
if(extra){
 el('scenario').closest('label').hidden=true;
 el('caseInfo').hidden=false;
 el('caseInfo').innerHTML='<strong>'+esc(DATA.headline)+'</strong><div>'+esc(DATA.limit)+'</div>';
 document.title=DATA.theme+' · NVIDIA 研报联读';
 
 
}
if(webSource){
 el('pdfToolbar').hidden=true;el('pdfLoading').hidden=true;el('paper').hidden=true;
 el('htmlSource').hidden=false;el('pdfScroll').classList.add('web-scroll');
 document.querySelector('.pdf-pane').setAttribute('aria-label','英文公开正文');
 el('docTitle').innerHTML='英文公开正文 <span class="minor">HTML</span>';
 el('downloadPdf').removeAttribute('download');el('downloadPdf').href=DATA.url;el('downloadPdf').textContent='查看发布页';
 el('downloadPdf').target='_blank';el('downloadPdf').rel='noopener noreferrer';
 el('renderState').textContent=DATA.passages.length+' 段正文';
 el('showContext').nextSibling.textContent=' 显示原句语境';
}
const byteArray = encoded => Uint8Array.from(atob(encoded), ch => ch.charCodeAt(0));
const blobUrls = [];
function objectURL(blob) { const url=URL.createObjectURL(blob); blobUrls.push(url); return url; }
const byId = new Map(DATA.entries.map(e => [e.id,e]));
const bySymbol = new Map([...DATA.entries].reverse().map(e => [e.name,e]));
el('auditLink').href='source_audit.html?report='+encodeURIComponent(slug);
el('p0Link').href='review.html?report='+encodeURIComponent(slug)+'#thesis';
const kindLabels = {data:'原文常量',derived:'计算推导',proof:'性质 / 实例证明',model:'项目规则',constructed:'构造反例'};
const state = {module:DATA.modules[0].id,scenario:'baseline',category:'key',search:'',activeIds:[],selected:null,page:1,renderedPage:0,viewport:null,zoom:'1.5',renderEpoch:0,renderTask:null,textLayer:null,pdf:null,pdfjs:null,focusEvidence:null,pendingFocus:false};
let toastTimer, resizeTimer, selectionTimer;
function toast(text) { el('toast').textContent=text; el('toast').hidden=false; clearTimeout(toastTimer); toastTimer=setTimeout(()=>el('toast').hidden=true,1900); }
function colorCode(text) {
 const re=/(--[^\n]*|"(?:\\.|[^"\\])*"|\b(?:def|theorem|structure|inductive|where|deriving|by|if|then|else|let|some|none|true|false|match|with|fun|do|namespace|end|intro|exact|apply|simp|norm_num|rw|rfl|constructor|cases|have|unfold|dsimp|linarith|nlinarith|ring|field_simp|split|try)\b|\b\d+(?:_\d+)*(?:\.\d+)?\b|\b[A-Za-z_][A-Za-z0-9_]*\b)/g;
 let out='',offset=0;
 for (const m of text.matchAll(re)) {
  out+=esc(text.slice(offset,m.index));const t=m[0];const cls=t.startsWith('--')?'comment':t.startsWith('"')?'string':/^\d/.test(t)?'number':/^(def|theorem|structure|inductive|where|deriving|by|if|then|else|let|some|none|true|false|match|with|fun|do|namespace|end|intro|exact|apply|simp|norm_num|rw|rfl|constructor|cases|have|unfold|dsimp|linarith|nlinarith|ring|field_simp|split|try)$/.test(t)?'keyword':'identifier';out+='<span class="syn-'+cls+'"'+(bySymbol.has(t)?' data-symbol="'+esc(t)+'"':'')+'>'+esc(t)+'</span>';offset=m.index+t.length;
 }
 return out+esc(text.slice(offset));
}
function visibleEntries() {
 const q=state.search.toLowerCase();
 return DATA.entries.filter(e=>e.module===state.module && (e.scenario==='global'||e.scenario===state.scenario) &&
  (q ? (e.name+' '+e.label+' '+e.code).toLowerCase().includes(q) : state.category==='key'?e.curated:state.category==='all'||e.category===state.category));
}
function renderEntries() {
 const rows=visibleEntries();el('entryCount').textContent=rows.length+' 项';el('moduleFile').textContent=DATA.modules.find(m=>m.id===state.module).file;
 el('codeList').innerHTML=rows.length ? rows.map(e=>{
  const lines=e.code.split('\n');const long=true;
  const proof=byId.get(e.id+'_checked');
  const jump=proof?'<button class="proof-link" data-proof="'+esc(proof.id)+'">查看证明</button>':'';
  return '<article class="lean-card'+(state.activeIds.includes(e.id)?' active':'')+'" data-entry-id="'+esc(e.id)+'"><div class="card-heading"><span class="tag '+e.category+'">'+kindLabels[e.category]+'</span><button class="pick" data-select="'+esc(e.id)+'" aria-label="定位：'+esc(e.label)+'">'+esc(e.label)+(e.preview?'<span class="result-pill">'+esc(e.preview)+'</span>':'')+'<small>'+esc(e.name)+'</small></button><span class="line-ref">L'+e.start_line+(e.end_line!==e.start_line?'–'+e.end_line:'')+'</span></div><pre class="code-block" data-code-entry="'+esc(e.id)+'"><code>'+lines.map((line,i)=>'<span class="code-line" data-source-line="'+(e.start_line+i)+'"><span class="line-number" aria-hidden="true">'+(e.start_line+i)+'</span><span class="code-text">'+colorCode(line)+'</span></span>').join('')+'</code></pre><div class="card-actions">'+jump+(long?'<button data-expand="'+esc(e.id)+'" aria-expanded="false">展开全文</button>':'')+'<button data-copy="'+esc(e.id)+'">复制代码</button></div></article>';
 }).join(''):'<div class="empty-state">没有匹配的声明。试试切换文件、情景或关键词。</div>';
 requestAnimationFrame(updateExpansionButtons);
}
function updateExpansionButtons(){document.querySelectorAll('.lean-card').forEach(card=>{const code=card.querySelector('.code-block'),button=card.querySelector('[data-expand]');if(button)button.hidden=!card.classList.contains('expanded')&&code.scrollHeight<=code.clientHeight+1;});}
function selectedEvidence() { return [...new Set(state.selected?.source_keys||[])].map(k=>DATA.evidence[k]).filter(Boolean); }
function allLocations() {
 const seen=new Set();const result=[];
 for (const e of selectedEvidence()) for (const loc of e.locations) for (const rect of loc.rects) {
  const context=state.selected.mapping==='context'||e.source_kind==='narrative_context'||(state.selected.module?.includes('Thesis')&&['driver','risk','rating','priorRating','divRule','quoteDate'].includes(e.id))||loc.role==='context';
  if (context&&!el('showContext').checked&&state.selected.mapping!=='context') continue;
  const key=loc.page+'|'+rect.join(',')+'|'+(context?'context':'value');
  if(seen.has(key))continue;seen.add(key);result.push({...loc,rect,context,evidenceId:e.id});
 }
 return result;
}
function updateSummary() {
 const x=state.selected;
 if(x)el('auditLink').href=(x.novKey||x.name?.startsWith('ngref_')||x.name?.startsWith('ngcell_'))?'november_global.html':'source_audit.html?report='+encodeURIComponent(slug)+(x.audit_key?'#'+x.audit_key:'');
 if(!x){el('selectionTitle').textContent='选择一条 Lean 声明';el('selectionNote').textContent='可以点击代码，也可以框选一段代码或一个已知常量名称。';el('mappingTag').textContent='等待选择';el('mappingTag').className='tag none';el('evidenceChips').replaceChildren();el('sourcePages').replaceChildren();el('sourceStatus').textContent='当前没有原文高亮。';el('assumptionDetails').hidden=true;return;}
 const ev=selectedEvidence();const pages=[...new Set(ev.flatMap(e=>e.locations.map(l=>l.page)))].sort((a,b)=>a-b);
 const tag={direct:'直接原文',inputs:'来源输入',context:'相关语境',none:'无逐字原文'}[x.mapping];
 el('mappingTag').textContent=tag;el('mappingTag').className='tag '+(x.mapping==='direct'?'data':x.mapping==='inputs'?'derived':x.mapping==='context'?'context':'none');el('selectionTitle').textContent=x.label;el('selectionNote').textContent=x.note;
 el('evidenceChips').innerHTML=ev.map(e=>'<button data-evidence="'+esc(e.id)+'" title="'+esc(e.quote)+'">'+(webSource?'':('第'+e.locations[0].page+'页 · '))+esc(e.label)+'</button>').join('');
 el('sourcePages').innerHTML=webSource?'':pages.map(p=>'<button data-pdf-page="'+p+'" class="'+(p===state.page?'active':'')+'">第 '+p+' 页 · '+ev.filter(e=>e.locations.some(l=>l.page===p)).length+' 项来源</button>').join('');
 const count=webSource?ev.length:allLocations().filter(l=>l.page===state.page&&!l.context).length;
 el('sourceStatus').textContent=!ev.length?'这条声明是项目规则或构造例，没有对应原文片段。':x.mapping==='context'?'蓝色高亮为原文背景，公式与定理由项目建立。':pages.includes(state.page)?(x.mapping==='direct'?'直接定位原文':'定位推导所用输入')+' · 本页 '+count+' 处核心片段':'当前页没有选中声明的来源，请切换上方来源页。';
 if(webSource)el('sourceStatus').textContent=ev.length?'已定位 '+ev.length+' 项正文依据':'这条共享规则没有逐字对应的原文。';
 if(x.preview)el('selectionNote').textContent='结果 '+x.preview+'。'+x.note;
 if(extra&&x.name?.startsWith('terminalCase'))el('selectionNote').textContent='终值变化 '+x.preview+'。长期增长率为项目假设，现金流按利润修订幅度调整。';
 const assumptions=[...new Set(x.assumption_ids||[])].map(id=>DATA.assumptions[id]).filter(Boolean);
 el('assumptionDetails').hidden=!assumptions.length;el('assumptionCount').textContent=assumptions.length+' 项补充约定 / 情景假设';el('assumptionText').innerHTML=assumptions.map(a=>'<p>'+esc(a.text)+'</p>').join('');
 el('selectionSummary').scrollTop=0;
 document.body.dataset.selectedSymbol=x.name||x.label;document.body.dataset.mapping=x.mapping;
}
function markActive() { document.querySelectorAll('.lean-card').forEach(c=>c.classList.toggle('active',state.activeIds.includes(c.dataset.entryId))); }
function selectEntries(ids,{symbol=null,virtual=null,scrollCode=false}={}) {
 const entries=ids.map(id=>byId.get(id)).filter(Boolean);if(!entries.length&&!virtual)return;
 state.activeIds=ids;state.focusEvidence=null;
 if(virtual)state.selected=virtual;
 else if(symbol){state.selected={...symbol,label:'符号 · '+symbol.name,note:symbol.note+' 此处定位选中的符号；证明展开列表中出现该符号，不等于整条计算依赖它。'};}
 else if(entries.length===1)state.selected=entries[0];
 else state.selected={label:'选中 '+entries.length+' 条 Lean 声明',name:'multiple',source_keys:[...new Set(entries.flatMap(e=>e.source_keys))],assumption_ids:[...new Set(entries.flatMap(e=>e.assumption_ids))],mapping:entries.every(e=>e.mapping==='direct')?'direct':'inputs',note:'合并显示所选声明可追溯的输入；构造例和项目规则没有被赋予虚构的原文位置。'};
 markActive();updateSummary();
 if(scrollCode)requestAnimationFrame(()=>{
  const card=[...document.querySelectorAll('.lean-card')].find(c=>c.dataset.entryId===ids[0]);
  if(!card)return;
  const list=el('codeList'),b=card.getBoundingClientRect(),v=list.getBoundingClientRect();
  list.scrollTop=Math.max(0,list.scrollTop+b.top-v.top-Math.max(0,(list.clientHeight-b.height)/2));
 });
 if(webSource){renderArticle();history.replaceState(null,'','#'+encodeURIComponent(state.selected.novKey||state.selected.name||'selection'));return;}
 const locs=allLocations();let page=state.page;
 if(locs.length&&!locs.some(l=>l.page===page))page=locs[0].page;
 if(state.renderedPage!==page||state.page!==page)void renderPage(page,true);else{drawHighlights();focusHighlight();}
 history.replaceState(null,'','#'+encodeURIComponent(state.selected.novKey||state.selected.name||'selection'));
}
function virtualField(word) {
 if(extra || DATA.modules.slice(2).some(m=>m.id===state.module))return null;
 const base={name:word,label:'模型字段 · '+word,assumption_ids:[],category:'model',mapping:'none',source_keys:[],note:'此字段是项目模型的参数，不是直接抽取的原文数字。'};
 if(['funding','readiness'].includes(word))return {...base,mapping:'context',source_keys:['claim:conversion_condition'],note:'原文提出客户资金与部署条件，但没有给出乘法系数。高亮仅显示这一限定语，系数属于补充假设。'};
 if(word==='priorWeight')return {...base,note:'1/12 与 11/12 是按均匀月份假设建立的财年转换权重，研报没有对应的数值片段。'};
 if(word==='dividend')return {...base,note:'当前情景将股息设为0，是补充假设，不能当作研报给出的股息预测。'};
 if(word==='dilutedShares')return {...base,mapping:'inputs',source_keys:['marketCap','price'],note:'高亮是计算当期股数代理所用的市值与股价。把代理用于未来加权稀释股数，是额外假设。'};
 if(['opportunity','capacity'].includes(word))return {...base,mapping:'inputs',source_keys:['revenue28'],note:'基准情景用报告收入预测校准该参数；高亮不是原文独立披露的需求机会或产能数字。'};
 if(word==='netMargin')return {...base,mapping:'inputs',source_keys:['profit28','revenue28'],note:'模型净利率由净利润/收入校准。高亮显示这两个输入，不把校准结果冒充原表另列的净利率。'};
 if(word==='pricing')return {...base,note:'价格因子是情景参数；原报告没有提供该聚合乘法系数。'};
 return null;
}
function readCodeSelection() {
 const selection=window.getSelection();if(!selection||selection.isCollapsed||!selection.rangeCount)return;
 const range=selection.getRangeAt(0);const list=el('codeList');
 if(!list.contains(range.startContainer)||!list.contains(range.endContainer))return;
 const text=selection.toString().trim();if(!text)return;
 const ids=[...list.querySelectorAll('.code-block')].filter(p=>range.intersectsNode(p)).map(p=>p.dataset.codeEntry);
 if(!ids.length)return;
 const symbol=/^[A-Za-z_][A-Za-z0-9_]*$/.test(text)?(byId.get(state.module+'.'+text)||bySymbol.get(text)):null;
 const field=/^[A-Za-z_][A-Za-z0-9_]*(?:\s*:=\s*[\s\S]*)?$/.test(text)?virtualField(text.split(/\s*:=/)[0]):null;
 selectEntries(ids,{symbol,virtual:symbol?null:field});
}
function renderArticle(){
 const article=el('htmlSource'), scroll=el('pdfScroll'), old=scroll.scrollTop;
 const refs=selectedEvidence();
 article.innerHTML='<div class="paper-meta">PHILLIP SECURITIES RESEARCH · '+esc(DATA.source_date)+'</div><h3>'+esc(DATA.title)+'</h3><p class="web-note">英文公开正文 · 依原段落重排，未取得完整 PDF</p>';
 let focus=null,first=null;
 DATA.passages.forEach((passage,index)=>{
  const p=document.createElement('p');p.lang='en';p.dataset.block=passage.id;
  const startPoints=new Set([0,passage.text.length]), ranges=[];
  for(const ref of refs)for(const loc of ref.locations){
   if(loc.block!==passage.id || (loc.role==='context'&&!el('showContext').checked))continue;
   const [start,end]=loc.span;startPoints.add(start);startPoints.add(end);ranges.push({start,end,id:ref.id,context:loc.role==='context'});
  }
  const cuts=[...startPoints].sort((a,b)=>a-b);
  for(let j=1;j<cuts.length;j++){
   const start=cuts[j-1],end=cuts[j],text=passage.text.slice(start,end);
   const hits=ranges.filter(x=>x.start<=start && end<=x.end);
   const hit=hits.find(x=>!x.context)||hits[0];
   if(!hit){p.append(document.createTextNode(text));continue;}
   const mark=document.createElement('mark');mark.textContent=text;mark.dataset.evidenceId=hit.id;
   mark.className=hit.context||state.selected?.mapping==='context'||(state.selected?.module?.includes('Thesis')&&['driver','risk','rating','priorRating'].includes(hit.id))?'context':state.selected.mapping==='direct'?'direct':'derived';
   if(!hit.context){first ||= mark;if(state.focusEvidence===hit.id){focus=mark;mark.classList.add('focused');}}
   p.append(mark);
  }
  article.append(p);
 });
 scroll.scrollTop=old;
 const dest=focus||first;
 if(dest)scroll.scrollTo({top:scroll.scrollTop+dest.getBoundingClientRect().top-scroll.getBoundingClientRect().top-scroll.clientHeight*.36,behavior:'instant'});
}
function drawHighlights() {
 if(webSource){renderArticle();return;}
 const layer=el('highlightLayer');if(!layer||!state.viewport)return;
 layer.replaceChildren();const pageInfo=DATA.pages.find(p=>p.number===state.renderedPage);if(!pageInfo)return;
 for(const loc of allLocations().filter(l=>l.page===state.renderedPage)) {
  const [x0,y0,x1,y1]=loc.rect;const v=state.viewport.convertToViewportRectangle([x0,pageInfo.height-y1,x1,pageInfo.height-y0]);
  const left=Math.min(v[0],v[2]),top=Math.min(v[1],v[3]),width=Math.abs(v[2]-v[0]),height=Math.abs(v[3]-v[1]);const pad=loc.context?1:1.5;
  const node=document.createElement('div');node.className='highlight '+(loc.context?'context':state.selected?.mapping==='direct'?'direct':'derived')+(state.focusEvidence===loc.evidenceId?' active-evidence':'');node.dataset.evidenceId=loc.evidenceId;node.dataset.page=String(loc.page);node.dataset.sourceRect=loc.rect.join(',');node.setAttribute('aria-label',loc.label);node.style.cssText=`left:${left-pad}px;top:${top-pad}px;width:${width+2*pad}px;height:${height+2*pad}px;`;layer.append(node);
 }
 document.body.dataset.highlightCount=String(layer.childElementCount);
}
function focusHighlight() {
 const layer=el('highlightLayer');if(!layer)return;
 const target=(state.focusEvidence?[...layer.children].find(n=>n.dataset.evidenceId===state.focusEvidence&&!n.classList.contains('context')):null)||layer.querySelector('.highlight:not(.context)')||layer.firstElementChild;
 if(!target)return;const scroller=el('pdfScroll'),b=target.getBoundingClientRect(),v=scroller.getBoundingClientRect();
 const top=scroller.scrollTop+b.top-v.top-(scroller.clientHeight-b.height)*.38;
 const left=scroller.scrollLeft+b.left-v.left-(scroller.clientWidth-b.width)/2;
 scroller.scrollTo({top:Math.max(0,top),left:Math.max(0,left),behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
}
async function renderPage(number,focus=false) {
 state.page=Math.max(1,Math.min(DATA.pages.length,Number(number)||1));el('pageNumber').value=state.page;el('prevPage').disabled=state.page===1;el('nextPage').disabled=state.page===DATA.pages.length;updateSummary();
 if(!state.pdf){state.pendingFocus=focus;return;}
 const epoch=++state.renderEpoch,pageNum=state.page;el('highlightLayer')?.replaceChildren();document.body.dataset.highlightCount='0';state.renderTask?.cancel();state.textLayer?.cancel();el('renderState').textContent='正在绘制第 '+pageNum+' 页';el('paper').classList.add('busy');
 try {
  const page=await state.pdf.getPage(pageNum);if(epoch!==state.renderEpoch)return;
  const base=page.getViewport({scale:1});const padding=parseFloat(getComputedStyle(el('pdfScroll')).paddingLeft)+parseFloat(getComputedStyle(el('pdfScroll')).paddingRight);const fit=Math.max(.25,(el('pdfScroll').clientWidth-padding)/base.width);const scale=state.zoom==='fit'?fit:Number(state.zoom)*96/72;const viewport=page.getViewport({scale});const ratio=Math.min(window.devicePixelRatio||1,2.5);
  const canvas=document.createElement('canvas');canvas.setAttribute('aria-label','原始研报 PDF 第 '+pageNum+' 页');canvas.width=Math.ceil(viewport.width*ratio);canvas.height=Math.ceil(viewport.height*ratio);canvas.style.width=viewport.width+'px';canvas.style.height=viewport.height+'px';const ctx=canvas.getContext('2d',{alpha:false});
  state.renderTask=page.render({canvasContext:ctx,viewport,transform:ratio!==1?[ratio,0,0,ratio,0,0]:null});await state.renderTask.promise;if(epoch!==state.renderEpoch)return;
  const text=document.createElement('div');text.className='textLayer';text.style.setProperty('--scale-factor',viewport.scale);const layer=document.createElement('div');layer.className='highlight-layer';layer.id='highlightLayer';
  state.viewport=viewport;state.renderedPage=pageNum;const paper=el('paper');paper.style.width=viewport.width+'px';paper.style.height=viewport.height+'px';paper.style.setProperty('--scale-factor',viewport.scale);paper.replaceChildren(canvas,text,layer);paper.classList.remove('busy');el('pdfLoading').hidden=true;el('pdfError').hidden=true;
  state.textLayer=new state.pdfjs.TextLayer({textContentSource:page.streamTextContent(),container:text,viewport});
  try{await state.textLayer.render();}catch(error){if(error.name!=='AbortException')console.warn('PDF text selection layer unavailable',error.message);}
  if(epoch!==state.renderEpoch)return;drawHighlights();el('renderState').textContent='第 '+pageNum+' 页 · '+Math.round(scale*72/96*100)+'%';document.body.dataset.pdfReady='true';document.body.dataset.renderedPage=String(pageNum);
  if(focus||state.pendingFocus){state.pendingFocus=false;requestAnimationFrame(focusHighlight);}else el('pdfScroll').scrollTo({top:0,left:0});
 }catch(error){if(error.name==='RenderingCancelledException'||epoch!==state.renderEpoch)return;el('paper').classList.remove('busy');el('pdfLoading').hidden=true;el('pdfError').hidden=false;el('pdfError').textContent='PDF 显示失败：'+error.message+'。可使用上方“下载原始 PDF”查看原文件。';el('renderState').textContent='绘制失败';console.error(error);}
}
function selectEvidence(id) { const e=DATA.evidence[id];if(!e)return;state.focusEvidence=id;if(webSource){renderArticle();return;}const page=e.locations[0].page;if(page!==state.renderedPage||page!==state.page)void renderPage(page,true);else{drawHighlights();focusHighlight();} }

el('codeList').addEventListener('click',async event=>{
 const jump=event.target.closest('[data-proof]');if(jump){openDeclaration(byId.get(jump.dataset.proof));return;}
 const copy=event.target.closest('[data-copy]');if(copy){const entry=byId.get(copy.dataset.copy);try{await navigator.clipboard.writeText(entry.code);toast('已复制 Lean 代码');}catch{const text=document.createElement('textarea');text.value=entry.code;document.body.append(text);text.select();const ok=document.execCommand('copy');text.remove();toast(ok?'已复制 Lean 代码':'请选择代码后复制');}return;}
 const expand=event.target.closest('[data-expand]');if(expand){const card=expand.closest('.lean-card');card.classList.toggle('expanded');expand.textContent=card.classList.contains('expanded')?'收起全文':'展开全文';expand.setAttribute('aria-expanded',String(card.classList.contains('expanded')));return;}
 const pick=event.target.closest('[data-select]');if(pick){clearTimeout(selectionTimer);window.getSelection()?.removeAllRanges();selectEntries([pick.dataset.select]);return;}
 const card=event.target.closest('.lean-card'),symbol=event.target.closest('[data-symbol]');if(card&&window.getSelection()?.isCollapsed)selectEntries([card.dataset.entryId],{symbol:symbol?(byId.get(state.module+'.'+symbol.dataset.symbol)||bySymbol.get(symbol.dataset.symbol)):null});
});
el('codeList').addEventListener('mouseup',event=>{if(!event.target.closest('.code-block'))return;clearTimeout(selectionTimer);selectionTimer=setTimeout(readCodeSelection,20);});
el('codeList').addEventListener('keyup',readCodeSelection);
el('clearSelection').addEventListener('click',()=>{state.selected=null;state.activeIds=[];state.focusEvidence=null;markActive();updateSummary();drawHighlights();history.replaceState(null,'',location.pathname+location.search);});
el('evidenceChips').addEventListener('click',e=>{const b=e.target.closest('[data-evidence]');if(b)selectEvidence(b.dataset.evidence);});
el('sourcePages').addEventListener('click',e=>{const b=e.target.closest('[data-pdf-page]');if(b){state.focusEvidence=null;void renderPage(Number(b.dataset.pdfPage),true);}});
el('prevPage').addEventListener('click',()=>void renderPage(state.page-1));el('nextPage').addEventListener('click',()=>void renderPage(state.page+1));el('pageNumber').addEventListener('change',()=>void renderPage(el('pageNumber').value));el('pageNumber').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();void renderPage(el('pageNumber').value);}});el('zoom').addEventListener('change',()=>{state.zoom=el('zoom').value;void renderPage(state.page,true);});el('showContext').addEventListener('change',()=>{updateSummary();drawHighlights();});
el('search').addEventListener('input',()=>{state.search=el('search').value;renderEntries();});el('category').addEventListener('change',()=>{state.category=el('category').value;renderEntries();});el('scenario').addEventListener('change',()=>{state.scenario=el('scenario').value;renderEntries();const entry=bySymbol.get(state.scenario+'_target');if(entry)selectEntries([entry.id],{scrollCode:true});});
function updateP0Module(index){
 for(const [i,id] of ['reportModule','coreModule','p0Module','p0Core','auditModule','auditCore','ngTab','ngTable','ngCore'].entries()){
  el(id).classList.toggle('active',i===index);el(id).setAttribute('aria-pressed',String(i===index));
 }
 el('scenario').closest('label').hidden=extra||index!==0;
 if(extra){el('caseInfo').querySelector('strong').textContent=index>=4?'原文审计 · 仅验证列明前提下的局部命题':index>=2?DATA.p0_note:DATA.headline;}
 if(!extra){el('auditLink').textContent=index>=6?'全局审计':'原文审计';if(index>=6)el('auditLink').href='november_global.html';}
 el('proofBadge').textContent=index>=6?DATA.novCount+' 条全局定理已核验':index===4?DATA.audit_count+' 条审计定理已核验':index===5?'共享审计规则已核验':index===2?DATA.p0_count+' 条 P0 实例定理已核验':index===3?'P0 共享规则已核验':DATA.proof_count+(extra?' 条实例定理已核验':' 条定理已核验');
}
if(!extra)for(const [id,name] of [['ngTab','no_original'],['ngTable','rule'],['ngCore','World']]){
  el(id).hidden=false;el(id).onclick=()=>openDeclaration(byId.get(DATA.novSymbols['ng_'+name]));
}
el('auditModule').onclick=()=>openDeclaration(bySymbol.get(DATA.audit_start));
el('auditCore').onclick=()=>openDeclaration(byId.get('ResearchCore.SourceAudit.Forced'));
el('p0Module').onclick=()=>openDeclaration(bySymbol.get('make'));
el('p0Core').onclick=()=>openDeclaration(bySymbol.get('boundary'));
function changeModule(index){updateP0Module(index);state.module=DATA.modules[index].id;el('reportModule').classList.toggle('active',index===0);el('reportModule').setAttribute('aria-pressed',String(index===0));el('coreModule').classList.toggle('active',index===1);el('coreModule').setAttribute('aria-pressed',String(index===1));el('scenario').disabled=index===1;state.search='';el('search').value='';state.category='key';el('category').value='key';renderEntries();const entry=extra?(index===0?bySymbol.get(DATA.initial):bySymbol.get(slug==='dbs-may'?'rolledBook':'marginFactor')):bySymbol.get(index===0?'src_multiple':'revenue');selectEntries([entry.id],{scrollCode:true});}
el('reportModule').addEventListener('click',()=>changeModule(0));el('coreModule').addEventListener('click',()=>changeModule(1));
function saveBlob(blob,name){const a=document.createElement('a');a.href=objectURL(blob);a.download=name;a.click();}
el('downloadHtml').addEventListener('click',()=>saveBlob(new Blob([ORIGINAL_DOCUMENT],{type:'text/html;charset=utf-8'}),'NVIDIA-Lean-'+DATA.source_date+'.html'));
el('downloadLean').addEventListener('click',()=>{const module=DATA.modules.find(m=>m.id===state.module);saveBlob(new Blob([module.source],{type:'text/plain;charset=utf-8'}),module.file.split('/').pop());});
let dragging=false;const divider=el('divider');
function setSplit(value){const mobile=matchMedia('(max-width:760px)').matches,w=el('workspace').clientWidth;const lo=mobile?30:Math.max(30,340/w*100),hi=mobile?70:Math.min(70,(w-368)/w*100);value=Math.min(hi,Math.max(lo,value));divider.setAttribute('aria-valuemin',String(Math.ceil(lo)));divider.setAttribute('aria-valuemax',String(Math.floor(hi)));document.documentElement.style.setProperty('--split',value+'%');divider.setAttribute('aria-valuenow',String(Math.round(value)));}
divider.addEventListener('pointerdown',e=>{dragging=true;divider.setPointerCapture(e.pointerId);document.body.classList.add('dragging');});divider.addEventListener('pointermove',e=>{if(!dragging)return;const b=el('workspace').getBoundingClientRect(),mobile=matchMedia('(max-width:760px)').matches;setSplit(100*(mobile?(e.clientY-b.top)/b.height:(e.clientX-b.left)/b.width));});
function stopDrag(){dragging=false;document.body.classList.remove('dragging');}divider.addEventListener('pointerup',stopDrag);divider.addEventListener('pointercancel',stopDrag);divider.addEventListener('dblclick',()=>setSplit(50));divider.addEventListener('keydown',e=>{if(['ArrowLeft','ArrowUp','ArrowRight','ArrowDown','Home'].includes(e.key)){e.preventDefault();setSplit(e.key==='Home'?50:Number(divider.getAttribute('aria-valuenow'))+(['ArrowLeft','ArrowUp'].includes(e.key)?-5:5));}});
new ResizeObserver(()=>{requestAnimationFrame(updateExpansionButtons);clearTimeout(resizeTimer);divider.setAttribute('aria-orientation',matchMedia('(max-width:760px)').matches?'horizontal':'vertical');if(state.pdf&&state.zoom==='fit')resizeTimer=setTimeout(()=>void renderPage(state.page,true),180);}).observe(el('pdfScroll'));

el('proofBadge').textContent=DATA.proof_count+(extra?' 条实例定理已核验':' 条定理已核验');el('pageTotal').textContent='/ '+DATA.pages.length;el('pageNumber').max=DATA.pages.length;el('scenario').innerHTML=Object.entries(DATA.scenario_labels).map(([key,label])=>'<option value="'+key+'">'+esc(label)+'</option>').join('');
const rawPdf=webSource?null:byteArray(activeReport.pdf);
if(!webSource){el('downloadPdf').href=objectURL(new Blob([rawPdf],{type:'application/pdf'}));el('downloadPdf').download='NVIDIA-DBS-'+DATA.source_date+'.pdf';}
function hashName(){try{return decodeURIComponent(location.hash.slice(1));}catch{return '';}}
function openDeclaration(entry){updateP0Module(DATA.modules.findIndex(m=>m.id===entry.module));state.module=entry.module;const report=state.module===DATA.modules[0].id;el('reportModule').classList.toggle('active',report);el('reportModule').setAttribute('aria-pressed',String(report));el('scenario').disabled=!report;if(entry.scenario!=='global'){state.scenario=entry.scenario;el('scenario').value=state.scenario;}state.search='';el('search').value='';state.category=entry.curated?'key':'all';el('category').value=state.category;renderEntries();selectEntries([entry.id],{scrollCode:true});}
function followAuditHash(){
 const name=hashName();
 if(!webSource&&(bySymbol.get(name)?.module===DATA.modules[4].id||(!extra&&name.startsWith('ng')))){
  state.zoom='fit';el('zoom').value='fit';
 }
 if(!extra&&Object.hasOwn(DATA.novSymbols,name)){openDeclaration(byId.get(DATA.novSymbols[name]));return;}
 if(Object.hasOwn(DATA.audit_ref,name)){
   const idx=name.startsWith('ng')?7:4;updateP0Module(idx);state.module=DATA.modules[idx].id;state.search='';el('search').value='';state.category='key';el('category').value='key';renderEntries();
   selectEntries([],{virtual:DATA.audit_ref[name]});return;
 }
 openDeclaration(bySymbol.get(name)||bySymbol.get(DATA.initial||'src_multiple'));
}
followAuditHash();
window.addEventListener('hashchange',followAuditHash);
if(!webSource)try {
 const libUrl=objectURL(new Blob([byteArray(BUNDLE.pdfjs)],{type:'text/javascript'}));const workerUrl=objectURL(new Blob([byteArray(BUNDLE.worker)],{type:'text/javascript'}));state.pdfjs=await import(libUrl);const worker=new Worker(workerUrl,{type:'module'});state.pdfjs.GlobalWorkerOptions.workerPort=worker;
 state.pdf=await state.pdfjs.getDocument({data:rawPdf,isEvalSupported:false,useSystemFonts:true,useWorkerFetch:false}).promise;
 if(state.pdf.numPages!==DATA.pages.length)throw new Error('原始 PDF 页数与定位数据不一致');
 await renderPage(state.page,true);
 window.addEventListener('beforeunload',()=>{worker.terminate();blobUrls.forEach(url=>URL.revokeObjectURL(url));});
}catch(error){el('pdfLoading').hidden=true;el('pdfError').hidden=false;el('pdfError').textContent='无法启动 PDF 查看器：'+error.message+'。原始文件已内嵌，可点击“下载原始 PDF”。';el('renderState').textContent='加载失败';console.error(error);}
