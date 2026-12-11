/**
 * Coral Crown — Sintetizador de SFX 100% original (Web Audio API)
 * Identidade sonora aquática, cristalina e percussiva.
 */

class SoundEngine {
  constructor() {
    this.ctx = null;
    this.muted = false;
  }

  unlock() {
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (AudioCtx) this.ctx = new AudioCtx();
    }
    if (this.ctx && this.ctx.state === 'suspended') {
      this.ctx.resume().catch(() => {});
    }
  }

  setMuted(m) {
    this.muted = !!m;
  }

  _now() {
    this.unlock();
    return this.ctx ? this.ctx.currentTime : 0;
  }

  _tone({ type = 'sine', freq = 440, endFreq = null, duration = 0.15, gain = 0.16, delay = 0, attack = 0.008 }) {
    if (this.muted) return;
    this.unlock();
    if (!this.ctx) return;
    const t0 = this.ctx.currentTime + delay;
    const osc = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, t0);
    if (endFreq !== null) {
      osc.frequency.exponentialRampToValueAtTime(Math.max(20, endFreq), t0 + duration);
    }
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(gain, t0 + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + duration);
    osc.connect(g);
    g.connect(this.ctx.destination);
    osc.start(t0);
    osc.stop(t0 + duration + 0.02);
  }

  _noise({ duration = 0.18, gain = 0.12, delay = 0, filterFreq = 900, q = 1.2, filterType = 'bandpass' }) {
    if (this.muted) return;
    this.unlock();
    if (!this.ctx) return;
    const t0 = this.ctx.currentTime + delay;
    const len = Math.max(1, Math.floor(this.ctx.sampleRate * duration));
    const buf = this.ctx.createBuffer(1, len, this.ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i++) data[i] = (Math.random() * 2 - 1);
    const src = this.ctx.createBufferSource();
    src.buffer = buf;
    const filt = this.ctx.createBiquadFilter();
    filt.type = filterType;
    filt.frequency.setValueAtTime(filterFreq, t0);
    filt.Q.setValueAtTime(q, t0);
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(gain, t0);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + duration);
    src.connect(filt);
    filt.connect(g);
    g.connect(this.ctx.destination);
    src.start(t0);
    src.stop(t0 + duration + 0.02);
  }

  click() {
    this._tone({ type: 'triangle', freq: 620, endFreq: 860, duration: 0.055, gain: 0.11 });
  }

  spinStart() {
    // Bolha ascendente + pulso grave gostoso
    this._tone({ type: 'sine', freq: 180, endFreq: 480, duration: 0.14, gain: 0.16 });
    this._tone({ type: 'triangle', freq: 340, endFreq: 720, duration: 0.11, gain: 0.09, delay: 0.04 });
    this._noise({ duration: 0.16, gain: 0.06, filterFreq: 1400, q: 2.0 });
  }

  reelStop(colIndex = 0) {
    // Baque macio subaquático + clique cristalino crescente por coluna
    const base = 135 + colIndex * 22;
    this._tone({ type: 'sine', freq: base, endFreq: 68, duration: 0.11, gain: 0.22 });
    this._tone({ type: 'triangle', freq: 520 + colIndex * 90, endFreq: 380, duration: 0.065, gain: 0.08 });
  }

  coinTick(pitch = 1) {
    this._tone({ type: 'sine', freq: 1180 * pitch, endFreq: 1620 * pitch, duration: 0.06, gain: 0.085 });
  }

  win() {
    const notes = [523.25, 659.25, 783.99, 1046.5];
    notes.forEach((f, i) => {
      this._tone({ type: 'triangle', freq: f, duration: 0.24, gain: 0.15, delay: i * 0.075 });
      this._tone({ type: 'sine', freq: f * 2, duration: 0.18, gain: 0.05, delay: i * 0.075 + 0.01 });
    });
  }

  bigWin() {
    const chord = [523.25, 659.25, 783.99, 987.77, 1046.5, 1318.5];
    chord.forEach((f, i) => {
      this._tone({ type: 'triangle', freq: f, duration: 0.38, gain: 0.16, delay: i * 0.065 });
      this._tone({ type: 'sawtooth', freq: f * 0.5, duration: 0.28, gain: 0.045, delay: i * 0.065 });
    });
    this._tone({ type: 'sine', freq: 130, endFreq: 260, duration: 0.45, gain: 0.18, delay: 0.02 });
  }

  superWin() {
    const fanfare = [523.25, 659.25, 783.99, 1046.5, 987.77, 1046.5, 1318.5, 1567.98];
    fanfare.forEach((f, i) => {
      this._tone({ type: 'triangle', freq: f, duration: 0.42, gain: 0.17, delay: i * 0.075 });
      this._tone({ type: 'sine', freq: f * 2, duration: 0.3, gain: 0.07, delay: i * 0.075 + 0.02 });
    });
    this._tone({ type: 'sawtooth', freq: 130.8, duration: 0.7, gain: 0.07, delay: 0.05 });
    this._noise({ duration: 0.35, gain: 0.07, delay: 0.3, filterFreq: 3200, filterType: 'highpass' });
  }

  shieldGain() {
    this._tone({ type: 'sine', freq: 440, endFreq: 880, duration: 0.22, gain: 0.15 });
    this._tone({ type: 'triangle', freq: 660, endFreq: 1320, duration: 0.28, gain: 0.11, delay: 0.08 });
  }

  shieldDefend() {
    // Impacto cristalino de bolha/escudo repelindo vilão
    this._tone({ type: 'sine', freq: 880, endFreq: 320, duration: 0.18, gain: 0.2 });
    this._tone({ type: 'triangle', freq: 520, endFreq: 1240, duration: 0.28, gain: 0.14, delay: 0.08 });
    this._noise({ duration: 0.14, gain: 0.09, filterFreq: 2400, q: 2.5 });
  }

  wheelCharge() {
    const notes = [440, 554.37, 659.25, 880];
    notes.forEach((f, i) => {
      this._tone({ type: 'sine', freq: f, duration: 0.2, gain: 0.13, delay: i * 0.07 });
    });
  }

  wheelTick() {
    this._tone({ type: 'triangle', freq: 920, endFreq: 420, duration: 0.032, gain: 0.12, attack: 0.002 });
  }

  villainAlert() {
    this._tone({ type: 'sawtooth', freq: 220, endFreq: 145, duration: 0.24, gain: 0.11 });
    this._tone({ type: 'sawtooth', freq: 185, endFreq: 110, duration: 0.28, gain: 0.12, delay: 0.14 });
  }

  diceBounce(intensity = 1) {
    const g = Math.min(0.22, 0.08 + intensity * 0.12);
    this._tone({ type: 'triangle', freq: 240 + Math.random() * 140, endFreq: 95, duration: 0.06, gain: g, attack: 0.002 });
    this._noise({ duration: 0.04, gain: g * 0.5, filterFreq: 1800 });
  }

  kragSlash() {
    // Zuum contínuo grave + impacto
    this._tone({ type: 'sawtooth', freq: 420, endFreq: 72, duration: 0.28, gain: 0.16 });
    this._noise({ duration: 0.22, gain: 0.14, filterFreq: 750, q: 0.9 });
  }

  vexZap() {
    // Descarga elétrica
    [0, 0.05, 0.1].forEach((d) => {
      this._tone({ type: 'square', freq: 920 + Math.random() * 520, endFreq: 310, duration: 0.055, gain: 0.09, delay: d });
    });
    this._noise({ duration: 0.18, gain: 0.11, filterFreq: 3400, filterType: 'bandpass' });
  }

  jawzChomp() {
    // Mordida grave + splash
    this._tone({ type: 'triangle', freq: 210, endFreq: 55, duration: 0.16, gain: 0.24 });
    this._noise({ duration: 0.14, gain: 0.13, filterFreq: 1100, delay: 0.03 });
  }
}

export const sfx = new SoundEngine();
