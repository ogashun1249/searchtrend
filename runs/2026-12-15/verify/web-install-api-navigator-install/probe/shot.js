// headful + Xvfb で navigator.install() を呼び、画面全体（ブラウザUI込み）を撮る
const { chromium } = require('playwright');
const { execSync } = require('child_process');
const serve = require('./server');
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
(async () => {
  const s1 = await serve(8123), s2 = await serve(8124);
  // newContext() はシークレット相当なのでインストール不可。永続プロファイルで起動する
  const ctx = await chromium.launchPersistentContext(__dirname + '/profile', { headless: !!process.env.HEADLESS, viewport: null, args: ['--no-proxy-server', '--window-size=1100,750'] });
  ctx.on('page', p => console.error('  [ctx] new page:', p.url()));
  for (const [name, args] of [['current', undefined], ['cross-origin', { manifest: 'http://127.0.0.1:8124/manifest.webmanifest', manifestId: 'http://127.0.0.1:8124/' }]]) {
    const p = await ctx.newPage();
    await p.goto('http://localhost:8123/probe.html'); await sleep(1500);
    await p.evaluate(([n, a]) => { window.nextCase = n; window.nextArgs = a; }, [name, args ?? null]);
    if (args === undefined) await p.evaluate(() => { window.nextArgs = undefined; });
    await p.click('#go'); await sleep(3000);
    if (!process.env.HEADLESS) execSync(`import -window root shot-${name}.png`);
    console.error(name, JSON.stringify(await p.evaluate(() => window.results.filter(r => r.case !== 'onload-no-activation'))));
    if (!p.isClosed()) { await p.keyboard.press('Escape'); await sleep(1000); }
    if (!p.isClosed()) console.error(name, 'after Escape', JSON.stringify(await p.evaluate(() => window.results.filter(r => r.case !== 'onload-no-activation'))));
    if (!p.isClosed()) await p.close();
  }
  await ctx.close(); s1.close(); s2.close();
})().catch(e => { console.error('FATAL', e); process.exit(1); });
