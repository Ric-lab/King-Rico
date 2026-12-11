/**
 * Coral Crown — Antigravity Edition
 * Controlador principal: rolos 3×3 com blur vertical, celebrações WIN/BIG WIN/SUPER WIN,
 * defesa por escudo, Roda de Atlântida (5/5), e os 3 vilões com mesa de dado 3D.
 */
import {
  BETS,
  SYMBOLS,
  CASH_IDS,
  ALL_SYMBOL_IDS,
  MAX_SHIELDS,
  MAX_WHEELS,
  generateSpin,
  buildDiceSetup,
  spinWheelPrize,
  roundCoins,
  formatCoins,
} from './engine.js';
import { SYMBOL_SVGS, renderSymbolMarkup } from './symbols.js';
import { sfx } from './sfx.js';
import { VfxLayer } from './vfx.js';
import { openDiceScene } from './dice-scene.js';
import { openWheelScene } from './wheel-scene.js';

const STORAGE_KEY = 'coral_crown_antigravity_v1';

const state = {
  balance: 1000,
  betIndex: 3, // 5
  shields: 2,
  wheels: 3,
  turbo: false,
  auto: false,
  muted: false,
  spinning: false,
  forceNext: 'auto',
  grid: ['pearl', 'crown', 'crystal', 'coin', 'chest', 'coin', 'crystal', 'shield', 'pearl'],
};

function loadState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return;
    const saved = JSON.parse(raw);
    if (typeof saved.balance === 'number' && saved.balance >= 0) state.balance = roundCoins(saved.balance);
    if (typeof saved.betIndex === 'number' && BETS[saved.betIndex] !== undefined) state.betIndex = saved.betIndex;
    if (typeof saved.shields === 'number') state.shields = Math.max(0, Math.min(MAX_SHIELDS, saved.shields));
    if (typeof saved.wheels === 'number') state.wheels = Math.max(0, Math.min(MAX_WHEELS, saved.wheels));
  } catch (_) {}
}

function saveState() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({
      balance: state.balance,
      betIndex: state.betIndex,
      shields: state.shields,
      wheels: state.wheels,
    }));
  } catch (_) {}
}

// DOM refs
const stage = document.getElementById('stage');
const vfxCanvas = document.getElementById('vfxCanvas');
const screenFlash = document.getElementById('screenFlash');
const balancePill = document.getElementById('balancePill');
const balanceVal = document.getElementById('balanceVal');
const winPlaque = document.getElementById('winPlaque');
const winVal = document.getElementById('winVal');
const heroWrap = document.getElementById('heroWrap');
const slotCabinet = document.getElementById('slotCabinet');
const slotWindow = document.getElementById('slotWindow');
const paylineSvg = document.getElementById('paylineSvg');
const shieldRail = document.getElementById('shieldRail');
const shieldRailIcon = document.getElementById('shieldRailIcon');
const shieldPips = document.getElementById('shieldPips');
const wheelRail = document.getElementById('wheelRail');
const wheelRailIcon = document.getElementById('wheelRailIcon');
const wheelCount = document.getElementById('wheelCount');
const statusBar = document.getElementById('statusBar');
const spinBtn = document.getElementById('spinBtn');
const betVal = document.getElementById('betVal');
const spinSub = document.getElementById('spinSub');
const betMinus = document.getElementById('betMinus');
const betPlus = document.getElementById('betPlus');
const refillBtn = document.getElementById('refillBtn');
const turboBtn = document.getElementById('turboBtn');
const muteBtn = document.getElementById('muteBtn');
const menuBtn = document.getElementById('menuBtn');
const menuModal = document.getElementById('menuModal');
const menuClose = document.getElementById('menuClose');
const paytableGrid = document.getElementById('paytableGrid');
const demoGrid = document.getElementById('demoGrid');
const celebrationOverlay = document.getElementById('celebrationOverlay');
const celebrationTier = document.getElementById('celebrationTier');
const celebrationValue = document.getElementById('celebrationValue');

const strips = [
  document.getElementById('strip0'),
  document.getElementById('strip1'),
  document.getElementById('strip2'),
];
const cols = Array.from(document.querySelectorAll('.reel-col'));

