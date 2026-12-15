const { chromium } = require('playwright');
const serve = require('./server');
const headless = process.env.HEADFUL ? false : true;
const extraArgs = process.env.ARGS ? process.env.ARGS.split(' ') : [];
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
(async () => {
  const s1 = await serve(8123), s2 = await serve(8124);
  const browser = await chromium.launch({ headless, channel: process.env.CHANNEL || undefined, args: ['--no-proxy-server', '--host-resolver-rules=MAP demo.test 127.0.0.1', ...extraArgs] });
  console.error('browser', browser.version(), 'headless', headless, 'args', extraArgs.join(' ') || '(none)');
  const ctx = await browser.newContext();
  const page = await ctx.newPage(); page.setDefaultTimeout(10000);
  page.on('console', m => console.error('  [console]', m.text()));
  page.on('dialog', d => { console.error('  [dialog]', d.type(), d.message()); d.dismiss(); });

  // (1) 公開状況
  for (const url of ['about:blank', 'http://demo.test:8123/probe.html', 'http://localhost:8123/probe.html']) {
    await page.goto(url);
    const r = await page.evaluate(() => ({ isSecureContext, install: typeof navigator.install,
      el: document.createElement('install').constructor.name,
      hasInstallElementCtor: typeof window.HTMLInstallElement,
      bip: 'onbeforeinstallprompt' in window }));
    console.error('(1)', url, JSON.stringify(r));
  }
  // localhost で詳しく
  await page.goto('http://localhost:8123/probe.html'); await sleep(1500);
  const perm = await page.evaluate(async () => { try { return (await navigator.permissions.query({ name: 'web-app-installation' })).state; } catch (e) { return e.name + ': ' + e.message; } });
  console.error('(perm) web-app-installation =', perm);
  const elInfo = await page.evaluate(() => { const e = document.getElementById('el'); return { ctor: e.constructor.name, rect: JSON.stringify(e.getBoundingClientRect()), props: Object.getOwnPropertyNames(Object.getPrototypeOf(e)), isValid: e.isValid, invalidReason: e.invalidReason, display: getComputedStyle(e).display }; });
  console.error('(4) <install> element', JSON.stringify(elInfo));

  ctx.on('page', p => console.error('  [ctx] new page opened:', p.url()));
  const cases = [
    ['onload-only', null],
    ['click-empty-options', {}],
    ['click-bad-manifest', { manifest: '/bad.webmanifest' }],
    ['click-manifestId-mismatch', { manifest: '/manifest.webmanifest', manifestId: 'http://localhost:8123/other' }],
    ['click-cross-origin', { manifest: 'http://127.0.0.1:8124/manifest.webmanifest', manifestId: 'http://127.0.0.1:8124/' }],
    ['click-current-document', undefined],
  ];
  for (const [name, args] of cases) {
    const p = await ctx.newPage(); p.setDefaultTimeout(10000);
    p.on('close', () => console.error('  [page closed during]', name));
    await p.goto('http://localhost:8123/probe.html'); await sleep(1000);
    if (args !== null) {
      await p.evaluate(([n, a]) => { window.nextCase = n; window.nextArgs = a; }, [name, args === undefined ? '__undef' : args]);
      if (args === undefined) await p.evaluate(() => { window.nextArgs = undefined; });
      await p.click('#go');
    }
    await sleep(+(process.env.WAIT || 4000));
    try { for (const r of await p.evaluate(() => window.results)) console.error('(2/3)', name, JSON.stringify(r)); }
    catch (e) { console.error('(2/3)', name, 'could not read results:', e.message.split('\n')[0]); }
    console.error('  pages now:', JSON.stringify(ctx.pages().map(x => x.url())));
    if (!p.isClosed()) await p.close();
  }
  // iframe
  const page2 = await ctx.newPage(); page2.setDefaultTimeout(10000); await page2.goto('http://localhost:8123/iframe.html'); await sleep(1500);
  const fr = page2.frames()[1];
  await fr.evaluate(() => { window.nextCase = 'iframe-click'; });
  await fr.click('#go'); await sleep(1500);
  for (const r of await fr.evaluate(() => window.results)) console.error('(iframe)', JSON.stringify(r));
  await browser.close(); s1.close(); s2.close();
})().catch(e => { console.error('FATAL', e); process.exit(1); });
