// 永続プロファイル + Xvfb で、ダイアログのボタンを実際にクリックして結果を見る
const { chromium } = require('playwright');
const { execSync } = require('child_process');
const serve = require('./server');
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const xclick = (x, y) => execSync(`python3 ${__dirname}/xclick.py ${x} ${y}`);
const shot = (n) => execSync(`import -window root ${__dirname}/${n}.png`);
(async () => {
  const s1 = await serve(8123), s2 = await serve(8124);
  const ctx = await chromium.launchPersistentContext(__dirname + '/profile2', { headless: false, viewport: null, args: ['--no-proxy-server', '--window-size=1100,750', '--window-position=0,0'] });
  ctx.on('page', p => console.error('  [ctx] new page:', p.url()));
  const run = async (name, args, steps) => {
    const p = await ctx.newPage(); p.on('close', () => console.error('  [page closed]', name));
    await p.goto('http://localhost:8123/probe.html'); await sleep(1500);
    await p.evaluate(([n, a]) => { window.nextCase = n; window.nextArgs = a ?? undefined; }, [name, args]);
    await p.click('#go'); await sleep(2500);
    for (const [label, x, y] of steps) { shot(`acc-${name}-${label}`); xclick(x, y); await sleep(3000); }
    shot(`acc-${name}-end`);
    const r = p.isClosed() ? 'page closed' : JSON.stringify(await p.evaluate(() => window.results.filter(r => r.case !== 'onload-no-activation')));
    console.error(name, r);
    console.error('  pages:', JSON.stringify(ctx.pages().map(x => x.url())));
    const perm = p.isClosed() ? '-' : await p.evaluate(async () => (await navigator.permissions.query({ name: 'web-app-installation' })).state);
    console.error('  web-app-installation permission =', perm);
  };
  await run('cancel', null, [['dialog', 595, 381]]);           // Cancel ボタン
  await run('current', null, [['dialog', 710, 381]]);          // Install ボタン
  await run('cross', { manifest: 'http://127.0.0.1:8124/manifest.webmanifest', manifestId: 'http://127.0.0.1:8124/' },
    [['perm', 401, 226], ['dialog', 710, 381]]);               // Allow → Install
  await sleep(1000);
  await ctx.close(); s1.close(); s2.close();
})().catch(e => { console.error('FATAL', e); process.exit(1); });
