const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({channel:'chrome'});
 try{
 const p=await b.newPage({viewport:{width:1400,height:930}}),err=[];
 p.on('pageerror',e=>err.push(e.message));p.setDefaultTimeout(6000);
 const root=process.env.AUDIT_URL||'http://127.0.0.1:8766/corpus/nvidia/';
 await p.goto(root+'finlean.html');
 const tab=k=>p.locator('#tabs [data-tab="'+k+'"]').click();
 assert.equal(await p.locator('#flags tbody tr').count(),24);
 assert.equal(await p.locator('#quarter .panel').count(),2);
 const body=await p.locator('body').innerText();
 for(const v of ['98.73','180.56','196.23'])assert.ok(body.includes(v));
 await tab('program');
 for(let i=0;i<6;i++){await p.selectOption('#pick',String(i));assert.ok((await p.locator('#inputs tbody tr').count())>0)}
 await tab('proofs');assert.equal(await p.locator('#proofList details').count(),46);
 await tab('blind');assert.match(await p.locator('#score').innerText(),/6 \/ 6/);
 assert.equal(await p.locator('#results tbody tr').count(),1);
 await p.setViewportSize({width:390,height:844});
 for(const k of ['issues','program','proofs','blind']){await tab(k);assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),k)}
 assert.deepEqual(err,[]);console.log('PASS: original disclosures, 24 table links and published-only cohort')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
