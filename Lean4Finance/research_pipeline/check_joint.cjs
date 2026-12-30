const { chromium }=require('playwright'),assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({channel:'chrome'});
 try{
 const p=await b.newPage({viewport:{width:1440,height:1000}});
 const err=[];p.on('pageerror',e=>err.push(e.message));p.setDefaultTimeout(4600);
 const base=process.env.AUDIT_URL||'http://127.0.0.1:8766/corpus/nvidia/';
 await p.goto(base+'portfolio_p0.html');await p.locator('a[href="joint.html"]').click();
 const tab=k=>p.locator('#tabs [data-page="'+k+'"]').click();
 const snap=async n=>{if(process.env.CAPTURE_DIR)await p.screenshot({path:process.env.CAPTURE_DIR+'/'+n+'.png'})};
 await p.waitForSelector('.track');await snap('compare');
 assert.equal(await p.locator('#compareSales tbody tr').count(),2);
 await p.locator('#spot').evaluate(e=>{e.value=210;e.dispatchEvent(new Event('input'))});
 assert.match(await p.locator('#spotResult').innerText(),/均超过/);
 await tab('history');assert.equal(await p.locator('#history tbody tr').count(),17);
 await snap('history');
 for(const n of [3,5,8,10,15,16]){
  await p.locator('#history [data-note="'+n+'"]').click();
  assert.ok((await p.locator('#selected q').count())>0);
 }
 await p.locator('[data-cut="2024-05-30"]').click();assert.equal(await p.locator('#history tbody tr').count(),6);
 await tab('alignment');assert.equal(await p.locator('#actuals tbody tr').count(),7);
 assert.match(await p.locator('#comparison').innerText(),/37.4057/);
 await p.locator('[data-pre="0"]').click();assert.match(await p.locator('#comparison').innerText(),/25,716\.43675/);
 await p.locator('[data-proof="joint_gap"]').click();assert.match(await p.locator('details[open] summary').innerText(),/joint_gap/);
 await tab('matrix');assert.equal(await p.locator('#matrix tbody tr').count(),15);
 await tab('drivers');await p.locator('#growth').evaluate(e=>{e.value=3.6;e.dispatchEvent(new Event('input'))});
 assert.match(await p.locator('#wacc').innerText(),/225/);
 const doc=await p.evaluate(()=>JSON.parse(document.getElementById('bundle').textContent));
 assert.equal(Object.keys(doc.proofs).length,41);
 for(const symbol of await p.locator('[data-proof]').evaluateAll(bs=>bs.map(b=>b.dataset.proof)))assert.ok(Object.keys(doc.proofs).some(x=>x.endsWith('.'+symbol)),symbol);
 await p.setViewportSize({width:390,height:840});
 for(const k of ['compare','history','matrix','proof','drivers','alignment']){
  await tab(k);assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),k);
 }
 console.log('UI verified',doc.phillip.length,doc.pairs.length,Object.keys(doc.proofs).length,err);
 assert.equal(err.length,0)
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
