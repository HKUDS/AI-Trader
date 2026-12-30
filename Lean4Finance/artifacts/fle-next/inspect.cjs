const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs')
;(async()=>{
const browser=await chromium.launch({channel:'chrome'})
try{
for(let width of [1440,390]){
 const p=await browser.newPage({viewport:{width,height:935}});const errors=[];p.on('pageerror',e=>errors.push(String(e)));p.setDefaultTimeout(3500)
 await p.goto(require('url').pathToFileURL(process.cwd()+'/index.html').href)
 const body=()=>p.locator('#body').innerText(),fit=async()=>assert(await p.evaluate(()=>document.body.scrollWidth<=window.innerWidth))
 assert.equal(await p.locator('#list button').count(),19,JSON.stringify(errors))
 assert.equal(await p.locator('#topic-count').innerText(),'19')
 await p.click('[data-id="M02"]');assert((await body()).includes('12 个相关公式'));await p.click('#detail summary');assert.equal(await p.locator('tbody tr').count(),12)
 await p.fill('#query','Q3_RESIDUAL');assert.equal(await p.locator('#list button').count(),1);await fit()
 for(let t=1;t<5;t++){
   await p.locator('nav button').nth(t).click();await fit()
   if(t===1)assert((await body()).includes('1,250,081,601'))
   if(t===2){
     const a=p.locator('#diffs button');assert.equal(await a.count(),23)
     for(let j=0;j<23;j++){await a.nth(j).click();assert(await p.locator('#sample a').count()>=4)}
     await p.locator('#sample summary').click();assert((await body()).includes('valid_2026Q2'))
   }
   if(t===3){assert((await body()).includes('1.6863'));await p.locator('summary').last().click();assert.equal(await p.locator('details tbody tr').count(),96)}
   if(t===4){assert.equal(await p.locator('tbody tr').count(),63);assert((await body()).includes('exit 0'))}
   assert(await p.evaluate(()=>[...document.querySelectorAll('a')].every(a=>a.href.startsWith('https://'))))
 }
 assert.deepEqual(errors,[]);console.log('Playwright OK',width);await p.close()
}
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
