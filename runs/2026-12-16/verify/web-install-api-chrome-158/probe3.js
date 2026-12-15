// <install> 要素: 読み込み直後クリックと、待ってからクリックの比較 (headed + 永続プロファイル)
const { chromium } = require('playwright');
const { execSync } = require('child_process');
const x = a => execSync(`python3 ${__dirname}/xinput.py ${a}`);
(async () => {
  require('fs').rmSync(__dirname + '/.profile3', { recursive: true, force: true });
  const ctx = await chromium.launchPersistentContext(__dirname + '/.profile3', { headless: false, viewport: null, args: ['--window-position=0,0', '--window-size=1280,800'] });
  const page = ctx.pages()[0];
  for (const wait of [0, 200, 500, 1000, 1500]) {
    await page.goto('http://localhost:8001/');
    await page.evaluate(() => document.querySelector('#btn').remove());
    if (wait) await page.waitForTimeout(wait);
    await page.click('#el');
    await page.waitForTimeout(1500);
    x('key Escape');
    await page.waitForTimeout(1000);
    console.log(`wait ${wait}ms ->`, JSON.stringify(await page.textContent('#log')));
  }
  await ctx.close();
})();
