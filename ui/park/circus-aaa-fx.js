// Living sky: rotating clouds and sunlit motes
// + 3rd-reel anticipation (gold Gemini ✦ for prizes, crimson red ✕ for villains)
// + real 3D coin bursts (sym-coin.webp) & readable pill win popup (100% visual, zero math/wallet changes).
export function installCircusAaaFx(fc, stage) {
  if (!fc || !stage || fc._aaaFxInstalled) return;
  fc._aaaFxInstalled = true;

  const motion = window.matchMedia?.('(prefers-reduced-motion: reduce)');
  const REDUCED = () => motion?.matches;
  const W = 453;
  const H = 960;
  const SKY_H = 260;
  const ANTIC_LINES = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 4, 8], [6, 4, 2]];

  const loadImg = src => {
    const im = new Image();
    im.decoding = 'async';
    im.src = src;
    return im;
  };
  const imgCoin = loadImg('/assets/symbols/sym-coin.webp');
  const imgCloud = loadImg('/assets/circus/cloud-win/central.webp');
  const imgCloudLeft = loadImg('/assets/circus/cloud-win/left-center.webp');

  // 0. Stage-locked AAA daylight sky backdrop (z-index: -3, behind clouds & park horizon).
  const skyBg = document.createElement('div');
  skyBg.className = 'park-aaa-sky-backdrop';
  skyBg.setAttribute('aria-hidden', 'true');
  stage.prepend(skyBg);

  // 1. Living sky canvas IN THE SKY (z-index: -2: rotating clouds behind trees/tents).
  const sky = document.createElement('canvas');
  sky.className = 'park-aaa-ambient-canvas';
  sky.setAttribute('aria-hidden', 'true');
  sky.width = W;
  sky.height = SKY_H;
  stage.insertBefore(sky, skyBg.nextSibling);
  const sctx = sky.getContext('2d');

  // 1b. Foreground park horizon (z-index: -1: 3D trees, hills & circus tents in front of clouds, behind King Rico).
  const parkFg = document.createElement('div');
  parkFg.className = 'park-aaa-park-fg';
  parkFg.setAttribute('aria-hidden', 'true');
  stage.insertBefore(parkFg, sky.nextSibling);

  // 2. Foreground VFX canvas + floating win popup host (active only during bursts).
  const fxHost = document.createElement('div');
  fxHost.className = 'park-aaa-vfx-host';
  fxHost.setAttribute('aria-hidden', 'true');
  const vfx = document.createElement('canvas');
  vfx.className = 'park-aaa-vfx-canvas';
  vfx.width = W;
  vfx.height = H;
  fxHost.append(vfx);
  stage.append(fxHost);
  const vctx = vfx.getContext('2d');

  // Smooth concave 4-point Gemini sparkle (✦) for prize wins.
  function drawGeminiSparkle(ctx, x, y, r, color, alpha, rot = 0) {
    const rad = Math.max(1, r);
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(x, y);
    if (rot) ctx.rotate(rot);
    const aura = ctx.createRadialGradient(0, 0, 0, 0, 0, rad * 1.15);
    aura.addColorStop(0, 'rgba(255, 210, 64, 0.52)');
    aura.addColorStop(1, 'rgba(255, 180, 32, 0)');
    ctx.fillStyle = aura;
    ctx.beginPath();
    ctx.arc(0, 0, rad * 1.15, 0, Math.PI * 2);
    ctx.fill();
    const g = ctx.createLinearGradient(-rad, -rad, rad, rad);
    g.addColorStop(0, '#fff7bd');
    g.addColorStop(0.5, color);
    g.addColorStop(1, '#e68c08');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(0, -rad);
    ctx.quadraticCurveTo(0, 0, rad, 0);
    ctx.quadraticCurveTo(0, 0, 0, rad);
    ctx.quadraticCurveTo(0, 0, -rad, 0);
    ctx.quadraticCurveTo(0, 0, 0, -rad);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#ffffff';
    ctx.globalAlpha = Math.min(1, alpha * 0.92);
    const cr = rad * 0.36;
    ctx.beginPath();
    ctx.moveTo(0, -cr);
    ctx.quadraticCurveTo(0, 0, cr, 0);
    ctx.quadraticCurveTo(0, 0, 0, cr);
    ctx.quadraticCurveTo(0, 0, -cr, 0);
    ctx.quadraticCurveTo(0, 0, 0, -cr);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  // Bold danger crimson-red ✕ mark for villain anticipation on the 3rd reel.
  function drawRedX(ctx, x, y, r, alpha, rot = 0) {
    const rad = Math.max(2, r * 0.72);
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(x, y);
    if (rot) ctx.rotate(rot);
    const aura = ctx.createRadialGradient(0, 0, 0, 0, 0, rad * 1.6);
    aura.addColorStop(0, 'rgba(255, 42, 62, 0.55)');
    aura.addColorStop(1, 'rgba(220, 16, 36, 0)');
    ctx.fillStyle = aura;
    ctx.beginPath();
    ctx.arc(0, 0, rad * 1.6, 0, Math.PI * 2);
    ctx.fill();
    ctx.lineCap = 'round';
    ctx.strokeStyle = '#7a0616';
    ctx.lineWidth = Math.max(3, rad * 0.62);
    ctx.beginPath();
    ctx.moveTo(-rad, -rad); ctx.lineTo(rad, rad);
    ctx.moveTo(rad, -rad); ctx.lineTo(-rad, rad);
    ctx.stroke();
    ctx.strokeStyle = '#ff384c';
    ctx.lineWidth = Math.max(2, rad * 0.42);
    ctx.beginPath();
    ctx.moveTo(-rad, -rad); ctx.lineTo(rad, rad);
    ctx.moveTo(rad, -rad); ctx.lineTo(-rad, rad);
    ctx.stroke();
    ctx.strokeStyle = '#ffd6dc';
    ctx.lineWidth = Math.max(1, rad * 0.16);
    ctx.beginPath();
    ctx.moveTo(-rad * 0.75, -rad * 0.75); ctx.lineTo(rad * 0.75, rad * 0.75);
    ctx.moveTo(rad * 0.75, -rad * 0.75); ctx.lineTo(-rad * 0.75, rad * 0.75);
    ctx.stroke();
    ctx.restore();
  }

  // One turn advances both layers. A half-step keeps each distant cloud
  // between two foreground clouds, including across the wrap.
  const cloudStep = Math.PI * 2 / 12;
  const cloudRadius = W / cloudStep;
  let cloudAngle = -cloudStep / 4;
  const cloudLayer = front => Array.from({ length: 12 }, (_, i) => ({
    offset: (i + (front ? 0 : .5)) * cloudStep,
    height: front ? 91 - ((i % 4) - 1.5) * 10 : 53 - ((i % 3) - 1) * 14,
    w: front ? 225 + (i % 3) * 28 : 155 + (i % 3) * 24,
    alpha: front ? .88 + (i % 2) * .08 : .68 + (i % 3) * .06,
    flip: front ? i % 2 === 0 : i % 2 === 1,
    variant: i % 2,
  }));
  const backClouds = cloudLayer(false), frontClouds = cloudLayer(true);

  // Gentle sunlit floating motes in the open sky.
  const skyMotes = Array.from({ length: 8 }, (_, i) => ({
    x: 40 + ((i * 57) % 375),
    y: 52 + ((i * 23) % 120),
    r: 1.6 + (i % 3) * 0.9,
    vy: -(5 + (i % 3) * 3.5),
    vx: (i % 2 === 0 ? 1 : -1) * (3 + (i % 3) * 2),
    phase: i * 1.1,
  }));

  const cloudSprites = [null, null];
  function getCloudSprite(variant) {
    const idx = variant ? 1 : 0;
    if (cloudSprites[idx]) return cloudSprites[idx];
    const src = idx === 0 ? imgCloud : imgCloudLeft;
    if (!src.complete || !src.naturalWidth) return null;
    const c = document.createElement('canvas');
    c.width = 480;
    c.height = 248;
    c.getContext('2d').drawImage(src, 260, 0, 830, src.naturalHeight, 0, 0, 480, 248);
    cloudSprites[idx] = c;
    return c;
  }

  function drawCloudLayer(ctx, clouds) {
    for (const cl of clouds) {
      let ang = (cloudAngle + cl.offset) % (Math.PI * 2);
      if (ang > Math.PI) ang -= Math.PI * 2;
      if (ang < -Math.PI) ang += Math.PI * 2;
      // Only draw clouds currently traversing the visible top arc of the giant invisible circle.
      if (Math.abs(ang) > 0.56) continue;
      const sp = getCloudSprite(cl.variant) || getCloudSprite(0);
      if (!sp) continue;
      const x = W / 2 + cloudRadius * Math.sin(ang);
      const y = cl.height + cloudRadius * (1 - Math.cos(ang));
      const h = (cl.w * sp.height) / sp.width;
      ctx.save();
      ctx.globalAlpha = cl.alpha;
      ctx.translate(x, y);
      ctx.rotate(ang * 0.55);
      if (cl.flip) ctx.scale(-1, 1);
      ctx.drawImage(sp, -cl.w / 2, -h * 0.52, cl.w, h);
      ctx.restore();
    }
  }

  function drawSkyFrame(dt) {
    sctx.clearRect(0, 0, W, SKY_H);

    // 1. Back giant rotating cloud circle (soft distant clouds)
    cloudAngle = (cloudAngle + 27 * dt / cloudRadius) % (Math.PI * 2);
    drawCloudLayer(sctx, backClouds);

    // 2. Front giant rotating cloud circle (big foreground clouds passing continuously)
    drawCloudLayer(sctx, frontClouds);

    // 3. Subtle sunlit floating golden dust motes
    for (const m of skyMotes) {
      m.phase += dt * 1.8;
      m.y += m.vy * dt;
      m.x += (m.vx + Math.sin(m.phase) * 4) * dt;
      if (m.y < 18) { m.y = 185; m.x = 35 + Math.random() * 380; }
      if (m.x < 10) m.x = W - 10;
      if (m.x > W - 10) m.x = 10;
      const a = 0.28 + 0.34 * Math.sin(m.phase * 1.3);
      if (a <= 0.04) continue;
      sctx.save();
      sctx.globalAlpha = a;
      sctx.fillStyle = '#fffbe0';
      sctx.beginPath();
      sctx.arc(m.x, m.y, m.r, 0, Math.PI * 2);
      sctx.fill();
      sctx.restore();
    }
  }

  let skyLast = 0, skyFrame;
  function renderSky(now) {
    if (!stage.isConnected || REDUCED()) return;
    if (document.hidden || fc._paused) {
      skyLast = now;
      skyFrame = requestAnimationFrame(renderSky);
      return;
    }
    if (now - skyLast < 48) {
      skyFrame = requestAnimationFrame(renderSky);
      return;
    }
    const dt = Math.max(0, Math.min(0.08, (now - (skyLast || now)) / 1000));
    skyLast = now;
    drawSkyFrame(dt);
    skyFrame = requestAnimationFrame(renderSky);
  }
  function updateMotion() {
    cancelAnimationFrame(skyFrame);
    if (!stage.isConnected) return;
    if (!REDUCED()) {
      skyLast = 0;
      skyFrame = requestAnimationFrame(renderSky);
      return;
    }
    drawSkyFrame(0);
  }
  for (const image of [imgCloud,imgCloudLeft]) {
    image.addEventListener('load', () => { if (REDUCED() && stage.isConnected) drawSkyFrame(0); }, {once:true});
  }
  motion?.addEventListener?.('change', updateMotion);
  updateMotion();

  // Foreground burst particles + expanding shockwave rings.
  const particles = [];
  const rings = [];
  let vfxRunning = false;
  let vfxLast = 0;
  let isVillainAntic = false;

  function ensureVfxLoop() {
    if (vfxRunning || REDUCED()) return;
    vfxRunning = true;
    vfxLast = performance.now();
    requestAnimationFrame(tickVfx);
  }

  function clearForeground() {
    particles.length = 0;
    rings.length = 0;
    vctx.clearRect(0, 0, W, H);
    clearWinBalloon();
  }

  function spawnWinSpray(x, y, count, big = false) {
    if (REDUCED()) return;
    rings.push({ x, y, r: 16, maxR: big ? 175 : 108, life: 0, dur: big ? 0.65 : 0.46, color: big ? '#ffe878' : '#ffd85e' });
    for (let i = 0; i < count; i++) {
      const a = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.35;
      const sp = (big ? 145 : 105) + Math.random() * (big ? 215 : 145);
      const isCoin = i % 2 === 0;
      particles.push({
        x,
        y,
        vx: Math.cos(a) * sp,
        vy: Math.sin(a) * sp - (big ? 95 : 65),
        g: isCoin ? 420 : 280,
        size: isCoin ? ((big ? 26 : 20) + Math.random() * 8) : ((big ? 9.5 : 7) + Math.random() * 5.5),
        rot: Math.random() * Math.PI * 2,
        vrot: (Math.random() - 0.5) * (isCoin ? 7 : 2),
        spinRate: 9 + Math.random() * 6,
        life: 0,
        dur: isCoin ? (0.72 + Math.random() * 0.38) : (0.52 + Math.random() * 0.34),
        kind: isCoin ? 'coin3d' : 'gemini',
        color: i % 3 === 0 ? '#fff9d6' : (i % 3 === 1 ? '#ffd44c' : '#ffae2b'),
      });
    }
    ensureVfxLoop();
  }

  let activeWin = null;

  function formatWin(amount) {
    return '+' + Number(amount).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function clearWinBalloon() {
    if (activeWin) {
      clearTimeout(activeWin.fadeTimer);
      clearTimeout(activeWin.removeTimer);
      activeWin.el?.remove();
      activeWin = null;
    }
    fxHost.querySelectorAll('.park-aaa-win-pop').forEach(n => n.remove());
  }

  function scheduleWinFade(win) {
    if (!win) return;
    clearTimeout(win.fadeTimer);
    clearTimeout(win.removeTimer);
    const holdMs = win.big ? 1800 : 1550;
    win.fadeTimer = setTimeout(() => {
      if (activeWin !== win || !win.el?.isConnected) return;
      win.el.classList.add('is-fading');
      win.removeTimer = setTimeout(() => {
        if (activeWin === win) clearWinBalloon();
      }, 360);
    }, holdMs);
  }

  function startWinBalloon(id, amount, x, y, big) {
    if (!amount || amount <= 0) return;
    clearWinBalloon();
    const pop = document.createElement('div');
    pop.className = 'park-aaa-win-pop' + (big ? ' is-big' : '');
    pop.textContent = formatWin(amount);
    pop.style.left = Math.max(92, Math.min(W - 92, x)) + 'px';
    pop.style.top = Math.max(225, Math.min(555, y)) + 'px';
    fxHost.append(pop);
    requestAnimationFrame(() => pop.classList.add('is-shown'));
    activeWin = { id, el: pop, big, fadeTimer: 0, removeTimer: 0 };
    scheduleWinFade(activeWin);
  }

  function updateWinBalloon(amount) {
    if (!activeWin || !activeWin.el?.isConnected) return;
    activeWin.el.textContent = formatWin(amount);
    scheduleWinFade(activeWin);
  }

  function tickVfx(now) {
    const dt = Math.max(0, Math.min(0.05, (now - vfxLast) / 1000));
    vfxLast = now;

    if (fc.state?.pays || fc.state?.homeOpen || fc._parkWheelVisible || fc._tonyPlaying || fc._tuckerPlaying || fc._rayPlaying) {
      clearForeground();
      vfxRunning = false;
      return;
    }

    vctx.clearRect(0, 0, W, H);

    for (let i = rings.length - 1; i >= 0; i--) {
      const rg = rings[i];
      rg.life += dt;
      if (rg.life >= rg.dur) {
        rings.splice(i, 1);
        continue;
      }
      const p = Math.max(0, Math.min(1, rg.life / rg.dur));
      const ease = 1 - Math.pow(1 - p, 3);
      const rad = Math.max(0.5, rg.r + (rg.maxR - rg.r) * ease);
      vctx.save();
      vctx.globalAlpha = (1 - p) * 0.82;
      vctx.strokeStyle = rg.color;
      vctx.lineWidth = Math.max(1.5, (rg.width || 6.5) * (1 - p));
      vctx.beginPath();
      vctx.arc(rg.x, rg.y, rad, 0, Math.PI * 2);
      vctx.stroke();
      vctx.restore();
    }

    for (let i = particles.length - 1; i >= 0; i--) {
      const pt = particles[i];
      pt.life += dt;
      if (pt.life >= pt.dur) {
        particles.splice(i, 1);
        continue;
      }
      pt.vy += pt.g * dt;
      pt.x += pt.vx * dt;
      pt.y += pt.vy * dt;
      pt.rot += pt.vrot * dt;
      const p = Math.max(0, Math.min(1, pt.life / pt.dur));
      const alpha = p < 0.14 ? p / 0.14 : 1 - (p - 0.14) / 0.86;
      if (pt.kind === 'coin3d') {
        vctx.save();
        vctx.globalAlpha = alpha;
        vctx.translate(pt.x, pt.y);
        vctx.rotate(pt.rot * 0.35);
        const sx = Math.max(0.22, Math.abs(Math.cos(pt.life * (pt.spinRate || 10))));
        vctx.scale(sx, 1);
        const s = Math.max(8, pt.size);
        if (imgCoin.complete && imgCoin.naturalWidth) {
          vctx.drawImage(imgCoin, -s / 2, -s / 2, s, s);
        } else {
          const rad = s * 0.45;
          vctx.fillStyle = '#ffd24c';
          vctx.beginPath();
          vctx.arc(0, 0, rad, 0, Math.PI * 2);
          vctx.fill();
        }
        vctx.restore();
      } else {
        drawGeminiSparkle(vctx, pt.x, pt.y, pt.size * (1 - p * 0.26), pt.color, alpha, pt.rot);
      }
    }

    if (particles.length > 0 || rings.length > 0) {
      requestAnimationFrame(tickVfx);
    } else {
      vfxRunning = false;
    }
  }

  function cellCenter(cellIndex) {
    const col = cellIndex % 3;
    const row = Math.floor(cellIndex / 3);
    return { x: 78 + col * 148, y: 260 + row * 134 };
  }

  // The actual right reel owns the canvas, so the camera also moves the sparks.
  let cueFrame=0;
  function paintCue(now) {
    cueFrame=0;
    if (!fc.state.antic) return;
    const canvas=stage.querySelector('.park-antic-fx canvas');
    if (!canvas) { cueFrame=requestAnimationFrame(paintCue); return; }
    const ctx=canvas.getContext('2d');
    const still=REDUCED();
    ctx.setTransform(2,0,0,2,0,0);
    ctx.clearRect(0,0,126,384);
    for (let i=0;i<10;i++) {
      const t=still ? .45 : (now/720+i*.382)%1;
      const x=(i%2?108:18)+2*Math.sin(i*5+t*2);
      const y=40+i*33+(.5-t)*46;
      const r=10+(i*3%5);
      const alpha=still ? .86 : Math.min(1,t*5,(1-t)*3);
      if (isVillainAntic) drawRedX(ctx,x,y,r,alpha,(t-.5)*.45);
      else drawGeminiSparkle(ctx,x,y,r,i%3?'#ffaa18':'#ffe066',alpha,(t-.5)*.75);
    }
    if (!still) cueFrame=requestAnimationFrame(paintCue);
  }

  let prevWinKey = '';
  const origRenderVals = fc.renderVals.bind(fc);
  fc.renderVals = (...args) => {
    const vals = origRenderVals(...args);
    const s = fc.state || {};
    const anticNow = !!s.antic;
    if (anticNow) {
      const vAntic = ANTIC_LINES.some(([a,b]) => s.grid[a] >= 12 && s.grid[a] <= 14 && s.grid[a] === s.grid[b]);
      if (vAntic !== isVillainAntic) {
        isVillainAntic = vAntic;
        stage.classList.toggle('is-villain-antic', isVillainAntic);
      }
      if (!cueFrame) cueFrame=requestAnimationFrame(paintCue);
    } else if (isVillainAntic) {
      isVillainAntic = false;
      stage.classList.remove('is-villain-antic');
    }

    if (s.spinning) {
      if (prevWinKey || activeWin) clearWinBalloon();
      prevWinKey = '';
    } else if (s.displayWin > 0 && !fc._parkWheelVisible && (s.winCells?.length > 0)) {
      const total = Number(s.winAmount || s.displayWin);
      const winId = `${total}:${(s.winCells || []).join(',')}`;
      if (winId !== prevWinKey) {
        prevWinKey = winId;
        const cells = s.winCells || [4];
        let sx = 0;
        let sy = 0;
        for (const c of cells) {
          const pt = cellCenter(c);
          sx += pt.x;
          sy += pt.y;
        }
        const cx = sx / cells.length;
        const cy = sy / cells.length;
        const bet = Number(fc.bet?.() || 10);
        const big = total >= bet * 3;
        startWinBalloon(winId, s.displayWin, cx, cy - 16, big);
        spawnWinSpray(cx, cy, big ? 32 : 18, big);
        if (big) {
          for (const c of cells.slice(0, 3)) {
            const pt = cellCenter(c);
            spawnWinSpray(pt.x, pt.y, 8, false);
          }
        }
      } else if (activeWin && activeWin.id === winId) {
        updateWinBalloon(s.displayWin);
      }
    }
    return vals;
  };
}
