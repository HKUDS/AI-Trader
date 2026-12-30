// Browser replay using only verified, real DBS artifacts. No network.
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true});
 try{
 for(const base of process.argv.slice(2)){
 const dirs=fs.readdirSync(base).filter(x=>/^[a-f0-9]{64}$/.test(x));
 assert.equal(dirs.length,2);
 for(const id of dirs){
  const dir=path.join(base,id),read=k=>JSON.parse(fs.readFileSync(path.join(dir,k)));
  const summary=read('summary.json'),c=read('contract.json');
  const p=await b.newPage({viewport:{width:1460,height:990},offline:true});
  const errors=[];p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(8000);
  await p.goto(pathToFileURL(path.resolve(dir,'audit.html')).href);
  await p.waitForSelector('.mark');assert.equal(await p.locator('#rows button').count(),summary.financial_checks);
  await p.selectOption('#filter','bad');
  assert.equal(await p.locator('#rows button').count(),summary.conflicts);
  if(process.env.CAPTURE_DIR)await p.screenshot({path:path.join(process.env.CAPTURE_DIR,summary.report_date+'.png')});
  await p.selectOption('#filter','all');
  for(const [i,x] of c.doc.checks.entries()){
   await p.locator('#rows button').nth(i).evaluate(b=>b.click());
   assert.ok((await p.locator('#proof').innerText()).startsWith('theorem row'+i+' '));
   assert.ok((await p.locator('#explain').innerText()).includes(x.source.at(-1).text));
  }
  await p.locator('#timing button').click();await p.waitForFunction(()=>document.querySelectorAll('.mark').length===2);
  assert.equal(await p.inputValue('#page'),'1');
  for(let i=0;i<2;i++){
    await p.locator('#rating button').nth(i).click();
    assert.equal(await p.inputValue('#page'),'3');
    assert.ok((await p.locator('#proof').innerText()).includes('theorem '+['large','small'][i]));
  }
  await p.locator('#pages button').last().click();assert.equal(await p.inputValue('#page'),'1');
  await p.setViewportSize({width:390,height:844});
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.deepEqual(errors,[]);console.log('PASS',id.slice(0,6),summary.proofs,summary.conflicts);
  await p.close()
 }
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
