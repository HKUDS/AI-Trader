const {chromium}=require('playwright'),assert=require('node:assert/strict')
;(async()=>{const b=await chromium.launch({channel:'chrome'});try{
for(const width of [390,1440]){
const p=await b.newPage({viewport:{width,height:880}})
await p.goto(require('url').pathToFileURL(process.cwd()+'/index.html').href)
assert.equal(await p.locator('details').count(),3)
for(const s of await p.locator('summary').all())await s.click()
assert(await p.evaluate(()=>document.body.scrollWidth<=innerWidth&&[...document.links].every(a=>a.href.startsWith('https://'))))
assert((await p.locator('body').innerText()).includes('theorem no_single_version'))
console.log('UI passed',width)
await p.close()
}}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
