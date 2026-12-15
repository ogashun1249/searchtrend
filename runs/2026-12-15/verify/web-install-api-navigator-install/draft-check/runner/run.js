// 原稿の serve.js で配信中の http://localhost:8123/ を、永続プロファイル + headful で開き、
// ボタン押下 → ダイアログの Install を XTest でクリック → ページのログを読む
const { chromium } = require('playwright');
const { execSync } = require('child_process');
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const out = __dirname + '/..';
const shot = (n) => execSync(`import -window root ${out}/${n}.png`);
const xclick = (x, y) => execSync(`python3 -I ${__dirname}/xclick.py ${x} ${y}`);
const steps = (process.env.CLICKS || '').split(';').filter(Boolean).map(s => s.split(',').map(Number));
(async () => {
  const ctx = await chromium.launchPersistentContext(out + '/profile', { headless: false, viewport: null,
    args: ['--no-proxy-server', '--window-size=1100,750', '--window-position=0,0'] });
  const p = ctx.pages()[0] || await ctx.newPage();
  await p.goto('http://localhost:8123/'); await sleep(2000);
  console.log('typeof navigator.install =', await p.evaluate(() => typeof navigator.install));
  console.log('log(onload) =', JSON.stringify(await p.textContent('#log')));
  await p.click('#btn'); await sleep(2500);
  shot('dc-dialog');
  for (const [x, y] of steps) { xclick(x, y); await sleep(3000); }
  shot('dc-end');
  console.log('log(after) =', JSON.stringify(await p.textContent('#log')));
  await ctx.close();
})().catch(e => { console.error('FATAL', e); process.exit(1); });
