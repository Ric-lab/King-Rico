/**
 * Axo Treasure — Cena do Dado 3D REAL em Three.js (v4 Prime)
 * - Transição cinematográfica: rosto do vilão cresce até cobrir a tela → mesa 3D a ~45°
 * - Mesa com feltro texturizado vivo + emblema do vilão + aro dourado 3D contínuo chanfrado
 * - Dado 3D PBR sem nenhuma fresta, texturas 512×512 com os ícones 3D reais e face 0 SALVO!
 * - Sombra projetada real (PCFSoftShadowMap), arraste em tempo real, quiques nas paredes e pouso exato.
 */
import * as THREE from './vendor/three-mini.js';
import { VILLAIN_ASSETS, SYMBOL_ASSETS } from './symbols.js';
import { sfx } from './sfx.js';

const PIP_IMAGES = {
  coin:   SYMBOL_ASSETS.coin,
  shield: SYMBOL_ASSETS.shield,
  wheel:  SYMBOL_ASSETS.wheel,
};

// BoxGeometry material order: 0:+X (right), 1:-X (left), 2:+Y (top), 3:-Y (bottom), 4:+Z (front), 5:-Z (back)
// Com rotation.order = 'YXZ', (rx, rz) traz a face para +Y e ry alinha 100% em pé para a câmera (verificado via Three.js)
const TOP_ROTATIONS = [
  { rx: 0,            ry: -Math.PI / 2, rz: Math.PI / 2 },  // 0: +X -> +Y upright
  { rx: 0,            ry: Math.PI / 2,  rz: -Math.PI / 2 }, // 1: -X -> +Y upright
  { rx: 0,            ry: 0,            rz: 0 },            // 2: +Y -> +Y upright
  { rx: Math.PI,      ry: 0,            rz: 0 },            // 3: -Y -> +Y upright
  { rx: -Math.PI / 2, ry: 0,            rz: 0 },            // 4: +Z -> +Y upright
  { rx: Math.PI / 2,  ry: Math.PI,      rz: 0 },            // 5: -Z -> +Y upright
];

function loadImage(src) {
  return new Promise((resolve) => {
    const img = new Image();
    img.crossOrigin = 'anonymous';
    img.onload = () => resolve(img);
    img.onerror = () => resolve(null);
    img.src = src;
  });
}

