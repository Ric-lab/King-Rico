// Living sky background (drifting clouds + occasional airplane, rocket, UFO)
// + 4-point Gemini sparkle VFX on 3rd-reel anticipation & win bursts (100% visual, zero math/wallet changes).
export function installCircusAaaFx(fc, stage) {
  if (!fc || !stage || fc._aaaFxInstalled) return;
  fc._aaaFxInstalled = true;

  const REDUCED = () => window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  const W = 453;
  const H = 960;
  const SKY_H = 216;

  // 1. Living sky canvas BEHIND King Rico & cabinet (half-res 226×108 for 4x lighter compositing; strictly y: 0..216).
  const sky = document.createElement('canvas');
  sky.className = 'park-aaa-ambient-canvas';
  sky.setAttribute('aria-hidden', 'true');
  sky.width = Math.round(W / 2);
  sky.height = Math.round(SKY_H / 2);
  sky.style.height = SKY_H + 'px';
  stage.prepend(sky);
  const sctx = sky.getContext('2d');
  sctx.scale(0.5, 0.5);

  // 2. Foreground VFX canvas + floating win popup host (active only during bursts/anticipation).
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

  // Crisp smooth concave 4-point Gemini sparkle (✦) with warm golden contrast on ivory paper.
  function drawGeminiSparkle(ctx, x, y, r, color, alpha, rot = 0) {
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(x, y);
    if (rot) ctx.rotate(rot);
    // Soft golden aura behind the 4-point star
    const aura = ctx.createRadialGradient(0, 0, 0, 0, 0, r * 1.15);
    aura.addColorStop(0, 'rgba(255, 210, 64, 0.55)');
    aura.addColorStop(1, 'rgba(255, 180, 32, 0)');
    ctx.fillStyle = aura;
    ctx.beginPath();
    ctx.arc(0, 0, r * 1.15, 0, Math.PI * 2);
    ctx.fill();
    // Crisp Gemini 4-point star silhouette
    const g = ctx.createLinearGradient(-r, -r, r, r);
    g.addColorStop(0, '#fff7bd');
    g.addColorStop(0.5, color);
    g.addColorStop(1, '#e68c08');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(0, -r);
    ctx.quadraticCurveTo(0, 0, r, 0);
    ctx.quadraticCurveTo(0, 0, 0, r);
    ctx.quadraticCurveTo(0, 0, -r, 0);
    ctx.quadraticCurveTo(0, 0, 0, -r);
    ctx.closePath();
    ctx.fill();
    // Bright specular center glint
    ctx.fillStyle = '#ffffff';
    ctx.globalAlpha = Math.min(1, alpha * 0.92);
    const cr = r * 0.36;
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

  // Soft fluffy painted-style cumulus clouds drifting gently in parallax across the sky.
  const clouds = [
    { x: 45, y: 56, scale: 0.62, speed: 6.5, alpha: 0.52 },
    { x: 310, y: 42, scale: 0.54, speed: 5.2, alpha: 0.46 },
    { x: 180, y: 122, scale: 0.78, speed: 9.0, alpha: 0.38 },
    { x: 395, y: 148, scale: 0.72, speed: 10.5, alpha: 0.46 },
  ];

  const cloudGrad = sctx.createLinearGradient(0, -24, 0, 18);
  cloudGrad.addColorStop(0, 'rgba(255, 255, 255, 0.96)');
  cloudGrad.addColorStop(0.65, 'rgba(235, 248, 255, 0.88)');
  cloudGrad.addColorStop(1, 'rgba(190, 228, 255, 0.42)');

  function drawCloud(ctx, x, y, sc, alpha) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(sc, sc);
    ctx.globalAlpha = alpha;
    ctx.fillStyle = cloudGrad;
    ctx.beginPath();
    ctx.arc(-28, 4, 14, 0, Math.PI * 2);
    ctx.arc(-11, -7, 21, 0, Math.PI * 2);
    ctx.arc(13, -4, 18, 0, Math.PI * 2);
    ctx.arc(31, 5, 13, 0, Math.PI * 2);
    ctx.ellipse(2, 9, 34, 10, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  // Occasional playful sky visitors: airplane, rocket, UFO (passing behind King Rico).
  const VISITOR_KINDS = ['plane', 'ufo', 'rocket'];
  let visitorIdx = 0;
  let nextVisitorIn = 3.2;
  let visitor = null;
  const puffs = [];

  function spawnVisitor() {
    const kind = VISITOR_KINDS[visitorIdx % VISITOR_KINDS.length];
    visitorIdx++;
    const dir = visitorIdx % 2 === 1 ? 1 : -1;
    if (kind === 'plane') {
      visitor = {
        kind, dir,
        x: dir > 0 ? -48 : W + 48,
        y: 58 + (visitorIdx % 3) * 20,
        vx: dir * 48,
        vy: 0,
        t: 0,
        puffAcc: 0,
      };
    } else if (kind === 'rocket') {
      visitor = {
        kind, dir,
        x: dir > 0 ? -36 : W + 36,
        y: 162,
        vx: dir * 68,
        vy: -24,
        t: 0,
        puffAcc: 0,
      };
    } else {
      visitor = {
        kind: 'ufo', dir,
        x: dir > 0 ? -48 : W + 48,
        y: 66 + (visitorIdx % 2) * 26,
        vx: dir * 40,
        vy: 0,
        t: 0,
        puffAcc: 0,
      };
    }
  }

  function drawPlane(ctx, v) {
    ctx.save();
    ctx.translate(v.x, v.y + Math.sin(v.t * 3.2) * 2.5);
    ctx.scale(v.dir * 0.72, 0.72);
    // Tail fin
    ctx.fillStyle = '#e5314b';
    ctx.beginPath();
    ctx.moveTo(-22, -2);
    ctx.lineTo(-30, -14);
    ctx.lineTo(-18, -12);
    ctx.lineTo(-14, -2);
    ctx.closePath();
    ctx.fill();
    // Fuselage
    const body = ctx.createLinearGradient(0, -10, 0, 10);
    body.addColorStop(0, '#ffdf5e');
    body.addColorStop(0.55, '#f29f1d');
    body.addColorStop(1, '#c96b08');
    ctx.fillStyle = body;
    ctx.beginPath();
    ctx.ellipse(0, 0, 24, 9.5, 0, 0, Math.PI * 2);
    ctx.fill();
    // Red racing stripe
    ctx.fillStyle = '#e5314b';
    ctx.fillRect(-16, -2, 30, 4);
    // Cockpit dome
    ctx.fillStyle = '#b8f2ff';
    ctx.beginPath();
    ctx.arc(3, -7, 6.5, Math.PI, 0);
    ctx.fill();
    // Upper wing
    ctx.fillStyle = '#ff5468';
    ctx.beginPath();
    ctx.roundRect(-8, -14, 18, 4.5, 2.5);
    ctx.fill();
    // Nose & spinning propeller
    ctx.fillStyle = '#e5314b';
    ctx.beginPath();
    ctx.arc(23, 0, 4.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.78)';
    const propH = 5 + Math.abs(Math.sin(v.t * 42)) * 9;
    ctx.fillRect(26, -propH, 2.4, propH * 2);
    ctx.restore();
  }

  function drawRocket(ctx, v) {
    ctx.save();
    ctx.translate(v.x, v.y);
    const angle = Math.atan2(v.vy, v.vx);
    ctx.rotate(angle);
    ctx.scale(0.72, 0.72);
    // Exhaust flame
    const fl = 11 + Math.sin(v.t * 36) * 4;
    ctx.fillStyle = '#ff8c24';
    ctx.beginPath();
    ctx.moveTo(-18, -5);
    ctx.lineTo(-18 - fl, 0);
    ctx.lineTo(-18, 5);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#fff3a8';
    ctx.beginPath();
    ctx.moveTo(-18, -2.6);
    ctx.lineTo(-18 - fl * 0.58, 0);
    ctx.lineTo(-18, 2.6);
    ctx.closePath();
    ctx.fill();
    // Fins
    ctx.fillStyle = '#e62e49';
    ctx.beginPath();
    ctx.moveTo(-12, -7);
    ctx.lineTo(-22, -15);
    ctx.lineTo(-17, -4);
    ctx.closePath();
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(-12, 7);
    ctx.lineTo(-22, 15);
    ctx.lineTo(-17, 4);
    ctx.closePath();
    ctx.fill();
    // Body
    const body = ctx.createLinearGradient(0, -10, 0, 10);
    body.addColorStop(0, '#ffffff');
    body.addColorStop(0.65, '#f2e8dc');
    body.addColorStop(1, '#c9bfb5');
    ctx.fillStyle = body;
    ctx.beginPath();
    ctx.moveTo(26, 0);
    ctx.quadraticCurveTo(14, -10, -16, -7);
    ctx.lineTo(-18, 0);
    ctx.lineTo(-16, 7);
    ctx.quadraticCurveTo(14, 10, 26, 0);
    ctx.closePath();
    ctx.fill();
    // Red nose cone
    ctx.fillStyle = '#e62e49';
    ctx.beginPath();
    ctx.moveTo(26, 0);
    ctx.quadraticCurveTo(18, -6.5, 10, -7.2);
    ctx.lineTo(10, 7.2);
    ctx.quadraticCurveTo(18, 6.5, 26, 0);
    ctx.closePath();
    ctx.fill();
    // Porthole window
    ctx.fillStyle = '#53d6ff';
    ctx.strokeStyle = '#ffd24c';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(-1, 0, 4.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  function drawUfo(ctx, v) {
    ctx.save();
    const hoverY = Math.sin(v.t * 4.5) * 4.5;
    const tilt = Math.sin(v.t * 2.4) * 0.08 * v.dir;
    ctx.translate(v.x, v.y + hoverY);
    ctx.rotate(tilt);
    ctx.scale(0.76, 0.76);
    // Subtle tractor glow underneath
    const beam = ctx.createRadialGradient(0, 7, 2, 0, 16, 18);
    beam.addColorStop(0, 'rgba(130, 255, 224, 0.45)');
    beam.addColorStop(1, 'rgba(130, 255, 224, 0)');
    ctx.fillStyle = beam;
    ctx.beginPath();
    ctx.arc(0, 11, 16, 0, Math.PI * 2);
    ctx.fill();
    // Glass dome
    const dome = ctx.createRadialGradient(-3, -10, 1, 0, -6, 14);
    dome.addColorStop(0, '#e3fbff');
    dome.addColorStop(0.55, '#6ce2ff');
    dome.addColorStop(1, '#2694d4');
    ctx.fillStyle = dome;
    ctx.beginPath();
    ctx.ellipse(0, -5, 13, 10, 0, Math.PI, 0);
    ctx.fill();
    // Metallic saucer body
    const hull = ctx.createLinearGradient(0, -6, 0, 8);
    hull.addColorStop(0, '#f3ecff');
    hull.addColorStop(0.45, '#b88cff');
    hull.addColorStop(1, '#5d269e');
    ctx.fillStyle = hull;
    ctx.beginPath();
    ctx.ellipse(0, 0, 25, 8.5, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#ffe27a';
    ctx.lineWidth = 1.4;
    ctx.stroke();
    // Blinking rim lights
    const lights = ['#ffea70', '#6ef7d2', '#ff70a6', '#6ef7d2', '#ffea70'];
    lights.forEach((c, idx) => {
      const lx = -16 + idx * 8;
      const blink = 0.45 + 0.55 * Math.sin(v.t * 9 + idx * 1.3);
      ctx.fillStyle = c;
      ctx.globalAlpha = blink;
      ctx.beginPath();
      ctx.arc(lx, 1, 2.3, 0, Math.PI * 2);
      ctx.fill();
    });
    ctx.restore();
  }

  let skyLast = 0;
  function renderSky(now) {
    if (!stage.isConnected) return;
    const reduced = REDUCED();
    if (!reduced && now - skyLast < 42) {
      requestAnimationFrame(renderSky);
      return;
    }
    const dt = Math.max(0, Math.min(0.08, (now - (skyLast || now)) / 1000));
    skyLast = now;

    sctx.clearRect(0, 0, W, SKY_H);

    // Passing clouds
    for (const c of clouds) {
      if (!reduced) {
        c.x += c.speed * dt;
        if (c.x > W + 70) c.x = -70;
      }
      drawCloud(sctx, c.x, c.y, c.scale, c.alpha);
    }

    if (!reduced) {
      // Soft contrail / rocket puffs
      for (let i = puffs.length - 1; i >= 0; i--) {
        const pf = puffs[i];
        pf.life += dt;
        if (pf.life >= pf.dur) {
          puffs.splice(i, 1);
          continue;
        }
        const p = Math.max(0, Math.min(1, pf.life / pf.dur));
        const rad = Math.max(0.5, pf.r + p * pf.grow);
        sctx.save();
        sctx.globalAlpha = (1 - p) * pf.alpha;
        sctx.fillStyle = pf.color;
        sctx.beginPath();
        sctx.arc(pf.x, pf.y, rad, 0, Math.PI * 2);
        sctx.fill();
        sctx.restore();
      }

      // Occasional visitor cycle
      if (!visitor) {
        nextVisitorIn -= dt;
        if (nextVisitorIn <= 0) spawnVisitor();
      } else {
        visitor.t += dt;
        visitor.x += visitor.vx * dt;
        visitor.y += visitor.vy * dt;
        visitor.puffAcc += dt;
        if (visitor.kind === 'plane' && visitor.puffAcc >= 0.14) {
          visitor.puffAcc = 0;
          puffs.push({ x: visitor.x - visitor.dir * 20, y: visitor.y + 1, r: 2.5, grow: 5.5, life: 0, dur: 1.35, color: '#ffffff', alpha: 0.45 });
        } else if (visitor.kind === 'rocket' && visitor.puffAcc >= 0.065) {
          visitor.puffAcc = 0;
          puffs.push({ x: visitor.x - visitor.dir * 14, y: visitor.y + 5, r: 3.2, grow: 7, life: 0, dur: 0.9, color: '#fff4cf', alpha: 0.55 });
        }

        if (visitor.kind === 'plane') drawPlane(sctx, visitor);
        else if (visitor.kind === 'rocket') drawRocket(sctx, visitor);
        else drawUfo(sctx, visitor);

        if (visitor.x < -75 || visitor.x > W + 75 || visitor.y < -50) {
          visitor = null;
          nextVisitorIn = 7.5 + Math.random() * 5.5;
        }
      }

      requestAnimationFrame(renderSky);
    }
  }
  requestAnimationFrame(renderSky);

  // Foreground burst particles + expanding golden rings.
  const particles = [];
  const rings = [];
  let vfxRunning = false;
  let vfxLast = 0;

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
    fxHost.querySelectorAll('.park-aaa-win-pop').forEach(n => n.remove());
  }

  function spawnBurst(x, y, count, big = false) {
    if (REDUCED()) return;
    rings.push({ x, y, r: 14, maxR: big ? 175 : 108, life: 0, dur: big ? 0.65 : 0.48, color: big ? '#ffe878' : '#ffd85e' });
    for (let i = 0; i < count; i++) {
      const a = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.35;
      const sp = (big ? 140 : 95) + Math.random() * (big ? 210 : 140);
      particles.push({
        x,
        y,
        vx: Math.cos(a) * sp,
        vy: Math.sin(a) * sp - (big ? 75 : 45),
        g: 320,
        size: (big ? 8.5 : 6.5) + Math.random() * 6,
        rot: 0,
        vrot: (Math.random() - 0.5) * 2.2,
        life: 0,
        dur: 0.58 + Math.random() * 0.42,
        kind: i % 4 === 0 ? 'coin' : 'gemini',
        color: i % 3 === 0 ? '#fff9d6' : (i % 3 === 1 ? '#ffd44c' : '#ffae2b'),
      });
    }
    ensureVfxLoop();
  }

  // 4-point Gemini sparkles rising along the 3rd reel during anticipation!
  function spawnAnticSpark() {
    if (REDUCED()) return;
    const rightColLeft = 304;
    const rightColRight = 438;
    const side = Math.random() < 0.5 ? rightColLeft : rightColRight;
    particles.push({
      x: side + (Math.random() - 0.5) * 16,
      y: 230 + Math.random() * 380,
      vx: (Math.random() - 0.5) * 24,
      vy: -(68 + Math.random() * 88),
      g: -18,
      size: 9.5 + Math.random() * 7.5,
      rot: 0,
      vrot: (Math.random() - 0.5) * 1.4,
      life: 0,
      dur: 0.48 + Math.random() * 0.3,
      kind: 'gemini',
      color: Math.random() < 0.5 ? '#ffe066' : '#ffaa18',
    });
    ensureVfxLoop();
  }

  function showWinPopup(amount, x, y, big) {
    if (!amount || amount <= 0) return;
    fxHost.querySelectorAll('.park-aaa-win-pop').forEach(n => n.remove());
    const pop = document.createElement('div');
    pop.className = 'park-aaa-win-pop' + (big ? ' is-big' : '');
    const formatted = Number(amount).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    pop.textContent = '+' + formatted;
    pop.style.left = Math.max(88, Math.min(W - 88, x)) + 'px';
    pop.style.top = Math.max(255, Math.min(585, y)) + 'px';
    fxHost.append(pop);
    setTimeout(() => pop.remove(), big ? 1450 : 1200);
  }

  let anticAccum = 0;
  function tickVfx(now) {
    const dt = Math.max(0, Math.min(0.05, (now - vfxLast) / 1000));
    vfxLast = now;

    if (fc.state?.pays || fc.state?.homeOpen || fc._parkWheelVisible || fc._parkBigWinFlight) {
      clearForeground();
      vfxRunning = false;
      return;
    }

    if (fc.state?.antic) {
      anticAccum += dt;
      while (anticAccum >= 0.048) {
        anticAccum -= 0.048;
        spawnAnticSpark();
      }
    } else {
      anticAccum = 0;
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
      vctx.globalAlpha = (1 - p) * 0.72;
      vctx.strokeStyle = rg.color;
      vctx.lineWidth = Math.max(1.5, 6 * (1 - p));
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
      const alpha = p < 0.15 ? p / 0.15 : 1 - (p - 0.15) / 0.85;
      if (pt.kind === 'coin') {
        vctx.save();
        vctx.globalAlpha = alpha;
        vctx.translate(pt.x, pt.y);
        vctx.rotate(pt.rot);
        const sx = Math.max(0.25, Math.abs(Math.cos(pt.life * 11)));
        vctx.scale(sx, 1);
        const rad = Math.max(1, pt.size * 0.82);
        const g = vctx.createRadialGradient(-rad * 0.3, -rad * 0.3, 1, 0, 0, rad);
        g.addColorStop(0, '#fff9d0');
        g.addColorStop(0.55, '#ffd040');
        g.addColorStop(1, '#b8680a');
        vctx.fillStyle = g;
        vctx.beginPath();
        vctx.arc(0, 0, rad, 0, Math.PI * 2);
        vctx.fill();
        vctx.strokeStyle = '#7a3f06';
        vctx.lineWidth = 1.2;
        vctx.stroke();
        vctx.restore();
      } else {
        drawGeminiSparkle(vctx, pt.x, pt.y, pt.size * (1 - p * 0.28), pt.color, alpha, pt.rot);
      }
    }

    if (particles.length > 0 || rings.length > 0 || fc.state?.antic) {
      requestAnimationFrame(tickVfx);
    } else {
      vfxRunning = false;
    }
  }

  function cellCenter(cellIndex) {
    const col = cellIndex % 3;
    const row = Math.floor(cellIndex / 3);
    return {
      x: 78 + col * 148,
      y: 288 + row * 134,
    };
  }

  let prevWinKey = '';
  let prevAntic = false;
  const origRenderVals = fc.renderVals.bind(fc);
  fc.renderVals = (...args) => {
    const vals = origRenderVals(...args);
    const s = fc.state || {};
    if (s.antic && !prevAntic) ensureVfxLoop();
    prevAntic = !!s.antic;

    if (s.spinning) {
      prevWinKey = '';
    } else if (s.displayWin > 0 && !s.showWin && !fc._parkBigWinFlight && !fc._parkWheelVisible && (s.winCells?.length > 0)) {
      const key = `${s.displayWin}:${(s.winCells || []).join(',')}`;
      if (key !== prevWinKey) {
        prevWinKey = key;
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
        const big = s.displayWin >= bet * 3;
        showWinPopup(s.displayWin, cx, cy - 12, big);
        spawnBurst(cx, cy, big ? 32 : 16, big);
        if (big) {
          for (const c of cells.slice(0, 3)) {
            const pt = cellCenter(c);
            spawnBurst(pt.x, pt.y, 10, false);
          }
        }
      }
    }
    return vals;
  };

  stage.addEventListener('pointerdown', e => {
    if (!e.target.closest?.('[data-spin-btn]')) return;
    if (fc.state?.spinning || fc.state?.pays || fc.state?.homeOpen) return;
    spawnBurst(226.5, 765, 10, false);
  }, { passive: true });
}
