#!/usr/bin/env node
// 図（SVG）を、記事の中と同じ幅・フォントで PNG にして目で確かめるための道具。
//   node scripts/render_figures.js content/figures/<slug>/*.svg     -> 同じ場所に <名前>.png（コミットしない）
//   node scripts/render_figures.js --mobile content/figures/<slug>/a.svg   スマホ幅（390px）で
// 文字のはみ出し・重なり、吹き出しの位置、小さすぎる文字を、出力した PNG を開いて確かめる。
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

(async () => {
  const args = process.argv.slice(2);
  const mobile = args.includes('--mobile');
  const files = args.filter(a => !a.startsWith('--'));
  if (!files.length) { console.error('usage: node scripts/render_figures.js [--mobile] <file.svg>...'); process.exit(2); }
  const css = fs.readFileSync(path.join(__dirname, 'style.css'), 'utf8');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: mobile ? 390 : 800, height: 600 }, deviceScaleFactor: 1 });
  for (const f of files) {
    const svg = fs.readFileSync(f, 'utf8').replace(/<\?xml[^>]*\?>/, '');
    await page.setContent(`<!doctype html><html><head><style>${css}</style></head><body class="is-article">
      <div class="part" style="margin:0"><figure class="fig"><div class="fig-svg">${svg}</div><figcaption>${path.basename(f)}</figcaption></figure></div></body></html>`);
    const el = await page.$('.fig');
    const out = f.replace(/\.svg$/, mobile ? '.mobile.png' : '.png');
    await el.screenshot({ path: out });
    const small = await page.$$eval('.fig-svg svg text', ts => ts.filter(t => t.getBoundingClientRect().height && parseFloat(getComputedStyle(t).fontSize) * (t.ownerSVGElement.getBoundingClientRect().width / t.ownerSVGElement.viewBox.baseVal.width) < 11.5).length);
    console.log(`${out}${small ? `  （表示で 11.5px 未満の文字が ${small} 個）` : ''}`);
  }
  await browser.close();
})();
