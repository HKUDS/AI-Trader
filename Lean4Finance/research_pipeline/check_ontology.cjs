const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({channel:'chrome'});
 try {
  const p=await b.newPage({viewport:{width:1400,height:940}}),errors=[];
  p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(6500);
  const root=process.env.AUDIT_URL||'http://127.0.0.1:8766/corpus/nvidia/';
  const tab=k=>p.locator('[data-tab="'+k+'"]').click();
  const count=async(sel,n)=>assert.equal(await p.locator(sel).count(),n,sel);
  const width=async k=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),k);
  await p.goto(root+'ontology.html');
  await count('#conceptList button',92);
  await count('#opList button',43);
  for(const alias of ['Revenue','Sales']){
   await p.fill('#query',alias);
   await count('#conceptList button',1); await count('[data-pick="finance.revenue"]',1);
  }
  const pdf=await p.locator('#conceptCard a[href*=".pdf"]').first().getAttribute('href');
  assert.equal((await p.request.head(root+pdf)).status(),200,pdf);
  await p.click('[data-q="P/E"]');await count('#conceptList button',4);
  assert((await p.innerText('#notice')).includes('候选'));
  await tab('operators');await p.fill('#opQuery','growthPercent');
  await count('[data-use="accounting.growth"]',1);
  await p.click('[data-use="accounting.growth"]');
  assert((await p.innerText('#opCard')).includes('Finance.growthPercent'));
  await tab('scope');await count('#pairs .detail-row',8);
  await tab('reports');await count('#issue option',6);await count('#sources tbody tr',22);
  let n=0;
  for(let i=0;i<6;i++){await p.selectOption('#issue',{index:i});n+=await p.locator('#mapping tbody tr').count()}
  assert.equal(n,99);
  await tab('calls');await count('#calls tbody tr',115);
  for(const [value,n] of [['joined',60],['conflict',24]]){
   await p.selectOption('#callFilter',value);await count('#calls tbody tr',n);
  }
  for(const w of [390,1400]){
   await p.setViewportSize({width:w,height:900});
   for(const k of ['concepts','operators','scope','reports','calls']){await tab(k);await width(k+w)}
  }
  const href=await p.locator('#calls a').first().getAttribute('href');
  await p.locator('#calls a').first().click();
  await p.waitForSelector('#highlightLayer .highlight',{timeout:14000});
  assert(p.url().endsWith(href));assert.deepEqual(errors,[]);
  console.log('5 tabs, mobile/desktop, 99 mappings, 115 calls, 60 links, 24 conflicts. PDF highlight:',href);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
