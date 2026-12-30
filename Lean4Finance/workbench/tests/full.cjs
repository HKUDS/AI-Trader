const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path')
;(async()=>{
 const b=await chromium.launch({channel:'chrome'})
 try{
 const p=await b.newPage({viewport:{width:1440,height:900}}),err=[]
 p.on('pageerror',e=>err.push(e.message))
 p.setDefaultTimeout(9000)
 const base=process.env.FL_ROOT||'http://127.0.0.1:8787/'
 await p.goto(base)
 await p.locator('a[href*="audit.html"]').click()
 await p.waitForSelector('#rows button')
 let file=path.resolve('../corpus/nvidia/raw/aa61c7e85ce6e2a5b1aa539f9c33b4b82b0eebe9f42f3543436f79bf65974f81.pdf')
 if(process.argv[2]==='current'){
   let job=await p.evaluate(async()=>{let token=(await(await fetch('/api/status')).json()).token;return (await(await fetch('/api/full',{headers:{'X-FinLean':token}})).json()).jobs.at(-1)})
   assert.equal(job.id,'u'+path.basename(file,'.pdf'))
   assert(['running','done'].includes(job.status))
   fs.writeFileSync('build/import.json',JSON.stringify(job));console.log(job);return
 }
 if(['upload','resume'].includes(process.argv[2])){
   await p.locator('#upload').click();await p.locator('#file').setInputFiles(file)
   const response=p.waitForResponse(r=>r.url().endsWith('/upload/pdf'))
   await p.locator('#start').click();assert((await response).ok());if(process.argv[2]==='resume'){await p.waitForFunction(()=>document.getElementById('state').textContent.includes('正在审计'));console.log('RESUMED');return};await p.waitForFunction(()=>document.getElementById('state').textContent.includes('原件指纹'));let job={id:new URL(p.url()).hash.slice(1)}
   assert.equal(job.id,'u'+path.basename(file,'.pdf'))
   console.log(job);fs.writeFileSync('build/import.json',JSON.stringify(job));return
 }
 const keys=await p.locator('#cases option').evaluateAll(os=>os.map(i=>i.value))
 let stats=[]
 for(const id of keys){
   await p.goto(base+'audit.html#'+id);await p.reload();await p.waitForSelector('#rows button');assert.equal(await p.locator('#cases').inputValue(),id)
   if(id==='pairmorning')assert((await p.locator('#detail').innerText()).includes('16.647'))
   if(id==='pairzacks'){await p.locator('#rows button').filter({hasText:'冲突 1'}).first().click();assert((await p.locator('#detail').innerText()).includes('Lean 已证'))}
   const count=await p.locator('nav button').count();assert(count>=6)
   let n=0
   for(let i=0;i<count;i++){
     await p.locator('nav button').nth(i).click()
     let first=p.locator('#rows button').first()
     if(!await first.count())continue
     n+=await p.locator('#rows button').count()
     await first.click()
     if(await p.locator('#detail .ref').count()){
       let ref=p.locator('#detail .ref').first();await ref.click()
       assert.equal(await p.locator('#paper .hit').count(),1)
     }
   }
   await p.locator('nav button').nth(2).click()
   if(!id.startsWith('u494')&&id!=='excel')await p.waitForSelector('#paper canvas')
   await p.locator('#download').click()
   const download=p.waitForEvent('download');await p.locator('#json').click()
   const d=JSON.parse(fs.readFileSync(await(await download).path()))
   assert(d.receipt.sha&&d.receipt.count>0&&d.properties)
   await p.locator('#close').click()
   stats.push([id,n,d.receipt.count])
   if(id==='pairzacks'||id==='iowa')await p.screenshot({path:'build/audit-'+id+'.png'})
 }
 for(let width of [1440,1050,820,390,360]){
    await p.setViewportSize({width,height:855})
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'overflow at '+width)
 }
 assert.equal(keys.length,10);assert(!await p.locator('#bench').isDisabled());if(!await p.locator('#bench').isDisabled()){await p.locator('#bench').click();await p.waitForSelector('#content tbody tr');assert.equal(await p.locator('#content>table tbody tr').count(),4)}
 assert.deepEqual(err,[]);fs.writeFileSync('build/full-qa.json',JSON.stringify(stats));console.log(stats)
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)})
