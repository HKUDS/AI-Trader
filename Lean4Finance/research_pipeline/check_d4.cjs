const assert=require('node:assert/strict'),{chromium}=require('playwright'),{pathToFileURL}=require('node:url');
(async()=>{
 const b=await chromium.launch({channel:'chrome'});
 try{
  const p=await b.newPage(),bad=[];p.on('pageerror',e=>bad.push(e.message));p.setDefaultTimeout(7000);
  for(const url of ['http://127.0.0.1:8766/corpus/nvidia/frozen.html',...process.argv.slice(2).map(f=>pathToFileURL(f).href)]){
    await p.goto(url);
    const n=await p.locator('#run option').count();
    assert.equal(n,url.startsWith('http')?8:1);
    const totals={goals:0,attempts:0,sources:0,branches:0};
    for(let i=0;i<n;i++){
      await p.selectOption('#run',{index:i});
      for(const k of ['model','sources','attempts','version','goals']){
        await p.click('[data-tab="'+k+'"]');
        const count=await p.evaluate(k=>{
          for(let j=0;j<entries.length;j++){
            pick(j);
            if(!$('detail').innerText.trim())throw Error('empty');
            if(k==='sources'&&!$('detail').querySelector('mark'))throw Error('evidence locator missing');
            if(k==='goals'&&!$('detail').innerText.includes(Object.values(f.obligations)[j].statement))throw Error('target mismatch');
            if(k==='version'&&r.parent&&!$('detail').innerText.includes(r.parent))throw Error('diff not linked');
          }
          return k==='version'?Number(!!r.parent):entries.length
        },k);
        if(k!=='model')totals[k==='version'?'branches':k]+=count;
        for(const width of [390,1380]){
          await p.setViewportSize({width,height:900});
          assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),i+' '+k+' '+width);
        }
      }
    }
    if(n===8){assert.equal(totals.goals,11);assert.equal(totals.attempts,16);assert.equal(totals.branches,2)}
    console.log(n,totals);
  }
  assert.deepEqual(bad,[])
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
