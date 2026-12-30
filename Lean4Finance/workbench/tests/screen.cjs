const {chromium}=require('playwright'),fs=require('fs')
;(async()=>{let browser=await chromium.launch({channel:'chrome'});try{
 const p=await browser.newPage({viewport:{width:1440,height:900}})
 p.on('pageerror',e=>console.log('error',e.message))
 p.on('console',e=>{if(e.type()==='error')console.log('console',e.text().slice(0,170))})
 await p.goto("http://127.0.0.1:8787/",{waitUntil:'networkidle'})
 for(const [width,height] of [[1440,900],[1280,768],[390,845]]){
  await p.setViewportSize({width,height});await p.waitForTimeout(400)
  console.log(width,await p.locator('.graphNode').count(),await p.evaluate(()=>document.body.scrollWidth))
  await p.screenshot({path:'build/view'+width+'.png'})
 }
 }finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1})
