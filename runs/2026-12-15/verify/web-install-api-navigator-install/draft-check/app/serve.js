const http = require('http'), fs = require('fs'), path = require('path');
const root = __dirname;
const types = { '.html': 'text/html', '.webmanifest': 'application/manifest+json', '.png': 'image/png' };
http.createServer((req, rsp) => {
  let p = req.url.split('?')[0]; if (p === '/') p = '/index.html';
  const f = path.join(root, p);
  if (!fs.existsSync(f)) { rsp.writeHead(404); return rsp.end('nf'); }
  rsp.writeHead(200, { 'content-type': types[path.extname(f)] || 'text/plain', 'access-control-allow-origin': '*' });
  fs.createReadStream(f).pipe(rsp);
}).listen(8123);
