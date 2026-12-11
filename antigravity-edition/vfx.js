/**
 * Axo Treasure — Motor de VFX AAA (Canvas 2D + Voos Físicos em Curva Bézier)
 * Bolhas ambiente, moedas 3D com reflexo especular, voos físicos de escudo/roleta,
 * explosões prismáticas, cortes do Krag, raios do Vex, splash do Jawz e screen shake.
 */

export class VfxLayer {
  constructor(canvas, stageEl) {
    this.canvas = canvas;
    this.stageEl = stageEl;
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
    this.ambientBubbles = Array.from({ length: 22 }, () => ({
      x: Math.random() * (this.w || 420),
      y: Math.random() * (this.h || 840),
      r: 2 + Math.random() * 6,
      vy: 14 + Math.random() * 26,
      phase: Math.random() * Math.PI * 2,
      alpha: 0.14 + Math.random() * 0.26,
    }));
  }

  shake(intensity = 5, duration = 260) {
    if (!this.stageEl) return;
    const t0 = performance.now();
    const step = (now) => {
      const p = (now - t0) / duration;
      if (p >= 1) {
        this.stageEl.style.transform = '';
        return;
      }
      const mag = intensity * (1 - p);
      const dx = (Math.random() - 0.5) * 2 * mag;
      const dy = (Math.random() - 0.5) * 2 * mag;
      this.stageEl.style.transform = `translate3d(${dx.toFixed(1)}px, ${dy.toFixed(1)}px, 0)`;
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  /**
   * Faz um asset 3D voar em curva Bézier suave com rastro de faíscas até o alvo!
   */
  flyAsset({ imgSrc, from, to, size = 56, arc = 85, duration = 680, trailColor = '#ffe066' }) {
    return new Promise((resolve) => {
      const el = document.createElement('img');
      el.src = imgSrc;
      el.className = 'vfx-fly-sprite';
      el.style.width = `${size}px`;
      el.style.height = `${size}px`;
      this.stageEl.appendChild(el);

      const cx = (from.x + to.x) / 2;
      const cy = Math.min(from.y, to.y) - arc;
      const t0 = performance.now();
      let lastSpark = 0;

      const step = (now) => {
        const t = Math.min(1, (now - t0) / duration);
        const ease = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
        const inv = 1 - ease;
        const x = inv * inv * from.x + 2 * inv * ease * cx + ease * ease * to.x;
        const y = inv * inv * from.y + 2 * inv * ease * cy + ease * ease * to.y;
        const scale = 0.72 + 0.45 * Math.sin(ease * Math.PI);
        const rot = -10 + 20 * ease;

        el.style.transform = `translate3d(${x - size / 2}px, ${y - size / 2}px, 0) scale(${scale}) rotate(${rot}deg)`;

        if (now - lastSpark > 36) {
          lastSpark = now;
          this.spawnSparkles(x, y, trailColor, 2);
        }

        if (t < 1) {
          requestAnimationFrame(step);
        } else {
          this.rings.push({ x: to.x, y: to.y, r: 8, maxR: 62, color: trailColor, life: 0.34, maxLife: 0.34 });
          this.spawnSparkles(to.x, to.y, trailColor, 14);
          el.remove();
          resolve();
        }
      };

      requestAnimationFrame(step);
    });
  }

  spawnCoinBurst(x, y, count = 24, targetX = null, targetY = null) {
    for (let i = 0; i < count; i++) {
      const ang = -Math.PI / 2 + (Math.random() - 0.5) * 2.0;
      const spd = 170 + Math.random() * 350;
      this.particles.push({
        kind: 'coin',
        x, y,
        vx: Math.cos(ang) * spd,
        vy: Math.sin(ang) * spd - 70,
        g: 580,
        r: 8 + Math.random() * 5,
        rot: Math.random() * Math.PI * 2,
        vrot: (Math.random() - 0.5) * 16,
        life: 0.95 + Math.random() * 0.55,
        maxLife: 1.5,
        tx: targetX,
        ty: targetY,
        homingDelay: targetX !== null ? 0.24 + Math.random() * 0.24 : 99,
        age: 0,
      });
    }
  }

  spawnSparkles(x, y, color = '#ffe066', count = 20) {
    for (let i = 0; i < count; i++) {
      const ang = Math.random() * Math.PI * 2;
      const spd = 65 + Math.random() * 230;
      this.particles.push({
        kind: 'spark',
        x, y,
        vx: Math.cos(ang) * spd,
        vy: Math.sin(ang) * spd,
        g: 130,
        r: 3 + Math.random() * 4.5,
        color,
        life: 0.5 + Math.random() * 0.4,
        maxLife: 0.9,
        age: 0,
      });
    }
  }

  spawnShieldWave(x, y) {
    this.shake(6, 260);
    this.rings.push({ x, y, r: 16, maxR: 250, color: '#46f0d2', life: 0.58, maxLife: 0.58 });
    this.rings.push({ x, y, r: 10, maxR: 185, color: '#ffffff', life: 0.44, maxLife: 0.44 });
    this.spawnSparkles(x, y, '#7affea', 36);
  }

  spawnKragSlash(offsetIndex = 0) {
    this.shake(7, 240);
    const cx = this.w * 0.5 + (offsetIndex % 2 === 0 ? -16 : 16);
    const cy = this.h * 0.48 + (offsetIndex % 3 - 1) * 18;
    [-0.45, 0, 0.45].forEach((off, i) => {
      this.slashes.push({
        x1: cx - 155 + off * 88,
        y1: cy - 115 + i * 26,
        x2: cx + 155 + off * 88,
        y2: cy + 95 + i * 26,
        life: 0.46,
        maxLife: 0.46,
        color: '#ff4238',
      });
    });
    this.spawnSparkles(cx, cy, '#ff7a52', 24);
  }

  spawnVexLightning(x, y) {
    this.shake(5, 220);
    for (let k = 0; k < 4; k++) {
      const pts = [];
      let px = x + (Math.random() - 0.5) * 44;
      const steps = 8;
      for (let i = 0; i <= steps; i++) {
        pts.push({
          x: px + (x - px) * (i / steps) + (i > 0 && i < steps ? (Math.random() - 0.5) * 42 : 0),
          y: y * (i / steps),
        });
      }
      this.bolts.push({ pts, life: 0.36 + k * 0.05, maxLife: 0.48, color: '#3dff9e' });
    }
    this.rings.push({ x, y, r: 12, maxR: 140, color: '#3dff9e', life: 0.42, maxLife: 0.42 });
    this.spawnSparkles(x, y, '#8cffc7', 26);
  }

  spawnJawzSplash(x, y) {
    this.shake(6, 220);
    this.rings.push({ x, y, r: 12, maxR: 165, color: '#2ea6ff', life: 0.46, maxLife: 0.46 });
    this.spawnSparkles(x, y, '#7ad0ff', 30);
  }

  spawnSuperFountain() {
    this.shake(6, 360);
    for (let i = 0; i < 6; i++) {
      setTimeout(() => {
        this.spawnCoinBurst(this.w * (0.15 + (i % 4) * 0.23), this.h * 0.78, 18);
        this.spawnSparkles(this.w * (0.18 + (i % 4) * 0.22), this.h * 0.32, i % 2 ? '#ffe066' : '#46f0d2', 20);
      }, i * 170);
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
    for (const b of this.ambientBubbles) {
      b.y -= b.vy * dt;
      b.phase += dt * 1.8;
      if (b.y < -20) {
        b.y = this.h + 15;
        b.x = Math.random() * this.w;
      }
    }

    for (let i = this.particles.length - 1; i >= 0; i--) {
      const p = this.particles[i];
      p.age += dt;
      p.life -= dt;
      if (p.life <= 0) { this.particles.splice(i, 1); continue; }
      if (p.kind === 'coin' && p.tx !== null && p.age > p.homingDelay) {
        p.x += (p.tx - p.x) * Math.min(1, dt * 9.0);
        p.y += (p.ty - p.y) * Math.min(1, dt * 9.0);
      } else {
        p.vy += p.g * dt;
        p.x += p.vx * dt;
        p.y += p.vy * dt;
      }
      if (p.rot !== undefined) p.rot += p.vrot * dt;
    }

    for (let i = this.rings.length - 1; i >= 0; i--) {
      const r = this.rings[i];
      r.life -= dt;
      if (r.life <= 0) { this.rings.splice(i, 1); continue; }
      const t = 1 - r.life / r.maxLife;
      r.r = 10 + (r.maxR - 10) * (1 - Math.pow(1 - t, 3));
    }

    for (let i = this.slashes.length - 1; i >= 0; i--) {
      this.slashes[i].life -= dt;
      if (this.slashes[i].life <= 0) this.slashes.splice(i, 1);
    }

    for (let i = this.bolts.length - 1; i >= 0; i--) {
      this.bolts[i].life -= dt;
      if (this.bolts[i].life <= 0) this.bolts.splice(i, 1);
    }
  }

  _draw() {
    const ctx = this.ctx;
    ctx.clearRect(0, 0, this.w, this.h);

    for (const b of this.ambientBubbles) {
      const bx = b.x + Math.sin(b.phase) * 7;
      ctx.beginPath();
      ctx.arc(bx, b.y, b.r, 0, Math.PI * 2);
      ctx.strokeStyle = `rgba(205, 250, 255, ${b.alpha})`;
      ctx.lineWidth = 1.2;
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(bx - b.r * 0.3, b.y - b.r * 0.3, b.r * 0.26, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(255, 255, 255, ${b.alpha * 1.45})`;
      ctx.fill();
    }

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

    for (const s of this.slashes) {
      const a = Math.max(0, s.life / s.maxLife);
      ctx.save();
      ctx.globalAlpha = a;
      ctx.lineCap = 'round';
      ctx.strokeStyle = '#1f0306';
      ctx.lineWidth = 18 * a + 4;
      ctx.beginPath();
      ctx.moveTo(s.x1, s.y1);
      ctx.lineTo(s.x2, s.y2);
      ctx.stroke();
      ctx.strokeStyle = s.color;
      ctx.lineWidth = 6.5 * a + 2;
      ctx.stroke();
      ctx.restore();
    }

    for (const b of this.bolts) {
      const a = Math.max(0, b.life / b.maxLife);
      ctx.save();
      ctx.globalAlpha = a;
      ctx.strokeStyle = b.color;
      ctx.lineWidth = 5;
      ctx.shadowColor = b.color;
      ctx.shadowBlur = 16;
      ctx.beginPath();
      b.pts.forEach((pt, idx) => idx === 0 ? ctx.moveTo(pt.x, pt.y) : ctx.lineTo(pt.x, pt.y));
      ctx.stroke();
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.restore();
    }

    for (const p of this.particles) {
      const a = Math.min(1, p.life / 0.35);
      ctx.save();
      ctx.globalAlpha = a;
      ctx.translate(p.x, p.y);
      if (p.kind === 'coin') {
        const sx = 0.38 + Math.abs(Math.cos(p.rot)) * 0.62;
        ctx.scale(sx, 1);
        // Borda grossa dourada 3D
        ctx.beginPath();
        ctx.arc(1.5, 1.5, p.r, 0, Math.PI * 2);
        ctx.fillStyle = '#a85500';
        ctx.fill();
        // Face dourada
        const g = ctx.createRadialGradient(-p.r * 0.3, -p.r * 0.3, 1, 0, 0, p.r);
        g.addColorStop(0, '#fff9bf');
        g.addColorStop(0.55, '#ffc426');
        g.addColorStop(1, '#c97100');
        ctx.beginPath();
        ctx.arc(0, 0, p.r, 0, Math.PI * 2);
        ctx.fillStyle = g;
        ctx.fill();
        ctx.lineWidth = 1.8;
        ctx.strokeStyle = '#fff8cc';
        ctx.stroke();
      } else {
        // Estrelinha brilhante de 4 pontas
        ctx.fillStyle = p.color;
        const r = p.r;
        ctx.beginPath();
        ctx.moveTo(0, -r * 1.4);
        ctx.quadraticCurveTo(0, 0, r * 1.4, 0);
        ctx.quadraticCurveTo(0, 0, 0, r * 1.4);
        ctx.quadraticCurveTo(0, 0, -r * 1.4, 0);
        ctx.quadraticCurveTo(0, 0, 0, -r * 1.4);
        ctx.fill();
      }
      ctx.restore();
    }
  }
}
