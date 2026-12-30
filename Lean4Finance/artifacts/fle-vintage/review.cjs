const {chromium}=require("playwright"),assert=require("node:assert/strict");
(async()=>{
let b=await chromium.launch({channel:'chrome'})
try{for(let width of [390,1440]){
let p=await b.newPage({viewport:{width,height:820}}),errors=[];p.on('pageerror',x=>errors.push(String(x)));p.setDefaultTimeout(3500)
await p.goto(require('url').pathToFileURL(process.cwd()+'/index.html').href)
let count=async n=>assert.equal(await p.locator('tbody tr').count(),n)
assert((await p.locator('body').innerText()).includes('36,690,582,226.65'),JSON.stringify(errors))
for(let [j,n] of [[1,870],[2,222],[3,66]]){
 await p.locator('nav button').nth(j).click();await count(n)
 assert(await p.evaluate(()=>document.body.scrollWidth<=innerWidth&&[...document.links].every(a=>a.href.startsWith('https://'))))
 await p.click('#only');await count([0,JSON.parse(require('fs').readFileSync('results/history.json')).filter(x=>Number(x.delta)!==0).length,91,0][j]);await p.click('#only')
 await p.selectOption('#co','山西汾酒')
 if(j===3)await count(10)
 else {await p.fill('#term','2022FY');assert(await p.locator('tbody tr').count()>0)}
}
assert.deepEqual(errors,[]);console.log('Passed',width);await p.close()
}}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