function makeFeltTexture(feltHex, darkHex, villainImg) {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 768;
  const ctx = c.getContext('2d');

  const g = ctx.createRadialGradient(256, 360, 40, 256, 384, 460);
  g.addColorStop(0, feltHex);
  g.addColorStop(1, darkHex);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, c.width, c.height);

  // Fibras finas de feltro
  ctx.fillStyle = 'rgba(255,255,255,0.035)';
  for (let i = 0; i < 4200; i++) {
    ctx.fillRect(Math.random() * c.width, Math.random() * c.height, 2, 1.5);
  }
  ctx.fillStyle = 'rgba(0,0,0,0.045)';
  for (let i = 0; i < 3200; i++) {
    ctx.fillRect(Math.random() * c.width, Math.random() * c.height, 1.5, 2);
  }

  // Moldura interna decorativa sutil no feltro
  ctx.strokeStyle = 'rgba(255, 232, 150, 0.22)';
  ctx.lineWidth = 4;
  ctx.strokeRect(32, 32, c.width - 64, c.height - 64);

  // Emblema do vilão impresso no centro do feltro
  if (villainImg) {
    ctx.save();
    ctx.globalAlpha = 0.28;
    const s = 270;
    ctx.drawImage(villainImg, (c.width - s) / 2, (c.height - s) / 2 - 20, s, s);
    ctx.restore();
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeFaceTexture(face, iconImg) {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');

  // Fundo da face
  const bg = ctx.createRadialGradient(200, 180, 30, 256, 256, 360);
  if (face.isZero) {
    bg.addColorStop(0, '#ebfff8');
    bg.addColorStop(0.65, '#9effdc');
    bg.addColorStop(1, '#36d9a0');
  } else {
    bg.addColorStop(0, '#fffef8');
    bg.addColorStop(0.65, '#f7e5be');
    bg.addColorStop(1, '#dfbd7c');
  }
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, 512, 512);

  // Moldura dourada interna chanfrada
  const rim = ctx.createLinearGradient(0, 0, 512, 512);
  rim.addColorStop(0, '#fff7bd');
  rim.addColorStop(0.5, '#f5ae2b');
  rim.addColorStop(1, '#a85200');
  ctx.strokeStyle = face.isZero ? '#00b87a' : rim;
  ctx.lineWidth = 28;
  ctx.strokeRect(20, 20, 472, 472);

  ctx.strokeStyle = 'rgba(255,255,255,0.65)';
  ctx.lineWidth = 5;
  ctx.strokeRect(42, 42, 428, 428);

  if (face.isZero) {
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '900 220px "Rammetto One", "Baloo 2", system-ui, sans-serif';
    ctx.fillStyle = '#006b46';
    ctx.fillText('0', 256, 225);
    ctx.font = '900 68px "Baloo 2", system-ui, sans-serif';
    ctx.fillStyle = '#008557';
    ctx.fillText('SALVO!', 256, 376);
  } else {
    if (iconImg) {
      ctx.drawImage(iconImg, 156, 72, 200, 200);
    }
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '900 132px "Rammetto One", "Baloo 2", system-ui, sans-serif';
    ctx.lineWidth = 14;
    ctx.strokeStyle = '#fff9df';
    ctx.strokeText(face.label, 256, 368);
    ctx.fillStyle = '#291200';
    ctx.fillText(face.label, 256, 368);
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

export function openDiceScene(setup) {
  return new Promise(async (resolve) => {
    const root = document.createElement('div');
    root.className = 'dice-overlay';
    root.style.setProperty('--felt', setup.feltColor);
    root.style.setProperty('--felt-dark', setup.feltDark);

    root.innerHTML = `
      <div class="dice-zoom-intro" id="diceIntro">
        <img src="${VILLAIN_ASSETS[setup.villain]}" alt="${setup.villain}" draggable="false" />
      </div>
      <div class="dice-3d-shell" id="diceShell">
        <canvas class="dice-webgl-canvas" id="diceCanvas"></canvas>
        <div class="dice-hud-top">
          <div class="dice-title">${setup.title}</div>
        </div>
        <div class="dice-hint" id="diceHint">👆 ARRASTE OU TOQUE PARA ROLAR</div>
        <div class="dice-result-banner" id="diceBanner" hidden>
          <div class="dice-result-num" id="diceResultNum"></div>
          <button type="button" class="dice-continue-btn" id="diceContinue">CONTINUAR</button>
        </div>
      </div>
    `;

    document.body.appendChild(root);
    requestAnimationFrame(() => root.classList.add('is-open'));

    const intro = root.querySelector('#diceIntro');
    const shell = root.querySelector('#diceShell');
    const canvas = root.querySelector('#diceCanvas');
    const hint = root.querySelector('#diceHint');
    const banner = root.querySelector('#diceBanner');
    const resultNum = root.querySelector('#diceResultNum');
    const continueBtn = root.querySelector('#diceContinue');

    const [villainImg, iconImg] = await Promise.all([
      loadImage(VILLAIN_ASSETS[setup.villain]),
      loadImage(PIP_IMAGES[setup.pipIcon] || SYMBOL_ASSETS.coin),
    ]);

    // Inicializa Three.js WebGL
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
    } catch (_) {
      // Fallback imediato se WebGL indisponível
      intro.classList.add('is-gone');
      resultNum.textContent = setup.rolledFace.isZero ? '0 · ESCAPOU!' : setup.rolledFace.label;
      banner.hidden = false;
      banner.classList.add('is-visible');
      continueBtn.addEventListener('click', () => { root.remove(); resolve(setup.rolledFace); });
      return;
    }

    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.12;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(setup.feltDark);

    const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 60);
    // Câmera intermediária a ~48° mostrando topo e frente do dado
    camera.position.set(0, 9.2, 8.2);
    camera.lookAt(0, 0, 0.4);

    // Iluminação de estúdio quente
    scene.add(new THREE.HemisphereLight('#fff8e6', '#2b1a0c', 0.95));
    const dirLight = new THREE.DirectionalLight('#fff5db', 1.65);
    dirLight.position.set(4.5, 11, 5.5);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.set(1024, 1024);
    dirLight.shadow.camera.near = 2;
    dirLight.shadow.camera.far = 26;
    const d = 6.5;
    dirLight.shadow.camera.left = -d;
    dirLight.shadow.camera.right = d;
    dirLight.shadow.camera.top = d;
    dirLight.shadow.camera.bottom = -d;
    dirLight.shadow.bias = -0.001;
    scene.add(dirLight);

    const rimLight = new THREE.PointLight('#ffe28a', 1.1, 22);
    rimLight.position.set(-4.5, 5, -4);
    scene.add(rimLight);

    // Mesa de feltro vivo
    const tableW = 6.2;
    const tableH = 9.4;
    const feltTex = makeFeltTexture(setup.feltColor, setup.feltDark, villainImg);
    const feltMat = new THREE.MeshStandardMaterial({
      map: feltTex,
      roughness: 0.88,
      metalness: 0.04,
    });
    const feltMesh = new THREE.Mesh(new THREE.PlaneGeometry(tableW, tableH), feltMat);
    feltMesh.rotation.x = -Math.PI / 2;
    feltMesh.receiveShadow = true;
    scene.add(feltMesh);

    // Aro dourado contínuo chanfrado (Shape + Path furo interno + ExtrudeGeometry)
    const outerW = tableW + 0.72;
    const outerH = tableH + 0.72;
    const shape = new THREE.Shape();
    shape.moveTo(-outerW / 2, -outerH / 2);
    shape.lineTo(outerW / 2, -outerH / 2);
    shape.lineTo(outerW / 2, outerH / 2);
    shape.lineTo(-outerW / 2, outerH / 2);
    shape.closePath();

    const hole = new THREE.Path();
    hole.moveTo(-tableW / 2, -tableH / 2);
    hole.lineTo(-tableW / 2, tableH / 2);
    hole.lineTo(tableW / 2, tableH / 2);
    hole.lineTo(tableW / 2, -tableH / 2);
    hole.closePath();
    shape.holes.push(hole);

    const frameGeo = new THREE.ExtrudeGeometry(shape, {
      depth: 0.52,
      bevelEnabled: true,
      bevelThickness: 0.14,
      bevelSize: 0.12,
      bevelSegments: 3,
    });
    const frameMat = new THREE.MeshStandardMaterial({
      color: '#f5b832',
      metalness: 0.76,
      roughness: 0.26,
    });
    const frameMesh = new THREE.Mesh(frameGeo, frameMat);
    frameMesh.rotation.x = -Math.PI / 2;
    frameMesh.position.y = -0.06;
    frameMesh.castShadow = true;
    frameMesh.receiveShadow = true;
    scene.add(frameMesh);

    // Dado 3D PBR com quinas arredondadas de cassino (RoundedBoxGeometry dourado + 6 faces embutidas)
    const diceSize = 1.52;
    const diceMesh = new THREE.Group();
    diceMesh.rotation.order = 'YXZ';

    const bodyGeo = new THREE.RoundedBoxGeometry(diceSize, diceSize, diceSize, 5, 0.22);
    const bodyMat = new THREE.MeshStandardMaterial({
      color: '#f5be3b',
      metalness: 0.62,
      roughness: 0.24,
    });
    const bodyMesh = new THREE.Mesh(bodyGeo, bodyMat);
    bodyMesh.castShadow = true;
    bodyMesh.receiveShadow = true;
    diceMesh.add(bodyMesh);

    const faceTextures = setup.faces.map((f) => makeFaceTexture(f, iconImg));
    const faceGeo = new THREE.PlaneGeometry(diceSize * 0.78, diceSize * 0.78);
    const half = diceSize / 2 + 0.008;
    // Mesmo mapeamento de índices 0..5 de TOP_ROTATIONS (+X, -X, +Y, -Y, +Z, -Z)
    const faceConfigs = [
      { pos: [half, 0, 0],  rot: [0, Math.PI / 2, 0] },  // 0: +X
      { pos: [-half, 0, 0], rot: [0, -Math.PI / 2, 0] }, // 1: -X
      { pos: [0, half, 0],  rot: [-Math.PI / 2, 0, 0] }, // 2: +Y
      { pos: [0, -half, 0], rot: [Math.PI / 2, 0, 0] },  // 3: -Y
      { pos: [0, 0, half],  rot: [0, 0, 0] },            // 4: +Z
      { pos: [0, 0, -half], rot: [0, Math.PI, 0] },      // 5: -Z
    ];
    const faceMaterials = faceTextures.map((tex) => new THREE.MeshStandardMaterial({
      map: tex,
      roughness: 0.22,
      metalness: 0.08,
    }));
    faceConfigs.forEach((cfg, idx) => {
      const plane = new THREE.Mesh(faceGeo, faceMaterials[idx]);
      plane.position.set(...cfg.pos);
      plane.rotation.set(...cfg.rot);
      diceMesh.add(plane);
    });

    diceMesh.position.set(0, diceSize / 2, 2.35);
    diceMesh.rotation.set(0.32, 0.44, -0.18);
    scene.add(diceMesh);

    function resize() {
      const w = shell.clientWidth || window.innerWidth;
      const h = shell.clientHeight || window.innerHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);
    }
    resize();
    window.addEventListener('resize', resize);

    // Intro zoom-in
    setTimeout(() => {
      intro.classList.add('is-gone');
      shell.classList.add('is-ready');
    }, 500);

    let alive = true;
    let rolled = false;
    let dragging = false;
    let startX = 0, startY = 0;
    let lastX = 0, lastY = 0, lastT = 0;
    let vxScreen = 0, vyScreen = 0;
    let idlePhase = 0;

    function renderLoop() {
      if (!alive) return;
      if (!rolled && !dragging) {
        idlePhase += 0.035;
        diceMesh.position.y = diceSize / 2 + Math.sin(idlePhase) * 0.06;
        diceMesh.rotation.y = 0.44 + Math.sin(idlePhase * 0.6) * 0.08;
      }
      renderer.render(scene, camera);
      requestAnimationFrame(renderLoop);
    }
    requestAnimationFrame(renderLoop);

    function launchRoll(impX, impZ) {
      if (rolled) return;
      rolled = true;
      hint.style.opacity = '0';
      sfx.diceBounce(1);

      const targetRot = TOP_ROTATIONS[setup.rolledIndex] || TOP_ROTATIONS[2];
      const duration = 1520;
      const startTime = performance.now();

      let px = diceMesh.position.x;
      let pz = diceMesh.position.z;
      let vx = Math.max(-9.5, Math.min(9.5, impX || (Math.random() - 0.5) * 6.5));
      let vz = Math.max(-13.5, Math.min(-5.5, impZ || -9.8));

      const boundX = tableW / 2 - diceSize * 0.65;
      const boundZ = tableH / 2 - diceSize * 0.65;

      const startRx = diceMesh.rotation.x;
      const startRy = diceMesh.rotation.y;
      const startRz = diceMesh.rotation.z;

      const extraX = Math.PI * 2 * (2 + Math.floor(Math.random() * 2));
      const extraZ = Math.PI * 2 * (1 + Math.floor(Math.random() * 2));
      // Giro natural para frente (negativo em X quando vai para -Z)
      const endRx = targetRot.rx - extraX;
      const endRy = targetRot.ry || 0;
      const endRz = targetRot.rz + extraZ;

      let prevTime = startTime;
      let b1 = false, b2 = false;

      function step(now) {
        if (!alive) return;
        const elapsed = now - startTime;
        const dt = Math.min(0.04, (now - prevTime) / 1000);
        prevTime = now;
        const t = Math.min(1, elapsed / duration);

        const drag = Math.pow(0.09, dt);
        px += vx * dt;
        pz += vz * dt;
        vx *= drag;
        vz *= drag;

        if (px > boundX)  { px = boundX;  vx = -Math.abs(vx) * 0.72; sfx.diceBounce(0.75); }
        if (px < -boundX) { px = -boundX; vx =  Math.abs(vx) * 0.72; sfx.diceBounce(0.75); }
        if (pz < -boundZ) { pz = -boundZ; vz =  Math.abs(vz) * 0.75; sfx.diceBounce(0.85); }
        if (pz > boundZ)  { pz = boundZ;  vz = -Math.abs(vz) * 0.65; sfx.diceBounce(0.6); }

        // Centraliza suavemente no final para leitura limpa
        if (t > 0.62) {
          const pull = (t - 0.62) / 0.38;
          px *= (1 - pull * 0.08);
          pz += (0.2 - pz) * (pull * 0.08);
        }

        // Quiques parabólicos realistas
        let py = diceSize / 2;
        if (t < 0.52) {
          py += Math.sin((t / 0.52) * Math.PI) * 2.55;
        } else if (t < 0.79) {
          if (!b1) { b1 = true; sfx.diceBounce(0.82); }
          py += Math.sin(((t - 0.52) / 0.27) * Math.PI) * 0.82;
        } else if (t < 0.93) {
          if (!b2) { b2 = true; sfx.diceBounce(0.45); }
          py += Math.sin(((t - 0.79) / 0.14) * Math.PI) * 0.22;
        }

        const ease = 1 - Math.pow(1 - t, 3);
        diceMesh.position.set(px, py, pz);
        diceMesh.rotation.set(
          startRx + (endRx - startRx) * ease,
          startRy + (endRy - startRy) * ease,
          startRz + (endRz - startRz) * ease
        );

        if (t < 1) {
          requestAnimationFrame(step);
        } else {
          diceMesh.position.set(px, diceSize / 2, pz);
          diceMesh.rotation.set(targetRot.rx, targetRot.ry || 0, targetRot.rz);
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
          }, 280);
        }
      }

      requestAnimationFrame(step);
    }

    function onDown(e) {
      if (rolled || !shell.classList.contains('is-ready')) return;
      dragging = true;
      const pt = e.touches ? e.touches[0] : e;
      startX = lastX = pt.clientX;
      startY = lastY = pt.clientY;
      lastT = performance.now();
      vxScreen = 0; vyScreen = 0;
      diceMesh.position.y = diceSize / 2 + 0.55;
    }

    function onMove(e) {
      if (!dragging || rolled) return;
      const pt = e.touches ? e.touches[0] : e;
      const now = performance.now();
      const dt = Math.max(0.008, (now - lastT) / 1000);
      vxScreen = (pt.clientX - lastX) / dt;
      vyScreen = (pt.clientY - lastY) / dt;
      const dx = (pt.clientX - startX) / 55;
      const dz = (pt.clientY - startY) / 55;
      diceMesh.position.x = Math.max(-2.1, Math.min(2.1, dx));
      diceMesh.position.z = Math.max(-1.8, Math.min(3.4, 2.35 + dz));
      diceMesh.rotation.x = 0.32 + dz * 0.45;
      diceMesh.rotation.z = -0.18 - dx * 0.45;
      lastX = pt.clientX;
      lastY = pt.clientY;
      lastT = now;
    }

    function onUp() {
      if (!dragging || rolled) return;
      dragging = false;
      const speed = Math.hypot(vxScreen, vyScreen);
      if (speed > 130) {
        launchRoll(vxScreen / 110, Math.min(-5.5, vyScreen / 95));
      } else {
        launchRoll((Math.random() - 0.5) * 5.2, -9.8);
      }
    }

    canvas.addEventListener('pointerdown', onDown);
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);

    function finish() {
      alive = false;
      window.removeEventListener('resize', resize);
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
      sfx.click();
      root.classList.remove('is-open');
      setTimeout(() => {
        // Libera recursos WebGL
        feltTex.dispose();
        feltMat.dispose();
        frameGeo.dispose();
        frameMat.dispose();
        bodyGeo.dispose();
        bodyMat.dispose();
        faceGeo.dispose();
        faceTextures.forEach((t) => t.dispose());
        faceMaterials.forEach((m) => m.dispose());
        renderer.dispose();
        root.remove();
        resolve(setup.rolledFace);
      }, 280);
    }

    continueBtn.addEventListener('click', finish);
  });
}
