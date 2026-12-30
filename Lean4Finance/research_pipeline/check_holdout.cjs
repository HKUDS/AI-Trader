const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'chrome'});
 try{
  const p=await browser.newPage();p.setDefaultTimeout(7500);const errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  const u='http://127.0.0.1:8766/corpus/nvidia/';
  await p.goto(u+'holdout.html#alba/claims/15');
  assert((await p.innerText('#detail')).includes('35.56%'));
  assert.equal(await p.locator('button[data-doc]').count(),4);
  const totals={themes:0,claims:0,flags:0,proof:0,log:0};
  for(let j=0;j<4;j++){
    await p.click('[data-doc="'+j+'"]');
    for(const tab of Object.keys(totals)){
      await p.click('[data-tab="'+tab+'"]');
      for(const width of [390,1400]){
        await p.setViewportSize({width,height:930});
        const n=await p.evaluate(()=>{
          for(let i=0;i<rows.length;i++){
            pick(i);
            if(!$('detail').innerText.trim()||document.documentElement.scrollWidth>innerWidth)throw Error(r.k+' '+tab+' '+i+' layout');
            if(tab==='proof'&&!$('detail').querySelector('pre'))throw Error('missing proof');
            if(tab==='themes'&&!$('detail').querySelector('a[href*="#page="]'))throw Error('no page link');
            if(tab==='claims'&&!$('detail').querySelector('.excerpt'))throw Error('no citation');
          }
          return rows.length;
        });
        if(width===1400)totals[tab]+=n;
      }
    }
  }
  assert.deepEqual(totals,{themes:48,claims:80,flags:14,proof:13,log:4});
  await p.click('[data-tab="themes"]');await p.fill('#q','PEG');
  assert((await p.locator('#list button').count())>0);
  for(const k of ['alba','henry','iowa','sigma','counter']){
    await p.goto(u+'holdout/'+k+'.html');
    assert.equal(await p.locator('#run option').count(),1);
    assert((await p.locator('#detail pre').count())>0);
  }
  assert.deepEqual(errors,[]);console.log('mobile and desktop',totals,'5 signature pages');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
