// example/ を配信する最小サーバ。probe.html と iframe.html も配る
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..', 'example');
const types = { '.html': 'text/html', '.webmanifest': 'application/manifest+json', '.png': 'image/png' };
module.exports = (port) => new Promise((res) => {
  const s = http.createServer((req, rsp) => {
    let p = req.url.split('?')[0]; if (p === '/') p = '/index.html';
    let f = path.join(root, p);
    if (!fs.existsSync(f)) f = path.join(__dirname, p);
    if (!fs.existsSync(f)) { rsp.writeHead(404); return rsp.end('nf'); }
    rsp.writeHead(200, { 'content-type': types[path.extname(f)] || 'text/plain', 'access-control-allow-origin': '*' });
    fs.createReadStream(f).pipe(rsp);
  }).listen(port, () => res(s));
});
