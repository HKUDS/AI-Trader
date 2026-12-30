const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 for(let width of [1440,390]){
 const p=await browser.newPage({viewport:{width,height:900}}),errors=[]
 p.on('pageerror',x=>errors.push(String(x)))
 await p.goto(require('url').pathToFileURL(process.cwd()+'/index.html').href)
 p.setDefaultTimeout(4500)
 const txt=async id=>p.locator('#'+id).innerText()
 assert.equal(await txt('focus'),'模型!B30',JSON.stringify(errors))
 assert((await txt('lean')).includes('needs_B30'))
 for(let [j,t] of [[1,'F5'],[2,'B27'],[3,'H8'],[5,'G4'],[6,'H4'],[7,'B52'],[8,'M59']]){
  await p.locator('#jump button').nth(j).click()
  assert((await txt('focus')).endsWith('!'+t))
  if(j===7)assert((await txt('formula')).includes('86.68396'))
 }
 await p.locator('#back').click();await p.locator('#deps button[data-k="Valuation output!B50"]').first().click()
 assert.equal(await txt('focus'),'Valuation output!B50')
 await p.locator('#grid .selected button').click()
 for(let [j,count] of [25,32,54,35,44,437,124].entries()){
  await p.locator('#views button').nth(j).click()
  assert.equal(await p.locator('#listing tbody tr').count(),count)
 }
 await p.locator('#listing button').first().click()
 assert.equal(await txt('focus'),'模型!G5')
 await p.selectOption('#book','925735adf');await p.selectOption('#sheet','资产负债表')
 await p.fill('#addr','H40');await p.locator('#go').click()
 assert((await txt('lean')).includes('1,252,270,215'))
 assert(await p.evaluate(()=>document.body.scrollWidth<=window.innerWidth))
 assert.deepEqual(errors,[])
 console.log('UI passed',width)
 await p.close()
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
