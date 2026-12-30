const {chromium}=require('playwright'), assert=require('node:assert/strict'), fs=require('fs')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome'})
 try{
 const p=await browser.newPage({viewport:{width:1440,height:900}}),errors=[],stats=[]
 p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(12000)
 const root='http://127.0.0.1:8787/audit.html?basis=1#'
 await p.goto(root+'pairbirling')
 await p.locator('#rows button').first().waitFor()
 const keys=await p.locator('#cases option').evaluateAll(os=>os.map(i=>i.value))
 assert.equal(keys.length,10)
 for(const id of keys){
    if(process.argv[2]==='brief'&&!['pairbirling','pairmorning','pairzacks','excel'].includes(id))continue
    await p.goto(root+id);await p.reload()
    await p.locator('#rows button').first().waitFor()
    assert.match(await p.locator('nav button.selected').innerText(),/口径与根因/,id)
    assert.match(await p.locator('#overview').innerText(),/本轮独立前提/)
    const records=p.locator('#rows button').filter({hasText:'历史回归 · K'})
    for(let j=0;j<await records.count();j++){
        await records.nth(j).click()
        const button=p.locator('#detail .ref').first();await button.click()
        await p.locator('#paper .hit').waitFor()
        assert.match(await p.locator('#detail').innerText(),/最小冲突集合/)
    }
    if(id==='pairbirling'){
        await p.locator('#rows button').filter({hasText:'市销率与股数口径'}).first().click()
        await p.waitForSelector('#paper canvas')
        assert.match(await p.locator('#detail').innerText(),/30.272/)
        await p.screenshot({path:'build/basis.png'})
    }
    if(id==='excel')assert.match(await p.locator('#rows').innerText(),/Valuation output!A28/)
    await p.locator('#download').click()
    const down=p.waitForEvent('download');await p.locator('#json').click()
    const r=JSON.parse(fs.readFileSync(await (await down).path()))
    assert(r.basis&&r.basis.source===r.input.source&&r.basis.receipt.count>0)
    stats.push([id,await records.count(),r.basis.regression?.rows.filter(x=>x.status==='excluded').length||0])
    await p.locator('#close').click()
    await p.locator('nav button').first().click()
    assert.match(await p.locator('#overview').innerText(),/完整主题/)
 }
 assert.equal(stats.reduce((a,x)=>a+x[2],0),7)
 if(process.argv[2]!=='brief')assert.equal(stats.reduce((a,x)=>a+x[1],0),12)
 assert.deepEqual(errors,[])
 fs.writeFileSync('build/basis-'+(process.argv[2]||'all')+'.json',JSON.stringify(stats));console.log('BROWSER_OK',stats)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
