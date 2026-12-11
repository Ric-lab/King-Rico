/**
 * Axo Treasure — Cena do Dado 3D v2 dos 3 Vilões
 * - Transição cinematográfica: rosto do vilão cresce até cobrir a tela → revela mesa de feltro vivo!
 * - Faces 0..5 (face 0 = escapou sem perder nada!)
 * - Cubo 3D volumoso com iluminação e sombras realistas, swipe responsivo e quiques nas bordas douradas.
 */
import { VILLAIN_ASSETS, SYMBOL_ASSETS } from './symbols.js';
import { sfx } from './sfx.js';

const FACE_ROTATIONS = [
  { rx: 0,    ry: 0    },
  { rx: 0,    ry: -90  },
  { rx: 0,    ry: 180  },
  { rx: 0,    ry: 90   },
  { rx: -90,  ry: 0    },
  { rx: 90,   ry: 0    },
];

const PIP_IMAGES = {
  coin:   SYMBOL_ASSETS.coin,
  shield: SYMBOL_ASSETS.shield,
  wheel:  SYMBOL_ASSETS.wheel,
};

export function openDiceScene(setup) {
  return new Promise((resolve) => {
    const root = document.createElement('div');
    root.className = 'dice-overlay';
    root.style.setProperty('--felt', setup.feltColor);
    root.style.setProperty('--felt-dark', setup.feltDark);

    const pipImg = PIP_IMAGES[setup.pipIcon] || SYMBOL_ASSETS.coin;
    const facesHtml = setup.faces.map((f, idx) => `
      <div class="dice-face dice-face--${idx} ${f.isZero ? 'dice-face--zero' : ''}">
        ${f.isZero
          ? `<span class="dice-face-zero">0</span><span class="dice-face-safe">SALVO!</span>`
          : `<img class="dice-face-img" src="${pipImg}" alt="" draggable="false" /><span class="dice-face-val">${f.label}</span>`
        }
      </div>
    `).join('');

    root.innerHTML = `
      <div class="dice-zoom-intro" id="diceIntro">
        <img src="${VILLAIN_ASSETS[setup.villain]}" alt="${setup.villain}" draggable="false" />
      </div>
      <div class="dice-table-frame" id="diceTable">
        <div class="dice-felt">
          <div class="dice-header">
            <div class="dice-title">${setup.title}</div>
          </div>
          <div class="dice-emblem">
            <img src="${VILLAIN_ASSETS[setup.villain]}" alt="${setup.villain}" draggable="false" />
          </div>
          <div class="dice-arena" id="diceArena">
            <div class="dice-shadow" id="diceShadow"></div>
            <div class="dice-stage" id="diceStage">
              <div class="dice-cube" id="diceCube">
                ${facesHtml}
              </div>
            </div>
          </div>
          <div class="dice-hint" id="diceHint">
            <span class="dice-hand">👆</span> ARRASTE OU TOQUE
          </div>
          <div class="dice-result-banner" id="diceBanner" hidden>
            <div class="dice-result-num" id="diceResultNum"></div>
            <button type="button" class="dice-continue-btn" id="diceContinue">CONTINUAR</button>
          </div>
        </div>
      </div>
    `;

    document.body.appendChild(root);
    requestAnimationFrame(() => root.classList.add('is-open'));

    const intro = root.querySelector('#diceIntro');
    const table = root.querySelector('#diceTable');
    const arena = root.querySelector('#diceArena');
    const stage = root.querySelector('#diceStage');
    const cube = root.querySelector('#diceCube');
    const shadow = root.querySelector('#diceShadow');
    const hint = root.querySelector('#diceHint');
    const banner = root.querySelector('#diceBanner');
    const resultNum = root.querySelector('#diceResultNum');
    const continueBtn = root.querySelector('#diceContinue');

    // Transição cinematográfica: rosto do vilão cresce e dá lugar à mesa
    setTimeout(() => {
      intro.classList.add('is-gone');
      table.classList.add('is-ready');
    }, 520);

    let rolled = false;
    let dragging = false;
    let startX = 0, startY = 0;
    let curX = 0, curY = 115;
    let lastX = 0, lastY = 0, lastT = 0;
    let vx = 0, vy = 0;

    function applyPos(x, y, z = 0, rx = -22, ry = 26) {
      stage.style.transform = `translate3d(${x}px, ${y - z}px, 0) scale(${1 + z / 400})`;
      shadow.style.transform = `translate3d(${x}px, ${y + 46}px, 0) scale(${Math.max(0.55, 1 - z / 280)})`;
      shadow.style.opacity = String(Math.max(0.2, 0.56 - z / 310));
      cube.style.transform = `rotateX(${rx}deg) rotateY(${ry}deg)`;
    }

    applyPos(0, 115, 0, -24, 28);

    function launchRoll(impulseX, impulseY) {
      if (rolled) return;
      rolled = true;
      hint.style.opacity = '0';
      sfx.diceBounce(1);

      const target = FACE_ROTATIONS[setup.rolledIndex] || FACE_ROTATIONS[0];
      const duration = 1480;
      const startTime = performance.now();

      const boundX = Math.min(118, (arena.clientWidth || 320) * 0.34);
      const boundY = Math.min(148, (arena.clientHeight || 380) * 0.34);

      let px = curX;
      let py = curY;
      let velX = Math.max(-720, Math.min(720, impulseX || (Math.random() - 0.5) * 440));
      let velY = Math.max(-920, Math.min(-280, impulseY || -680));

      const extraSpinsX = 360 * (2 + Math.floor(Math.random() * 2));
      const extraSpinsY = 360 * (2 + Math.floor(Math.random() * 2));
      const startRx = -24;
      const startRy = 28;
      const endRx = target.rx + extraSpinsX;
      const endRy = target.ry + extraSpinsY;

      let prevTime = startTime;
      let bounced1 = false, bounced2 = false;

      function step(now) {
        const elapsed = now - startTime;
        const dt = Math.min(0.04, (now - prevTime) / 1000);
        prevTime = now;
        const t = Math.min(1, elapsed / duration);

        const drag = Math.pow(0.08, dt);
        px += velX * dt;
        py += velY * dt;
        velX *= drag;
        velY *= drag;

        if (px > boundX)  { px = boundX;  velX = -Math.abs(velX) * 0.72; sfx.diceBounce(0.75); }
        if (px < -boundX) { px = -boundX; velX =  Math.abs(velX) * 0.72; sfx.diceBounce(0.75); }
        if (py < -boundY) { py = -boundY; velY =  Math.abs(velY) * 0.74; sfx.diceBounce(0.85); }
        if (py > boundY)  { py = boundY;  velY = -Math.abs(velY) * 0.65; sfx.diceBounce(0.6); }

        if (t > 0.65) {
          const pull = (t - 0.65) / 0.35;
          px *= (1 - pull * 0.085);
          py *= (1 - pull * 0.085);
        }

        let z = 0;
        if (t < 0.54) {
          z = Math.sin((t / 0.54) * Math.PI) * 120;
        } else if (t < 0.81) {
          if (!bounced1) { bounced1 = true; sfx.diceBounce(0.8); }
          z = Math.sin(((t - 0.54) / 0.27) * Math.PI) * 40;
        } else if (t < 0.94) {
          if (!bounced2) { bounced2 = true; sfx.diceBounce(0.45); }
          z = Math.sin(((t - 0.81) / 0.13) * Math.PI) * 12;
        }

        const ease = 1 - Math.pow(1 - t, 3);
        applyPos(px, py, z, startRx + (endRx - startRx) * ease, startRy + (endRy - startRy) * ease);

        if (t < 1) {
          requestAnimationFrame(step);
        } else {
          applyPos(px, py, 0, target.rx, target.ry);
          cube.classList.add('is-landed');
          setTimeout(() => {
            if (setup.rolledFace.isZero) {
              sfx.diceZeroSafe();
              resultNum.textContent = '0 · ESCAPOU!';
              resultNum.classList.add('is-safe');
            } else {
              resultNum.textContent = setup.rolledFace.label;
            }
            banner.hidden = false;
            requestAnimationFrame(() => banner.classList.add('is-visible'));
          }, 300);
        }
      }

      requestAnimationFrame(step);
    }

    function onDown(e) {
      if (rolled) return;
      dragging = true;
      const pt = e.touches ? e.touches[0] : e;
      startX = lastX = pt.clientX;
      startY = lastY = pt.clientY;
      lastT = performance.now();
      vx = 0; vy = 0;
    }

    function onMove(e) {
      if (!dragging || rolled) return;
      const pt = e.touches ? e.touches[0] : e;
      const now = performance.now();
      const dt = Math.max(0.008, (now - lastT) / 1000);
      vx = (pt.clientX - lastX) / dt;
      vy = (pt.clientY - lastY) / dt;
      curX = Math.max(-105, Math.min(105, pt.clientX - startX));
      curY = Math.max(-85, Math.min(135, 115 + (pt.clientY - startY)));
      applyPos(curX, curY, 26, -24 + (pt.clientY - lastY) * 1.4, 28 + (pt.clientX - lastX) * 1.4);
      lastX = pt.clientX;
      lastY = pt.clientY;
      lastT = now;
    }

    function onUp() {
      if (!dragging || rolled) return;
      dragging = false;
      const speed = Math.hypot(vx, vy);
      if (speed > 140) {
        launchRoll(vx * 0.78, Math.min(-340, vy * 0.85));
      } else {
        launchRoll((Math.random() - 0.5) * 340, -700);
      }
    }

    arena.addEventListener('pointerdown', onDown);
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);

    function finish() {
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
      sfx.click();
      root.classList.remove('is-open');
      setTimeout(() => {
        root.remove();
        resolve(setup.rolledFace);
      }, 280);
    }

    continueBtn.addEventListener('click', finish);
  });
}
