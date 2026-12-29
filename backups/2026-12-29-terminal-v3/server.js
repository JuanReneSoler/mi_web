const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const load = (file, type) => ({ type, body: fs.readFileSync(path.join(__dirname, 'views', file)) });
const routes = new Map([
  ['/', load('index.html', 'text/html; charset=utf-8')],
  ['/cv', load('cv.html', 'text/html; charset=utf-8')],
  ['/cv.pdf', load('cv.pdf', 'application/pdf')],
]);
const port = process.env.PORT || 3000;

http.createServer((req, res) => {
  const page = routes.get(req.url.split('?')[0]);
  if (!page) {
    res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
    return res.end('Página no encontrada');
  }
  const headers = {
    'Content-Type': page.type,
    'Content-Length': page.body.length,
    'Cache-Control': 'no-cache',
    'X-Content-Type-Options': 'nosniff',
  };
  if (page.type === 'application/pdf') headers['Content-Disposition'] = 'inline; filename="CV-Juan-Rene-Soler.pdf"';
  res.writeHead(200, headers);
  res.end(req.method === 'HEAD' ? undefined : page.body);
}).listen(port, () => console.log(`Escuchando en el puerto ${port}`));
