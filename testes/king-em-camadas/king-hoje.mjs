// O King que está no ar hoje, para comparar: 12 desenhos inteiros trocados e inclinados.
// A função pose() é cópia fiel de KingRico.dc.html; aqui só muda onde ela desenha (canvas em vez de <img>).
export const DESENHOS = ['master', 'blink', 'wink', 'look', 'happy', 'sad', 'surprised', 'crouch2', 'cheerRise', 'cheer', 'cheerFall', 'land'];
export class KingHoje {
  constructor(imgs) { this.imgs = imgs; this._api = { tom: { forca: 1, sorri: false, ginga: 0, bis: false } }; this.t = 0; this.mt = 0; this.m = 'idle'; this.cur = 'master'; this.velho = null; this.troca = 9; this.sm = { y: 0, r: 0, sx: 1, sy: 1 }; }
  play(m) { this.m = m; this.mt = this.t; this._stop = null; }
  reelStop(column) { if (this.m === 'root') this._stop = { column, at: this.t * 1000 }; }
  pose(t, u, m) {
    let f = 'master', y = 0, r = 0, sx = 1, sy = 1;
    if (m === 'idle') {
      if (this._api?.tom.sorri) f = 'happy';
      if (this._api?.tom.ginga) { const h = Math.min(1, u / .8), w = Math.sin(u * 3.1); r = 1.7 * h * w; y = -2.8 * h * Math.abs(w); }
      // Two normal blinks, then a gentle one-eye wink.
      const p = u % 4.8, cycle = Math.floor(u / 4.8);
      if (p > 4.55 && p < (cycle % 3 === 2 ? 4.75 : 4.69)) f = cycle % 3 === 2 ? 'wink' : 'blink';
    } else if (m === 'root') {
      f = 'look';
      const lean = 1 - Math.pow(1 - Math.min(1,u/.32),3);
      const remaining = this.props?.remaining ?? 9;
      const column = this._stop ? Math.min(2,this._stop.column+1) : remaining>6 ? 0 : remaining>3 ? 1 : 2;
      const beat = this._stop ? Math.max(0,t-this._stop.at/1000) : 1;
      const nod = Math.sin(Math.min(1,beat/.19)*Math.PI);
      const breath = Math.sin(u*3.8);
      y = lean*(5+breath*1.8+nod*6);
      sx = 1+lean*(.016+.014*nod); sy = 1-lean*(.019+.019*nod);
      r = (column-1)*2.9*lean;
    } else if (m === 'happy' || m === 'wave' || m === 'tap') {
      // Compress, raise the hand, then settle into the smile.
      const pulse=(start,duration)=>Math.sin(Math.PI*Math.min(1,Math.max(0,(u-start)/duration)));
      const dip=pulse(0,.1),lift=pulse(.1,.43),land=pulse(.53,.16),after=pulse(.69,.31);
      f = u<.08 ? 'happy' : u<.19 ? 'cheerRise' : u<.40 ? 'cheer' : u<.54 ? 'cheerFall' : 'happy';
      y=6*dip-19*lift+5*land-5*after;
      r=-3.1*lift+1.4*land-.8*after;
      sx=1+.038*(dip+land)-.024*lift; sy=1-.04*(dip+land)+.032*lift;
    } else if (m === 'espera') {
      // Expectativa: inclina para a slot, acompanha de um lado ao outro e volta.
      if (u >= 1.5) return this.pose(t, u - 1.5, 'idle');
      const h = Math.sin(u / 1.5 * Math.PI);
      f = u < 1.34 ? 'look' : 'master'; y = 6 * h; r = 2.4 * h * Math.sin(u * 3.6); sx = 1 + .014 * h; sy = 1 - .016 * h;
    } else if (m === 'torce') {
      // Torcida: olha para a slot, dá dois pulinhos de punho erguido e pisca.
      if (u >= 2.1) return this.pose(t, u - 2.1, 'idle');
      if (u < .5) { const h = Math.sin(u / .5 * Math.PI / 2); f = 'look'; y = 6 * h; sy = 1 - .02 * h; sx = 1 + .016 * h; }
      else if (u < 1.5) { const p = (u - .5) % .5 / .5, arc = Math.sin(Math.min(1, p / .72) * Math.PI); f = p < .8 ? 'cheerRise' : 'happy'; y = 3 - 17 * arc; r = (u < 1 ? -1.6 : 1.6) * arc; sx = 1 - .016 * arc; sy = 1 + .02 * arc; }
      else f = u < 1.86 ? 'wink' : 'happy';
    } else if (m === 'pisca') {
      // Devolveu parte: acena de leve e pisca, sem pular.
      if (u >= 1.1) return this.pose(t, u - 1.1, 'idle');
      const h = Math.sin(Math.min(1, u / .5) * Math.PI);
      f = u > .16 && u < .62 ? 'wink' : 'master'; y = 4 * h; r = 1.2 * h; sy = 1 - .014 * h; sx = 1 + .012 * h;
    } else if (m === 'assente') {
      // Devolveu parte, depois de prêmio: aprova duas vezes com a cabeça, sem o sorriso aberto da vitória.
      if (u >= 1.15) return this.pose(t, u - 1.15, 'idle');
      const h = u < .9 ? Math.abs(Math.sin(u / .45 * Math.PI)) : 0;
      f = u > .38 && u < .52 ? 'blink' : 'master'; y = 6 * h; sy = 1 - .016 * h; sx = 1 + .013 * h;
    } else if (m === 'olha') {
      // Olha para a slot, demora um pouco e pisca.
      if (u >= 1.4) return this.pose(t, u - 1.4, 'idle');
      const h = Math.sin(Math.min(1, u / .95) * Math.PI);
      f = u < .95 ? 'look' : u < 1.32 ? 'wink' : 'master'; y = 5 * h; r = -2.2 * h; sy = 1 - .014 * h; sx = 1 + .012 * h;
    } else if (m === 'ombro') {
      // Primeiro giro sem prêmio: dá de ombros, fecha os olhos um instante e volta.
      if (u >= .95) return this.pose(t, u - .95, 'idle');
      const h = Math.sin(Math.min(1, u / .7) * Math.PI);
      f = u > .20 && u < .46 ? 'blink' : 'master'; y = -7 * h; r = 1.6 * h; sy = 1 + .018 * h; sx = 1 - .012 * h;
    } else if (m === 'nega') {
      // Primeiro giro sem prêmio: balança a cabeça de um lado ao outro e termina com uma piscada.
      if (u >= 1.2) return this.pose(t, u - 1.2, 'idle');
      const h = Math.sin(Math.min(1, u / .8) * Math.PI);
      f = u < .72 ? 'sad' : u < 1.08 ? 'wink' : 'master'; y = 4 * h; r = 2.6 * h * Math.sin(u / .8 * Math.PI * 4); sy = 1 - .01 * h;
    } else if (m === 'anima') {
      // Sem prêmio: olha para a slot e dá um pulinho de punho erguido, para o próximo.
      if (u >= 1.35) return this.pose(t, u - 1.35, 'idle');
      if (u < .42) { const h = Math.sin(u / .42 * Math.PI / 2); f = 'look'; y = 5 * h; sy = 1 - .018 * h; sx = 1 + .014 * h; }
      else if (u < .92) { const p = (u - .42) / .5, arc = Math.sin(Math.min(1, p / .74) * Math.PI); f = p < .8 ? 'cheerRise' : 'happy'; y = 3 - 14 * arc; r = 1.4 * arc; sx = 1 - .014 * arc; sy = 1 + .018 * arc; }
      else f = u < 1.22 ? 'wink' : 'master';
    } else if (m === 'sad') {
      if (u >= .56) return this.pose(t, u - .56, 'idle');
      f = 'sad'; const h = Math.sin(u / .56 * Math.PI);
      y = 4.5 * h; sx = 1 + .026 * h; sy = 1 - .032 * h; r = 1.2 * h;
    } else if (m === 'surprise') {
      f = 'surprised';
      const h = Math.sin(Math.min(1, u / .30) * Math.PI);
      r = -2.2 * Math.max(0, 1 - u / .32); y = -8 * h; sx = 1 - .035 * h; sy = 1 + .048 * h;
    } else if (m === 'cheer' || m === 'dance') {
      const p = (u % 1.25)/1.25;
      if (p < .15) { f = 'land'; const sq = Math.sin(p / .15 * Math.PI); y = 4 * sq; sx = 1 + .04 * sq; sy = 1 - .045 * sq; }
      else if (p < .64) {
        const a = (p-.15)/.49;
        f = a < .22 ? 'cheerRise' : a < .7 ? 'cheer' : 'cheerFall';
        const arc = Math.sin(a * Math.PI);
        y = -65 * arc; sx = 1 - .03 * arc; sy = 1 + .04 * arc;
      } else {
        f = p < .78 ? 'land' : 'happy';
        if (p < .78) { const sq = Math.sin((p - .64) / .14 * Math.PI); y = 4 * sq; sx = 1 + .04 * sq; sy = 1 - .045 * sq; }
      }
    }
    if (m === 'dance') r += 3.4 * Math.sin(u * 5);
    return {f,y,r,sx,sy};
  }
  avanca(dt) {
    this.t += dt; const q = this.pose(this.t, this.t - this.mt, this.m), a = 1 - Math.exp(-dt * 18), s = this.sm; q.y *= this._api.tom.forca; q.r *= this._api.tom.forca;
    this.troca += dt * 1000; if (q.f !== this.cur) { this.dur = ['blink', 'wink'].includes(q.f) || ['blink', 'wink'].includes(this.cur) ? 28 : 55; this.velho = this.cur; this.cur = q.f; this.troca = 0; }
    s.y += (q.y - s.y) * a; s.r += (q.r - s.r) * a; s.sx += (q.sx - s.sx) * a; s.sy += (q.sy - s.sy) * a;
  }
  // desenha em unidades de 640, com a respiração e a sombra que o jogo aplica
  desenha(x) {
    const s = this.sm, b = (1 - Math.cos(this.t / 3.4 * Math.PI * 2)) / 2; x.save(); x.translate(320, 0); x.scale(1 + .0087 * b, 1 + .013 * b); x.translate(-320, -8.8 * b);
    x.translate(320, 588.8 + s.y * 1.25); x.rotate(s.r * Math.PI / 180); x.scale(s.sx, s.sy); x.translate(-320, -588.8);
    x.filter = 'contrast(1.05) saturate(1.04)'; const o = this.velho && this.troca < this.dur ? 1 - this.troca / this.dur : 0; x.drawImage(this.imgs[this.cur], 0, 0, 640, 640); if (o) { x.globalAlpha = o; x.drawImage(this.imgs[this.velho], 0, 0, 640, 640); } x.restore();
  }
}