const vfx = new VfxLayer(vfxCanvas);

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function currentBet() {
  return BETS[state.betIndex];
}

function getCenterInStage(el) {
  const sr = stage.getBoundingClientRect();
  const er = el.getBoundingClientRect();
  return {
    x: er.left - sr.left + er.width / 2,
    y: er.top - sr.top + er.height / 2,
  };
}

function setStatus(text) {
  statusBar.textContent = text;
}

function setHeroMood(mood) {
  heroWrap.classList.remove('is-happy', 'is-alert');
  if (mood === 'happy') heroWrap.classList.add('is-happy');
  if (mood === 'alert') heroWrap.classList.add('is-alert');
}

function flashScreen(kind, ms = 360) {
  screenFlash.className = `screen-flash is-${kind}`;
  setTimeout(() => { screenFlash.className = 'screen-flash'; }, ms);
}

function updateHud() {
  balanceVal.textContent = formatCoins(state.balance);
  const bet = currentBet();
  betVal.textContent = Number.isInteger(bet) ? String(bet) : bet.toFixed(2).replace('.', ',');
  spinSub.textContent = state.auto ? 'AUTO' : 'GIRAR';
  spinBtn.classList.toggle('is-auto', state.auto);
  betMinus.disabled = state.spinning || state.betIndex <= 0;
  betPlus.disabled = state.spinning || state.betIndex >= BETS.length - 1;
  turboBtn.classList.toggle('is-active', state.turbo);
  muteBtn.textContent = state.muted ? '🔇' : '🔊';

  const pips = shieldPips.querySelectorAll('.shield-pip');
  pips.forEach((p, idx) => p.classList.toggle('is-filled', idx < state.shields));

  wheelCount.textContent = `${state.wheels}/${MAX_WHEELS}`;
  wheelRail.classList.toggle('is-ready', state.wheels >= MAX_WHEELS);
}

function animateNumber(el, from, to, duration = 650, withTicks = false) {
  return new Promise((resolve) => {
    const t0 = performance.now();
    let lastTick = 0;
    function step(now) {
      const p = Math.min(1, (now - t0) / duration);
      const ease = 1 - Math.pow(1 - p, 3);
      const val = from + (to - from) * ease;
      el.textContent = formatCoins(val);
      if (withTicks && now - lastTick > 75) {
        lastTick = now;
        sfx.coinTick(0.95 + p * 0.35);
      }
      if (p < 1) requestAnimationFrame(step);
      else {
        el.textContent = formatCoins(to);
        resolve();
      }
    }
    requestAnimationFrame(step);
  });
}

function cellHeight() {
  return (slotWindow.clientHeight || 336) / 3;
}

function renderStaticGrid(grid) {
  const ch = cellHeight();
  for (let c = 0; c < 3; c++) {
    const strip = strips[c];
    strip.style.transition = 'none';
    strip.style.transform = 'translate3d(0, 0, 0)';
    const cells = [grid[c], grid[c + 3], grid[c + 6]];
    strip.innerHTML = cells.map((symId, row) => `
      <div class="reel-cell" data-cell="${row * 3 + c}" style="height:${ch}px">
        ${renderSymbolMarkup(symId)}
      </div>
    `).join('');
  }
}

function clearWinVisuals() {
  paylineSvg.innerHTML = '';
  slotCabinet.classList.remove('is-win-glow', 'is-villain-glow');
  slotWindow.querySelectorAll('.reel-cell.is-winner').forEach((el) => el.classList.remove('is-winner'));
}

function drawPaylines(wins) {
  paylineSvg.innerHTML = '';
  const colX = [50, 150, 250];
  const rowY = [48, 144, 240];
  const winnerCells = new Set();

  wins.forEach((w) => {
    w.cells.forEach((i) => winnerCells.add(i));
    if (w.dir === 'full') return;
    const pts = w.cells.map((idx) => `${colX[idx % 3]},${rowY[Math.floor(idx / 3)]}`).join(' ');
    const p1 = document.createElementNS('http://www.w3.org/2000/svg', 'polyline');
    p1.setAttribute('points', pts);
    p1.setAttribute('class', 'payline-path');
    const p2 = document.createElementNS('http://www.w3.org/2000/svg', 'polyline');
    p2.setAttribute('points', pts);
    p2.setAttribute('class', 'payline-path--inner');
    paylineSvg.appendChild(p1);
    paylineSvg.appendChild(p2);
  });

  winnerCells.forEach((idx) => {
    const cell = slotWindow.querySelector(`.reel-cell[data-cell="${idx}"]`);
    if (cell) cell.classList.add('is-winner');
  });
}

