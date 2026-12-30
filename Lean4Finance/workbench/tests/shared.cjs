const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path')
;(async()=>{
 const b=await chromium.launch({channel:'chrome'})
 try{
 const p=await b.newPage({viewport:{width:1440,height:900}}),errors=[]
 p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(14000)
 const base='http://127.0.0.1:8787/native.html'
 await p.goto(base);await p.waitForSelector('#rows button')
 const choices=await p.locator('#cases option').evaluateAll(xs=>xs.map(i=>i.value))
 const test=choices.find(id=>id.startsWith('nbcb')&&id.length>82)
 assert(test)
 await p.goto(base+'#'+test);await p.reload()
 await p.locator('#catalog').click();await p.waitForSelector('#libRows details',{state:'attached'})
 let count=await p.locator('#libRows details').count()
 assert(count>=718)
 await p.locator('#libTerm').fill('每股收益')
 assert.match(await p.locator('#libRows').innerText(),/compute_sound/)
 await p.locator('#libTerm').fill('no_common_eps_of_cross_ne')
 await p.locator('#libRows summary').first().click()
 assert.match(await p.locator('#libRows pre').first().innerText(),/ResearchExtensions.ForwardMultiple/)
 await p.screenshot({path:'build/financial-library.png'})
 await p.locator('#close').click()
 let tested=[]
 for(const key of choices.filter(x=>x[65]==='l')){
    await p.goto(base+'#'+key);await p.reload()
    await p.locator('nav button').filter({hasText:'共享依赖'}).click()
    assert.match(await p.locator('#detail').innerText(),/实际导入/)
    if(key===test){
        await p.locator('#rows button').filter({hasText:'no_common_eps_of_cross_ne'}).click()
        assert.match(await p.locator('#detail').innerText(),/ZacksJanuary.checkCenters/)
        await p.screenshot({path:'build/financial-use.png'})
    }
    await p.locator('#save').click()
    const down=p.waitForEvent('download');await p.locator('#record').click()
    const record=JSON.parse(fs.readFileSync(await(await down).path()))
    assert.equal(record.key,key);assert.equal(record.library.key,record.receipt.library)
    tested.push([key,record.library.symbols.length]);await p.locator('#close').click()
 }
 await p.locator('#upload').click()
 assert(await p.locator('#share').isChecked());await p.locator('#share').uncheck()
 await p.locator('#file').setInputFiles(path.resolve('../artifacts/full/cases/pairbirling/source.pdf'));await p.locator('#start').click()
 await p.waitForFunction(()=>location.hash.length===66&&location.hash.startsWith('#n60bf'))
 await p.waitForFunction(()=>!document.querySelector('nav').textContent.includes('共享依赖'))
 for(const width of [1440,970,820,390,360]){
    await p.setViewportSize({width,height:855})
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'overflow '+width)
 }
 assert.deepEqual(errors,[]);fs.writeFileSync('build/shared-ui.json',JSON.stringify({count,tested}));console.log(count,tested)
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)})
