const fs=require('fs'),{HyperFormula:HF}=require('hyperformula');
const report={engine:HF.version,books:{}}
for (const file of fs.readdirSync('evidence').filter(x=>x.endsWith('.graph.json'))){
 const g=JSON.parse(fs.readFileSync('evidence/'+file))
 if(!g.meta.formulas)continue
 const map=Object.create(null)
 for(const s of g.meta.sheets)map[s.name]=Array.from({length:s.rows},()=>Array(s.cols).fill(null))
 function at(k){const [,s,c,r]=k.match(/^(.+)!([A-Z]+)(\d+)$/)
  return [s,Number(r)-1,[...c].reduce((i,z)=>i*26+z.charCodeAt(0)-64,0)-1]}
 for(const [k,v] of Object.entries(g.cells)){
    const [s,r,c]=at(k);map[s][r][c]=v.kind!='f'&&typeof v.raw=='string'&&v.raw.startsWith('=')?"'"+v.raw:v.raw
 }
 const engine=HF.buildFromSheets(map,{licenseKey:'gpl-v3',smartRounding:false})
 const cells={},counts={}
 for(const [k,v] of Object.entries(g.cells)){
    if(v.kind!='f')continue
    const [s,row,col]=at(k)
    let val=engine.getCellValue({row,col,sheet:engine.getSheetId(s)})
    const error=!!(val&&typeof val==='object')
    let status=error?(v.blocked?'双侧未得数值':'仅第三方受阻'):v.blocked?'仅本地受阻':(val===v.value||typeof val==='number'&&typeof v.value==='number'&&Math.abs(val-v.value)<=Math.max(1e-8,Math.abs(v.value)*1e-9))?'相符':'差异'
    counts[status]=(counts[status]||0)+1
    cells[k]={val:error?val.value:val,status}
 }
 const key=file.split('.')[0];report.books[key]={cells,counts}
 console.log(key,counts,cells['Valuation output!B52']||'')
 engine.destroy()
}
fs.writeFileSync('evidence/hf.json',JSON.stringify(report,null,2))

const g=JSON.parse(fs.readFileSync('evidence/dd78fcdb8.graph.json')),sheet='Valuation output',rows=[],keys=['B37','B38','B39','B40','B43','B48','B50','B52','B54']
const cut={}
function append(k){
 if(!k.startsWith(sheet+'!'))throw Error(k)
 const obj=g.cells[k],a=k.split('!')[1],r=Number(a.slice(1))-1,c=a.charCodeAt(0)-65
 if(!rows[r])rows[r]=[]
 if(keys.includes(a)){
   rows[r][c]=obj.raw
   for(const dep of obj.direct)append(dep)
 }else{
   const v=obj.kind==='f'?obj.cache:obj.raw
   if(typeof v!=='number')throw Error(k)
   rows[r][c]=v;cut[k]=v
 }
}
keys.forEach(a=>append(sheet+'!'+a))
const hf=HF.buildFromArray(Array.from({length:54},(_,i)=>Array.from({length:14},(_,j)=>rows[i]?.[j]??null)),{licenseKey:'gpl-v3',smartRounding:false})
const local={}
for(const a of keys){
 const val=hf.getCellValue({sheet:0,row:Number(a.slice(1))-1,col:1})
 const cache=g.cells[sheet+'!'+a].cache
 if(typeof val!=='number'||Math.abs(val-cache)>Math.max(1e-8,Math.abs(cache)*1e-9))throw Error(a)
 local[sheet+'!'+a]={val,cache}
}
fs.writeFileSync('evidence/bridge.json',JSON.stringify({cut,local},null,2))
console.log('Cash flow boundary',Object.keys(cut).length,'Original formulas',keys.length,local[sheet+'!B52'])
hf.destroy()