function animateReels(targetGrid) {
  const ch = cellHeight();
  const baseCount = state.turbo ? 10 : 18;
  const promises = [];

  for (let c = 0; c < 3; c++) {
    const strip = strips[c];
    const colEl = cols[c];
    const extraCount = baseCount + c * (state.turbo ? 4 : 7);
    const prevCol = [state.grid[c], state.grid[c + 3], state.grid[c + 6]];
    const nextCol = [targetGrid[c], targetGrid[c + 3], targetGrid[c + 6]];

    // Monta fita contínua: [novos 3 no topo] + [símbolos aleatórios no meio] + [anteriores 3 na base]
    const filler = Array.from({ length: extraCount }, () =>
      ALL_SYMBOL_IDS[Math.floor(Math.random() * ALL_SYMBOL_IDS.length)]
    );
    const fullList = [...nextCol, ...filler, ...prevCol];
    const startOffset = -(fullList.length - 3) * ch;

    strip.style.transition = 'none';
    strip.innerHTML = fullList.map((symId, idx) => `
      <div class="reel-cell" ${idx < 3 ? `data-cell="${idx * 3 + c}"` : ''} style="height:${ch}px">
        ${renderSymbolMarkup(symId)}
      </div>
    `).join('');
    strip.style.transform = `translate3d(0, ${startOffset}px, 0)`;

    const duration = (state.turbo ? 460 : 840) + c * (state.turbo ? 160 : 280);

    const p = new Promise((resolve) => {
      requestAnimationFrame(() => {
        colEl.classList.add('is-blurring');
        const t0 = performance.now();
        function frame(now) {
          const t = Math.min(1, (now - t0) / duration);
          // Ease-out com pequeno overshoot elástico na parada
          let y;
          if (t < 0.88) {
            const k = t / 0.88;
            const ease = 1 - Math.pow(1 - k, 2.6);
            y = startOffset * (1 - ease) + (12 * Math.sin(k * Math.PI));
          } else {
            colEl.classList.remove('is-blurring');
            const k = (t - 0.88) / 0.12;
            y = 10 * (1 - k);
          }
          strip.style.transform = `translate3d(0, ${y}px, 0)`;

          if (t < 1) {
            requestAnimationFrame(frame);
          } else {
            colEl.classList.remove('is-blurring');
            strip.style.transform = 'translate3d(0, 0, 0)';
            sfx.reelStop(c);
            resolve();
          }
        }
        requestAnimationFrame(frame);
      });
    });
    promises.push(p);
  }

  return Promise.all(promises).then(() => {
    state.grid = [...targetGrid];
    renderStaticGrid(state.grid);
  });
}

function showCelebration(tier, amount) {
  return new Promise((resolve) => {
    const label = tier === 'super' ? 'SUPER WIN!' : tier === 'big' ? 'BIG WIN!' : 'WIN!';
    celebrationOverlay.classList.toggle('is-super', tier === 'super');
    celebrationTier.textContent = label;
    celebrationValue.textContent = '0,00';
    celebrationOverlay.classList.add('is-open');

    if (tier === 'super') {
      sfx.superWin();
      vfx.spawnSuperFountain();
    } else if (tier === 'big') {
      sfx.bigWin();
      vfx.spawnCoinBurst(stage.clientWidth / 2, stage.clientHeight * 0.55, 34);
    } else {
      sfx.win();
    }

    let closed = false;
    const close = () => {
      if (closed) return;
      closed = true;
      celebrationOverlay.classList.remove('is-open');
      celebrationOverlay.removeEventListener('click', close);
      setTimeout(resolve, 220);
    };

    celebrationOverlay.addEventListener('click', close);
    animateNumber(celebrationValue, 0, amount, tier === 'super' ? 1300 : 900, true).then(() => {
      setTimeout(close, tier === 'super' ? 1400 : 950);
    });
  });
}

