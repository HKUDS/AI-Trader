const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({channel:'chrome'});
 try{
  const p=await b.newPage(),bad=[];
  p.on('pageerror',e=>bad.push(e.message));p.setDefaultTimeout(4200);
  const url='http://127.0.0.1:8766/corpus/nvidia/issue_review.html';
  await p.goto(url+'#G037');
  const count=()=>p.locator('#list button').count();
  assert.equal(await count(),265);
  assert.equal(await p.locator('#doc option').count(),23);
  assert((await p.innerText('#card')).includes('6,685'));
  for(const [i,n] of [265,3,5,126,81,42,8].entries()){
    await p.locator('#stats button').nth(i).click();assert.equal(await count(),n);
  }
  await p.click('#reset');
  for(const [k,n] of [['候选',130],['缺口',135]]){
    await p.selectOption('#kind',{label:k});assert.equal(await count(),n);
  }
  await p.click('#reset');
  await p.selectOption('#why','quote_mismatch');assert.equal(await count(),37);
  await p.click('#reset');
  await p.fill('#q','P115');assert.equal(await count(),1);assert((await p.innerText('#card')).includes('233,714'));
  await p.fill('#q','P123');assert((await p.innerText('#card')).includes('Closing Price as of 20 Nov 2026'));
  assert.equal((await p.request.head(new URL(await p.locator('#card a').first().getAttribute('href'),url).href)).status(),200);
  await p.click('#reset');
  for(const width of [390,1400]){
   await p.setViewportSize({width,height:850});
   const broken=await p.evaluate(()=>{
     let errors=[];
     for(const r of R){
       show(r);
       if(!$('card').textContent.includes(r.id)||!$('card').querySelector('.block')||document.documentElement.scrollWidth>innerWidth)errors.push(r.id);
     }
     return errors;
   });
   assert.deepEqual(broken,[]);
  }
  assert.deepEqual(bad,[]);
  console.log('265 details on desktop and mobile. Filters, direct links and 22 snapshots verified.');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
