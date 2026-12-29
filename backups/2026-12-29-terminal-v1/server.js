const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const page = fs.readFileSync(path.join(__dirname, 'views', 'index.html'));
const port = process.env.PORT || 3000;

http.createServer((req, res) => {
  const { pathname } = new URL(req.url, 'http://localhost');
  const found = pathname === '/';
  if (!found) {
    res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
    return res.end('Página no encontrada');
  }
  res.writeHead(200, {
    'Content-Type': 'text/html; charset=utf-8',
    'Cache-Control': 'no-cache',
    'X-Content-Type-Options': 'nosniff',
  });
  res.end(req.method === 'HEAD' ? undefined : page);
}).listen(port, () => console.log(`Escuchando en el puerto ${port}`));
