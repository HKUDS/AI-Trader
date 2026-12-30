const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
(async()=>{
 const b=await chromium.launch({channel:'chrome'});
 try{
  const p=await b.newPage({viewport:{width:1340,height:900}}),errors=[];
  p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(6000);
  const root='http://127.0.0.1:8766/corpus/nvidia/';
  await p.goto(root+'dynamic.html');
  const raster=await p.evaluate(async()=>{
    const root='/finlean-plugin/plugins/finlean/scripts/pdfjs/';
    const api=await import(root+'pdf.min.mjs');api.GlobalWorkerOptions.workerSrc=root+'pdf.worker.min.mjs';
    let hit=0;
    for(const f of P.filter(x=>D.docs[x.source].kind==='pdf')){
      const pdf=await api.getDocument({url:'raw/'+f.source+'.pdf',isEvalSupported:false}).promise;
      const page=await pdf.getPage(2),viewport=page.getViewport({scale:2});
      const canvas=document.createElement('canvas');canvas.width=viewport.width;canvas.height=viewport.height;
      const ctx=canvas.getContext('2d',{willReadFrequently:true});
      await page.render({canvasContext:ctx,viewport}).promise;
      for(const n of Object.values(f.nodes).filter(n=>n.origin==='grid')){
        const b=D.docs[f.source].blocks[n.block].loc;
        if(b.page!==2)throw Error('Unexpected grid page');
        const [x,y,r,t]=b.bbox.map(q=>Math.round(q*2)),pix=ctx.getImageData(x,y,r-x,t-y).data;
        if(!pix.some((v,i)=>i%4===1&&v<155))throw Error('Empty report cell '+n.block);
        hit++;
      }
      await pdf.destroy();
    }
    return hit;
  });
  assert.equal(raster,301);
  const tab=k=>p.click('[data-tab="'+k+'"]'),count=()=>p.locator('#list button').count();
  const opts=await p.locator('#report option').allTextContents();
  assert.equal(opts.length,22);
  let cells=0,conditions=0,highlights=0;
  for(let i=0;i<opts.length;i++){
   await p.selectOption('#report',{index:i});
   await tab('observations');
   assert((await count())>0);assert((await p.locator('#detail mark').count())>0);highlights++;
   await tab('controls');cells+=await count();
   if(opts[i].includes('DBS')){
    assert((await p.locator('#detail pre').innerText()).includes('theorem'));
    const link=await p.locator('#detail a').first().getAttribute('href');
    assert.equal((await p.request.head(root+link)).status(),200);
   }
   await tab('rules');conditions+=await count();
  }
  assert.equal(cells,60);assert.equal(conditions,4);
  await tab('bridges');assert.equal(await count(),28);
  await p.fill('#query','valuation.wacc');assert.equal(await count(),4);
  await p.fill('#query','');
  await p.selectOption('#report',{index:opts.findIndex(s=>s.includes('DBS'))});
  for(const width of [390,1400]){
    await p.setViewportSize({width,height:920});
    for(const key of ['chain','observations','calls','controls','pending','rules','bridges']){
      await tab(key);
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),key+width);
      const n=await count();assert(n>0);
      await p.locator('#list button').last().click();
      assert((await p.innerText('#detail')).length>0);
    }
  }
  for(const file of process.argv.slice(2)){
   await p.goto(pathToFileURL(file).href);await tab('calls');
   assert((await count())>0);
   assert((await p.locator('#detail pre').first().innerText()).includes('theorem'));
  }
  assert.deepEqual(errors,[]);
  console.log('Raster hits',raster,'Desktop/mobile. Reports:',highlights,'intervals:',cells,'rules:',conditions,'local plugin pages:',process.argv.length-2)
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
