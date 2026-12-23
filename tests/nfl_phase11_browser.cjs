// Read a private generated board in memory. Usage: node tests/nfl_phase11_browser.cjs BOARD
const {chromium} = require('playwright')
const fs = require('node:fs')
const assert = require('node:assert/strict')

async function run() {
  const browser = await chromium.launch({executablePath: process.env.CHROME_PATH || undefined})
  try {
    const source = fs.readFileSync(process.argv[2], 'utf8')
    for (const width of [390, 1366]) {
      const page = await browser.newPage({viewport: {width, height: 840}})
      const errors = []
      page.on('pageerror', e => errors.push(e.message))
      await page.setContent(source)
      const payload = JSON.parse(await page.locator('[data-source]').textContent())
      const all = payload.rows
      const positive = all.filter(r => r.ev > 0)
      const rows = page.locator('tr.record')
      const filters = page.locator('select')
      assert.equal(await page.locator('th').count(), 8)
      assert.equal(await rows.count(), positive.length)
      assert.equal(await filters.count(), 10)
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
      const grid = page.locator('.grid')
      const first = rows.first().locator('td').first()
      const left = (await first.boundingBox()).x
      await grid.evaluate(x => {x.scrollLeft = x.scrollWidth})
      assert.ok(Math.abs((await first.boundingBox()).x - left) < 1)
      assert.ok(await grid.evaluate(x => {
        const last=x.querySelector('th:last-child').getBoundingClientRect()
        return last.left >= x.querySelector('th').getBoundingClientRect().right - 1 &&
          last.right <= x.getBoundingClientRect().right + 1
      }))
      await grid.evaluate(x => {x.scrollLeft = 0})
      await rows.first().locator('button').click()
      const detail = page.locator('.more').first()
      assert.match(await detail.innerText(), /Prior EV/)
      assert.match(await detail.innerText(), /Segment P&L per bet/)
      if (positive[0].history) {
        const summary = detail.locator('summary')
        assert.match(await detail.innerText(), /Opening observed|Stale|Missing|Blocked/)
        if (await summary.count()) {
          await summary.click()
          const entries = detail.locator('.tick')
          assert.equal(await entries.count(), positive[0].history.ticks.length)
          assert.match(await entries.first().innerText(), /EV/)
          assert.ok(await detail.evaluate(e => e.scrollWidth <= e.clientWidth + 1))
        }
      }
      await filters.first().selectOption('All rows')
      assert.equal(await rows.count(), all.length)
      const times = await rows.locator('td:first-child small').allTextContents()
      assert.deepEqual(times, [...all].sort((a,b)=>(a.utc||'~').localeCompare(b.utc||'~')).map(r=>r.time))
      for (const [i,key] of ['role','model','tier','market','status','signal','movement','betStatus'].entries()) {
        const value = all.find(r=>r[key])?.[key]
        if (!value) continue
        await filters.nth(i+1).selectOption(value)
        assert.equal(await rows.count(), all.filter(r=>r[key]===value).length)
        await filters.nth(i+1).selectOption('All')
      }
      await filters.last().selectOption('4W P&L')
      const cash = await rows.locator('td:nth-child(7)').allTextContents()
      const values = cash.map(x=>x==='—' ? -Infinity : Number(x.split(' / ')[1].replace(/[$,]/g,'')))
      assert.deepEqual(values, all.map(r=>r.four?.pnl??-Infinity).sort((a,b)=>b-a))
      if (all.some(r=>r.four)) {
        await rows.first().locator('button').click()
        assert.match(await detail.innerText(), /Segment P&L per bet .*n=\d+/)
      }
      await filters.last().selectOption('Model EV')
      assert.equal((await rows.first().locator('td').nth(3).innerText()).split('\n')[0],
        '+'+(Math.max(...positive.map(r=>r.ev))*100).toFixed(2)+'%')
      await page.locator('[data-reset]').click()
      assert.equal(await rows.count(), positive.length)
      assert.equal(await filters.last().inputValue(), 'Start time')
      assert.deepEqual(errors, [])
      console.log(width, 'px passed', all.length, 'rows', positive.length, 'positive')
      await page.close()
    }
  } finally { await browser.close() }
}
run().catch(e=>{ console.error(e);process.exitCode=1 })
