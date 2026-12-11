/**
 * Axo Treasure — Sintetizador de Áudio AAA (Web Audio API)
 * Compressor master + reverb sintético leve + camadas (sub-bass + corpo + brilho cristalino).
 */

class SoundEngine {
  constructor() {
    this.ctx = null;
    this.master = null;
    this.reverb = null;
    this.muted = false;
  }

  unlock() {
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      this.ctx = new AudioCtx();

      // Master compressor para som cheio, limpo e sem distorção
      const comp = this.ctx.createDynamicsCompressor();
      comp.threshold.value = -14;
      comp.knee.value = 18;
      comp.ratio.value = 6;
      comp.attack.value = 0.004;
      comp.release.value = 0.14;

      const outGain = this.ctx.createGain();
      outGain.gain.value = 0.9;
      comp.connect(outGain);
      outGain.connect(this.ctx.destination);
      this.master = comp;

      // Reverb sintético curto (sala subaquática cristalina 0.42s)
      const conv = this.ctx.createConvolver();
      const len = Math.floor(this.ctx.sampleRate * 0.42);
      const ir = this.ctx.createBuffer(2, len, this.ctx.sampleRate);
      for (let ch = 0; ch < 2; ch++) {
        const d = ir.getChannelData(ch);
        for (let i = 0; i < len; i++) {
          d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 2.8) * 0.35;
        }
      }
      conv.buffer = ir;
      const revGain = this.ctx.createGain();
      revGain.gain.value = 0.24;
      conv.connect(revGain);
      revGain.connect(this.master);
      this.reverb = conv;
    }
    if (this.ctx && this.ctx.state === 'suspended') {
      this.ctx.resume().catch(() => {});
    }
  }

  setMuted(m) {
    this.muted = !!m;
    if (this.ambGain && this.ctx) {
      this.ambGain.gain.setTargetAtTime(this.muted ? 0.0001 : 0.028, this.ctx.currentTime, 0.25);
    }
  }

  haptic(pattern = 12) {
    try {
      if (!this.muted && typeof navigator !== 'undefined' && navigator.vibrate) {
        navigator.vibrate(pattern);
      }
    } catch (_) {}
  }

  startAmbience() {
    if (this.ambStarted) return;
    this.unlock();
    if (!this.ctx || !this.master) return;
    this.ambStarted = true;

    const g = this.ctx.createGain();
    g.gain.value = this.muted ? 0.0001 : 0.028;
    const lp = this.ctx.createBiquadFilter();
    lp.type = 'lowpass';
    lp.frequency.value = 420;
    lp.connect(g);
    g.connect(this.reverb || this.master);
    this.ambGain = g;

    // Acorde aquático quente em Dó maior 9 (C3, G3, D4, E4) com LFO lentíssimo
    const freqs = [130.81, 196.0, 293.66, 329.63];
    freqs.forEach((f, idx) => {
      const osc = this.ctx.createOscillator();
      osc.type = idx === 0 ? 'sine' : 'triangle';
      osc.frequency.value = f;
      const og = this.ctx.createGain();
      og.gain.value = idx === 0 ? 0.45 : 0.18;
      osc.connect(og);
      og.connect(lp);
      osc.start();
    });

    // LFO modulando suavemente o filtro (sensação de maré subaquática)
    const lfo = this.ctx.createOscillator();
    const lfoGain = this.ctx.createGain();
    lfo.frequency.value = 0.14;
    lfoGain.gain.value = 180;
    lfo.connect(lfoGain);
    lfoGain.connect(lp.frequency);
    lfo.start();
  }

  _tone({ type = 'sine', freq = 440, endFreq = null, duration = 0.16, gain = 0.18, delay = 0, attack = 0.006, wet = true }) {
    if (this.muted) return;
    this.unlock();
    if (!this.ctx || !this.master) return;
    const t0 = this.ctx.currentTime + delay;
    const osc = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, t0);
    if (endFreq !== null) {
      osc.frequency.exponentialRampToValueAtTime(Math.max(24, endFreq), t0 + duration);
    }
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(gain, t0 + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + duration);
    osc.connect(g);
    g.connect(this.master);
    if (wet && this.reverb) g.connect(this.reverb);
    osc.start(t0);
    osc.stop(t0 + duration + 0.03);
  }

  _noise({ duration = 0.18, gain = 0.12, delay = 0, filterFreq = 900, endFreq = null, q = 1.2, filterType = 'bandpass' }) {
    if (this.muted) return;
    this.unlock();
    if (!this.ctx || !this.master) return;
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
    if (endFreq !== null) {
      filt.frequency.exponentialRampToValueAtTime(Math.max(40, endFreq), t0 + duration);
    }
    filt.Q.setValueAtTime(q, t0);
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(gain, t0);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + duration);
    src.connect(filt);
    filt.connect(g);
    g.connect(this.master);
    src.start(t0);
    src.stop(t0 + duration + 0.03);
  }

  click() {
    this._tone({ type: 'triangle', freq: 580, endFreq: 880, duration: 0.055, gain: 0.13, wet: false });
    this._tone({ type: 'sine', freq: 180, endFreq: 95, duration: 0.045, gain: 0.12, wet: false });
  }

  spinStart() {
    // Sub-thump tátil + varredura aquática brilhante
    this._tone({ type: 'sine', freq: 140, endFreq: 56, duration: 0.13, gain: 0.28, wet: false });
    this._tone({ type: 'triangle', freq: 260, endFreq: 640, duration: 0.16, gain: 0.13 });
    this._noise({ duration: 0.2, gain: 0.09, filterFreq: 700, endFreq: 2400, q: 1.6 });
  }

  reelStop(colIndex = 0) {
    // Peso físico de tambor parando + brilho cristalino subindo a cada coluna
    const sub = 118 + colIndex * 14;
    this._tone({ type: 'sine', freq: sub, endFreq: 46, duration: 0.13, gain: 0.32, wet: false });
    this._tone({ type: 'triangle', freq: 440 + colIndex * 110, endFreq: 320 + colIndex * 70, duration: 0.075, gain: 0.11, wet: false });
    this._noise({ duration: 0.045, gain: 0.07, filterFreq: 1600, q: 1.4 });
  }

  anticipationRiser(isVillain = false) {
    // Riser de suspense no 3º rolo
    if (isVillain) {
      this._tone({ type: 'sawtooth', freq: 150, endFreq: 310, duration: 0.85, gain: 0.09 });
      this._tone({ type: 'triangle', freq: 220, endFreq: 440, duration: 0.85, gain: 0.08, delay: 0.05 });
    } else {
      const notes = [523.25, 659.25, 783.99, 987.77, 1174.66];
      notes.forEach((f, i) => {
        this._tone({ type: 'sine', freq: f, duration: 0.18, gain: 0.09, delay: i * 0.14 });
      });
    }
  }

  coinTick(pitch = 1) {
    this._tone({ type: 'sine', freq: 1240 * pitch, endFreq: 1760 * pitch, duration: 0.07, gain: 0.11 });
    this._tone({ type: 'triangle', freq: 2480 * pitch, duration: 0.045, gain: 0.045 });
  }

  counterImpact() {
    // Bell + pluck no contato da ficha/escudo com o contador
    this._tone({ type: 'sine', freq: 1760, duration: 0.36, gain: 0.14 });
    this._tone({ type: 'triangle', freq: 880, endFreq: 440, duration: 0.16, gain: 0.16, wet: false });
  }

  win() {
    const notes = [523.25, 659.25, 783.99, 1046.5];
    notes.forEach((f, i) => {
      this._tone({ type: 'triangle', freq: f, duration: 0.28, gain: 0.17, delay: i * 0.07 });
      this._tone({ type: 'sine', freq: f * 2, duration: 0.22, gain: 0.07, delay: i * 0.07 + 0.01 });
    });
    this._tone({ type: 'sine', freq: 130.8, duration: 0.32, gain: 0.2, wet: false });
  }

  bigWin() {
    const chord = [523.25, 659.25, 783.99, 987.77, 1046.5, 1318.5, 1567.98];
    chord.forEach((f, i) => {
      this._tone({ type: 'triangle', freq: f, duration: 0.45, gain: 0.17, delay: i * 0.065 });
      this._tone({ type: 'sawtooth', freq: f * 0.5, duration: 0.34, gain: 0.055, delay: i * 0.065 });
    });
    this._tone({ type: 'sine', freq: 110, endFreq: 220, duration: 0.5, gain: 0.25, wet: false });
  }

  superWin() {
    const fanfare = [523.25, 659.25, 783.99, 1046.5, 987.77, 1046.5, 1318.5, 1567.98, 2093.0];
    fanfare.forEach((f, i) => {
      this._tone({ type: 'triangle', freq: f, duration: 0.48, gain: 0.18, delay: i * 0.072 });
      this._tone({ type: 'sine', freq: f * 2, duration: 0.35, gain: 0.08, delay: i * 0.072 + 0.015 });
    });
    this._tone({ type: 'sawtooth', freq: 130.8, duration: 0.85, gain: 0.08, delay: 0.04 });
    this._tone({ type: 'sine', freq: 65.4, duration: 0.9, gain: 0.28, wet: false });
    this._noise({ duration: 0.45, gain: 0.08, delay: 0.28, filterFreq: 3200, filterType: 'highpass' });
  }

  shieldGain() {
    this._tone({ type: 'sine', freq: 523.25, endFreq: 1046.5, duration: 0.24, gain: 0.16 });
    this._tone({ type: 'triangle', freq: 783.99, endFreq: 1567.98, duration: 0.32, gain: 0.12, delay: 0.07 });
  }

  defenseLaunch() {
    this._tone({ type: 'triangle', freq: 220, endFreq: 520, duration: 0.28, gain: 0.15 });
  }

  shieldDefend() {
    // Impacto cristalino de escudo quebrando a trinca
    this._tone({ type: 'sine', freq: 120, endFreq: 48, duration: 0.16, gain: 0.3, wet: false });
    this._tone({ type: 'sine', freq: 1046.5, duration: 0.45, gain: 0.18 });
    this._tone({ type: 'triangle', freq: 1567.98, duration: 0.38, gain: 0.12, delay: 0.05 });
    this._noise({ duration: 0.16, gain: 0.1, filterFreq: 2600, q: 2.2 });
  }

  wheelCharge() {
    const notes = [440, 554.37, 659.25, 880, 1108.73];
    notes.forEach((f, i) => {
      this._tone({ type: 'sine', freq: f, duration: 0.26, gain: 0.14, delay: i * 0.065 });
    });
  }

  wheelTick() {
    this._tone({ type: 'triangle', freq: 960, endFreq: 420, duration: 0.028, gain: 0.14, attack: 0.002, wet: false });
  }

  villainAlert() {
    this._tone({ type: 'sawtooth', freq: 210, endFreq: 135, duration: 0.24, gain: 0.13 });
    this._tone({ type: 'sawtooth', freq: 175, endFreq: 98, duration: 0.32, gain: 0.14, delay: 0.15 });
    this._tone({ type: 'sine', freq: 92, endFreq: 54, duration: 0.36, gain: 0.24, wet: false });
  }

  diceBounce(intensity = 1) {
    const g = Math.min(0.26, 0.09 + intensity * 0.14);
    this._tone({ type: 'triangle', freq: 240 + Math.random() * 140, endFreq: 85, duration: 0.065, gain: g, attack: 0.002, wet: false });
    this._noise({ duration: 0.045, gain: g * 0.45, filterFreq: 1900 });
  }

  diceZeroSafe() {
    // Fanfarra de alívio quando o dado cai em 0!
    [523.25, 659.25, 783.99].forEach((f, i) => {
      this._tone({ type: 'sine', freq: f, duration: 0.24, gain: 0.15, delay: i * 0.07 });
    });
  }

  kragSlash() {
    // Zuum contínuo grave descendente + impacto pesado
    this._tone({ type: 'sawtooth', freq: 440, endFreq: 62, duration: 0.3, gain: 0.17 });
    this._tone({ type: 'sine', freq: 130, endFreq: 42, duration: 0.26, gain: 0.32, delay: 0.05, wet: false });
    this._noise({ duration: 0.24, gain: 0.15, filterFreq: 950, endFreq: 260, q: 0.9 });
  }

  vexZap() {
    [0, 0.05, 0.1].forEach((d) => {
      this._tone({ type: 'square', freq: 980 + Math.random() * 560, endFreq: 290, duration: 0.06, gain: 0.1, delay: d });
    });
    this._noise({ duration: 0.2, gain: 0.13, filterFreq: 3600, filterType: 'bandpass' });
  }

  jawzChomp() {
    this._tone({ type: 'triangle', freq: 220, endFreq: 48, duration: 0.18, gain: 0.28, wet: false });
    this._noise({ duration: 0.18, gain: 0.14, filterFreq: 1200, endFreq: 420, delay: 0.02 });
  }
}

export const sfx = new SoundEngine();
