// Living stage sunlight/sparkles + tactile win burst & floating payout popup (100% visual, zero math/wallet changes).
export function installCircusAaaFx(fc, stage) {
  if (!fc || !stage || fc._aaaFxInstalled) return;
  fc._aaaFxInstalled = true;

  const REDUCED = () => window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  const W = 453;
  const H = 960;

  // 1. Ambient sunlit rays + floating golden motes BEHIND the cabinet (never paints over reels).
  const amb = document.createElement('canvas');
  amb.className = 'park-aaa-ambient-canvas';
  amb.setAttribute('aria-hidden', 'true');
  amb.width = 226;
  amb.height = 480;
  stage.prepend(amb);
  const actx = amb.getContext('2d');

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

  // Ambient motes distributed strictly in sky (y: 12..195) and sunlit lawn (y: 640..895).
  const motes = Array.from({ length: 22 }, (_, i) => {
    const inSky = i < 14;
    return {
      inSky,
      x: ((i * 47 + 19) % 210) + 8,
      y: inSky ? 14 + ((i * 29) % 86) : 330 + ((i * 31) % 125),
      r: inSky ? 1.4 + (i % 3) * 0.75 : 1.3 + (i % 3) * 0.65,
      vx: (i % 2 ? 1 : -1) * (3.5 + (i % 4) * 1.4),
      vy: inSky ? -(2.2 + (i % 3) * 1.1) : -(3.2 + (i % 3) * 1.3),
      phase: i * 0.85,
      star: i % 3 === 0,
    };
  });

  function drawStar(ctx, x, y, r, color, alpha) {
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.fillStyle = color;
    ctx.translate(x, y);
    ctx.beginPath();
    for (let i = 0; i < 8; i++) {
      const rad = i % 2 === 0 ? r : r * 0.34;
      const a = (i * Math.PI) / 4;
      if (i === 0) ctx.moveTo(Math.cos(a) * rad, Math.sin(a) * rad);
      else ctx.lineTo(Math.cos(a) * rad, Math.sin(a) * rad);
    }
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  let ambLast = 0;
  function renderAmbient(now) {
    if (!stage.isConnected) return;
    const reduced = REDUCED();
    if (!reduced && now - ambLast < 36) {
      requestAnimationFrame(renderAmbient);
      return;
    }
    const dt = Math.min(0.08, (now - (ambLast || now)) / 1000);
    ambLast = now;
    const t = now * 0.001;

    actx.clearRect(0, 0, amb.width, amb.height);

    // Subtle warm golden sunbeams radiating softly from behind King Rico's crown.
    const cx = 113;
    const cy = 44;
    const pulse = reduced ? 1 : 0.86 + 0.14 * Math.sin(t * 0.85);
    actx.save();
    actx.translate(cx, cy);
    for (let i = 0; i < 7; i++) {
      const baseAngle = -Math.PI * 0.92 + (i / 6) * Math.PI * 0.84;
      const sway = reduced ? 0 : Math.sin(t * 0.45 + i * 1.1) * 0.04;
      const a0 = baseAngle + sway - 0.055;
      const a1 = baseAngle + sway + 0.055;
      const len = 148;
      const grad = actx.createRadialGradient(0, 0, 8, 0, 0, len);
      grad.addColorStop(0, `rgba(255, 250, 212, ${(0.22 * pulse).toFixed(3)})`);
      grad.addColorStop(0.55, `rgba(255, 240, 170, ${(0.08 * pulse).toFixed(3)})`);
      grad.addColorStop(1, 'rgba(255, 240, 170, 0)');
      actx.fillStyle = grad;
      actx.beginPath();
      actx.moveTo(0, 0);
      actx.arc(0, 0, len, a0, a1);
      actx.closePath();
      actx.fill();
    }
    actx.restore();

    // Floating golden bokeh & tiny star motes in sky and lawn.
    for (const m of motes) {
      if (!reduced) {
        m.x += m.vx * dt;
        m.y += m.vy * dt;
        if (m.x < 4) m.x = 222;
        if (m.x > 222) m.x = 4;
        if (m.inSky && m.y < 8) m.y = 102;
        if (!m.inSky && m.y < 322) m.y = 456;
      }
      const tw = reduced ? 0.52 : 0.22 + 0.58 * (0.5 + 0.5 * Math.sin(t * 2.1 + m.phase));
      if (m.star) {
        drawStar(actx, m.x, m.y, m.r * 2.2, '#fff8cf', tw * 0.85);
      } else {
        actx.fillStyle = m.inSky ? `rgba(255, 250, 214, ${(tw * 0.72).toFixed(3)})` : `rgba(255, 236, 148, ${(tw * 0.65).toFixed(3)})`;
        actx.beginPath();
        actx.arc(m.x, m.y, m.r, 0, Math.PI * 2);
        actx.fill();
      }
    }

    if (!reduced) requestAnimationFrame(renderAmbient);
  }
  requestAnimationFrame(renderAmbient);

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
        size: (big ? 6.5 : 5) + Math.random() * 5.5,
        rot: Math.random() * Math.PI * 2,
        vrot: (Math.random() - 0.5) * 8,
        life: 0,
        dur: 0.58 + Math.random() * 0.42,
        kind: i % 4 === 0 ? 'coin' : 'star',
        color: i % 3 === 0 ? '#fff9d6' : (i % 3 === 1 ? '#ffd44c' : '#ffae2b'),
      });
    }
    ensureVfxLoop();
  }

  function spawnAnticSpark() {
    if (REDUCED()) return;
    const rightColLeft = 304;
    const rightColRight = 438;
    const side = Math.random() < 0.5 ? rightColLeft : rightColRight;
    particles.push({
      x: side + (Math.random() - 0.5) * 14,
      y: 230 + Math.random() * 380,
      vx: (Math.random() - 0.5) * 28,
      vy: -(65 + Math.random() * 85),
      g: -20,
      size: 4 + Math.random() * 4.5,
      rot: Math.random() * Math.PI,
      vrot: (Math.random() - 0.5) * 10,
      life: 0,
      dur: 0.42 + Math.random() * 0.25,
      kind: 'star',
      color: Math.random() < 0.5 ? '#fff7c4' : '#ffbf38',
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
    const dt = Math.min(0.05, (now - vfxLast) / 1000);
    vfxLast = now;

    if (fc.state?.pays || fc.state?.homeOpen || fc._parkWheelVisible || fc._parkBigWinFlight) {
      clearForeground();
      vfxRunning = false;
      return;
    }

    if (fc.state?.antic) {
      anticAccum += dt;
      while (anticAccum >= 0.045) {
        anticAccum -= 0.045;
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
      const p = rg.life / rg.dur;
      const ease = 1 - Math.pow(1 - p, 3);
      const rad = rg.r + (rg.maxR - rg.r) * ease;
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
      const p = pt.life / pt.dur;
      const alpha = p < 0.15 ? p / 0.15 : 1 - (p - 0.15) / 0.85;
      if (pt.kind === 'coin') {
        vctx.save();
        vctx.globalAlpha = alpha;
        vctx.translate(pt.x, pt.y);
        vctx.rotate(pt.rot);
        const sx = Math.max(0.25, Math.abs(Math.cos(pt.life * 11)));
        vctx.scale(sx, 1);
        const rad = pt.size * 0.92;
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
        drawStar(vctx, pt.x, pt.y, pt.size * (1 - p * 0.3), pt.color, alpha);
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

  // Hook renderVals cleanly (non-invasive observer) to trigger win bursts & anticipation sparks.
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
        spawnBurst(cx, cy, big ? 34 : 18, big);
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

  // Subtle golden micro-sparkle when tapping SPIN.
  stage.addEventListener('pointerdown', e => {
    if (!e.target.closest?.('[data-spin-btn]')) return;
    if (fc.state?.spinning || fc.state?.pays || fc.state?.homeOpen) return;
    spawnBurst(226.5, 765, 10, false);
  }, { passive: true });
}
