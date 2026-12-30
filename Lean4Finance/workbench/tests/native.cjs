const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path'),crypto=require('crypto')
;(async()=>{
 const b=await chromium.launch({channel:'chrome'})
 try{
 const p=await b.newPage({viewport:{width:1440,height:900}})
 const errors=[],base='http://127.0.0.1:8787/'
 p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(9500)
 await p.goto(base);await p.locator('.newStudy').click()
 await p.waitForSelector('#file',{state:'attached'})
 assert.match(p.url(),/native\.html/)
 const file=path.resolve('../artifacts/full/cases/pairbirling/source.pdf')
 const key='n'+crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')
 await p.locator('#file').setInputFiles(file);await p.locator('#start').click()
 await p.waitForFunction(key=>location.hash==='#'+key&&document.getElementById('cases').value===key,key)
 await p.waitForSelector('#detail .ref');await p.locator('#detail .ref').first().click();await p.waitForSelector('#paper .hit');await p.waitForSelector('#paper canvas')
 await p.screenshot({path:'build/native.png'})
 let ids=await p.locator('#cases option').evaluateAll(options=>options.map(o=>o.value)),rows=[]
 for(const id of ids){
    await p.goto(base+'native.html#'+id);await p.reload();await p.waitForSelector('#rows button')
    assert.equal(await p.locator('#cases').inputValue(),id)
    if(id.startsWith('n494')){assert.match(await p.locator('#rows').innerText(),/实例证明/);assert.match(await p.locator('#detail').innerText(),/特定输入/)}
   for(let name of ['源码','原文复核','编译记录','回执']){
        await p.locator('#tabs button').filter({hasText:name}).first().click()
        assert((await p.locator('#detail').innerText()).length>10)
    }
    await p.locator('#save').click()
    let output={}
    for(let action of ['lean','log','record']){
        let download=p.waitForEvent('download')
        await p.locator('#'+action).click()
        output[action]=fs.readFileSync(await(await download).path(),'utf8')
    }
    let record=JSON.parse(output.record), receipt=JSON.parse(output.log)
    assert.equal(record.engine,'native')
    assert.equal(receipt.sha,crypto.createHash('sha256').update(output.lean).digest('hex'))
    assert.equal(output.lean,record.code)
    rows.push([id,record.status,record.summary.theorems.length])
    await p.locator('#close').click()
 }
 for(const width of [1440,1080,820,390,360]){
    await p.setViewportSize({width,height:855})
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'overflow '+width)
 }
 await p.goto(base+'audit.html#pairbirling');await p.waitForSelector('#rows button')
 await p.locator('#direct').click();await p.waitForSelector('#rows button')
 assert.match(p.url(),/native\.html/)
 assert.deepEqual(errors,[])
 fs.writeFileSync('build/native-ui.json',JSON.stringify(rows));console.log('UI OK',rows)
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)})
