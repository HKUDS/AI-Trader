const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs')
;(async()=>{
 const b=await chromium.launch({channel:'chrome'})
 const url=process.env.FL_ROOT||'http://127.0.0.1:8787/'
 try{
 const p=await b.newPage({viewport:{width:1440,height:900}}),errors=[]
 p.on('pageerror',x=>errors.push(x.message))
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,130))})
 p.setDefaultTimeout(5000)
 const act=a=>p.locator('[data-action="'+a+'"]').first().click()
 const graph=()=>p.locator('[data-item="node:rev"]').waitFor()
 await p.goto(url,{waitUntil:'networkidle'})
 await graph()
 await p.screenshot({path:'build/FinLean.png'})
 const sizes=[[1536,864],[1280,800],[1024,768],[820,1000],[390,844],[360,780],[1440,900]]
 for(let [width,height] of sizes){
  await p.setViewportSize({width,height});await p.waitForTimeout(185)
  const {visible,over}=await p.evaluate(()=>{
   const holder=document.querySelector('#canvas').getBoundingClientRect()
   const boxes=[...document.querySelectorAll('.graphNode')].map(x=>x.getBoundingClientRect())
   const visible=boxes.every(r=>r.x>=holder.left-1&&r.y>=holder.top-1&&r.right<=holder.right+1&&r.bottom<=holder.bottom+1)
   const over=boxes.flatMap((r,i)=>boxes.slice(i+1).filter(x=>x.left<r.right-1&&x.right>r.left+1&&x.top<r.bottom-1&&x.bottom>r.top+1)).length
   return {visible,over}
  })
  console.log('Layout',width,height,visible,over);assert(visible);assert.equal(over,0)
  await p.screenshot({path:'build/layout'+width+'.png'})
 }
 const r=p.locator('[data-item="node:rev"]');let pos=await r.boundingBox()
 await p.mouse.move(pos.x+43,pos.y+23);await p.mouse.down();await p.mouse.move(pos.x+75,pos.y+47,{steps:6});await p.mouse.up()
 assert((await r.boundingBox()).x>pos.x+10)
 await act('arrange');await act('select:node:rev');await p.locator('.quote').click()
 await p.locator('#b80.primaryHi').waitFor();await act('previousView');await graph();assert(await r.evaluate(x=>x.classList.contains('selected')))
 let nr=0,ng=0
 for(const k of ['alba','henry','iowa','sigma']){
   await act('report:'+k);await p.waitForFunction(x=>location.hash.startsWith('#r='+x),k)
   await act('mode:evidence')
   nr+=await p.evaluate(()=>{let ar=[...document.querySelectorAll('.listed')];for(const b of ar){b.click();const el=document.querySelector('.inspectBody');if(!el||el.textContent.includes('undefined'))throw Error('statement '+b.dataset.item)}return ar.length})
   await act('mode:proof')
   const ids=await p.locator('.listed').evaluateAll(a=>a.map(x=>x.dataset.item.split(':')[1]))
   for(const id of ids){
     await p.evaluate(n=>document.querySelector('[data-action="select:goal:'+n+'"]').click(),id)
     assert((await p.locator('.snippet pre').innerText()).includes(id))
     await p.evaluate(n=>document.querySelector('[data-action="formula:'+n+'"]').click(),id)
     assert.equal(await p.locator('.formulaNode').count(),1)
     assert((await p.locator('.miniInput').count())>=2)
     await p.evaluate(()=>document.querySelector('[data-action="mode:proof"]').click())
     ng++
   }
   await act('mode:coverage');assert.equal(await p.locator('.listed').count(),12)
   await p.locator('.listed').last().click();await act('gaps');await act('close')
   console.log(k,nr,ng)
 }
 assert.equal(nr,1401);assert.equal(ng,103)
 await act('mode:library')
 await p.locator(".thumb img").evaluateAll(nodes=>Promise.all(nodes.map(n=>n.decode())))
 assert(await p.evaluate(()=>Array.from(document.querySelectorAll('.thumb img')).every(i=>i.naturalWidth>0)))
 assert.deepEqual(errors,[])
 console.log('Interactive review OK')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
