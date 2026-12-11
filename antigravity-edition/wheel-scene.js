/**
 * Axo Treasure — Roda de Atlântida AAA (v4 Prime)
 * - Aro metálico dourado em relevo + 24 LEDs correndo em sequência
 * - Fatias com acabamento de gema lapidada + reflexo vítreo rotativo
 * - Faíscas douradas saindo do ponteiro a cada tique + explosão de confetes/estrelas no prêmio
 * - Placa ornamental 3D (plaque-win.webp) no cartão de resultado
 */
import { WHEEL_SLICES, formatCoins } from './engine.js';
import { sfx } from './sfx.js';

export function openWheelScene({ bet, result }) {
  return new Promise((resolve) => {
    const root = document.createElement('div');
    root.className = 'wheel-overlay';
    root.innerHTML = `
      <div class="wheel-backdrop">
        <div class="wheel-rays"></div>
      </div>
      <div class="wheel-content">
        <div class="wheel-badge">RODA DE ATLÂNTIDA</div>
        <div class="wheel-sub">Aposta média ${formatCoins(bet)} · Prêmio garantido</div>
        <div class="wheel-rig">
          <div class="wheel-pointer" id="wheelPointer"></div>
          <canvas id="wheelCanvas" width="660" height="660"></canvas>
          <button type="button" class="wheel-center-btn" id="wheelSpinBtn">
            <img src="./assets/btn-spin.webp" alt="" draggable="false" />
            <span>GIRAR</span>
          </button>
        </div>
        <div class="wheel-result" id="wheelResult" hidden>
          <div class="wheel-result-mult" id="wheelResultMult"></div>
          <div class="wheel-result-val" id="wheelResultVal"></div>
          <button type="button" class="wheel-collect-btn" id="wheelCollectBtn">COLETAR</button>
        </div>
      </div>
    `;

    document.body.appendChild(root);
    requestAnimationFrame(() => root.classList.add('is-open'));

    const canvas = root.querySelector('#wheelCanvas');
    const ctx = canvas.getContext('2d');
    const pointer = root.querySelector('#wheelPointer');
    const spinBtn = root.querySelector('#wheelSpinBtn');
    const resBox = root.querySelector('#wheelResult');
    const resMult = root.querySelector('#wheelResultMult');
    const resVal = root.querySelector('#wheelResultVal');
    const collectBtn = root.querySelector('#wheelCollectBtn');

    const count = WHEEL_SLICES.length;
    const arc = (Math.PI * 2) / count;
    let angle = -Math.PI / 2;
    let spinning = false;
    let done = false;
    let highlightIdx = -1;
    let pulseTick = 0;

    // Partículas locais da roleta (faíscas no ponteiro + confete/estrelas no prêmio)
    const sparks = [];

    function emitPointerSparks() {
      const cx = canvas.width / 2;
      const py = 56;
      for (let i = 0; i < 6; i++) {
        sparks.push({
          x: cx + (Math.random() - 0.5) * 14,
          y: py,
          vx: (Math.random() - 0.5) * 6.5,
          vy: -1.5 - Math.random() * 4,
          r: 2.5 + Math.random() * 3.5,
          color: i % 2 ? '#fff6b0' : '#ffbe26',
          life: 24 + Math.random() * 14,
          maxLife: 38,
        });
      }
    }

    function emitWinConfetti() {
      const cx = canvas.width / 2;
      const cy = canvas.height / 2;
      const colors = ['#ffe066', '#46f0d2', '#ff5788', '#ffffff', '#ff9500'];
      for (let i = 0; i < 48; i++) {
        const ang = Math.random() * Math.PI * 2;
        const spd = 4 + Math.random() * 10;
        sparks.push({
          x: cx,
          y: cy,
          vx: Math.cos(ang) * spd,
          vy: Math.sin(ang) * spd - 2,
          r: 4 + Math.random() * 4.5,
          color: colors[i % colors.length],
          life: 48 + Math.random() * 28,
          maxLife: 76,
        });
      }
    }

    function drawWheel() {
      const w = canvas.width;
      const h = canvas.height;
      const cx = w / 2;
      const cy = h / 2;
      const r = w * 0.42;
      ctx.clearRect(0, 0, w, h);

      // Halo luminoso externo
      const halo = ctx.createRadialGradient(cx, cy, r, cx, cy, r + 48);
      halo.addColorStop(0, 'rgba(255, 214, 76, 0.45)');
      halo.addColorStop(1, 'rgba(255, 214, 76, 0)');
      ctx.fillStyle = halo;
      ctx.beginPath();
      ctx.arc(cx, cy, r + 48, 0, Math.PI * 2);
      ctx.fill();

      // Aro externo metálico dourado chanfrado
      const rimGrad = ctx.createLinearGradient(0, 0, w, h);
      rimGrad.addColorStop(0, '#fff9bf');
      rimGrad.addColorStop(0.35, '#ffc426');
      rimGrad.addColorStop(0.7, '#a85200');
      rimGrad.addColorStop(1, '#ffe47a');
      ctx.beginPath();
      ctx.arc(cx, cy, r + 28, 0, Math.PI * 2);
      ctx.fillStyle = rimGrad;
      ctx.fill();
      ctx.lineWidth = 6;
      ctx.strokeStyle = '#632b00';
      ctx.stroke();

      // Aro interno escuro para contraste
      ctx.beginPath();
      ctx.arc(cx, cy, r + 4, 0, Math.PI * 2);
      ctx.fillStyle = '#4a1f00';
      ctx.fill();

      // Fatias lapidadas
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(angle);

      for (let i = 0; i < count; i++) {
        const s = WHEEL_SLICES[i];
        const a0 = i * arc;
        const a1 = a0 + arc;
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.arc(0, 0, r, a0, a1);
        ctx.closePath();

        const g = ctx.createRadialGradient(0, 0, 26, 0, 0, r);
        g.addColorStop(0, s.accent);
        g.addColorStop(0.55, s.color);
        g.addColorStop(1, s.color);
        ctx.fillStyle = g;
        ctx.fill();

        // Faceta de gema (triângulo interno brilhante)
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.arc(0, 0, r * 0.86, a0 + 0.04, a0 + arc * 0.5);
        ctx.closePath();
        ctx.fillStyle = 'rgba(255,255,255,0.14)';
        ctx.fill();

        if (i === highlightIdx) {
          ctx.fillStyle = `rgba(255,255,255,${0.25 + 0.25 * Math.sin(pulseTick * 0.22)})`;
          ctx.fill();
        }

        ctx.lineWidth = 5;
        ctx.strokeStyle = '#fff3b8';
        ctx.stroke();

        // Texto com contorno duplo
        ctx.save();
        ctx.rotate(a0 + arc / 2);
        ctx.textAlign = 'right';
        ctx.textBaseline = 'middle';
        ctx.font = '900 42px "Rammetto One", "Baloo 2", system-ui, sans-serif';
        ctx.lineWidth = 8;
        ctx.strokeStyle = 'rgba(24, 8, 0, 0.65)';
        ctx.strokeText(s.label, r - 26, 0);
        ctx.fillStyle = '#ffffff';
        ctx.fillText(s.label, r - 26, 0);
        ctx.restore();
      }

      // 24 LEDs dourados correndo no aro
      const ledCount = 24;
      const speedDiv = spinning ? 3 : 7;
      for (let i = 0; i < ledCount; i++) {
        const a = (i / ledCount) * Math.PI * 2;
        const px = Math.cos(a) * (r + 16);
        const py = Math.sin(a) * (r + 16);
        const lit = (i + Math.floor(pulseTick / speedDiv)) % 2 === 0;
        ctx.beginPath();
        ctx.arc(px, py, lit ? 8 : 5.5, 0, Math.PI * 2);
        ctx.fillStyle = lit ? '#fffef0' : '#cc7400';
        if (lit) {
          ctx.shadowColor = '#ffe675';
          ctx.shadowBlur = 14;
        }
        ctx.fill();
        ctx.shadowBlur = 0;
        ctx.lineWidth = 1.8;
        ctx.strokeStyle = '#6e3200';
        ctx.stroke();
      }

      ctx.restore();

      // Reflexo vítreo sutil fixo no topo da roda
      ctx.save();
      ctx.beginPath();
      ctx.arc(cx, cy, r, Math.PI * 1.15, Math.PI * 1.85);
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.28)';
      ctx.lineWidth = 10;
      ctx.lineCap = 'round';
      ctx.stroke();
      ctx.restore();

      // Partículas locais (faíscas/confete)
      for (let i = sparks.length - 1; i >= 0; i--) {
        const p = sparks[i];
        p.x += p.vx;
        p.y += p.vy;
        p.vy += 0.16;
        p.life -= 1;
        if (p.life <= 0) { sparks.splice(i, 1); continue; }
        ctx.save();
        ctx.globalAlpha = Math.max(0, p.life / p.maxLife);
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
    }

    drawWheel();

    let idleRaf = 0;
    function idleLoop() {
      pulseTick++;
      drawWheel();
      idleRaf = requestAnimationFrame(idleLoop);
    }
    idleRaf = requestAnimationFrame(idleLoop);

    function startSpin() {
      if (spinning || done) return;
      spinning = true;
      spinBtn.disabled = true;
      spinBtn.classList.add('is-spinning');
      sfx.spinStart();

      const sliceCenter = result.index * arc + arc / 2;
      const desiredMod = ((-Math.PI / 2) - sliceCenter + Math.PI * 20) % (Math.PI * 2);
      const curMod = ((angle % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
      let delta = desiredMod - curMod;
      if (delta <= 0) delta += Math.PI * 2;
      const jitter = (Math.random() - 0.5) * arc * 0.4;
      const totalDelta = Math.PI * 2 * 6 + delta + jitter;
      const startAngle = angle;
      const duration = 4300;
      const t0 = performance.now();

      let lastSeg = Math.floor(((angle + Math.PI / 2) / arc));

      function tick(now) {
        const t = Math.min(1, (now - t0) / duration);
        const ease = 1 - Math.pow(1 - t, 4.2);
        angle = startAngle + totalDelta * ease;

        const seg = Math.floor(((angle + Math.PI / 2) / arc));
        if (seg !== lastSeg) {
          lastSeg = seg;
          sfx.wheelTick();
          emitPointerSparks();
          pointer.classList.remove('is-tick');
          void pointer.offsetWidth;
          pointer.classList.add('is-tick');
        }

        if (t < 1) {
          requestAnimationFrame(tick);
        } else {
          spinning = false;
          done = true;
          highlightIdx = result.index;
          emitWinConfetti();
          if (result.tier === 'super') sfx.superWin();
          else if (result.tier === 'big') sfx.bigWin();
          else sfx.win();

          resMult.textContent = `${result.slice.label} MULTIPLICADOR!`;
          resVal.textContent = `+ ${formatCoins(result.payout)}`;
          resBox.hidden = false;
          requestAnimationFrame(() => resBox.classList.add('is-visible'));
        }
      }

      requestAnimationFrame(tick);
    }

    spinBtn.addEventListener('click', startSpin);
    canvas.addEventListener('click', startSpin);

    collectBtn.addEventListener('click', () => {
      sfx.click();
      cancelAnimationFrame(idleRaf);
      root.classList.remove('is-open');
      setTimeout(() => {
        root.remove();
        resolve(result);
      }, 280);
    });
  });
}
