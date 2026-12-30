const {chromium}=require('playwright'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url'),path=require('node:path');
(async()=>{
const b=await chromium.launch({channel:'chrome'});
try{
 const p=await b.newPage(),errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 await p.goto(pathToFileURL(path.resolve('index.html')).href+'#result/room');
 assert((await p.innerText('#info')).includes('25.20000'));
 await p.click('[data-key="constraintSeparation"]');
 assert((await p.innerText('#info')).includes('reachesCap'));
 for(const [k,n] of Object.entries({result:5,items:21,short:48,long:68,stocks:20,lean:46,source:96})){
  await p.click('[data-tab="'+k+'"]');
  for(const width of [390,1420]){
   await p.setViewportSize({width,height:880});
   let items=await p.evaluate(()=>{
    for(let r of rows){
     pick(r.id)
     if(!$('info').innerText.trim()||document.documentElement.scrollWidth>innerWidth)throw Error(tab+'/'+r.id+' overflow')
     if(tab==='lean'&&!$('info').innerText.includes('theorem '+r.id))throw Error(r.id)
     for(const e of $('info').querySelectorAll('[data-to]')){
      const {to,key}=e.dataset
      if(to==='lean'&&!D.goals[key])throw Error(key)
      if(['short','long'].includes(to)&&!D[to].rules.some(t=>t.id===key))throw Error(to+key)
     }
    }
    return rows.length
   })
   assert.equal(items,n)
  }
 }
 assert.deepEqual(errors,[]);console.log('Desktop/mobile OK. Reviewed all panels, proof navigation and source links.')
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
