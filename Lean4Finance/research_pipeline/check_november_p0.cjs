const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'chrome'});
 try {
 const p=await browser.newPage({viewport:{width:1440,height:990}}),errors=[];
 p.on('pageerror',e=>errors.push(String(e)));
 const root=process.env.AUDIT_URL||'http://127.0.0.1:8766/corpus/nvidia/';
 const go=key=>p.locator('#tabs [data-page="'+key+'"]').click({timeout:3000});
 const snap=async name=>{if(process.env.CAPTURE_DIR)await p.screenshot({path:process.env.CAPTURE_DIR+'/'+name+'.png'})};
 await p.goto(root+'november_global.html');await p.locator('a[href="november_p0.html"]').click({timeout:4000});
 await snap('evidence');
 const link=await p.locator('#facts a').first().getAttribute('href');
 assert.equal(await p.locator('#allEvidence details').count(),22);
 const data=await p.evaluate(()=>JSON.parse(document.getElementById('bundle').textContent));
 const visible=async()=>await p.locator('#reach b').innerText();
 for(const [key,g] of Object.entries(data.evidence.nodes)){
  await p.locator('[data-goal="'+key+'"]').click();
  for(const [i,path] of g.minimal.entries()){
   await p.locator('#reset').click();assert.match(await visible(),/尚无/);
   await p.locator('[data-fill="'+i+'"]').click();assert.match(await visible(),/覆盖/);
   for(const k of path){
    const box=p.locator('[data-key="'+k+'"]').first();await box.click();assert.match(await visible(),/尚无/);
    await box.click();assert.match(await visible(),/覆盖/);
   }
  }
 }
 assert.match(await p.locator('#inverse').innerText(),/61.956/);
 await p.locator('#complement').evaluate(e=>{e.value=10;e.dispatchEvent(new Event('input'))});
 assert.match(await p.locator('#inverse').innerText(),/无法覆盖/);
 await go('policy');assert.equal(await p.locator('#metrics tbody tr').count(),178);
 await p.fill('#metricQuery','SBC');assert.equal(await p.locator('#metrics tbody tr').count(),15);
 await go('business');
 for(let i=0;i<12;i++){
  await p.locator('[data-t="'+i+'"]').click();
  const shown=await p.locator('#rating .tag').allTextContents();
  const x=data.interventions[i];
  assert.deepEqual(shown,[x.meets,x.large,x.small].map(y=>y?'通过':'未通过'));
 }
 await snap('business');
 for(const [v,n] of [[0,2],[35,1],[40,0],[100,0]]){
  await p.locator('#fund').evaluate((e,y)=>{e.value=y;e.dispatchEvent(new Event('input'))},v);
  assert.equal(await p.locator('#live .bad').count(),n);
 }
 await go('robust');assert.equal(await p.locator('#matrix tbody tr').count(),54);
 for(const [v,a,b] of [[30,0,0],[33,54,0],[35,54,19],[37,54,54]]){
   await p.locator('[data-x="'+v+'"]').click();assert.deepEqual(await p.locator('#cross strong').allTextContents(),[a+' / 54',b+' / 54']);
 }
 for(const [i,n] of [[0,0],[1,1],[2,2],[3,2]]){
  await p.locator('[data-s="'+i+'"]').click();assert.ok(await p.locator('#matrix .bad').count()>=n);
  console.log(await p.locator('#split').innerText());
 }
 for(const m of data.modules)for(const item of m.items)if(item.declaration_kind==='theorem')assert.ok(data.verified.proofs[item.id]);
 for(const q of await p.locator('[data-proof]').evaluateAll(bs=>bs.map(b=>b.dataset.proof)))assert.ok(Object.keys(data.verified.proofs).some(n=>n.endsWith('.'+q)));
 await p.locator('[data-proof="all_repaired_iff"]').click();assert.match(await p.locator('#proofs details[open] summary').innerText(),/all_repaired_iff/);
 await p.setViewportSize({width:390,height:844});
 for(const id of ['business','policy','robust','evidence','lean']){await go(id);assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),id)}
 await p.goto(root+link);await p.waitForSelector('#highlightLayer .highlight',{timeout:8000});console.log(await p.locator('#selectionTitle').innerText());
 assert.deepEqual(errors,[]);console.log('Browser PASS');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
