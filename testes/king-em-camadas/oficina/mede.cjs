// Mede cada reação: até onde vão tromba, orelhas e coroa, o maior passo entre dois quadros e quanto custa a conta de cada quadro.
const { abre } = require('./abre.cjs');
(async () => { const { p, aqui, fecha } = await abre(); await p.goto(`${aqui}/oficina/medida.html`); await p.waitForFunction(() => window.pronto, null, { timeout: 15000 });
  for (const n of await p.evaluate(() => nomes)) console.log(n.padEnd(9), await p.evaluate(n => mede(n), n));
  const custo = async () => (await p.evaluate(() => ['idle', 'cheer', 'danca', 'unha'].map(n => [n, ...custo(n)]))).map(([n, ms, pts]) => `${n} ${ms.toFixed(2)} ms (${pts} pontos)`).join('  ');
  console.log('conta por quadro:', await custo()); const s = await p.context().newCDPSession(p); await s.send('Emulation.setCPUThrottlingRate', { rate: 4 }); console.log('com processador 4x mais lento:', await custo()); await fecha(); })();
