// Exercise a local verified report without sending the private data anywhere.
const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const {chromium}=require('playwright')

async function run() {
  const file=path.resolve(process.argv[2])
  const report=JSON.parse(fs.readFileSync(file.replace(/\.html$/,'.json'),'utf8'))
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined})
  try {
    for (const width of [390,1366]) {
      const page=await browser.newPage({viewport:{width,height:860},offline:true})
      const errors=[]
      page.on('pageerror',e=>errors.push(e.message))
      page.on('request',r=>{if(!r.url().startsWith('file:')) errors.push('unexpected network')})
      await page.goto(pathToFileURL(file).href)
      assert.equal(await page.locator('nav button').count(),8)
      assert.equal(await page.locator('nav [aria-pressed=true]').innerText(),'30 days')
      for(const [name,w] of Object.entries(report.periods)){
        await page.getByRole('button',{name,exact:true}).click()
        assert.ok((await page.locator('#coverage').innerText()).includes(w.coverage))
        const money=v=>v==null?'—':v.toLocaleString('en-US',{style:'currency',currency:'USD'})
        const cards=await page.locator('.amount').allTextContents()
        assert.equal(cards[0],String(w.all.bets))
        assert.equal(cards[1],money(w.all.pnl_usd))
        assert.equal(cards[3],money(w.all.pnl_per_bet_usd))
        const amounts=await page.locator('#partition tbody td:nth-child(5)').allTextContents()
        assert.deepEqual(amounts,[w.signals,w.against,w.unmatched,w.all].map(r=>money(r.pnl_usd)))
        assert.equal(await page.locator('#trend svg').count(),w.all.bets?1:0)
        if(w.all.bets){
          const svg=page.locator('#trend svg')
          const rect=await svg.boundingBox()
          await svg.hover({position:{x:Math.floor(rect.width-1),y:50}})
          assert.ok((await page.locator('#range').textContent()).includes('Cumulative '+money(w.all.pnl_usd)))
        }
        assert.equal(await page.locator('#breakdown tbody tr').count(),w.cohorts.length)
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      }
      const w=report.periods.Lifetime
      for(const field of ['release','role','market','tier','segment','kind']){
        const value=w.cohorts.find(g=>g[field])?.[field]
        if(!value)continue
        await page.locator('#'+field).selectOption(value)
        assert.equal(await page.locator('#breakdown tbody tr').count(),w.cohorts.filter(g=>g[field]===value).length)
        await page.locator('#reset').click()
      }
      for(const mode of ['markets','reasons']){
        await page.locator('#mode').selectOption(mode)
        assert.equal(await page.locator('#breakdown tbody tr').count(),w[mode].length)
      }
      await page.locator('#reset').click()
      assert.equal(await page.locator('#breakdown tbody tr').count(),w.cohorts.length)
      assert.deepEqual(errors,[])
      if(process.env.NFL_SCREENSHOT_DIR)await page.screenshot({path:path.join(process.env.NFL_SCREENSHOT_DIR,'dashboard-'+width+'.png'),fullPage:true})
      await page.close()
      console.log(width,'px passed')
    }
  } finally {await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