async function creditCoinsWithVfx(amount, tier) {
  const prevBal = state.balance;
  state.balance = roundCoins(state.balance + amount);
  saveState();

  const cabCenter = getCenterInStage(slotCabinet);
  const balCenter = getCenterInStage(balancePill);
  winPlaque.classList.add('is-pop');
  vfx.spawnCoinBurst(cabCenter.x, cabCenter.y, tier === 'super' ? 38 : tier === 'big' ? 26 : 16, balCenter.x, balCenter.y);

  await Promise.all([
    animateNumber(winVal, 0, amount, 600, false),
    animateNumber(balanceVal, prevBal, state.balance, 720, true),
  ]);
  setTimeout(() => winPlaque.classList.remove('is-pop'), 260);
}

async function handleVillainAttack(spinResult, bet) {
  const { villainHit } = spinResult.evaluation;
  const vId = villainHit.villain;
  const vName = SYMBOLS[vId].name;

  slotCabinet.classList.add('is-villain-glow');
  setHeroMood('alert');
  sfx.villainAlert();
  drawPaylines([villainHit.line]);

  // 1. Defesa pelo Escudo Aegis (Krag ou Jawz)
  if (spinResult.defended) {
    setStatus(`🛡️ Escudo Aegis bloqueou ${vName}!`);
    await sleep(550);
    state.shields = Math.max(0, state.shields - 1);
    updateHud();
    saveState();

    const cabCenter = getCenterInStage(slotCabinet);
    flashScreen('shield', 420);
    sfx.shieldDefend();
    vfx.spawnShieldWave(cabCenter.x, cabCenter.y);

    // Quebra o vilão central da trinca
    const { cell, newSymbol } = spinResult.defenseReplacement;
    state.grid[cell] = newSymbol;
    renderStaticGrid(state.grid);
    clearWinVisuals();
    setHeroMood('happy');
    await sleep(650);
    return;
  }

  // 2. Ataque sem defesa → abre Mesa do Dado 3D
  const diceSetup = buildDiceSetup(vId, {
    bet,
    balance: state.balance,
    shields: state.shields,
    wheels: state.wheels,
  });

  if (diceSetup.skipReason) {
    setStatus(diceSetup.skipReason);
    await sleep(1000);
    return;
  }

  setStatus(`⚠️ ${vName} invadiu! Role o dado!`);
  await sleep(620);

  const rolled = await openDiceScene(diceSetup);

  // 3. Volta ao palco e aplica o golpe temático do vilão
  if (vId === 'krag') {
    const loss = Math.min(state.balance, rolled.value);
    const prev = state.balance;
    state.balance = roundCoins(Math.max(0, state.balance - loss));
    saveState();
    flashScreen('krag', 520);
    sfx.kragSlash();
    vfx.spawnKragSlash();
    setStatus(`🐙 Krag golpeou e levou ${formatCoins(loss)} moedas!`);
    await animateNumber(balanceVal, prev, state.balance, 650, false);
    await sleep(500);
  } else if (vId === 'vex') {
    const loss = Math.min(state.shields, rolled.value);
    state.shields = Math.max(0, state.shields - loss);
    saveState();
    const pos = getCenterInStage(shieldRail);
    flashScreen('vex', 520);
    sfx.vexZap();
    vfx.spawnVexLightning(pos.x, pos.y);
    updateHud();
    setStatus(`⚡ Vex drenou ${loss} ${loss === 1 ? 'escudo' : 'escudos'}!`);
    await sleep(750);
  } else if (vId === 'jawz') {
    const loss = Math.min(state.wheels, rolled.value);
    state.wheels = Math.max(0, state.wheels - loss);
    saveState();
    const pos = getCenterInStage(wheelRail);
    flashScreen('jawz', 520);
    sfx.jawzChomp();
    vfx.spawnJawzSplash(pos.x, pos.y);
    updateHud();
    setStatus(`🦈 Jawz mordeu ${loss} ${loss === 1 ? 'ficha' : 'fichas'} da roleta!`);
    await sleep(750);
  }
}

