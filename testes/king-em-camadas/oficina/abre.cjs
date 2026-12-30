// Navegador e servidor de arquivos da oficina. A raiz é o repositório; `atalhos` manda um começo de endereço para outra pasta.
const http = require('http'), fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const RAIZ = path.join(__dirname, '../../..'), TIPO = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.css': 'text/css', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.mp3': 'audio/mpeg' };
exports.RAIZ = RAIZ; exports.TRAB = path.join(RAIZ, 'work/king-em-camadas');
exports.abre = async (tela = {}, atalhos = {}) => {
  const srv = http.createServer((q, r) => { let u = decodeURIComponent(q.url.split('?')[0]); if (u.endsWith('/')) u += 'index.html'; const de = Object.keys(atalhos).find(k => u.startsWith(k)), f = de ? path.join(atalhos[de], u.slice(de.length)) : path.join(RAIZ, u); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TIPO[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); }).listen(0);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await (await b.newContext(tela)).newPage();
  p.on('pageerror', e => console.log('ERRO', e.message.slice(0, 200))); p.on('console', m => m.type() === 'error' && console.log('console', m.text().slice(0, 200)));
  return { p, url: `http://127.0.0.1:${srv.address().port}`, aqui: `http://127.0.0.1:${srv.address().port}/testes/king-em-camadas`, fecha: async () => { await b.close(); srv.close(); } };
};
