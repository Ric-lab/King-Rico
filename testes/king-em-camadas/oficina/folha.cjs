// Folha de quadros parados, para olhar uma reação com calma.
// node folha.cjs '[["saida.png",[[segundo,"reação"|"cena:nome"|fita],...],[instantes],escala,colunas],...]'
const { abre } = require('./abre.cjs'), fs = require('fs');
(async () => { const { p, aqui, fecha } = await abre({ viewport: { width: 700, height: 760 } }); await p.goto(`${aqui}/oficina/quadros.html`); await p.waitForFunction(() => window.pronto, null, { timeout: 15000 });
  for (const [saida, roteiro, instantes, esc, cols] of JSON.parse(process.argv[2])) { const u = await p.evaluate(a => folha(...a), [roteiro, instantes, esc, cols]); fs.writeFileSync(saida, Buffer.from(u.split(',')[1], 'base64')); }
  await fecha(); })();
