const { chromium } = require('playwright');
const BASE = 'http://localhost:8001';
const TIMEOUT = 8000;
// クリック(ユーザー操作)の中で任意の navigator.install 呼び出しを行い、結果を返す
async function clickCall(page, argsExpr) {
  await page.evaluate(({ argsExpr, TIMEOUT }) => {
    window.__res = null;
    const b = document.createElement('button'); b.id = 't' + Math.random().toString(36).slice(2); b.textContent = 'T';
    b.style.cssText = 'position:fixed;top:0;left:0;width:80px;height:40px;z-index:9';
    b.onclick = () => {
      const t0 = performance.now();
      let p;
      try { p = navigator.install(...eval(argsExpr)); }
      catch (e) { window.__res = `sync throw ${e.name}: ${e.message}`; return; }
      p.then(v => window.__res = `resolved ${JSON.stringify(v)} (${Math.round(performance.now()-t0)}ms)`,
             e => window.__res = `rejected ${e.name}: ${e.message} (${Math.round(performance.now()-t0)}ms)`);
      setTimeout(() => { if (!window.__res) window.__res = `pending after ${TIMEOUT}ms`; }, TIMEOUT);
    };
    document.body.appendChild(b); window.__bid = b.id;
  }, { argsExpr, TIMEOUT });
  const id = await page.evaluate(() => window.__bid);
  await page.click('#' + id);
  await page.waitForFunction(() => window.__res, null, { timeout: TIMEOUT + 3000 });
  return page.evaluate(() => window.__res);
}
(async () => {
  const mode = process.env.MODE || 'headless';  // headless | headed | headed-persistent
  let browser, ctx;
  if (mode === 'headed-persistent') {
    require('fs').rmSync(__dirname + '/.profile', { recursive: true, force: true });
    ctx = await chromium.launchPersistentContext(__dirname + '/.profile', { headless: false });
    browser = ctx;
  } else {
    browser = await chromium.launch({ headless: mode === 'headless' });
    ctx = await browser.newContext();
  }
  console.log('mode:', mode);
  let page = await ctx.newPage();
  console.log('UA:', await page.evaluate(() => navigator.userAgent));
  page.on('console', m => console.log('  [console]', m.type(), m.text()));
  page.on('dialog', d => console.log('  [dialog]', d.type(), d.message()));
  await page.goto(BASE + '/');
  console.log('\n## (1) 機能検出');
  console.log(JSON.stringify(await page.evaluate(() => {
    const el = document.querySelector('#el');
    const r = el.getBoundingClientRect();
    return {
      isSecureContext, inNavigator: 'install' in navigator, typeof: typeof Navigator.prototype.install,
      installCtor: el.constructor.name, isUnknown: el instanceof HTMLUnknownElement,
      HTMLInstallElement: typeof window.HTMLInstallElement,
      protoProps: Object.getOwnPropertyNames(Object.getPrototypeOf(el)),
      rect: [Math.round(r.width), Math.round(r.height)], innerText: el.innerText,
      btnHidden: document.querySelector('#btn').hidden,
      policyAllows: document.featurePolicy ? document.featurePolicy.allowsFeature('web-app-installation') : 'n/a',
    };
  }), null, 1));
  console.log('permissions.query:', await page.evaluate(() =>
    navigator.permissions.query({ name: 'web-app-installation' }).then(s => s.state, e => `${e.name}: ${e.message}`)));
  await page.screenshot({ path: 'install-element.png', clip: { x: 0, y: 0, width: 400, height: 120 } });

  console.log('\n## (2) ユーザー操作なしで呼ぶ (ページ読み込み時のスクリプトから)');
  {
    const p2 = await ctx.newPage();
    await p2.addInitScript(() => addEventListener('load', () => {
      window.__auto = 'pending';
      try { navigator.install().then(v => window.__auto = 'resolved ' + JSON.stringify(v), e => window.__auto = `rejected ${e.name}: ${e.message}`); }
      catch (e) { window.__auto = `sync throw ${e.name}: ${e.message}`; }
    }));
    await p2.goto(BASE + '/');
    await p2.waitForTimeout(3000);
    console.log('load 時 ->', await p2.evaluate(() => window.__auto));
    await p2.close();
  }
  console.log('(参考) page.evaluate から呼ぶ ->', await page.evaluate(() => {
    let p; try { p = navigator.install(); } catch (e) { return `sync throw ${e.name}: ${e.message}`; }
    return Promise.race([p.then(v => 'resolved ' + JSON.stringify(v), e => `rejected ${e.name}: ${e.message}`),
                         new Promise(r => setTimeout(() => r('pending after 5000ms'), 5000))]);
  }));
  console.log('\n## (3) クリックから呼ぶ (index.html, id あり)');
  await page.close(); page = await ctx.newPage(); await page.goto(BASE + '/');
  await page.click('#btn');
  await page.waitForTimeout(2000);
  if (process.env.DISPLAY) { try { require('child_process').execSync(`import -window root screen-${mode}-btn.png`); console.log('screen saved'); } catch (e) { console.log('screen err', e.message); } }
  await page.waitForTimeout(TIMEOUT);
  console.log('log:', JSON.stringify(await page.textContent('#log')));
  console.log('<install> 要素クリック:');
  await page.close(); page = await ctx.newPage(); await page.goto(BASE + '/');
  await page.evaluate(() => document.querySelector('#btn').remove());
  try { await page.click('#el', { timeout: 3000 }); await page.waitForTimeout(2000);
    if (process.env.DISPLAY) { try { require('child_process').execSync(`import -window root screen-${mode}-el.png`); } catch (e) {} }
    await page.waitForTimeout(TIMEOUT); console.log('log:', JSON.stringify(await page.textContent('#log'))); }
  catch (e) { console.log('click failed:', e.message.split('\n')[0]); }

  console.log('\n## (4) manifest の不備');
  for (const p of ['/noid.html', '/nomanifest.html']) {
    const pg = await ctx.newPage(); await pg.goto(BASE + p);
    console.log(p, '->', await clickCall(pg, '[]')); await pg.close();
  }
  await page.goto(BASE + '/');
  const cases = [
    ['options に manifest なし', '[{}]'],
    ['manifest が空文字', '[{manifest: ""}]'],
    ['存在しない manifest', '[{manifest: "/nope.json"}]'],
    ['id なし manifest + manifestId なし', '[{manifest: "/manifest-noid.json"}]'],
    ['id なし manifest + manifestId 不一致', '[{manifest: "/manifest-noid.json", manifestId: "/wrong"}]'],
    ['id なし manifest + manifestId 一致', '[{manifest: "/manifest-noid.json", manifestId: "/noid.html"}]'],
    ['(5) 別オリジン localhost:8002', '[{manifest: "http://localhost:8002/manifest.json"}]'],
    ['(5) 別オリジン 127.0.0.1:8002', '[{manifest: "http://127.0.0.1:8002/manifest.json"}]'],
    ['(5) 別オリジン manifestId 付き', '[{manifest: "http://127.0.0.1:8002/manifest-noid.json", manifestId: "http://127.0.0.1:8002/noid.html"}]'],
  ];
  for (const [label, expr] of cases) { const pg = await ctx.newPage(); await pg.goto(BASE + '/'); console.log(label, '->', await clickCall(pg, expr)); await pg.close(); }

  console.log('\n## iframe 内から呼ぶ');
  await page.close(); page = await ctx.newPage(); await page.goto(BASE + '/');
  await page.evaluate(b => { const f = document.createElement('iframe'); f.src = b + '/'; f.id = 'f'; document.body.appendChild(f); }, BASE);
  await page.waitForTimeout(1000);
  const frame = page.frames().find(f => f !== page.mainFrame());
  console.log('iframe ->', await clickCall(frame, '[]'));
  await browser.close();
})().catch(e => { console.error('FATAL', e); process.exit(1); });
