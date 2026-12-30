const assert=require('node:assert/strict'),{chromium}=require('playwright'),{pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({channel:'chrome'});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.setDefaultTimeout(5000);
  for(const url of ['http://127.0.0.1:8766/corpus/nvidia/agent_plans.html',...process.argv.slice(2).map(p=>pathToFileURL(p).href)]){
   await page.goto(url);
   const n=await page.locator('#report option').count();
   assert.equal(n,url.startsWith('http')?5:1);
   for(let i=0;i<n;i++){
    await page.selectOption('#report',{index:i});
    const tabs=await page.locator('#tabs button').evaluateAll(bs=>bs.map(b=>b.dataset.tab));
    assert((await page.innerText('#warning')).includes('审计范围'));
    for(const tab of tabs){
     await page.click('[data-tab="'+tab+'"]');
     const tests=await page.evaluate(()=>{
       let tested=0;
       for(let j=0;j<rows.length;j++){
         pick(j);
         if(!$('detail').innerText.trim())throw Error('Empty details');
         if(tab==='calls'&&!$('detail').querySelector('pre'))throw Error('No Lean signature');
         tested++;
       }
       return tested;
     });
     if(tab==='chain')assert(tests>0);
     for(const width of [390,1380]){
      await page.setViewportSize({width,height:900});
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),tab+' width');
     }
    }
   }
   console.log('Rendered sources',n);
  }
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
