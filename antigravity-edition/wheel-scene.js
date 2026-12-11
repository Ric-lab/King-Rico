/**
 * Coral Crown — Roda de Atlântida (Roleta de Bônus em Tela Cheia)
 * Transição circular expansiva, roda Canvas 2D nítida com 8 fatias vibrantes,
 * tique físico sincronizado às divisórias, suporte a botão ou arraste.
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
        <div class="wheel-sub">Prêmio garantido · Aposta ${formatCoins(bet)}</div>
        <div class="wheel-rig">
          <div class="wheel-pointer" id="wheelPointer"></div>
          <canvas id="wheelCanvas" width="600" height="600"></canvas>
          <button type="button" class="wheel-center-btn" id="wheelSpinBtn">GIRAR</button>
        </div>
        <div class="wheel-result" id="wheelResult" hidden>
          <div class="wheel-result-mult" id="wheelResultMult"></div>
          <div class="wheel-result-val" id="wheelResultVal"></div>
          <button type="button" class="wheel-collect-btn" id="wheelCollectBtn">COLETAR PRÊMIO</button>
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

    function drawWheel() {
      const w = canvas.width;
      const h = canvas.height;
      const cx = w / 2;
      const cy = h / 2;
      const r = w * 0.44;
      ctx.clearRect(0, 0, w, h);

      // Outer gold bezel
      const rimGrad = ctx.createLinearGradient(0, 0, w, h);
      rimGrad.addColorStop(0, '#fff4a8');
      rimGrad.addColorStop(0.5, '#ffbe26');
      rimGrad.addColorStop(1, '#b55e00');
      ctx.beginPath();
      ctx.arc(cx, cy, r + 24, 0, Math.PI * 2);
      ctx.fillStyle = rimGrad;
      ctx.fill();
      ctx.lineWidth = 5;
      ctx.strokeStyle = '#6e3200';
      ctx.stroke();

      // Slices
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

        const g = ctx.createRadialGradient(0, 0, 20, 0, 0, r);
        g.addColorStop(0, s.accent);
        g.addColorStop(0.65, s.color);
        g.addColorStop(1, s.color);
        ctx.fillStyle = g;
        ctx.fill();

        if (i === highlightIdx) {
          ctx.fillStyle = `rgba(255,255,255,${0.25 + 0.2 * Math.sin(pulseTick * 0.18)})`;
          ctx.fill();
        }

        ctx.lineWidth = 4;
        ctx.strokeStyle = '#fff3b8';
        ctx.stroke();

        // Label
        ctx.save();
        ctx.rotate(a0 + arc / 2);
        ctx.textAlign = 'right';
        ctx.textBaseline = 'middle';
        ctx.font = '900 38px "Baloo 2", system-ui, sans-serif';
        ctx.lineWidth = 6;
        ctx.strokeStyle = 'rgba(0,0,0,0.45)';
        ctx.strokeText(s.label, r - 28, 0);
        ctx.fillStyle = '#ffffff';
        ctx.fillText(s.label, r - 28, 0);
        ctx.restore();
      }

      // 24 chasing golden LED lights on outer rim
      const ledCount = 24;
      for (let i = 0; i < ledCount; i++) {
        const a = (i / ledCount) * Math.PI * 2;
        const px = Math.cos(a) * (r + 12);
        const py = Math.sin(a) * (r + 12);
        const lit = (i + Math.floor(pulseTick / 6)) % 2 === 0;
        ctx.beginPath();
        ctx.arc(px, py, lit ? 7.5 : 5.5, 0, Math.PI * 2);
        ctx.fillStyle = lit ? '#fffde8' : '#d98000';
        if (lit) {
          ctx.shadowColor = '#ffe675';
          ctx.shadowBlur = 12;
        } else {
          ctx.shadowBlur = 0;
        }
        ctx.fill();
        ctx.shadowBlur = 0;
        ctx.lineWidth = 1.8;
        ctx.strokeStyle = '#703400';
        ctx.stroke();
      }

      ctx.restore();

      // Inner hub ring
      ctx.beginPath();
      ctx.arc(cx, cy, 58, 0, Math.PI * 2);
      ctx.fillStyle = rimGrad;
      ctx.fill();
      ctx.lineWidth = 4;
      ctx.strokeStyle = '#fff5bd';
      ctx.stroke();
    }

    drawWheel();

    let idleRaf = 0;
    function idleLoop() {
      pulseTick++;
      drawWheel();
      if (!done || highlightIdx >= 0) {
        idleRaf = requestAnimationFrame(idleLoop);
      }
    }
    idleRaf = requestAnimationFrame(idleLoop);

    function startSpin() {
      if (spinning || done) return;
      spinning = true;
      spinBtn.disabled = true;
      spinBtn.classList.add('is-spinning');
      sfx.spinStart();

      // Queremos que o centro da fatia `result.index` pare exatamente no ponteiro superior (-PI/2)
      const sliceCenter = result.index * arc + arc / 2;
      const desiredMod = ((-Math.PI / 2) - sliceCenter + Math.PI * 20) % (Math.PI * 2);
      const curMod = ((angle % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
      let delta = desiredMod - curMod;
      if (delta <= 0) delta += Math.PI * 2;
      // 6 voltas completas + jitter seguro dentro da fatia
      const jitter = (Math.random() - 0.5) * arc * 0.42;
      const totalDelta = Math.PI * 2 * 6 + delta + jitter;
      const startAngle = angle;
      const duration = 4200;
      const t0 = performance.now();

      let lastSeg = Math.floor(((angle + Math.PI / 2) / arc));

      function tick(now) {
        const t = Math.min(1, (now - t0) / duration);
        // Curva quintic ease-out bem suave com suspense no final
        const ease = 1 - Math.pow(1 - t, 4.2);
        angle = startAngle + totalDelta * ease;

        const seg = Math.floor(((angle + Math.PI / 2) / arc));
        if (seg !== lastSeg) {
          lastSeg = seg;
          sfx.wheelTick();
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
