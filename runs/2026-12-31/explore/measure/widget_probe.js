// 部品に入力して、画面に出た文字を JSON で出す（check_widget.py が呼ぶ）
const fs = require('fs'); const { chromium } = require(process.env.PW || 'playwright');
(async () => {
  const cases = JSON.parse(fs.readFileSync(0, 'utf8')), b = await chromium.launch(), p = await b.newPage(), out = [], errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.setContent('<div>' + fs.readFileSync(process.argv[2], 'utf8') + '</div>');
  for (const c of cases) {
    for (const [i, k] of ['limit', 'threads', 'work', 'period'].entries()) await p.fill('#cll-' + k, String(c[i]));
    out.push(await p.evaluate(() => Object.fromEntries(['lead', 'value', 'detail', 'edge', 'chart'].map(k => [k, document.getElementById('cll-' + k).hidden ? '(hidden)' : document.getElementById('cll-' + k).textContent]))));
  }
  console.log(JSON.stringify({ out, errs })); await b.close();
})();
