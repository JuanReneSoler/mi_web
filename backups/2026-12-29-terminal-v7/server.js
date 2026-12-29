const http = require('node:http');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const crypto = require('node:crypto');

const view = file => fs.readFileSync(path.join(__dirname, 'views', file));
const html = file => ({ type: 'text/html; charset=utf-8', body: view(file) });
const pdf = (file, name) => ({ type: 'application/pdf', body: view(file), name });
const routes = new Map([
  ['/', html('index.html')],
  ['/cv', html('cv.html')],
  ['/cv.pdf', pdf('cv.pdf', 'CV-Juan-Rene-Soler.pdf')],
  ['/cv-en', html('cv-en.html')],
  ['/cv-en.pdf', pdf('cv-en.pdf', 'Resume-Juan-Rene-Soler.pdf')],
]);
const admin = html('admin.html');
const construction = html('construccion.html');
// La terminal avisa al dueño de que los visitantes ven la página en construcción.
const ownerHome = { ...routes.get('/'), body: Buffer.from(String(routes.get('/').body).replace('<body>', '<body data-construction>')) };

// Modo en construcción. El estado vive fuera de la carpeta de la versión, para que sobreviva a un deploy.
const stateFile = path.join(os.homedir(), '.juanrenesoler-construccion');
const underConstruction = () => fs.existsSync(stateFile);

// ADMIN_PASSWORD_SHA256 es el hash de una clave larga y aleatoria; la clave no está en el servidor.
const secret = /^[0-9a-f]{64}$/.test(process.env.ADMIN_PASSWORD_SHA256 || '') ? Buffer.from(process.env.ADMIN_PASSWORD_SHA256, 'hex') : null;
const sessionHours = 24 * 7;
const sign = expires => crypto.createHmac('sha256', secret).update(`owner:${expires}`).digest('hex');
const same = (a, b) => a.length === b.length && crypto.timingSafeEqual(a, b);
const validPassword = p => same(crypto.createHash('sha256').update(p).digest(), secret);
function isOwner(req) {
  const m = secret && /(?:^|;\s*)owner=(\d{1,15})\.([0-9a-f]{64})(?:;|$)/.exec(req.headers.cookie || '');
  return Boolean(m) && Number(m[1]) > Date.now() && same(Buffer.from(m[2]), Buffer.from(sign(m[1])));
}
let failures = [];

function send(res, status, type, body, extra = {}) {
  res.writeHead(status, {
    'Content-Type': type,
    'Content-Length': Buffer.byteLength(body),
    'Cache-Control': 'private, no-store',
    'X-Content-Type-Options': 'nosniff',
    ...extra,
  });
  res.end(res.req.method === 'HEAD' ? undefined : body);
}
const json = (res, status, data, extra) => send(res, status, 'application/json; charset=utf-8', JSON.stringify(data), extra);

function control(req, res) {
  if (req.method !== 'POST') return json(res, 405, { error: 'method' }, { Allow: 'POST' });
  if (!/^application\/json\b/.test(req.headers['content-type'] || '')) return json(res, 415, { error: 'type' });
  if (!secret) return json(res, 503, { error: 'config' });
  let raw = '';
  req.setEncoding('utf8');
  req.on('data', part => {
    raw += part;
    if (raw.length > 1000) { json(res, 413, { error: 'size' }, { Connection: 'close' }); req.destroy(); }
  });
  req.on('end', () => {
    if (res.headersSent) return;
    let data;
    try { data = JSON.parse(raw); } catch { return json(res, 400, { error: 'json' }); }
    const { action, password } = data || {};
    if (!['on', 'off', 'status', 'login'].includes(action)) return json(res, 400, { error: 'action' });
    const extra = {};
    if (!isOwner(req)) {
      if (typeof password !== 'string') return json(res, 401, { error: 'auth' });
      failures = failures.filter(t => t > Date.now() - 60000);
      if (failures.length >= 10) return json(res, 429, { error: 'wait' }, { 'Retry-After': '60' });
      if (!validPassword(password)) { failures.push(Date.now()); return json(res, 401, { error: 'password' }); }
      const expires = Date.now() + sessionHours * 3600000;
      extra['Set-Cookie'] = `owner=${expires}.${sign(expires)}; Path=/; Max-Age=${sessionHours * 3600}; HttpOnly; Secure; SameSite=Strict`;
    }
    try {
      if (action === 'on') fs.writeFileSync(stateFile, new Date().toISOString());
      if (action === 'off') fs.rmSync(stateFile, { force: true });
    } catch (e) {
      console.error('No se pudo cambiar el modo en construcción:', e.message);
      return json(res, 500, { error: 'state' });
    }
    json(res, 200, { construction: underConstruction() }, extra);
  });
}

const port = process.env.PORT || 3000;
http.createServer((req, res) => {
  const url = req.url.split('?')[0];
  if (url === '/api/construction') return control(req, res);
  if (url === '/admin') return send(res, 200, admin.type, admin.body, { 'X-Robots-Tag': 'noindex' });
  const hidden = underConstruction();
  if (hidden && !isOwner(req)) return send(res, 503, construction.type, construction.body, { 'Retry-After': '3600' });
  const page = hidden && url === '/' ? ownerHome : routes.get(url);
  if (!page) return send(res, 404, 'text/plain; charset=utf-8', 'Página no encontrada');
  send(res, 200, page.type, page.body, page.name ? { 'Content-Disposition': `inline; filename="${page.name}"` } : {});
}).listen(port, () => console.log(`Escuchando en el puerto ${port}`));