async function triggerBonusWheel(bet) {
  setStatus('🎡 5/5! Roda de Atlântida liberada!');
  sfx.wheelCharge();
  await sleep(500);

  const wheelPrize = spinWheelPrize(bet);
  const res = await openWheelScene({ bet, result: wheelPrize });

  state.wheels = 0;
  updateHud();
  saveState();

  setHeroMood('happy');
  if (res.tier === 'big' || res.tier === 'super') {
    await showCelebration(res.tier, res.payout);
  }
  await creditCoinsWithVfx(res.payout, res.tier);
  setStatus(`🎡 Roda de Atlântida pagou ${res.slice.label} (+${formatCoins(res.payout)})!`);
}

async function doSpin() {
  if (state.spinning) return;
  sfx.unlock();

  const bet = currentBet();
  if (state.balance < bet) {
    state.auto = false;
    updateHud();
    setStatus('Saldo insuficiente! Toque em +1.000 no topo.');
    return;
  }

  state.spinning = true;
  clearWinVisuals();
  setHeroMood('idle');
  winVal.textContent = '0,00';

  state.balance = roundCoins(state.balance - bet);
  saveState();
  updateHud();
  setStatus('Girando os rolos...');
  sfx.spinStart();

  const force = state.forceNext;
  state.forceNext = 'auto';
  syncDemoSelection();

  const spinRes = generateSpin({
    bet,
    shields: state.shields,
    wheels: state.wheels,
    force,
  });

  await animateReels(spinRes.grid);

  const ev = spinRes.evaluation;

  // 1. Prêmios em moedas
  if (ev.totalCash > 0) {
    slotCabinet.classList.add('is-win-glow');
    drawPaylines(ev.wins);
    setHeroMood('happy');

    if (ev.fullScreen) {
      setStatus(`💎 TELA CHEIA 150×! +${formatCoins(ev.totalCash)}`);
    } else {
      setStatus(`✨ Prêmio de ${formatCoins(ev.totalCash)}!`);
    }

    if (ev.tier === 'big' || ev.tier === 'super') {
      await showCelebration(ev.tier, ev.totalCash);
    } else {
      sfx.win();
    }
    await creditCoinsWithVfx(ev.totalCash, ev.tier);
  }

  // 2. Escudo ganho
  if (ev.shieldsWon > 0) {
    drawPaylines(ev.wins.filter((w) => w.symbol === 'shield'));
    state.shields = Math.min(MAX_SHIELDS, state.shields + ev.shieldsWon);
    saveState();
    updateHud();
    sfx.shieldGain();
    const pos = getCenterInStage(shieldRail);
    vfx.spawnSparkles(pos.x, pos.y, '#46f0d2', 22);
    setStatus(`🛡️ +${ev.shieldsWon} Escudo Aegis (${state.shields}/${MAX_SHIELDS})!`);
    await sleep(550);
  }

  // 3. Ficha de Roleta ganha
  if (ev.wheelsWon > 0 || spinRes.forceWheelFull) {
    drawPaylines(ev.wins.filter((w) => w.symbol === 'wheel'));
    state.wheels = spinRes.forceWheelFull
      ? MAX_WHEELS
      : Math.min(MAX_WHEELS, state.wheels + ev.wheelsWon);
    saveState();
    updateHud();
    sfx.wheelCharge();
    const pos = getCenterInStage(wheelRail);
    vfx.spawnSparkles(pos.x, pos.y, '#ffe066', 24);
    setStatus(`🎡 Roleta ${state.wheels}/${MAX_WHEELS}!`);
    await sleep(500);
  }

  // 4. Vilão (defesa ou dado 3D)
  if (ev.villainHit) {
    await handleVillainAttack(spinRes, bet);
  }

  // 5. Se completou 5/5 fichas de roleta → abre Roda de Atlântida
  if (state.wheels >= MAX_WHEELS) {
    await triggerBonusWheel(bet);
  }

  if (ev.totalCash === 0 && !ev.villainHit && ev.shieldsWon === 0 && ev.wheelsWon === 0) {
    setStatus('Tente novamente · Coral Crown');
  }

  state.spinning = false;
  updateHud();

  if (state.auto) {
    await sleep(state.turbo ? 320 : 650);
    if (state.auto && !state.spinning) doSpin();
  }
}

