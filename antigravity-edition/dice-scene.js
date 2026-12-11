/**
 * Coral Crown — Cena de Dado 3D interativa dos 3 Vilões
 * Feltro vivo com aro dourado contínuo chanfrado, rosto do vilão no centro,
 * cubo 3D arrastável (swipe ou toque) com física de rolagem, quiques e resultado exato.
 */
import { VILLAIN_ASSETS } from './symbols.js';
import { sfx } from './sfx.js';

// Orientações finais para deixar cada face (0..5) exatamente de frente para a câmera
const FACE_ROTATIONS = [
  { rx: 0,    ry: 0    }, // face 0 (front)
  { rx: 0,    ry: -90  }, // face 1 (right)
  { rx: 0,    ry: 180  }, // face 2 (back)
  { rx: 0,    ry: 90   }, // face 3 (left)
  { rx: -90,  ry: 0    }, // face 4 (top)
  { rx: 90,   ry: 0    }, // face 5 (bottom)
];

const PIP_GLYPHS = {
  coin:   '🪙',
  shield: '🛡️',
  wheel:  '🎡',
};

export function openDiceScene(setup) {
  return new Promise((resolve) => {
    const root = document.createElement('div');
    root.className = 'dice-overlay';
    root.style.setProperty('--felt', setup.feltColor);
    root.style.setProperty('--felt-dark', setup.feltDark);

    const glyph = PIP_GLYPHS[setup.pipIcon] || '★';
    const facesHtml = setup.faces.map((f, idx) => `
      <div class="dice-face dice-face--${idx}">
        <span class="dice-face-icon">${glyph}</span>
        <span class="dice-face-val">${f.label}</span>
      </div>
    `).join('');

    root.innerHTML = `
      <div class="dice-table-frame">
        <div class="dice-felt">
          <div class="dice-header">
            <div class="dice-title">${setup.title}</div>
            <div class="dice-sub">${setup.subtitle}</div>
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
            <span class="dice-hand">👆</span> Arraste para cima ou toque no dado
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

    const arena = root.querySelector('#diceArena');
    const stage = root.querySelector('#diceStage');
    const cube = root.querySelector('#diceCube');
    const shadow = root.querySelector('#diceShadow');
    const hint = root.querySelector('#diceHint');
    const banner = root.querySelector('#diceBanner');
    const resultNum = root.querySelector('#diceResultNum');
    const continueBtn = root.querySelector('#diceContinue');

    let rolled = false;
    let dragging = false;
    let startX = 0, startY = 0;
    let curX = 0, curY = 110;
    let lastX = 0, lastY = 0, lastT = 0;
    let vx = 0, vy = 0;

    function applyPos(x, y, z = 0, rx = -18, ry = 22) {
      stage.style.transform = `translate3d(${x}px, ${y - z}px, 0) scale(${1 + z / 420})`;
      shadow.style.transform = `translate3d(${x}px, ${y + 44}px, 0) scale(${Math.max(0.55, 1 - z / 280)})`;
      shadow.style.opacity = String(Math.max(0.22, 0.55 - z / 320));
      cube.style.transform = `rotateX(${rx}deg) rotateY(${ry}deg)`;
    }

    applyPos(0, 110, 0, -22, 26);

    function launchRoll(impulseX, impulseY) {
      if (rolled) return;
      rolled = true;
      hint.style.opacity = '0';
      sfx.diceBounce(1);

      const target = FACE_ROTATIONS[setup.rolledIndex] || FACE_ROTATIONS[0];
      const duration = 1450;
      const startTime = performance.now();

      const initX = curX;
      const initY = curY;
      // Impulso horizontal e vertical com quique nas bordas da arena
      const boundX = Math.min(115, (arena.clientWidth || 320) * 0.34);
      const boundY = Math.min(145, (arena.clientHeight || 380) * 0.34);

      let px = initX;
      let py = initY;
      let velX = Math.max(-680, Math.min(680, impulseX || (Math.random() - 0.5) * 420));
      let velY = Math.max(-880, Math.min(-260, impulseY || -640));

      const extraSpinsX = 360 * (2 + Math.floor(Math.random() * 2));
      const extraSpinsY = 360 * (2 + Math.floor(Math.random() * 2));
      const startRx = -22;
      const startRy = 26;
      const endRx = target.rx + extraSpinsX;
      const endRy = target.ry + extraSpinsY;

      let prevTime = startTime;
      let bounced1 = false, bounced2 = false;

      function step(now) {
        const elapsed = now - startTime;
        const dt = Math.min(0.04, (now - prevTime) / 1000);
        prevTime = now;
        const t = Math.min(1, elapsed / duration);

        // Movimento no feltro com atrito e colisão nas bordas
        const drag = Math.pow(0.08, dt);
        px += velX * dt;
        py += velY * dt;
        velX *= drag;
        velY *= drag;

        if (px > boundX) { px = boundX; velX = -Math.abs(velX) * 0.72; sfx.diceBounce(0.75); }
        if (px < -boundX) { px = -boundX; velX = Math.abs(velX) * 0.72; sfx.diceBounce(0.75); }
        if (py < -boundY) { py = -boundY; velY = Math.abs(velY) * 0.72; sfx.diceBounce(0.85); }
        if (py > boundY) { py = boundY; velY = -Math.abs(velY) * 0.65; sfx.diceBounce(0.6); }

        // Puxa suavemente para o centro no terço final para boa leitura
        if (t > 0.65) {
          const pull = (t - 0.65) / 0.35;
          px *= (1 - pull * 0.08);
          py *= (1 - pull * 0.08);
        }

        // Altura (dois quiques naturais)
        let z = 0;
        if (t < 0.55) {
          const k = t / 0.55;
          z = Math.sin(k * Math.PI) * 115;
        } else if (t < 0.82) {
          if (!bounced1) { bounced1 = true; sfx.diceBounce(0.8); }
          const k = (t - 0.55) / 0.27;
          z = Math.sin(k * Math.PI) * 38;
        } else if (t < 0.94) {
          if (!bounced2) { bounced2 = true; sfx.diceBounce(0.45); }
          const k = (t - 0.82) / 0.12;
          z = Math.sin(k * Math.PI) * 11;
        }

        // Rotação com ease-out cúbico pousando exatamente na face sorteada
        const ease = 1 - Math.pow(1 - t, 3);
        const rx = startRx + (endRx - startRx) * ease;
        const ry = startRy + (endRy - startRy) * ease;

        applyPos(px, py, z, rx, ry);

        if (t < 1) {
          requestAnimationFrame(step);
        } else {
          applyPos(px, py, 0, target.rx, target.ry);
          cube.classList.add('is-landed');
          setTimeout(() => {
            resultNum.textContent = `${glyph} ${setup.rolledFace.label}`;
            banner.hidden = false;
            requestAnimationFrame(() => banner.classList.add('is-visible'));
          }, 320);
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
      const dx = pt.clientX - lastX;
      const dy = pt.clientY - lastY;
      vx = dx / dt;
      vy = dy / dt;
      curX = Math.max(-100, Math.min(100, pt.clientX - startX));
      curY = Math.max(-80, Math.min(130, 110 + (pt.clientY - startY)));
      applyPos(curX, curY, 24, -22 + dy * 1.4, 26 + dx * 1.4);
      lastX = pt.clientX;
      lastY = pt.clientY;
      lastT = now;
    }

    function onUp() {
      if (!dragging || rolled) return;
      dragging = false;
      const speed = Math.hypot(vx, vy);
      if (speed > 140) {
        launchRoll(vx * 0.75, Math.min(-340, vy * 0.85));
      } else {
        // Toque simples também rola o dado com impulso agradável
        launchRoll((Math.random() - 0.5) * 320, -680);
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
