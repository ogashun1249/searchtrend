#!/usr/bin/env node
// 操作できる部品（content/widgets/ の HTML 断片）を、記事の中と同じ CSS で実際のブラウザーに表示して確かめる道具。
//   node scripts/render_widgets.js content/widgets/<slug>/*.html   -> 同じ場所に <名前>.pc.png と <名前>.mobile.png（コミットしない）
// 幅 1280 と 390 で、JavaScript のエラー、外部への通信、横のはみ出し、名前の無い入力欄、小さすぎるボタンを調べる。
// 問題があれば1行ずつ出して終了コード 1。計算や正誤の正しさは見ない（それは explore-reviewer の仕事）。
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

(async () => {
  const files = process.argv.slice(2);
  if (!files.length) { console.error('usage: node scripts/render_widgets.js <file.html>...'); process.exit(2); }
  const css = fs.readFileSync(path.join(__dirname, 'style.css'), 'utf8');
  const browser = await chromium.launch();
  let bad = 0;
  for (const f of files) {
    for (const [name, width] of [['pc', 1280], ['mobile', 390]]) {
      const page = await browser.newPage({ viewport: { width, height: 800 }, deviceScaleFactor: 1 });
      const problems = [];
      page.on('pageerror', e => problems.push(`JavaScript のエラー: ${e.message}`));
      page.on('console', m => { if (m.type() === 'error') problems.push(`console.error: ${m.text()}`); });
      page.on('request', r => { if (/^(https?|wss?):/.test(r.url())) problems.push(`外部への通信: ${r.url()}`); });
      const lang = f.split(path.sep).includes('en') ? 'en' : 'ja';
      await page.setContent(`<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><style>${css}</style></head>
        <body class="is-article"><main class="wrap"><div class="post"><div class="body"><section class="part">
        <div class="widget" style="margin-top:20px">${fs.readFileSync(f, 'utf8')}</div></section></div></div></main></body></html>`);
      await page.waitForTimeout(300);
      problems.push(...await page.evaluate(() => {
        const out = [];
        if (document.documentElement.scrollWidth > document.documentElement.clientWidth) out.push('ページが横にはみ出す');
        const w = document.querySelector('.widget');
        if (w.scrollWidth > w.clientWidth + 1) out.push('部品の中身が横にはみ出す');
        for (const el of w.querySelectorAll('input, select')) {
          if (!el.labels.length && !el.getAttribute('aria-label')) out.push(`入力欄に label がない: ${el.id || el.name || el.type}`);
        }
        for (const b of w.querySelectorAll('button')) {
          const r = b.getBoundingClientRect();
          if (r.height && r.height < 40) out.push(`ボタンが小さい（${Math.round(r.height)}px）: ${b.textContent.trim().slice(0, 20)}`);
        }
        return out;
      }));
      const png = f.replace(/\.html$/, `.${name}.png`);
      await (await page.$('.widget')).screenshot({ path: png });
      console.log(`${png}: ${problems.length ? 'NG' : 'ok'}`);
      for (const p of new Set(problems)) { console.log(`  - ${p}`); bad++; }
      await page.close();
    }
  }
  await browser.close();
  process.exit(bad ? 1 : 0);
})();
