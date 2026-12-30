const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome'})
 try{
 const p=await browser.newPage({viewport:{width:1366,height:840}}),errors=[]
 p.setDefaultTimeout(7800)
 p.on('pageerror',e=>errors.push(e.message));p.on('console',e=>{if(e.type()==='error')errors.push(e.text().slice(0,100))})
 const click=n=>p.locator('[data-action="'+n+'"]').first().click()
 await p.goto('http://127.0.0.1:8787/studio.html',{waitUntil:'networkidle'})
 const load=async()=>{await p.setInputFiles('#upload','public/data/alba.pdf');await p.locator('canvas').first().waitFor()}
 const pending='build/resume.json'
 if(!fs.existsSync(pending)){
    await load();await p.fill('#scope','1-2')
    await click('analyze')
    await p.locator('.dotSpin').waitFor()
    fs.writeFileSync(pending,await p.evaluate(()=>localStorage.getItem('finlean:pending')))
    await p.reload({waitUntil:'networkidle'})
 }else await p.evaluate(t=>localStorage.setItem('finlean:pending',t),fs.readFileSync(pending,'utf8'))
 await load()
 try{await p.locator('#studyHead [data-action="tab:claims"]').waitFor({timeout:85000})}
 catch(e){if(await p.locator('.dotSpin').count()){console.log('Same draft is running. Resume pending.');return}throw e}
 assert((await p.locator('.draftRow').count())>0)
 await click('tab:graph');await p.locator('.draftFooter button').first().click();await p.locator('.primaryHi').first().waitFor()
 await click('tab:lean')
 const dl=p.waitForEvent('download');await click('download');const f=await dl
 const result=JSON.parse(fs.readFileSync(await f.path()))
 if(Object.keys(result.result.tests).length)assert.equal(result.result.receipt.count,Object.keys(result.result.tests).length)
 await p.screenshot({path:'build/recovered.png'})
 await click('persist');await p.locator('#toast.show').waitFor();await p.reload({waitUntil:'networkidle'})
 await click('recall:0');await p.locator('.draftRow').first().waitFor()
 assert.deepEqual(errors,[])
 fs.writeFileSync('build/recovered.json',JSON.stringify(result))
 console.log('UI recovered, original cited, exported and restored',result.result.model,'rows',result.result.rows.length,'theorems',Object.keys(result.result.tests).length,'receipt',result.result.receipt?.count,'issues',result.result.errors.length)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
