const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true});
 try {
 const p=await b.newPage({viewport:{width:1380,height:980}}),errors=[];
 const root=process.env.AUDIT_URL||'http://127.0.0.1:8766/corpus/nvidia/';
 p.on('pageerror',e=>errors.push(String(e)));p.setDefaultTimeout(7000);
 await p.goto(root+'review.html');await p.locator('a[href="portfolio_p0.html"]').first().click();
 const tab=k=>p.locator('[data-stage="'+k+'"]').click();
 const d=await p.evaluate(()=>JSON.parse(document.getElementById('bundle').textContent));
 const capture=async k=>{if(process.env.CAPTURE_DIR)await p.screenshot({path:process.env.CAPTURE_DIR+'/'+k+'.png'})};
 await capture('evidence');
 assert.equal(Object.keys(d.reports).length,5);
 for(const [slug,r] of Object.entries(d.reports)){
  await p.goto(root+'portfolio_p0.html?report='+slug+'#evidence');
  await p.locator('[data-report="'+slug+'"]').click();
  assert.equal(await p.locator('#question').innerText(),r.spec.title);
  const link=await p.locator('#driver').getAttribute('href');
  for(const [key,g] of Object.entries(r.nodes)){
    await p.locator('[data-goal="'+key+'"]').click();
    for(const [i,path] of g.minimal.entries()){
      await p.locator('#reset').click();await p.locator('[data-fill="'+i+'"]').click();
      assert.match(await p.locator('#reach').innerText(),/覆盖一条/);
      for(const k of path){
        const l=p.locator('[data-key="'+k+'"]').first();
        await l.evaluate(e=>e.click());assert.match(await p.locator('#reach').innerText(),/尚未/);
        await l.evaluate(e=>e.click());
      }
    }
  }
  await tab('policy');assert.equal(await p.locator('#metrics tbody tr').count(),Object.keys(r.metrics).length);
  await tab('business');
  for(const [i,t] of r.operating.entries()){
    await p.locator('[data-trial="'+i+'"]').click();
    assert.equal(await p.locator('#conclusion .tag').innerText(),t.passes?'超过比较线':'未超过比较线');
  }
  await tab('robust');assert.equal(await p.locator('#variantTable tbody tr').count(),r.variants.rows.length);
  if(slug==='roll-forward')await capture('valuation');
  const prev=await p.locator('#sensitivityResult').innerText();
  await p.locator('#sensitivity').evaluate(e=>{e.value=e.min;e.dispatchEvent(new Event('input'))});
  assert.notEqual(await p.locator('#sensitivityResult').innerText(),prev);
  await p.locator('#variantLinks button').first().click();assert.match(await p.locator('#proofs details[open] summary').innerText(),new RegExp(r.spec.proof));
  await p.goto(root+link);await p.waitForSelector('#highlightLayer .highlight,#htmlSource mark');
  console.log(slug,await p.locator('#selectionTitle').innerText(),r.operating.length);
 }
 await p.goto(root+'source_lean.html?report=dbs-may#ref-metric-cell72_3');await p.waitForSelector('.highlight');
 assert.equal(await p.inputValue('#pageNumber'),'2');
 await p.goto(root+'portfolio_p0.html');await p.setViewportSize({width:390,height:840});
 for(const id of ['evidence','policy','business','robust','lean']){await tab(id);assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),id)}
 await p.locator('#reports a').click();await p.waitForSelector('#allEvidence details');
 assert.deepEqual(errors,[]);console.log('PASS')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
