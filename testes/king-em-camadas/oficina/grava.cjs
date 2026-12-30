// Grava a comparação (video.html) quadro a quadro. node grava.cjs pasta parte de partes
const { abre } = require('./abre.cjs'), fs = require('fs'), path = require('path');
(async () => { const [, , out, parte = 0, partes = 1] = process.argv; fs.mkdirSync(out, { recursive: true }); const { p, aqui, fecha } = await abre({ viewport: { width: 1080, height: 1920 } });
  await p.goto(`${aqui}/oficina/video.html`); await p.waitForFunction(() => window.pronto, null, { timeout: 20000 }); const N = await p.evaluate(() => total), a = Math.floor(N * parte / partes), z = Math.floor(N * (+parte + 1) / partes);
  await p.evaluate(a => { for (let i = 0; i < a; i++) quadro(false); }, a);
  for (let i = a; i < z; i += 10) { const L = await p.evaluate(n => { const o = []; for (let i = 0; i < n; i++) o.push(quadro(true)); return o; }, Math.min(10, z - i)); L.forEach((u, k) => fs.writeFileSync(path.join(out, String(i + k).padStart(5, '0') + '.jpg'), Buffer.from(u.split(',')[1], 'base64'))); }
  await fecha(); })();
