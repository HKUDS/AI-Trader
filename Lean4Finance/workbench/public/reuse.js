const label={def:'定义',theorem:'定理',lemma:'引理',inductive:'归纳类型',structure:'结构体'}
export function reuse(library,{prose,code,hint,snippet}) {
 const l=library
 const rows=[{title:'本次使用记录',meta:l.key.slice(0,12),html:()=>prose('检索 '+l.modules.length+' 个模块，直接导入 '+l.imports.length+' 个项目模块，使用 '+l.symbols.length+' 个共享声明，其中 '+l.theorems.length+' 条定理或引理。')+hint('使用记录由 Lean 编译后的表达式提取，包含经局部定义传递的依赖。单纯写了 import 不计入复用。')+'<h3>选库请求</h3>'+code(l.query||'自带源码或未发起检索')+'<h3>实际导入</h3>'+code(l.imports.join('\n')||'无项目导入')+'<h3>本次版本</h3>'+code(l.key)}]
 for(const symbol of l.symbols){
   const refs=Object.entries(l.uses).filter(([,x])=>x.all.includes(symbol.name))
   const ids=[...new Set(refs.flatMap(([name])=>snippet(name)?.ids||[]))]
   rows.push({title:symbol.name.split('.').pop(),meta:(label[symbol.kind]||symbol.kind)+' · '+symbol.module.split('.').pop(),ids,text:symbol.name+' '+symbol.code+' '+symbol.keywords,html:()=>hint('来源标注来自本篇引用该声明的代码。请核对原文是否满足定理假设。')+prose('导入方式')+code('import '+symbol.module+'\n#check '+symbol.name)+'<h3>当前版本的声明</h3>'+code(symbol.code)+'<h3>在本篇中的引用</h3>'+refs.map(([target,x])=>prose((x.direct.includes(symbol.name)?'直接 · ':'间接 · ')+target)).join('')})
 }
 return rows
}
export function catalog(data,{modal,e,code}){
 const $=id=>document.getElementById(id)
 const modules=data.modules.map(x=>x.module)
 modal('<h2>金融库 · '+data.entries.length+' 个声明</h2><small>当前版本 '+e(data.key.slice(0,12))+' · '+modules.length+' 个模块</small><div class="libSearch"><input id="libTerm" type="search" placeholder="搜索关键词、类型或声明名"><select id="libModule" aria-label="筛选模块"><option value="">全部模块</option>'+modules.filter(m=>m!=='ResearchCore').map(m=>'<option>'+e(m)+'</option>').join('')+'</select></div><p>统一导入 <b>import ResearchCore</b>。独立扩展按模块名导入。</p><div id="libRows"></div>')
 function render(){
   let parts=$('libTerm').value.toLowerCase().trim().split(/\s+/),mod=$('libModule').value
   let hits=data.entries.filter(v=>(!mod||v.module===mod)&&parts.every(p=>(v.name+' '+v.module+' '+v.keywords+' '+v.signature+' '+label[v.kind]).toLowerCase().includes(p)))
   $('libRows').innerHTML='<small>'+hits.length+' 个匹配</small>'+hits.map(x=>'<details><summary>'+e(x.name)+' · '+e(label[x.kind]||x.kind)+'</summary>'+code('import '+x.module+'\n\n'+x.code)+'</details>').join('')
 }
 $('libTerm').oninput=render;$('libModule').onchange=render;render();$('libTerm').focus()
}
