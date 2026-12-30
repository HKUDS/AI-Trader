const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
 const p=await browser.newPage({viewport:{width:1424,height:1000}});
 const errors=[];p.on('pageerror',x=>errors.push(String(x))); p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 const root=process.env.AUDIT_URL||'http://127.0.0.1:8766/corpus/nvidia/';
 await p.goto(root+'source_audit.html');
 console.log(await p.locator('h2').innerText());
 const reports=await p.locator('#reports button').evaluateAll(bs=>bs.map(x=>x.dataset.report));
 let visited=0;
 for(const slug of reports){
   await p.goto(root+'source_audit.html?report='+slug);
   await p.locator('#reports [data-report="'+slug+'"]').click();
   const items=await p.locator('#list button').evaluateAll(bs=>bs.map(x=>x.dataset.key));
   for(const id of items){
     await p.locator('#list [data-key="'+id+'"]').evaluate(b=>b.click());
     const msg=await p.locator('#detail').innerText();
     assert.ok(!/undefined|NaN|Infinity/.test(msg),msg);
     assert.equal(await p.locator('#list [aria-current=true]').getAttribute('data-key'),id);
     visited++;
   }
   await p.locator('#reports [data-report="'+slug+'"]').click();
   assert.equal(await p.locator('#route button').count(),5);
   const go=await p.locator('.primary').getAttribute('href');
   await p.locator('.primary').click();
   await p.waitForURL('**/'+go);await p.waitForSelector('#highlightLayer .highlight, #htmlSource mark',{timeout:7000});
   console.log(slug,go,await p.locator('#sourceStatus').innerText());
   assert.equal(await p.locator('#auditModule').getAttribute('aria-pressed'),'true');
   await p.locator('#auditCore').click();assert.equal(await p.locator('#auditCore').getAttribute('aria-pressed'),'true');
 }
 await p.goto(root+'source_lean.html?report=inventory#ref-mandate');
 await p.waitForSelector('#htmlSource mark',{timeout:5000});
 console.log('disclosure',await p.locator('#selectionTitle').innerText());
 await p.goto(root+'review.html?report=dbs-nov#thesis');
 await p.locator('#p0Links a[href^="source_audit"]').first().click();
 await p.locator('#filter').selectOption('conflict');
 assert.equal(await p.locator('#list button').count(),16);
 await p.locator('#query').fill('EBITDA');
 assert.ok((await p.locator('#list button').count())>0);
 await p.setViewportSize({width:390,height:850});
 await p.goto(root+'source_audit.html?report=dbs-nov#valueGap');
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 console.log('mobile dims',await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth]));
 console.log({visited,errors});
 assert.ok(visited===106 && errors.length===0);
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
