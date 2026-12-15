// node server.js : 8001(本体) と 8002(別オリジン) で同じファイルを配信
const http = require('http'), fs = require('fs'), path = require('path');
const types = { '.html': 'text/html', '.json': 'application/manifest+json', '.png': 'image/png' };
for (const port of [8001, 8002]) {
  http.createServer((req, res) => {
    const p = path.join(__dirname, 'public', new URL(req.url, 'http://x').pathname.replace(/\/$/, '/index.html'));
    fs.readFile(p, (e, buf) => {
      if (e) { res.writeHead(404); return res.end('not found'); }
      res.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' });
      res.end(buf);
    });
  }).listen(port, () => console.log('listening', port));
}
