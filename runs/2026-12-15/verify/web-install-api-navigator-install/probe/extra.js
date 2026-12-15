// (a) example/index.html を開いて beforeinstallprompt が来るか (b) <install> 要素をクリックしたらどうなるか
const { chromium } = require('playwright');
const { execSync } = require('child_process');
const serve = require('./server');
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
(async () => {
  const s1 = await serve(8123);
  const ctx = await chromium.launchPersistentContext(__dirname + '/profile3', { headless: false, viewport: null, args: ['--no-proxy-server', '--window-size=1100,750', '--window-position=0,0'] });
  const p = await ctx.newPage();
  await p.goto('http://localhost:8123/'); await sleep(6000);
  console.error('(a) log:', JSON.stringify(await p.textContent('#log')));
  await p.click('#el'); await sleep(2500);
  execSync(`import -window root ${__dirname}/extra-install-element.png`);
  console.error('(b) after clicking <install>: pages', JSON.stringify(ctx.pages().map(x => x.url())));
  await ctx.close(); s1.close();
})().catch(e => { console.error('FATAL', e); process.exit(1); });
