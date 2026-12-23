// Verify the private report locally against its JSON companion, offline.
const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const fs=require('node:fs')
const assert=require('node:assert/strict')
const path=require('node:path')

async function run(){
  const file=path.resolve(process.argv[2])
  const d=JSON.parse(fs.readFileSync(file.replace(/\.html$/,'.json'),'utf8'))
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined})
  try{
    for(const width of [390,1366]){
      const page=await browser.newPage({viewport:{width,height:900},offline:true})
      const errors=[]
      page.on('pageerror',e=>errors.push(e.message))
      page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push('network request')})
      await page.goto(pathToFileURL(file).href)
      const rows=page.locator('tbody button')
      assert.equal(await rows.count(),d.items.length)
      for(const [name,s] of Object.entries(d.snapshots)){
        await page.getByRole('button',{name,exact:true}).click()
        const msg=await page.locator('#summary').textContent()
        if(s.status==='COVERED'){
          assert.ok(msg.includes(s.count+' open'))
          assert.ok(msg.includes((s.risk/100).toLocaleString('en-US',{style:'currency',currency:'USD'})))
          await page.selectOption('#review','Open at snapshot')
          assert.equal(await rows.count(),s.count)
          await page.click('#reset')
        }else{
          assert.ok(msg.includes('Unknown exposure')&&!msg.includes('$'))
          assert.ok(await page.locator('#review option').nth(1).evaluate(el=>el.disabled))
        }
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      }
      for(const [mode,key] of [['Repeated imports','repeated_sightings'],['Refunds','refund'],['Corrections','corrections']]){
        await page.selectOption('#review',mode)
        assert.equal(await rows.count(),d.items.filter(r=>r[key]>0).length)
      }
      await page.click('#reset')
      for(const status of ['OPEN','SETTLED','PLACEMENT_NOT_COVERED','VOID']){
        await page.selectOption('#status',status)
        assert.equal(await rows.count(),d.counts[status]||0)
      }
      await page.click('#reset')
      await page.selectOption('#link','Signal')
      assert.equal(await rows.count(),d.items.filter(r=>r.release).length)
      if(await rows.count()){
        await rows.first().click()
        assert.match(await page.locator('.info').innerText(),/Original Full Kelly/)
        assert.match(await page.locator('.info').innerText(),/Wallet history/)
      }
      await page.fill('#search','no such selection')
      assert.equal(await rows.count(),0)
      await page.click('#reset')
      assert.equal(await rows.count(),d.items.length)
      assert.deepEqual(errors,[])
      if(process.env.NFL_SCREENSHOT_DIR)await page.screenshot({path:path.join(process.env.NFL_SCREENSHOT_DIR,'positions-'+width+'.png')})
      await page.close()
      console.log(width,'px passed')
    }
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