function syncDemoSelection() {
  demoGrid.querySelectorAll('.demo-btn').forEach((btn) => {
    btn.classList.toggle('is-selected', btn.dataset.force === state.forceNext);
  });
}

function initUI() {
  loadState();

  shieldRailIcon.innerHTML = SYMBOL_SVGS.shield;
  wheelRailIcon.innerHTML = SYMBOL_SVGS.wheel;

  paytableGrid.innerHTML = CASH_IDS.map((id) => `
    <div class="pay-item">
      ${SYMBOL_SVGS[id]}
      <span>${SYMBOLS[id].pay}×</span>
    </div>
  `).join('');

  renderStaticGrid(state.grid);
  updateHud();

  // Hold Spin for Auto-Spin, tap for single spin
  let holdTimer = null;
  let heldAuto = false;

  spinBtn.addEventListener('pointerdown', () => {
    heldAuto = false;
    holdTimer = setTimeout(() => {
      heldAuto = true;
      state.auto = !state.auto;
      sfx.click();
      updateHud();
      if (state.auto && !state.spinning) doSpin();
    }, 520);
  });

  const cancelHold = () => {
    if (holdTimer) { clearTimeout(holdTimer); holdTimer = null; }
  };

  spinBtn.addEventListener('pointerup', () => {
    cancelHold();
    if (heldAuto) return;
    if (state.auto) {
      state.auto = false;
      updateHud();
      return;
    }
    doSpin();
  });
  spinBtn.addEventListener('pointerleave', cancelHold);

  betMinus.addEventListener('click', () => {
    if (state.spinning || state.betIndex <= 0) return;
    state.betIndex--;
    sfx.click();
    saveState();
    updateHud();
  });

  betPlus.addEventListener('click', () => {
    if (state.spinning || state.betIndex >= BETS.length - 1) return;
    state.betIndex++;
    sfx.click();
    saveState();
    updateHud();
  });

  refillBtn.addEventListener('click', () => {
    sfx.win();
    state.balance = roundCoins(state.balance + 1000);
    saveState();
    updateHud();
    const pos = getCenterInStage(balancePill);
    vfx.spawnSparkles(pos.x, pos.y, '#7affc2', 18);
    setStatus('+1.000,00 moedas adicionadas!');
  });

  turboBtn.addEventListener('click', () => {
    state.turbo = !state.turbo;
    sfx.click();
    updateHud();
    setStatus(state.turbo ? '⚡ Modo Turbo ativado' : 'Modo normal');
  });

  muteBtn.addEventListener('click', () => {
    state.muted = !state.muted;
    sfx.setMuted(state.muted);
    updateHud();
  });

  wheelRail.addEventListener('click', () => {
    if (state.spinning) return;
    if (state.wheels >= MAX_WHEELS) {
      state.spinning = true;
      triggerBonusWheel(currentBet()).finally(() => {
        state.spinning = false;
        updateHud();
      });
    } else {
      setStatus(`Junte ${MAX_WHEELS - state.wheels} fichas de roleta para girar a Roda!`);
    }
  });

  menuBtn.addEventListener('click', () => {
    sfx.click();
    menuModal.hidden = false;
  });

  menuClose.addEventListener('click', () => {
    sfx.click();
    menuModal.hidden = true;
  });

  menuModal.addEventListener('click', (e) => {
    if (e.target === menuModal) menuModal.hidden = true;
  });

  demoGrid.addEventListener('click', (e) => {
    const btn = e.target.closest('.demo-btn');
    if (!btn) return;
    state.forceNext = btn.dataset.force;
    sfx.click();
    syncDemoSelection();
    menuModal.hidden = true;
    setStatus(`🎯 Próximo giro configurado: ${btn.textContent.trim()}`);
  });

  window.addEventListener('resize', () => {
    if (!state.spinning) renderStaticGrid(state.grid);
  });

  window.addEventListener('keydown', (e) => {
    if (e.code === 'Space' && menuModal.hidden) {
      e.preventDefault();
      doSpin();
    }
  });
}

initUI();
