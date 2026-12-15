// ローカル確認専用。公開サーバーには使わない
const http = require('http'), fs = require('fs'), path = require('path');
const root = __dirname;
const types = { '.html': 'text/html', '.webmanifest': 'application/manifest+json', '.png': 'image/png' };
http.createServer((req, rsp) => {
  try {
    let p = decodeURIComponent(req.url.split('?')[0]); if (p === '/') p = '/index.html';
    const f = path.normalize(path.join(root, p));
    if (!f.startsWith(root + path.sep)) { rsp.writeHead(403); return rsp.end('forbidden'); }
    if (!fs.existsSync(f) || !fs.statSync(f).isFile()) { rsp.writeHead(404); return rsp.end('not found'); }
    rsp.writeHead(200, { 'content-type': types[path.extname(f)] || 'text/plain', 'access-control-allow-origin': '*' });
    fs.createReadStream(f).on('error', () => rsp.destroy()).pipe(rsp);
  } catch (e) {
    if (!rsp.headersSent) rsp.writeHead(400);
    rsp.end('bad request');
  }
}).listen(8123, '127.0.0.1');
