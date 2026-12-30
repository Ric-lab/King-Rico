// Mede cada reação: cajado rígido, mão que não escorrega, até onde vão tromba, orelhas e coroa, e quanto custa a conta de cada quadro.
const { abre } = require('./abre.cjs');
(async () => { const { p, aqui, fecha } = await abre(); await p.goto(`${aqui}/oficina/medida.html`); await p.waitForFunction(() => window.pronto, null, { timeout: 15000 });
  for (const n of await p.evaluate(() => nomes)) console.log(n.padEnd(9), await p.evaluate(n => mede(n), n)); const [ms, pts] = await p.evaluate(() => custo()); console.log('conta por quadro', ms.toFixed(2), 'ms;', pts, 'pontos');
  const s = await p.context().newCDPSession(p); await s.send('Emulation.setCPUThrottlingRate', { rate: 4 }); console.log('com processador 4x mais lento', (await p.evaluate(() => custo()))[0].toFixed(2), 'ms'); await fecha(); })();
