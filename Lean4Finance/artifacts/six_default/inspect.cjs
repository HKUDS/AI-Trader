const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs')
;(async()=>{
const b=await chromium.launch({channel:'chrome'})
try{
for(let width of [1440,390]){
 const p=await b.newPage({viewport:{width,height:950}}),errors=[]
 p.on('pageerror',e=>errors.push(String(e)))
 await p.goto(require('url').pathToFileURL(process.cwd()+'/index.html').href)
 p.setDefaultTimeout(4000)
 assert.equal(await p.locator('#reports button').count(),4,JSON.stringify(errors))
 let count=0
 for(let k=0;k<4;k++){
  await p.locator('#reports button').nth(k).click()
  for(let j=0;j<4;j++){
   await p.locator('#tabs button').nth(j).click()
   let l=p.locator('#list button'),size=await l.count()
   if(j===2)count+=size
   else assert.equal(size,[12,20,0,1][j])
   await l.last().click()
   if(j===2)await p.locator('#detail summary').first().click()
   assert(await p.evaluate(()=>document.body.scrollWidth<=innerWidth))
   await p.evaluate(()=>{for(const x of document.querySelectorAll('#list button')){x.click();if(!document.querySelector('#detail a')||document.querySelector('#detail').innerText.includes('undefined'))throw Error('empty detail')}})
  }
 }
 assert.equal(count,JSON.parse(fs.readFileSync('output/scores.json')).now.kernel)
 assert.deepEqual(errors,[])
 console.log('UI OK',width,count)
 await p.close()
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
