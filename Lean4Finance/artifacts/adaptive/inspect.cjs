const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs')
;(async()=>{
const b=await chromium.launch({channel:'chrome'})
const data=JSON.parse(fs.readFileSync('output/scores.json'))
try{
for(let width of [1440,390]){
 const p=await b.newPage({viewport:{width,height:910}}),errors=[]
 p.on('pageerror',e=>errors.push(String(e)))
 await p.goto(require('url').pathToFileURL(process.cwd()+'/index.html').href)
 p.setDefaultTimeout(5500);assert.equal(await p.locator('#reports button').count(),4,JSON.stringify(errors))
 let fit=async()=>assert(await p.evaluate(()=>document.body.scrollWidth<=innerWidth))
 await p.locator('#bench button').nth(1).click();await fit()
 await p.locator('#bench button').first().click()
 for(let k=0;k<4;k++){
   await p.locator('#reports button').nth(k).click()
   let c=data.cases[k]
   for(let j=0;j<6;j++){
     await p.locator('#tabs button').nth(j).click()
     let l=p.locator('#list button'),size=await l.count()
     assert.equal(size,[12,c.rows.length,c.now.kernel,c.counts.raw,c.counts.sourceBlocks,1][j])
     if(!size)continue
     await l.last().click()
     if(j===2)await p.locator('#detail summary').first().click()
     await fit()
     assert(await p.locator('#detail a').count())
     if(j===1){
        await p.locator('#detail button[data-tab="4"]').first().click()
        assert((await p.locator('#detail').innerText()).includes('对应')||(await p.locator('#detail').innerText()).includes('引用本块'))
        await p.locator('#detail button[data-tab="1"]').first().click()
        await p.selectOption('#filter',{index:2})
        assert.equal(await p.locator('#list button').count(),c.rows.length-c.now.joint)
        await p.click('#clear')
     }
     if(j===4){await p.fill('#find','p1 #0');assert.equal(await p.locator('#list button').count(),1)}
   }
 }
 assert.deepEqual(errors,[])
 console.log('UI passed for all reports',width)
 await p.close()
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
