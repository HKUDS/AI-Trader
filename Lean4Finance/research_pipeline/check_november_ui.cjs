const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
 const p=await browser.newPage({viewport:{width:1440,height:1000}});
 const errors=[];p.on('pageerror',x=>errors.push(String(x)));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 const root=process.env.AUDIT_URL||'http://127.0.0.1:8766/corpus/nvidia/';
 const global=root+'november_global.html';
 await p.goto(global);
 const snap=async key=>{if(process.env.CAPTURE_DIR)await p.screenshot({path:process.env.CAPTURE_DIR+'/'+key+'.png'})};
 await snap('global');
 assert.equal(await p.locator('.decide').count(),4);
 const tab=k=>p.locator('[data-tab="'+k+'"]').click();
 await tab('accounting');
 assert.equal(await p.locator('#rules tbody tr').count(),16);
 await p.selectOption('#mode','all');assert.equal(await p.locator('#rules tbody tr').count(),34);
 await tab('witness');
 for (const [k,rating] of Object.entries({smooth:'通过,通过',edge:'未通过,未通过',smallEdge:'通过,未通过',forward:'通过,通过',published:'通过,通过'})){
   await p.locator('[data-case="'+k+'"]').click();
   assert.equal((await p.locator('#output .tag').allTextContents()).join(','),rating);
 }
 await p.locator('[data-case="edge"]').click();
 await snap('witness');
 for (const [v,count] of [[0,0],[40,1],[50,2],[100,2]]){
   await p.locator('#slider').evaluate((x,v)=>{x.value=v;x.dispatchEvent(new Event('input'))},v);
   assert.equal(await p.locator('#output .bad').count(),count);
 }
 await tab('proof');assert.equal(await p.locator('#proofList details').count(),54);
 await p.fill('#search','no_original_counterexample');
 assert.equal(await p.locator('#proofList details').count(),1);
 await tab('evidence');
 for(let j=1;j<=7;j++){
   await p.locator('[data-page="'+j+'"]').click();
   assert.ok(await p.locator('#ledger details').count());
   if(j===2)assert.equal(await p.locator('#ledger table a').count(),165);
 }
 const links=['ng_no_original','ng_aligned_buy','ng_continuous_boundary','ngcell_127','ngref_buyRule','ngref_uncertain','ngref_office','ng_market','ng_World'];
 for(const id of links){
   await p.goto(root+'source_lean.html?report=dbs-nov#'+id);
   await p.waitForFunction(id=>location.hash==='#'+id&&document.querySelectorAll('#highlightLayer .highlight').length>0&&document.getElementById('renderState').textContent.includes('%'),id,{timeout:9000});
   console.log(id,await p.locator('#selectionTitle').innerText(),await p.inputValue('#pageNumber'));
   if(id==='ng_no_original')await snap('nglean');
 }
 await p.goto(global+'#witness');await p.setViewportSize({width:390,height:850});
 for(const k of ['result','accounting','witness','evidence','proof']){
  await tab(k);assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'mobile '+k);
 }
 await snap('ngmobile');
 assert.equal(errors.length,0,errors.join('\n'));
 console.log('PASS');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
