const { chromium } = require('playwright');
(async () => {
  const headless = process.argv[2] !== 'headed';
  const browser = await chromium.launch({ headless, channel: process.argv[3] });
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  page.on('request', r => console.log('  [req]', r.url()));
  await page.goto('http://localhost:8001/noid.html');
  const cdp = await ctx.newCDPSession(page);
  for (const name of ['web-app-installation', 'webAppInstallation']) {
    try { await cdp.send('Browser.setPermission', { permission: { name }, setting: 'granted', origin: 'http://localhost:8001' }); console.log('setPermission ok', name); }
    catch (e) { console.log('setPermission err', name, e.message); }
  }
  try { console.log('installability', JSON.stringify(await cdp.send('Page.getInstallabilityErrors'))); } catch (e) { console.log(e.message); }
  try { console.log('manifest', JSON.stringify(await cdp.send('Page.getAppManifest')).slice(0, 300)); } catch (e) { console.log(e.message); }
  console.log('perm state', await page.evaluate(() => navigator.permissions.query({ name: 'web-app-installation' }).then(s => s.state)));
  await page.click('#btn');
  for (let i = 0; i < 6; i++) { await page.waitForTimeout(5000); console.log((i+1)*5 + 's log:', JSON.stringify(await page.textContent('#log'))); if (await page.textContent('#log')) break; }
  await browser.close();
})();
