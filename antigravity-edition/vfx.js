/**
 * Coral Crown — Motor de VFX Canvas 2D
 * Bolhas ambiente, chuva de moedas, explosão de escudo, cortes do Krag,
 * raios elétricos do Vex, ondas do Jawz e fogos de Big/Super Win.
 */

export class VfxLayer {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.particles = [];
    this.ambientBubbles = [];
    this.slashes = [];
    this.bolts = [];
    this.rings = [];
    this.running = true;
    this.resize();
    this._initBubbles();
    window.addEventListener('resize', () => this.resize());
    this._last = performance.now();
    this._loop(this._last);
  }

  resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = this.canvas.clientWidth || window.innerWidth;
    const h = this.canvas.clientHeight || window.innerHeight;
    this.w = w;
    this.h = h;
    this.canvas.width = Math.floor(w * dpr);
    this.canvas.height = Math.floor(h * dpr);
    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  _initBubbles() {
    this.ambientBubbles = Array.from({ length: 18 }, () => ({
      x: Math.random() * (this.w || 420),
      y: Math.random() * (this.h || 840),
      r: 2.5 + Math.random() * 6.5,
      vy: 14 + Math.random() * 26,
      phase: Math.random() * Math.PI * 2,
      alpha: 0.14 + Math.random() * 0.25,
    }));
  }

  spawnCoinBurst(x, y, count = 24, targetX = null, targetY = null) {
    for (let i = 0; i < count; i++) {
      const ang = -Math.PI / 2 + (Math.random() - 0.5) * 1.9;
      const spd = 160 + Math.random() * 340;
      this.particles.push({
        kind: 'coin',
        x, y,
        vx: Math.cos(ang) * spd,
        vy: Math.sin(ang) * spd - 60,
        g: 560,
        r: 7 + Math.random() * 5,
        rot: Math.random() * Math.PI * 2,
        vrot: (Math.random() - 0.5) * 14,
        life: 0.9 + Math.random() * 0.55,
        maxLife: 1.45,
        tx: targetX,
        ty: targetY,
        homingDelay: targetX !== null ? 0.22 + Math.random() * 0.22 : 99,
        age: 0,
      });
    }
  }

  spawnSparkles(x, y, color = '#ffe066', count = 20) {
    for (let i = 0; i < count; i++) {
      const ang = Math.random() * Math.PI * 2;
      const spd = 70 + Math.random() * 240;
      this.particles.push({
        kind: 'spark',
        x, y,
        vx: Math.cos(ang) * spd,
        vy: Math.sin(ang) * spd,
        g: 140,
        r: 3 + Math.random() * 4.5,
        color,
        life: 0.55 + Math.random() * 0.4,
        maxLife: 0.95,
        age: 0,
      });
    }
  }

  spawnShieldWave(x, y) {
    this.rings.push({ x, y, r: 18, maxR: 230, color: '#46f0d2', life: 0.55, maxLife: 0.55 });
    this.rings.push({ x, y, r: 10, maxR: 170, color: '#ffffff', life: 0.42, maxLife: 0.42 });
    this.spawnSparkles(x, y, '#7affea', 32);
  }

  spawnKragSlash() {
    const cx = this.w * 0.5;
    const cy = this.h * 0.48;
    [-0.45, 0, 0.45].forEach((off, i) => {
      this.slashes.push({
        x1: cx - 150 + off * 90,
        y1: cy - 110 + i * 28,
        x2: cx + 150 + off * 90,
        y2: cy + 90 + i * 28,
        life: 0.48,
        maxLife: 0.48,
        color: '#ff4238',
      });
    });
    this.spawnSparkles(cx, cy, '#ff6b4a', 26);
  }

  spawnVexLightning(x, y) {
    for (let k = 0; k < 4; k++) {
      const pts = [];
      let px = x + (Math.random() - 0.5) * 40;
      let py = 0;
      const steps = 8;
      for (let i = 0; i <= steps; i++) {
        pts.push({
          x: px + (x - px) * (i / steps) + (i > 0 && i < steps ? (Math.random() - 0.5) * 38 : 0),
          y: py + (y - py) * (i / steps),
        });
      }
      this.bolts.push({ pts, life: 0.36 + k * 0.05, maxLife: 0.48, color: '#3dff9e' });
    }
    this.rings.push({ x, y, r: 12, maxR: 130, color: '#3dff9e', life: 0.42, maxLife: 0.42 });
    this.spawnSparkles(x, y, '#8cffc7', 24);
  }

  spawnJawzSplash(x, y) {
    this.rings.push({ x, y, r: 12, maxR: 160, color: '#2ea6ff', life: 0.46, maxLife: 0.46 });
    this.spawnSparkles(x, y, '#7ad0ff', 28);
  }

  spawnSuperFountain() {
    for (let i = 0; i < 4; i++) {
      setTimeout(() => {
        this.spawnCoinBurst(this.w * (0.2 + i * 0.2), this.h * 0.72, 18);
        this.spawnSparkles(this.w * (0.2 + i * 0.2), this.h * 0.35, i % 2 ? '#ffe066' : '#46f0d2', 18);
      }, i * 160);
    }
  }

  _loop(now) {
    if (!this.running) return;
    const dt = Math.min(0.05, (now - this._last) / 1000);
    this._last = now;
    this._update(dt);
    this._draw();
    requestAnimationFrame((t) => this._loop(t));
  }

  _update(dt) {
    // Ambient bubbles
    for (const b of this.ambientBubbles) {
      b.y -= b.vy * dt;
      b.phase += dt * 1.8;
      if (b.y < -20) {
        b.y = this.h + 15;
        b.x = Math.random() * this.w;
      }
    }

    // Particles
    for (let i = this.particles.length - 1; i >= 0; i--) {
      const p = this.particles[i];
      p.age += dt;
      p.life -= dt;
      if (p.life <= 0) { this.particles.splice(i, 1); continue; }
      if (p.kind === 'coin' && p.tx !== null && p.age > p.homingDelay) {
        p.x += (p.tx - p.x) * Math.min(1, dt * 8.5);
        p.y += (p.ty - p.y) * Math.min(1, dt * 8.5);
      } else {
        p.vy += p.g * dt;
        p.x += p.vx * dt;
        p.y += p.vy * dt;
      }
      if (p.rot !== undefined) p.rot += p.vrot * dt;
    }

    // Rings
    for (let i = this.rings.length - 1; i >= 0; i--) {
      const r = this.rings[i];
      r.life -= dt;
      if (r.life <= 0) { this.rings.splice(i, 1); continue; }
      const t = 1 - r.life / r.maxLife;
      r.r = 12 + (r.maxR - 12) * (1 - Math.pow(1 - t, 3));
    }

    // Slashes
    for (let i = this.slashes.length - 1; i >= 0; i--) {
      this.slashes[i].life -= dt;
      if (this.slashes[i].life <= 0) this.slashes.splice(i, 1);
    }

    // Bolts
    for (let i = this.bolts.length - 1; i >= 0; i--) {
      this.bolts[i].life -= dt;
      if (this.bolts[i].life <= 0) this.bolts.splice(i, 1);
    }
  }

  _draw() {
    const ctx = this.ctx;
    ctx.clearRect(0, 0, this.w, this.h);

    // Ambient underwater bubbles
    for (const b of this.ambientBubbles) {
      const bx = b.x + Math.sin(b.phase) * 7;
      ctx.beginPath();
      ctx.arc(bx, b.y, b.r, 0, Math.PI * 2);
      ctx.strokeStyle = `rgba(205, 250, 255, ${b.alpha})`;
      ctx.lineWidth = 1.2;
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(bx - b.r * 0.3, b.y - b.r * 0.3, b.r * 0.25, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(255, 255, 255, ${b.alpha * 1.4})`;
      ctx.fill();
    }

    // Shockwave rings
    for (const r of this.rings) {
      const alpha = Math.max(0, r.life / r.maxLife);
      ctx.beginPath();
      ctx.arc(r.x, r.y, r.r, 0, Math.PI * 2);
      ctx.strokeStyle = r.color;
      ctx.globalAlpha = alpha * 0.85;
      ctx.lineWidth = 6 * alpha + 1.5;
      ctx.stroke();
      ctx.globalAlpha = 1;
    }

    // Slashes (Krag)
    for (const s of this.slashes) {
      const a = Math.max(0, s.life / s.maxLife);
      ctx.save();
      ctx.globalAlpha = a;
      ctx.lineCap = 'round';
      ctx.strokeStyle = '#1f0306';
      ctx.lineWidth = 16 * a + 4;
      ctx.beginPath();
      ctx.moveTo(s.x1, s.y1);
      ctx.lineTo(s.x2, s.y2);
      ctx.stroke();
      ctx.strokeStyle = s.color;
      ctx.lineWidth = 6 * a + 2;
      ctx.stroke();
      ctx.restore();
    }

    // Lightning bolts (Vex)
    for (const b of this.bolts) {
      const a = Math.max(0, b.life / b.maxLife);
      ctx.save();
      ctx.globalAlpha = a;
      ctx.strokeStyle = b.color;
      ctx.lineWidth = 5;
      ctx.shadowColor = b.color;
      ctx.shadowBlur = 14;
      ctx.beginPath();
      b.pts.forEach((pt, idx) => idx === 0 ? ctx.moveTo(pt.x, pt.y) : ctx.lineTo(pt.x, pt.y));
      ctx.stroke();
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.restore();
    }

    // Particles
    for (const p of this.particles) {
      const a = Math.min(1, p.life / 0.35);
      ctx.save();
      ctx.globalAlpha = a;
      ctx.translate(p.x, p.y);
      if (p.kind === 'coin') {
        const sx = 0.45 + Math.abs(Math.cos(p.rot)) * 0.55;
        ctx.scale(sx, 1);
        ctx.beginPath();
        ctx.arc(0, 0, p.r, 0, Math.PI * 2);
        ctx.fillStyle = '#ffbe26';
        ctx.fill();
        ctx.lineWidth = 2;
        ctx.strokeStyle = '#fff5b8';
        ctx.stroke();
      } else {
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(0, 0, p.r, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
  }
}
