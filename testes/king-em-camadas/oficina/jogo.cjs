// Grava o teste da roleta quadro a quadro, com o relógio na mão, com o King animado ou com o de antes.
// JOGO=pasta do teste montado (padrão: work/slot-na-roleta/site). node jogo.cjs pasta animado|antes quadros '[[quadro,"js"],...]'
const { abre, RAIZ } = require('./abre.cjs'), fs = require('fs'), path = require('path');
(async () => { const [, , out, qual, total, acoes] = process.argv, A = JSON.parse(acoes); fs.mkdirSync(out, { recursive: true });
  const { p, url, fecha } = await abre({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1080 / 390, isMobile: true, hasTouch: true }, { '/': process.env.JOGO || path.join(RAIZ, 'work/slot-na-roleta/site') });
  await p.clock.install(); await p.goto(`${url}/`, { timeout: 45000 }); await p.waitForFunction('window.__fc?._festa&&!document.getElementById("kr-boot-screen")', null, { timeout: 45000 });
  await p.locator('.park-daily-button').first().click({ force: true, timeout: 4000 }).catch(() => {}); await p.waitForTimeout(700); await p.locator('.park-daily-button.is-primary').click({ timeout: 6000 }).catch(e => console.log('presente', e.message.slice(0, 60))); await p.waitForTimeout(1800);
  await p.evaluate(q => window.KingRicoAnimado?.escolhe(q), qual); await p.waitForFunction(q => (document.documentElement.dataset.king || 'antes') === q, qual, { timeout: 15000 });
  await p.clock.pauseAt(new Date(await p.evaluate(() => Date.now()) + 300)); const t0 = Date.now(), FPS = 30;
  for (let i = 0; i < +total; i++) { for (const [q, js] of A) if (q === i) await p.evaluate(js); await p.clock.runFor(i % 3 ? 33 : 34);
    await p.evaluate(dt => { for (const a of document.getAnimations()) { try { const f = a.effect?.getComputedTiming().endTime ?? Infinity; if (a.playState === 'running') a.pause(); if (a.playState !== 'paused') continue; const t = (a.currentTime ?? 0) + dt * (a.playbackRate || 1); if (t >= f) a.finish(); else a.currentTime = t; } catch {} } }, 1000 / FPS);
    await p.screenshot({ path: path.join(out, String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 90, clip: { x: 0, y: 0, width: 390, height: 1920 / 1080 * 390 } }); }
  console.log(out, 'ms por quadro', Math.round((Date.now() - t0) / total), await p.evaluate(() => JSON.stringify([...document.querySelectorAll('.park-mascot [data-k=registration]')].map(e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height].map(Math.round); })))); await fecha(); })().catch(e => { console.log('PAROU', e.message.slice(0, 300)); process.exit(1); });
