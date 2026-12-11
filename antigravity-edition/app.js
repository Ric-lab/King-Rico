/**
 * Axo Treasure — Antigravity Edition v2 (AAA Polish)
 * - Rolos 3×3 com blur proporcional à velocidade real + feixe de antecipação na coluna 3
 * - Voos físicos em curva Bézier (escudos, roletas, defesa contra vilões)
 * - Defesa reavalia a grade e paga linha transversal se formar prêmio
 * - Base da roleta calculada pela média das 5 apostas coletadas
 * - Dado 3D com face 0..5 + 1 golpe do Krag por unidade sorteada
 * - Celebração progressiva WIN → BIG WIN → SUPER WIN com Axo Rex + chuva de moedas 3D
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
} from './engine.js?v=5';
import { SYMBOL_ASSETS, VILLAIN_ASSETS, renderSymbolMarkup } from './symbols.js?v=5';
import { sfx } from './sfx.js?v=5';
import { VfxLayer } from './vfx.js?v=5';
import { openDiceScene } from './dice-scene.js?v=5';
import { openWheelScene } from './wheel-scene.js?v=5';

const STORAGE_KEY = 'axo_treasure_antigravity_v2';

const state = {
  balance: 1000,
  betIndex: 3, // 5
  shields: 2,
  wheels: 3,
  wheelBetSum: 15,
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
    if (typeof saved.wheelBetSum === 'number' && saved.wheelBetSum >= 0) state.wheelBetSum = roundCoins(saved.wheelBetSum);
  } catch (_) {}
}

function saveState() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({
      balance: state.balance,
      betIndex: state.betIndex,
      shields: state.shields,
      wheels: state.wheels,
      wheelBetSum: state.wheelBetSum,
    }));
  } catch (_) {}
}

// DOM refs
const splashScreen = document.getElementById('splashScreen');
const splashFill = document.getElementById('splashFill');
const stage = document.getElementById('stage');
const vfxCanvas = document.getElementById('vfxCanvas');
const screenFlash = document.getElementById('screenFlash');
const villainActor = document.getElementById('villainActor');
const villainActorImg = document.getElementById('villainActorImg');
const balancePill = document.getElementById('balancePill');
const balanceVal = document.getElementById('balanceVal');
const winPlaque = document.getElementById('winPlaque');
const winVal = document.getElementById('winVal');
const heroWrap = document.getElementById('heroWrap');
const heroPoseIdle = heroWrap.querySelector('.hero-img--idle');
const heroPoseHappy = heroWrap.querySelector('.hero-img--happy');
const heroPoseAlert = heroWrap.querySelector('.hero-img--alert');
const slotCabinet = document.getElementById('slotCabinet');
const slotWindow = document.getElementById('slotWindow');
const paylineSvg = document.getElementById('paylineSvg');
const anticipationBeam = document.getElementById('anticipationBeam');
const shieldRail = document.getElementById('shieldRail');
const shieldPips = document.getElementById('shieldPips');
const wheelRail = document.getElementById('wheelRail');
const wheelCount = document.getElementById('wheelCount');
const floatingToast = document.getElementById('floatingToast');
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
const blurNodes = [
  document.getElementById('blurNode0'),
  document.getElementById('blurNode1'),
  document.getElementById('blurNode2'),
];

const vfx = new VfxLayer(vfxCanvas, stage);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let toastTimer = null;
function showToast(text, ms = 1600) {
  floatingToast.textContent = text;
  floatingToast.classList.add('is-show');
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => floatingToast.classList.remove('is-show'), ms);
}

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

function getCellCenter(cellIndex) {
  const cell = slotWindow.querySelector(`.reel-cell[data-cell="${cellIndex}"]`);
  return cell ? getCenterInStage(cell) : getCenterInStage(slotCabinet);
}

function setHeroMood(mood) {
  heroWrap.classList.remove('is-happy', 'is-alert', 'is-watching');
  if (mood === 'happy') heroWrap.classList.add('is-happy');
  if (mood === 'alert') heroWrap.classList.add('is-alert');
  if (mood === 'watching') heroWrap.classList.add('is-watching');

  heroPoseIdle.classList.toggle('is-shown', mood !== 'happy' && mood !== 'alert');
  heroPoseHappy.classList.toggle('is-shown', mood === 'happy');
  heroPoseAlert.classList.toggle('is-shown', mood === 'alert');
}

function triggerVillainActor(villainId) {
  const src = VILLAIN_ASSETS[villainId];
  if (!src) return;
  villainActorImg.src = src;
  villainActor.className = 'villain-actor';
  void villainActor.offsetWidth;
  villainActor.classList.add(`is-${villainId}`);
}

function preloadAssets() {
  const urls = [
    './assets/bg-atlantis.webp',
    './assets/hero-axo.webp',
    './assets/hero-axo-happy.webp',
    './assets/hero-axo-alert.webp',
    './assets/frame-cabinet.webp',
    './assets/plaque-win.webp',
    './assets/btn-spin.webp',
    './assets/btn-bet.webp',
    ...Object.values(SYMBOL_ASSETS),
  ];
  let loaded = 0;
  const step = () => {
    loaded++;
    if (splashFill) splashFill.style.width = `${Math.min(100, Math.round((loaded / urls.length) * 100))}%`;
  };
  const all = Promise.all(urls.map((u) => new Promise((res) => {
    const img = new Image();
    img.onload = img.onerror = () => { step(); res(); };
    img.src = u;
  })));
  const timeout = sleep(1800);
  Promise.race([all, timeout]).then(() => {
    if (splashFill) splashFill.style.width = '100%';
    setTimeout(() => splashScreen && splashScreen.classList.add('is-done'), 220);
  });
}

function flashScreen(kind, ms = 360) {
  screenFlash.className = `screen-flash is-${kind}`;
  setTimeout(() => { screenFlash.className = 'screen-flash'; }, ms);
}

function bumpEl(el) {
  el.classList.remove('is-bump');
  void el.offsetWidth;
  el.classList.add('is-bump');
  setTimeout(() => el.classList.remove('is-bump'), 220);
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

function animateNumber(el, from, to, duration = 650, withTicks = false, onStep = null) {
  return new Promise((resolve) => {
    const t0 = performance.now();
    let lastTick = 0;
    function step(now) {
      const p = Math.min(1, (now - t0) / duration);
      const ease = 1 - Math.pow(1 - p, 3);
      const val = from + (to - from) * ease;
      el.textContent = formatCoins(val);
      if (onStep) onStep(val, p);
      if (withTicks && now - lastTick > 72) {
        lastTick = now;
        sfx.coinTick(0.95 + p * 0.4);
      }
      if (p < 1) requestAnimationFrame(step);
      else {
        el.textContent = formatCoins(to);
        if (onStep) onStep(to, 1);
        resolve();
      }
    }
    requestAnimationFrame(step);
  });
}

function cellHeight() {
  return (slotWindow.clientHeight || 340) / 3;
}

function renderStaticGrid(grid) {
  const ch = cellHeight();
  for (let c = 0; c < 3; c++) {
    const strip = strips[c];
    strip.style.transition = 'none';
    strip.style.filter = 'none';
    strip.style.transform = 'translate3d(0, 0, 0)';
    blurNodes[c].setAttribute('stdDeviation', '0 0');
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
  slotWindow.classList.remove('has-win');
  slotCabinet.classList.remove('is-win-glow', 'is-villain-glow');
  anticipationBeam.className = 'anticipation-beam';
  slotWindow.querySelectorAll('.reel-cell.is-winner').forEach((el) => el.classList.remove('is-winner'));
}

function spawnWinPopup(amount, cellIndex = 4) {
  if (!amount || amount <= 0) return;
  const pos = getCellCenter(cellIndex);
  const el = document.createElement('div');
  el.className = 'win-float-popup';
  el.textContent = `+${formatCoins(amount)}`;
  el.style.left = `${pos.x}px`;
  el.style.top = `${pos.y}px`;
  stage.appendChild(el);
  setTimeout(() => el.remove(), 1100);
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

  if (winnerCells.size > 0) slotWindow.classList.add('has-win');
  winnerCells.forEach((idx) => {
    const cell = slotWindow.querySelector(`.reel-cell[data-cell="${idx}"]`);
    if (cell) cell.classList.add('is-winner');
  });
}

function animateReels(targetGrid, anticipation) {
  const ch = cellHeight();
  const baseCount = state.turbo ? 12 : 20;
  const useAnticipation = anticipation?.active && !state.turbo;
  const promises = [];

  for (let c = 0; c < 3; c++) {
    const strip = strips[c];
    const blurNode = blurNodes[c];
    const extraCount = baseCount + c * (state.turbo ? 4 : 8) + (c === 2 && useAnticipation ? 16 : 0);
    const prevCol = [state.grid[c], state.grid[c + 3], state.grid[c + 6]];
    const nextCol = [targetGrid[c], targetGrid[c + 3], targetGrid[c + 6]];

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

    const duration = (state.turbo ? 440 : 800) + c * (state.turbo ? 150 : 280) + (c === 2 && useAnticipation ? 680 : 0);

    const p = new Promise((resolve) => {
      requestAnimationFrame(() => {
        const t0 = performance.now();
        let prevY = startOffset;
        let prevTime = t0;
        let lastBlur = -1;

        function frame(now) {
          const t = Math.min(1, (now - t0) / duration);
          const dt = Math.max(8, now - prevTime);
          let y;

          if (t < 0.88) {
            const k = t / 0.88;
            const ease = 1 - Math.pow(1 - k, 2.75);
            y = startOffset * (1 - ease) + (14 * Math.sin(k * Math.PI));
          } else {
            const k = (t - 0.88) / 0.12;
            y = 12 * (1 - k) * (1 - k);
          }

          // Blur vertical proporcional à velocidade real (px/ms)
          const vel = Math.abs(y - prevY) / dt;
          const blurAmt = t > 0.86 ? 0 : Math.min(18, Math.max(0, (vel - 0.28) * 5.2));
          const roundedBlur = Math.round(blurAmt * 2) / 2;
          if (roundedBlur !== lastBlur) {
            lastBlur = roundedBlur;
            if (roundedBlur > 0) {
              blurNode.setAttribute('stdDeviation', `0.35 ${roundedBlur}`);
              strip.style.filter = `url(#reelBlur${c})`;
            } else {
              blurNode.setAttribute('stdDeviation', '0 0');
              strip.style.filter = 'none';
            }
          }

          strip.style.transform = `translate3d(0, ${y}px, 0)`;
          prevY = y;
          prevTime = now;

          if (t < 1) {
            requestAnimationFrame(frame);
          } else {
            blurNode.setAttribute('stdDeviation', '0 0');
            strip.style.filter = 'none';
            strip.style.transform = 'translate3d(0, 0, 0)';
            sfx.reelStop(c);

            // Quando coluna 1 para e há antecipação, acende feixe luminoso na coluna 2!
            if (c === 1 && useAnticipation) {
              anticipationBeam.classList.add('is-active');
              if (anticipation.isVillain) anticipationBeam.classList.add('is-villain');
              sfx.anticipationRiser(anticipation.isVillain);
            }
            if (c === 2 && useAnticipation) {
              anticipationBeam.className = 'anticipation-beam';
            }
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

function showCelebration(tier, amount, bet) {
  return new Promise((resolve) => {
    celebrationOverlay.classList.remove('is-big', 'is-super');
    celebrationTier.textContent = 'WIN!';
    celebrationTier.classList.remove('is-upgrade');
    celebrationValue.textContent = '0,00';
    celebrationOverlay.classList.add('is-open');

    if (tier === 'super') {
      sfx.superWin();
      vfx.spawnSuperFountain();
    } else {
      sfx.bigWin();
      vfx.spawnCoinBurst(stage.clientWidth / 2, stage.clientHeight * 0.65, 36);
    }

    let stageReached = 0; // 0=WIN, 1=BIG WIN, 2=SUPER WIN
    let closed = false;

    const close = () => {
      if (closed) return;
      closed = true;
      celebrationOverlay.classList.remove('is-open', 'is-big', 'is-super');
      celebrationOverlay.removeEventListener('click', close);
      setTimeout(resolve, 220);
    };

    celebrationOverlay.addEventListener('click', close);

    animateNumber(
      celebrationValue,
      0,
      amount,
      tier === 'super' ? 1650 : 1150,
      true,
      (curVal) => {
        const ratio = bet > 0 ? curVal / bet : 0;
        if (stageReached < 1 && ratio >= 20) {
          stageReached = 1;
          celebrationOverlay.classList.add('is-big');
          celebrationTier.textContent = 'BIG WIN!';
          celebrationTier.classList.add('is-upgrade');
          vfx.shake(5, 220);
          sfx.haptic([24, 30, 35]);
          setTimeout(() => celebrationTier.classList.remove('is-upgrade'), 240);
        }
        if (stageReached < 2 && ratio >= 35) {
          stageReached = 2;
          celebrationOverlay.classList.add('is-super');
          celebrationTier.textContent = 'SUPER WIN!';
          celebrationTier.classList.add('is-upgrade');
          vfx.shake(8, 280);
          sfx.haptic([35, 35, 55]);
          setTimeout(() => celebrationTier.classList.remove('is-upgrade'), 260);
        }
      }
    ).then(() => {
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
  vfx.spawnCoinBurst(cabCenter.x, cabCenter.y, tier === 'super' ? 42 : tier === 'big' ? 28 : 18, balCenter.x, balCenter.y);

  await Promise.all([
    animateNumber(winVal, 0, amount, 620, false),
    animateNumber(balanceVal, prevBal, state.balance, 760, true),
  ]);
  bumpEl(balancePill);
  setTimeout(() => winPlaque.classList.remove('is-pop'), 260);
}

async function handleVillainAttack(spinResult, bet) {
  const { villainHit } = spinResult.evaluation;
  const vId = villainHit.villain;

  slotCabinet.classList.add('is-villain-glow');
  setHeroMood('alert');
  sfx.villainAlert();
  sfx.haptic([35, 30, 35]);
  drawPaylines([villainHit.line]);

  // 1. Defesa física em curva Bézier pelo Escudo Aegis (Krag ou Jawz com roletas)
  if (spinResult.defended) {
    await sleep(420);
    sfx.defenseLaunch();

    const shieldOrigin = getCenterInStage(shieldRail);
    const targetCellIdx = spinResult.defenseReplacement.cell;
    const targetPos = getCellCenter(targetCellIdx);

    state.shields = Math.max(0, state.shields - 1);
    updateHud();
    saveState();

    await vfx.flyAsset({
      imgSrc: SYMBOL_ASSETS.shield,
      from: shieldOrigin,
      to: targetPos,
      size: 62,
      arc: 95,
      duration: 640,
      trailColor: '#46f0d2',
    });

    flashScreen('shield', 440);
    sfx.shieldDefend();
    sfx.haptic([40]);
    vfx.spawnShieldWave(targetPos.x, targetPos.y);

    // Substitui vilão central e REAVALIA se formou linha premiada transversal!
    state.grid = [...spinResult.postDefenseGrid];
    renderStaticGrid(state.grid);
    clearWinVisuals();
    setHeroMood('happy');

    const postEv = spinResult.postDefenseEval;
    if (postEv && postEv.totalCash > 0) {
      slotCabinet.classList.add('is-win-glow');
      drawPaylines(postEv.wins);
      spawnWinPopup(postEv.totalCash, postEv.wins[0]?.cells[1] ?? 4);
      if (postEv.tier === 'big' || postEv.tier === 'super') {
        await showCelebration(postEv.tier, postEv.totalCash, bet);
      } else {
        sfx.win();
      }
      await creditCoinsWithVfx(postEv.totalCash, postEv.tier);
    } else {
      await sleep(520);
    }
    return;
  }

  // 2. Ataque sem defesa → verifica estoque e abre Mesa do Dado 3D
  const diceSetup = buildDiceSetup(vId, {
    bet,
    balance: state.balance,
    shields: state.shields,
    wheels: state.wheels,
  });

  if (diceSetup.skipReason) {
    showToast(diceSetup.skipReason);
    await sleep(900);
    return;
  }

  await sleep(520);
  const rolled = await openDiceScene(diceSetup);

  // Face ZERO = escapou ileso!
  if (rolled.isZero || rolled.units === 0) {
    setHeroMood('happy');
    showToast('🛡️ Escapou ileso!');
    await sleep(750);
    return;
  }

  // 3. Golpes físicos dos vilões aparecendo em cena no palco!
  if (vId === 'krag') {
    const hits = Math.max(1, rolled.units);
    const totalLoss = Math.min(state.balance, rolled.value);
    const perHit = roundCoins(totalLoss / hits);
    for (let h = 0; h < hits; h++) {
      const prev = state.balance;
      const chunk = h === hits - 1 ? Math.min(state.balance, roundCoins(totalLoss - perHit * h)) : Math.min(state.balance, perHit);
      state.balance = roundCoins(Math.max(0, state.balance - chunk));
      triggerVillainActor('krag');
      flashScreen('krag', 320);
      sfx.kragSlash();
      sfx.haptic([35]);
      vfx.spawnKragSlash(h);
      await animateNumber(balanceVal, prev, state.balance, 280, false);
      await sleep(180);
    }
    saveState();
    await sleep(260);
  } else if (vId === 'vex') {
    const loss = Math.min(state.shields, rolled.value);
    state.shields = Math.max(0, state.shields - loss);
    saveState();
    const pos = getCenterInStage(shieldRail);
    triggerVillainActor('vex');
    flashScreen('vex', 520);
    sfx.vexZap();
    sfx.haptic([30, 25, 30]);
    vfx.spawnVexLightning(pos.x, pos.y);
    updateHud();
    bumpEl(shieldRail);
    await sleep(740);
  } else if (vId === 'jawz') {
    const loss = Math.min(state.wheels, rolled.value);
    const avg = state.wheels > 0 ? state.wheelBetSum / state.wheels : currentBet();
    state.wheels = Math.max(0, state.wheels - loss);
    state.wheelBetSum = roundCoins(avg * state.wheels);
    saveState();
    const pos = getCenterInStage(wheelRail);
    triggerVillainActor('jawz');
    flashScreen('jawz', 520);
    sfx.jawzChomp();
    sfx.haptic([45]);
    vfx.spawnJawzSplash(pos.x, pos.y);
    updateHud();
    bumpEl(wheelRail);
    await sleep(740);
  }
}

async function triggerBonusWheel() {
  sfx.wheelCharge();
  await sleep(420);

  // Base calculada pela média das 5 apostas em que as fichas foram coletadas
  const avgBet = state.wheelBetSum > 0 ? roundCoins(state.wheelBetSum / MAX_WHEELS) : currentBet();
  const wheelPrize = spinWheelPrize(avgBet);
  const res = await openWheelScene({ bet: avgBet, result: wheelPrize });

  state.wheels = 0;
  state.wheelBetSum = 0;
  updateHud();
  saveState();

  setHeroMood('happy');
  if (res.tier === 'big' || res.tier === 'super') {
    await showCelebration(res.tier, res.payout, avgBet);
  }
  await creditCoinsWithVfx(res.payout, res.tier);
}

async function doSpin() {
  if (state.spinning) return;
  sfx.unlock();
  sfx.startAmbience();
  sfx.haptic(12);

  const bet = currentBet();
  if (state.balance < bet) {
    state.auto = false;
    updateHud();
    showToast('Saldo baixo! Toque em +1.000');
    return;
  }

  state.spinning = true;
  clearWinVisuals();
  setHeroMood('watching');
  winVal.textContent = '0,00';

  state.balance = roundCoins(state.balance - bet);
  saveState();
  updateHud();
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

  await animateReels(spinRes.grid, spinRes.anticipation);

  const ev = spinRes.evaluation;

  // 1. Prêmios em moedas
  if (ev.totalCash > 0) {
    slotCabinet.classList.add('is-win-glow');
    const cashWins = ev.wins.filter((w) => SYMBOLS[w.symbol]?.kind === 'cash');
    drawPaylines(cashWins);
    setHeroMood('happy');
    spawnWinPopup(ev.totalCash, cashWins[0]?.cells[1] ?? 4);

    if (ev.tier === 'big' || ev.tier === 'super') {
      await showCelebration(ev.tier, ev.totalCash, bet);
    } else {
      sfx.win();
    }
    await creditCoinsWithVfx(ev.totalCash, ev.tier);
  }

  // 2. Trinca de Escudo → voo físico em arco até o contador!
  if (ev.shieldsWon > 0) {
    const shieldWins = ev.wins.filter((w) => w.symbol === 'shield');
    drawPaylines(shieldWins);
    sfx.shieldGain();
    const midCell = shieldWins[0]?.cells[1] ?? 4;
    await vfx.flyAsset({
      imgSrc: SYMBOL_ASSETS.shield,
      from: getCellCenter(midCell),
      to: getCenterInStage(shieldRail),
      size: 54,
      arc: 70,
      duration: 600,
      trailColor: '#46f0d2',
    });
    state.shields = Math.min(MAX_SHIELDS, state.shields + ev.shieldsWon);
    saveState();
    updateHud();
    bumpEl(shieldRail);
    sfx.counterImpact();
    await sleep(280);
  }

  // 3. Trinca de Roleta → voo físico até 0/5 mantendo as 3 casas pulsando!
  if (ev.wheelsWon > 0 || spinRes.forceWheelFull) {
    const wheelWins = ev.wins.filter((w) => w.symbol === 'wheel');
    drawPaylines(wheelWins);
    sfx.wheelCharge();
    const midCell = wheelWins[0]?.cells[1] ?? 4;
    await vfx.flyAsset({
      imgSrc: SYMBOL_ASSETS.wheel,
      from: getCellCenter(midCell),
      to: getCenterInStage(wheelRail),
      size: 56,
      arc: 75,
      duration: 620,
      trailColor: '#ffe066',
    });

    if (spinRes.forceWheelFull) {
      const missing = Math.max(0, MAX_WHEELS - state.wheels);
      state.wheelBetSum = roundCoins(state.wheelBetSum + missing * bet);
      state.wheels = MAX_WHEELS;
    } else {
      const added = Math.min(MAX_WHEELS - state.wheels, ev.wheelsWon);
      state.wheels += added;
      state.wheelBetSum = roundCoins(state.wheelBetSum + added * bet);
    }
    saveState();
    updateHud();
    bumpEl(wheelRail);
    sfx.counterImpact();
    await sleep(320);
  }

  // 4. Vilão (defesa física ou dado 3D)
  if (ev.villainHit) {
    await handleVillainAttack(spinRes, bet);
  }

  // 5. Completou 5/5 fichas de roleta → abre Roda de Atlântida em tela cheia!
  if (state.wheels >= MAX_WHEELS) {
    await triggerBonusWheel();
  }

  if (ev.totalCash === 0 && !ev.villainHit && ev.shieldsWon === 0 && ev.wheelsWon === 0) {
    setHeroMood('idle');
  }

  state.spinning = false;
  updateHud();

  if (state.auto) {
    await sleep(state.turbo ? 300 : 620);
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
  preloadAssets();

  paytableGrid.innerHTML = CASH_IDS.map((id) => `
    <div class="pay-item">
      <img src="${SYMBOL_ASSETS[id]}" alt="${SYMBOLS[id].name}" />
      <span>${SYMBOLS[id].pay}×</span>
    </div>
  `).join('');

  renderStaticGrid(state.grid);
  updateHud();

  // Hold Spin para Auto-Spin com anel circular de progresso
  let holdTimer = null;
  let heldAuto = false;

  spinBtn.addEventListener('pointerdown', () => {
    heldAuto = false;
    spinBtn.classList.add('is-holding');
    holdTimer = setTimeout(() => {
      heldAuto = true;
      spinBtn.classList.remove('is-holding');
      state.auto = !state.auto;
      sfx.click();
      updateHud();
      if (state.auto && !state.spinning) doSpin();
    }, 520);
  });

  const cancelHold = () => {
    spinBtn.classList.remove('is-holding');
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
    bumpEl(balancePill);
    const pos = getCenterInStage(balancePill);
    vfx.spawnSparkles(pos.x, pos.y, '#7affc2', 20);
    showToast('+1.000,00 moedas');
  });

  turboBtn.addEventListener('click', () => {
    state.turbo = !state.turbo;
    sfx.click();
    updateHud();
    showToast(state.turbo ? '⚡ Turbo ligado' : 'Modo normal');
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
      triggerBonusWheel().finally(() => {
        state.spinning = false;
        updateHud();
      });
    } else {
      bumpEl(wheelRail);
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
    showToast(`🎯 ${btn.textContent.trim()}`);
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
