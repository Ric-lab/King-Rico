// King Rico em camadas: o desenho aprovado, cortado em peças, movido por código.
// Um canvas, uma imagem (king-atlas.webp) e uma chamada de desenho por quadro.
// Medidas em unidades do desenho (640 × 640, y para baixo).
const lim = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const suave = v => { v = lim(v); return v * v * (3 - 2 * v); };
const mist = (a, b, t) => a + (b - a) * t;
const TAU = Math.PI * 2;

// De trás para a frente.
const ORDEM = ['sombraE', 'sombraD', 'sombra', 'sombraBraco', 'orelhaE', 'orelhaD', 'corpo', 'cajado', 'sCaido', 'caido', 'aberto', 'sGola', 'gola', 'sRosto', 'branco', 'irisE', 'irisD', 'palpebraBaixo', 'palpebra', 'rosto', 'sorriso', 'triste', 'susto', 'aberta', 'sobrancelhaE', 'sobrancelhaD', 'sTromba', 'tromba', 'coroa', 'erguido'];

// Cada canal persegue o alvo da reação como mola: [força (rad/s), amortecimento].
const CANAIS = {
  lat: [9, .9], agacha: [30, .75], resp: [30, 1], hx: [13, .7], hy: [17, .62], rol: [12, .62], yaw: [13, .85], pitch: [14, .8],
  ox: [46, 1], oy: [42, 1], pE: [70, 1], pD: [70, 1], sE: [26, .75], sD: [26, .75], aE: [24, .85], aD: [24, .85],
  aberta: [30, .85], triste: [26, 1], susto: [34, .9], sorri: [20, .9],
  oE: [15, .3], oD: [15, .3], oE2: [10.5, .27], oD2: [10.5, .27], abE: [15, .55], abD: [15, .55],
  t1: [11, .6], t2: [9.5, .5], t3: [9, .42], br: [24, 1], brA: [19, .5], coY: [24, .32], coR: [17, .34], capa: [8, .32], voa: [11, .34], golaY: [21, .36],
};
const NOMES = Object.keys(CANAIS);
const REPOUSO = Object.fromEntries(NOMES.map(n => [n, 0]));

// Linha do meio da tromba, da testa à ponta.
const TROMBA = [[325, 208], [326, 226], [328, 243], [330, 260], [334, 277], [342, 292], [354, 304], [367, 308], [379, 302]];
const OMBRO = [436, 342], PE = [139, 620], PESCOCO = [323, 296];
const K = 13; // quanto o meio do rosto anda quando ele vira a cabeça

export async function carregaKing(base = './') {
  const [dados, blob] = await Promise.all([fetch(base + 'king.json').then(r => r.json()), fetch(base + 'king-atlas.webp').then(r => r.blob())]);
  const img = new Image(); img.src = URL.createObjectURL(blob); await img.decode(); return { dados, img };
}

// ---------- reações: cada uma diz, a cada instante, para onde vai cada parte ----------
const pulo = (t, ini, dur, alt) => { const p = (t - ini) / dur; return p <= 0 || p >= 1 ? 0 : 4 * alt * p * (1 - p); };
const entre = (t, a, b) => t >= a && t < b;
const vai = (t, a, b) => suave((t - a) / (b - a));

function parado(a, s) {
  const t = s.t, w = t * 1.3;
  a.resp = Math.sin(t * TAU / 3.4);
  a.lat = 2.4 * Math.sin(t * .62 - .4);
  a.yaw = .20 * Math.sin(t * .55) + .08 * Math.sin(t * 1.27 + 1); a.pitch = .07 * Math.sin(t * .83 + 2);
  a.rol = .020 * Math.sin(t * .62 + .5); a.hy = -1.6 * Math.sin(t * TAU / 3.4 - .7);
  a.t1 = .12 * Math.sin(w); a.t2 = .14 * Math.sin(w - .8); a.t3 = .16 * Math.sin(w - 1.6);
  a.oE = .035 * Math.sin(w * .9 + .3); a.oD = .035 * Math.sin(w * .9 - .5); a.abE = a.abD = .10 * Math.sin(w * .9);
  a.oE2 = a.oE; a.oD2 = a.oD; a.capa = .3 * Math.sin(t * .62 - 1.2);
}
// Olhos que passeiam, piscadas e a orelha que se mexe sozinha: só no parado, em horas sorteadas.
function vidaPropria(a, s) {
  const o = s.olhar; a.ox += o.x; a.oy += o.y; a.yaw += o.x * .30; a.pitch += o.y * .22; a.rol += o.x * .012;
  const f = s.orelha, q = s.t - f.em; if (q >= 0 && q < .5) { const v = Math.sin(lim(q / .5) * TAU) * .20 * (1 - q); if (f.lado < 0) { a.oE += v; a.oE2 += v; a.abE += .5 * Math.sin(lim(q / .3) * Math.PI); } else { a.oD += v; a.oD2 += v; a.abD += .5 * Math.sin(lim(q / .3) * Math.PI); } }
}

export const REACOES = {
  idle: { dur: Infinity, faz(a, s) { parado(a, s); vidaPropria(a, s); a.sorri = s.tom.sorri ? 1 : 0; if (s.tom.ginga) { const h = suave(s.u / .8), v = Math.sin(s.u * 3.1); a.lat += 6 * h * v; a.rol += .05 * h * v; a.t1 -= .16 * h * v; a.t3 -= .12 * h * v; a.agacha += 4 * h * Math.abs(v); } } },

  // Olhando as fitas: a cabeça desce para a máquina e acompanha a fita que vai parar.
  root: { dur: Infinity, faz(a, s) {
    parado(a, s); const e = vai(s.u, 0, .26), c = s.coluna - 1;
    a.pitch = .74 * e; a.oy = 1.12 * e; a.ox = .62 * c * e; a.yaw = .55 * c * e; a.rol = .035 * c * e; a.lat = 5 * c * e; a.hy = 5 * e;
    a.sE = a.sD = .25 * e; a.oE = a.oD = .06 * e; a.abE = a.abD = -.45 * e; a.oE2 = a.oD2 = .08 * e; a.t1 = a.t1 * .5 - .08 * c; a.t3 = a.t3 * .6 - .16 * e;
  } },

  // Quase: puxa o ar, abre as orelhas, encolhe a tromba e se debruça sobre a última fita.
  quase: { dur: 2.1, faz(a, s) {
    parado(a, s); const u = s.u, ar = vai(u, 0, .16) * (1 - vai(u, .30, .50)), vem = vai(u, .30, .62), fim = 1 - vai(u, 1.80, 2.1), v = vem * fim, tenso = vai(u, .5, 1.8) * fim;
    a.resp = mist(1.6 * ar, .2, vem); a.hy = -9 * ar + 7 * v; a.agacha = -4 * ar + 5 * v; a.pitch = -.35 * ar + .60 * v; a.yaw = .40 * v; a.lat = 5 * v; a.rol = .03 * v;
    a.oy = -.15 * ar + .85 * v; a.ox = .55 * v; a.sE = a.sD = (1.25 * ar + (.95 + .25 * tenso) * v); a.aE = a.aD = -.10 * v; a.susto = .9 * ar + (.42 + .2 * tenso) * v;
    a.oE = a.oD = .30 * ar + (.17 + .07 * tenso) * v; a.oE2 = a.oD2 = .34 * ar + (.20 + .09 * tenso) * v; a.abE = a.abD = -1 * ar - (.8 + .2 * tenso) * v;
    a.t1 = -.10 * ar + .10 * v; a.t2 = -.05 * v; a.t3 = -.35 * ar - (.60 + .35 * tenso) * v;
  } },

  // Prêmio: agacha, dois pulinhos, orelhas batendo, tromba balançando e a mão aberta.
  happy: { dur: 1.55, faz(a, s) {
    parado(a, s); const u = s.u, f = 1 - vai(u, 1.2, 1.55), pre = entre(u, 0, .09), g = s.tom.forca;
    s.pulo = Math.max(pulo(u, .09, .36, 22 * g), pulo(u, .53, .30, 13 * g));
    a.agacha = pre ? 11 : entre(u, .45, .53) ? 11 : entre(u, .83, .90) ? 7 : 0; a.pitch = pre ? .35 : -.42 * f; a.hy = pre ? 4 : -3 * f;
    a.rol = (u < .45 ? -.085 : u < .85 ? .075 : -.02) * f; a.yaw = (u < .45 ? -.35 : u < .85 ? .35 : .05) * f; a.lat = (u < .45 ? -4 : 4) * f;
    a.aberta = (u > .05 ? 1 : 0) * f; a.sE = a.sD = pre ? -.4 : .85 * f; a.pE = a.pD = pre ? .45 : 0;
    a.t1 = (u < .34 ? -.15 : u < .74 ? .28 : -.07) * f; a.t2 = (u < .40 ? -.08 : u < .80 ? .14 : -.04) * f; a.t3 = -.26 * f;
    const o = (entre(u, .09, .28) ? .17 : entre(u, .28, .48) ? -.13 : entre(u, .53, .70) ? .15 : entre(u, .70, .88) ? -.09 : 0); a.oE = a.oD = o; a.oE2 = a.oD2 = o * 1.15; a.abE = a.abD = -.5 * f;
    a.br = u > .05 && u < 1.16 ? 1 : 0; a.brA = -.10 * Math.sin((u - .1) * 9) * f;
  } },

  // Prêmio grande: braço erguido, dois ou três pulos altos, coroa saltando e capa abrindo.
  cheer: { dur: 2.0, faz(a, s) {
    parado(a, s); const n = s.tom.forca > 1.2 ? 3 : 2, u = s.u, P = .60, fimP = .13 + n * P, f = 1 - vai(u, fimP + .12, fimP + .55), pre = u < .13, k = Math.floor((u - .13) / P), q = ((u - .13) / P % 1 + 1) % 1, no = !pre && k < n, lado = k % 2 ? 1 : -1;
    s.pulo = no ? pulo(q * P, 0, .51, [84, 68, 50][k] * lim(s.tom.forca, .8, 1.12)) : 0; REACOES.cheer.dur = fimP + .6;
    a.agacha = pre ? 17 : no ? (q > .84 ? 15 : q > .18 && q < .56 ? 10 : -5) : u < fimP + .08 ? 8 : 0; a.pitch = pre ? .5 : -.60 * f; a.hy = pre ? 7 : -4 * f; a.pE = a.pD = pre ? .5 : 0; if (entre(u, fimP + .10, fimP + .34)) a.pD = 1;
    a.rol = (pre ? 0 : no ? .085 * lado : 0); a.yaw = no ? .38 * lado : 0; a.lat = no ? 5 * lado : 0; a.aberta = (u > .08 ? 1.08 : 0) * f; a.sE = a.sD = pre ? -.5 : 1.05 * f;
    a.t1 = (pre ? .1 : no ? (lado < 0 ? -.13 : .32) * (q < .55 ? 1 : -.4) : 0); a.t2 = no ? .16 * lado * (q < .65 ? 1 : -.4) : 0; a.t3 = (pre ? .2 : -.22) * f;
    const o = no ? (q < .36 ? .15 : q < .80 ? .06 : -.18) : 0; a.oE = a.oD = o; a.oE2 = a.oD2 = o * 1.2; a.abE = a.abD = pre ? .5 : -.7 * f;
    a.br = u > .07 && u < fimP + .30 ? 2 : 0; a.brA = no ? (q < .5 ? -.10 : .12) : 0;
  } },

  // Sem prêmio: orelhas caem, tromba escorre, suspira e já olha para você de novo.
  sad: { dur: 1.15, faz(a, s) {
    parado(a, s); const u = s.u, e = vai(u, 0, .12) * (1 - vai(u, .86, 1.15)), volta = vai(u, .56, .74);
    a.pitch = mist(.50, .12, volta) * e; a.hy = 9 * e; a.rol = -.045 * e; a.agacha = 7 * e; a.lat = -2 * e; a.yaw = -.12 * e; a.resp = -1.2 * e;
    a.sE = a.sD = .10 * e; a.aE = a.aD = -.46 * e; a.triste = e; a.pE = a.pD = mist(.44, .24, volta) * e; a.oy = mist(.62, -.05, volta) * e;
    a.oE = a.oD = -.24 * e; a.oE2 = a.oD2 = -.34 * e; a.abE = a.abD = .75 * e; a.t1 = .10 * e; a.t2 = .10 * e; a.t3 = .62 * e;
  } },

  // Vilão: susto curto, um pulinho para trás, orelhas abertas.
  surprise: { dur: 1.0, faz(a, s) {
    parado(a, s); const u = s.u, e = vai(u, 0, .06) * (1 - vai(u, .72, 1)); s.pulo = pulo(u, .02, .26, 15);
    a.pitch = -.5 * e; a.hy = -8 * e; a.susto = e; a.sE = a.sD = 1.35 * e; a.oE = a.oD = .30 * e; a.oE2 = a.oD2 = .36 * e; a.abE = a.abD = -1.1 * e; a.t1 = -.22 * e; a.t3 = -.8 * e; a.agacha = entre(u, .28, .36) ? 8 : 0; a.oy = .3 * e;
  } },

  // ---- gestos pequenos, entre os giros ----
  // Torcida: olha para a slot, dois pulinhos de punho erguido e uma piscada.
  torce: { dur: 2.1, faz(a, s) {
    parado(a, s); const u = s.u, olha = vai(u, 0, .2) * (1 - vai(u, .42, .55)), f = 1 - vai(u, 1.75, 2.1); s.pulo = Math.max(pulo(u, .52, .38, 24), pulo(u, 1.0, .38, 24)); a.agacha = entre(u, .43, .52) || entre(u, .90, 1.0) || entre(u, 1.38, 1.46) ? 10 : 0;
    a.pitch = .7 * olha - .35 * (1 - olha) * f; a.oy = 1.05 * olha; a.hy = 5 * olha; a.br = u > .42 && u < 1.6 ? 2 : 0; a.aberta = u > .5 ? .8 * f : 0; a.sE = a.sD = .6 * f; a.rol = (entre(u, .5, 1) ? -.07 : entre(u, 1, 1.5) ? .07 : 0); a.t1 = a.rol * 2.6; a.t3 = -.22 * f; a.pD = entre(u, 1.55, 1.82) ? 1 : 0; a.abE = a.abD = -.4 * f;
  } },
  // Expectativa: inclina para a slot e acompanha de um lado ao outro.
  espera: { dur: 1.5, faz(a, s) { parado(a, s); const u = s.u, h = vai(u, 0, .24) * (1 - vai(u, 1.12, 1.42)), g = Math.sin(u * 4.4); a.pitch = .68 * h; a.oy = 1.05 * h; a.ox = .6 * g * h; a.yaw = .45 * g * h; a.rol = .03 * g * h; a.hy = 5 * h; a.sE = a.sD = .35 * h; a.t1 = -.06 * g * h; a.t3 = -.20 * h; a.abE = a.abD = -.35 * h; } },
  // Voltou uma parte da aposta: acena de leve com a cabeça e pisca.
  pisca: { dur: 1.1, faz(a, s) { parado(a, s); const u = s.u, h = Math.sin(lim(u / .6) * Math.PI); a.hy = 6 * h; a.pitch = .30 * h; a.rol = .055 * h; a.pD = entre(u, .18, .58) ? 1 : 0; a.sE = .5 * h; a.t1 = -.14 * h; a.t3 = -.20 * h; a.sorri = h; } },
  // Voltou uma parte, depois de prêmio: aprova duas vezes com a cabeça.
  assente: { dur: 1.15, faz(a, s) { parado(a, s); const u = s.u, h = u < .9 ? Math.abs(Math.sin(u / .45 * Math.PI)) : 0; a.hy = 8 * h; a.pitch = .55 * h; a.sE = a.sD = .35 * (u < .95 ? 1 : 0); a.pE = a.pD = entre(u, .38, .50) ? 1 : 0; a.t3 = -.22 * h; a.sorri = u < 1 ? 1 : 0; } },
  // Olha para a slot, demora um pouco e pisca para quem joga.
  olha: { dur: 1.4, faz(a, s) { parado(a, s); const u = s.u, e = vai(u, 0, .22) * (1 - vai(u, .78, .95)); a.pitch = .7 * e; a.oy = 1.05 * e; a.hy = 5 * e; a.yaw = -.35 * e; a.rol = -.03 * e; a.sE = a.sD = .25 * e; a.t3 = -.18 * e; a.pD = entre(u, 1.0, 1.24) ? 1 : 0; a.sorri = u > .95 ? 1 : 0; } },
  // Dá de ombros: sobe o corpo, abre a mão e fecha os olhos um instante.
  ombro: { dur: 1.0, faz(a, s) { parado(a, s); const u = s.u, h = vai(u, 0, .14) * (1 - vai(u, .56, .84)); a.agacha = -7 * h; a.hy = 4 * h; a.rol = .075 * h; a.br = u > .03 && u < .66 ? 1 : 0; a.brA = -.16 * h; a.pE = a.pD = entre(u, .16, .46) ? 1 : 0; a.sE = a.sD = .8 * h; a.aE = a.aD = -.22 * h; a.triste = .8 * h; a.t1 = .08 * h; a.t3 = .25 * h; a.golaY = -5 * h; } },
  // Balança a cabeça de um lado ao outro; a tromba e as orelhas vão atrás. Termina com uma piscada.
  nega: { dur: 1.35, faz(a, s) { parado(a, s); const u = s.u, h = vai(u, 0, .10) * (1 - vai(u, .72, .90)), g = Math.sin(u / .42 * TAU); a.yaw = .95 * g * h; a.rol = .030 * g * h; a.pitch = .25 * h; a.hy = 4 * h; a.aE = a.aD = -.22 * h; a.triste = .9 * h; a.t1 = -.24 * Math.sin((u - .10) / .42 * TAU) * h; a.t2 = -.18 * Math.sin((u - .16) / .42 * TAU) * h; a.oE = a.oD = -.10 * h; a.pD = entre(u, .98, 1.22) ? 1 : 0; a.sorri = u > .95 ? 1 : 0; } },
  // Sem prêmio, mas animado para o próximo: olha a slot e dá um pulinho.
  anima: { dur: 1.35, faz(a, s) { parado(a, s); const u = s.u, olha = vai(u, 0, .18) * (1 - vai(u, .32, .44)), f = vai(u, .36, .46) * (1 - vai(u, 1.0, 1.35)); s.pulo = pulo(u, .42, .38, 20); a.agacha = entre(u, .33, .42) ? 9 : entre(u, .80, .88) ? 8 : 0; a.pitch = .7 * olha - .3 * f; a.oy = 1.05 * olha; a.hy = 5 * olha; a.br = u > .36 && u < .95 ? 2 : 0; a.aberta = .75 * f; a.sE = a.sD = .6 * f; a.rol = -.05 * f; a.t1 = -.16 * f; a.t3 = -.22 * f; a.pD = entre(u, 1.02, 1.24) ? 1 : 0; a.abE = a.abD = -.35 * f; } },

  // Tchau: braço no alto, três acenos e uma piscada.
  wave: { dur: 1.75, faz(a, s) {
    parado(a, s); const u = s.u, e = vai(u, 0, .12) * (1 - vai(u, 1.42, 1.75)); a.br = u > .02 && u < 1.42 ? 2 : 0; a.brA = u > .22 && u < 1.42 ? .26 * Math.sin((u - .22) * TAU * 1.7) : 0;
    a.rol = .07 * e; a.yaw = .2 * e; a.pitch = -.2 * e; a.aberta = .8 * e; a.sE = a.sD = .7 * e; a.pD = entre(u, .62, .86) ? 1 : 0; a.t1 = -.22 * e + a.t1; a.t3 = -.4 * e; a.lat = 3 * e; a.abE = a.abD = -.4 * e;
  } },
};
// Os outros nomes que o jogo já usa caem na reação mais próxima.
const APELIDO = { tap: 'happy', dance: 'cheer' };

export function criaKing(canvas, { dados, img }, { vista = [-20, -130, 680, 780], semente = 7 } = {}) {
  const gl = canvas.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
  if (!gl) return null;
  // ---------- malha ----------
  const pecas = [], X0 = [], Y0 = [], UV = [], IDX = [];
  for (const nome of ORDEM) {
    const [x, y, w, h, u, v, passo, esc = 1] = dados.pecas[nome], nx = passo ? Math.max(1, Math.round(w / passo)) : 1, ny = passo ? Math.max(1, Math.round(h / passo)) : 1, ini = X0.length;
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { X0.push(x + i * w / nx); Y0.push(y + j * h / ny); UV.push((u + i * w / nx / esc) / dados.largura, (v + j * h / ny / esc) / dados.altura); }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = ini + j * (nx + 1) + i, b = a + nx + 1; IDX.push(a, a + 1, b, b, a + 1, b + 1); }
    pecas.push({ nome, ini, fim: X0.length, cx: x + w / 2, cy: y + h / 2 });
  }
  const N = X0.length, pos = new Float32Array(N * 3), peca = Object.fromEntries(pecas.map(p => [p.nome, p]));
  const capa = new Float32Array(N); dados.capa.forEach((w, i) => { capa[peca.corpo.ini + i] = w; });
  // tromba: a que altura da linha do meio cada ponto está preso
  const NT = 24, len = [0]; for (let i = 1; i < TROMBA.length; i++) len.push(len[i - 1] + Math.hypot(TROMBA[i][0] - TROMBA[i - 1][0], TROMBA[i][1] - TROMBA[i - 1][1]));
  const L = len.at(-1), meio = f => { const d = f * L; let i = 1; while (i < len.length - 1 && len[i] < d) i++; const k = (d - len[i - 1]) / (len[i] - len[i - 1]); return [mist(TROMBA[i - 1][0], TROMBA[i][0], k), mist(TROMBA[i - 1][1], TROMBA[i][1], k)]; };
  const eixo = Array.from({ length: NT + 1 }, (_, i) => meio(i / NT)), preso = new Float32Array(N);
  for (const nome of ['tromba', 'sTromba']) for (let i = peca[nome].ini; i < peca[nome].fim; i++) { let s = 0, w = 0; for (let k = 0; k <= NT * 3; k++) { const c = meio(k / NT / 3), q = Math.exp(-((c[0] - X0[i]) ** 2 + (c[1] - Y0[i]) ** 2) / 130); s += q * k / NT / 3; w += q; } preso[i] = w > 1e-9 ? s / w : (Y0[i] > 290 ? 1 : 0); }
  const TX = new Float32Array(NT + 1), TY = new Float32Array(NT + 1), TA = new Float32Array(NT + 1);

  // ---------- WebGL ----------
  const uvs = new Float32Array(UV), indices = new Uint16Array(IDX); let bPos, fora = false;
  function prepara() {
    const sh = (tipo, src) => { const o = gl.createShader(tipo); gl.shaderSource(o, src); gl.compileShader(o); return o; }, prog = gl.createProgram();
    gl.attachShader(prog, sh(gl.VERTEX_SHADER, 'attribute vec3 p;attribute vec2 uv;uniform vec4 v;varying vec2 q;varying float a;void main(){q=uv;a=p.z;vec2 c=(p.xy-v.xy)/v.zw*2.-1.;gl_Position=vec4(c.x,-c.y,0.,1.);}'));
    gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, 'precision mediump float;uniform sampler2D t;varying vec2 q;varying float a;void main(){gl_FragColor=texture2D(t,q)*a;}'));
    gl.linkProgram(prog); gl.useProgram(prog);
    const buf = (alvo, arr, uso) => { const b = gl.createBuffer(); gl.bindBuffer(alvo, b); gl.bufferData(alvo, arr, uso); return b; }, aP = gl.getAttribLocation(prog, 'p'), aU = gl.getAttribLocation(prog, 'uv');
    buf(gl.ARRAY_BUFFER, uvs, gl.STATIC_DRAW); gl.enableVertexAttribArray(aU); gl.vertexAttribPointer(aU, 2, gl.FLOAT, false, 0, 0);
    bPos = buf(gl.ARRAY_BUFFER, pos, gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(aP); gl.vertexAttribPointer(aP, 3, gl.FLOAT, false, 0, 0);
    buf(gl.ELEMENT_ARRAY_BUFFER, indices, gl.STATIC_DRAW);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.uniform4f(gl.getUniformLocation(prog, 'v'), ...vista);
  }
  prepara();
  // celular que volta do fundo pode ter perdido a placa de vídeo: refaz tudo e segue
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); fora = true; }); canvas.addEventListener('webglcontextrestored', () => { prepara(); fora = false; });

  // ---------- estado ----------
  let sorte = semente; const acaso = () => (sorte = (sorte * 16807) % 2147483647) / 2147483647;
  const p = { ...REPOUSO }, v = { ...REPOUSO }, a = { ...REPOUSO };
  const s = { t: 0, u: 0, pulo: 0, coluna: 0, tom: { forca: 1, sorri: false, ginga: 0, bis: false }, olhar: { x: 0, y: 0, ate: 1.4 }, orelha: { em: 2.2, lado: 1 } };
  let humor = 'idle', piscaEm = 1.1, pisca = 9, alto = 0, velAlto = 0, queda = 0, velQueda = 0;
  function play(nome) { const n = REACOES[nome] ? nome : APELIDO[nome] || 'idle'; if (n === 'idle' && isFinite(REACOES[humor].dur)) { s.depois = 'idle'; return; } if (n === 'root' && humor !== 'root') s.coluna = 0; queda = alto; velQueda = velAlto; humor = n; s.u = 0; s.depois = null; }
  function reelStop(c) { if (humor !== 'root') return; s.coluna = Math.min(2, c + 1); v.hy += 95; v.oE -= 2.2; v.oD -= 2.2; v.t3 -= 1.6; v.golaY += 20; }

  function passo(dt) {
    s.t += dt; s.u += dt; const r = REACOES[humor]; if (s.u >= r.dur) { humor = s.seguinte || 'idle'; s.u = 0; }
    for (const n of NOMES) a[n] = 0; s.pulo = 0; REACOES[humor].faz(a, s);
    // piscar vale em qualquer reação, menos na hora de arregalar os olhos
    if ((humor === 'quase' || humor === 'surprise') && s.u < 1.3) { pisca = 9; piscaEm = Math.max(piscaEm, s.t + .2); }
    if (s.t > piscaEm) { pisca = 0; piscaEm = s.t + 2.2 + 2.6 * acaso() - (acaso() < .22 ? 1.9 : 0); } pisca += dt;
    const fecha = pisca < .10 ? 1 : 0; a.pE = Math.max(a.pE, fecha); a.pD = Math.max(a.pD, fecha); if (fecha) { a.sE -= .22; a.sD -= .22; }
    if (s.t > s.olhar.ate) { const q = acaso(); s.olhar = q < .5 ? { x: 0, y: 0, ate: s.t + 1.6 + 1.6 * acaso() } : { x: (q < .75 ? -1 : 1) * (.55 + .4 * acaso()), y: .5 * acaso() - .1, ate: s.t + .7 + .7 * acaso() }; }
    if (s.t > s.orelha.em + .6) s.orelha = { em: s.t + 1.6 + 2.6 * acaso(), lado: acaso() < .5 ? -1 : 1 };
    // o pulo é balística; se a reação troca no ar, ele termina de cair
    if (queda > 0 || velQueda > 0) { velQueda -= 1700 * dt; queda = Math.max(0, queda + velQueda * dt); if (!queda) velQueda = 0; }
    const novo = Math.max(s.pulo, queda), vel = (novo - alto) / dt, dv = lim(vel - velAlto, -900, 900); alto = novo; velAlto = vel;
    // o que é mole sente o tranco do corpo: orelha, tromba, coroa, capa e gola chegam depois
    v.oE -= dv * .0052; v.oD -= dv * .0052; v.oE2 -= dv * .0080; v.oD2 -= dv * .0080; v.t2 += dv * .0012; v.t3 += dv * .0026; v.hy += dv * .16; v.golaY += dv * .10; v.voa -= dv * .011;
    a.voa += lim(-velAlto / 420, -.25, 1); a.capa += -p.lat * .05; a.coR = -p.rol * .35;
    const hyAntes = v.hy, latAntes = v.lat;
    for (const n of NOMES) { const [w, z] = CANAIS[n]; v[n] += (w * w * (a[n] - p[n]) - 2 * z * w * v[n]) * dt; p[n] += v[n] * dt; }
    // coroa: solta da cabeça quando ela freia subindo, e volta a assentar (nunca entra na testa)
    v.coY -= lim((v.hy - hyAntes) + dv * .30, -60, 60) * -.75; if (p.coY > 0) { p.coY = 0; if (v.coY > 0) v.coY *= -.25; }
    v.t1 -= (v.lat - latAntes) * .012;
  }

  // ---------- forma ----------
  let X = 0, Y = 0;
  const gira = (cx, cy, g) => { const c = Math.cos(g), n = Math.sin(g), dx = X - cx, dy = Y - cy; X = cx + dx * c - dy * n; Y = cy + dx * n + dy * c; };
  const alturaLat = y => Math.pow(lim((600 - y) / 255, 0, 1.25), 1.15);
  function tronco() {
    const x = X, y = Y, h = alturaLat(y), m = Math.exp(-(((y - 445) / 72) ** 2)), b = suave((566 - y) / 200);
    X = x + p.lat * h + (x - 323) * (.0040 * p.agacha * m + .009 * p.resp * Math.exp(-(((y - 415) / 80) ** 2)));
    Y = y + p.agacha * suave((612 - y) / 95) - 2.6 * p.resp * b;
  }
  // rosto: o meio anda mais que a borda, como numa bola
  const fundo = (x, y) => Math.sqrt(Math.max(0, 1 - ((x - 323) / 116) ** 2 - ((y - 205) / 118) ** 2));
  let NX = 0, NY = 0;
  function cabeca(z) { X += p.yaw * K * z; Y += p.pitch * K * z; gira(PESCOCO[0], PESCOCO[1], p.rol); X += NX + p.hx; Y += NY + p.hy; }
  const FI = Math.PI / 180, manso = (g, alto, baixo) => g > 0 ? alto * Math.tanh(g / alto) : baixo * Math.tanh(g / baixo); // orelha tem fim de curso

  function forma() {
    const sobe = -alto; X = PESCOCO[0]; Y = PESCOCO[1]; tronco(); NX = X - PESCOCO[0]; NY = Y - PESCOCO[1];
    const grava = (i, al) => { pos[i * 3] = X; pos[i * 3 + 1] = Y + sobe; pos[i * 3 + 2] = al; };
    const cada = (nome, f) => { const q = peca[nome]; for (let i = q.ini; i < q.fim; i++) { X = X0[i]; Y = Y0[i]; const al = f(i, q); grava(i, al === undefined ? 1 : al); } };
    const phi = Math.atan(p.lat * .5 / 235);
    cada('sombra', () => { X += p.lat * .7 * alturaLat(Y); Y += 13 + p.agacha * .5 + alto * .25; });
    // orelhas
    for (const [nome, l, o1, o2, ab, cai] of [['sombraE', -1, p.oE, p.oE2, p.abE, 13], ['sombraD', 1, p.oD, p.oD2, p.abD, 13], ['orelhaE', -1, p.oE, p.oE2, p.abE, 0], ['orelhaD', 1, p.oD, p.oD2, p.abD, 0]]) cada(nome, () => {
      const rx = 323 + l * 70, ry = 176, d = l * (X - rx), k = lim(d / 172, 0, 1.1), k2 = suave(k * 1.25), baixo = suave((Y - 205) / 105);
      X = rx + l * (d > 0 ? d * (1 - .15 * ab * k2 + .09 * l * p.yaw) : d); Y += -7 * ab * k * (1 - baixo) * -1 + 5 * ab * baixo * k; X += l * 9 * (o2 - o1) * baixo * (1 - k) * 2;
      gira(rx, ry, -l * manso(mist(o1, o2, k), .30, .52) * (.25 + .75 * k2)); cabeca(-.30); Y += cai && cai + alto * .25;
    });
    // corpo: a mão do cetro fica presa nele; a capa balança
    cada('corpo', i => {
      const x = X, y = Y, w = capa[i] * suave((y - 372) / 120), presa = (1 - suave((x - 182) / 66)) * (1 - suave((y - 428) / 34)); tronco();
      if (w) { const lado = x < 323 ? -1 : 1; X += w * (p.capa * 9 + lado * p.voa * 24); Y -= w * Math.max(0, p.voa) * 15; }
      if (presa) { const bx = X, by = Y; X = x; Y = y; gira(PE[0], PE[1], phi); X = mist(bx, X, presa); Y = mist(by, Y, presa); }
    });
    cada('cajado', () => { gira(PE[0], PE[1], phi); });
    // braço solto: caído (0), mão aberta (1), erguido (2); a troca acontece no meio do giro
    const br = lim(p.br, 0, 2), ox = OMBRO[0], oy = OMBRO[1]; X = ox; Y = oy; tronco(); const ddx = X - ox, ddy = Y - oy;
    const troca = (c, l = .05) => suave((br - c + l) / (2 * l)), aA = 1 - troca(.5), aB = troca(.5) * (1 - troca(1.5)), aC = troca(1.5);
    const braco = (nome, g, al) => cada(nome, () => { if (al < .004) return 0; gira(ox, oy, g); X += ddx; Y += ddy; return al; });
    const balanco = p.oD * .10 - p.lat * .004;
    cada('sombraBraco', () => { gira(ox, oy, -28 * FI * br + p.brA + balanco); X += ddx; Y += ddy + 13 + alto * .25; return 1 - suave((br - .25) / .8); });
    braco('sCaido', 0, aA * (1 - suave(br / .3))); braco('caido', -28 * FI * br + p.brA + balanco, Math.min(1, aA * 2)); braco('aberto', (br < 1 ? 28 * (1 - br) : -98 * (br - 1)) * FI + p.brA, Math.min(1, aB * 2)); braco('erguido', 98 * FI * (2 - br) + p.brA, Math.min(1, aC * 2));
    // gola: acompanha o peito e abre passagem para o braço erguido
    const abre = suave((br - 1) / .55);
    for (const nome of ['sGola', 'gola']) cada(nome, () => { const x = X, borda = Math.abs(x - 323) / 150; tronco(); Y += p.golaY * (.35 + .65 * borda) * .8; if (x > 395 && abre) { const q = (x - 395) * abre; X -= q * .42; Y -= q * .10; } });
    // cabeça
    cada('sRosto', () => { cabeca(.2); return 1 - lim(-p.hy / 14, 0, .7); });
    const olhoX = l => l < 0 ? (p.ox < 0 ? 8.5 : 5) * p.ox : (p.ox < 0 ? 5 : 8.5) * p.ox, olhoY = p.oy > 0 ? 10.5 * p.oy : 7 * p.oy;
    cada('branco', () => { cabeca(fundo(X, Y)); });
    for (const [nome, l] of [['irisE', -1], ['irisD', 1]]) cada(nome, (i, q) => { const z = fundo(q.cx, q.cy); X += olhoX(l); Y += olhoY; cabeca(z); });
    const desce = Math.max(0, p.oy) * .10;
    cada('palpebraBaixo', () => { const l = X < 323 ? p.pE : p.pD; cabeca(fundo(X, Y)); return suave((l - .72) / .22); });
    cada('palpebra', () => { const e = X < 323, q = lim((e ? p.pE : p.pD) + desce, 0, 1.02), t = lim((X - (e ? 285 : 360)) / 24, -1, 1), z = fundo(X, Y), yc = 201.5 + 9.5 * (1 - t * t), yt = 192 - 21 * Math.sqrt(1 - t * t); Y += (1 - q) * (yt - 7 - yc); cabeca(z); return q < .02 ? 0 : 1; });
    cada('rosto', () => { cabeca(fundo(X, Y)); });
    // boca: o risco do sorriso achata e vira, e a boca aberta cresce a partir dele
    const ab = lim(p.aberta, 0, 1.12), su = lim(p.susto, 0, 1.1), tr = lim(p.triste), aO = suave(ab / .22), oO = suave(su / .25), fechada = (1 - aO) * (1 - oO);
    cada('sorriso', () => { const z = fundo(X, Y), t = (X - 326) / 49; Y = mist(Y, 268, suave(tr * 2)); Y -= 3.2 * p.sorri * t * t; cabeca(z); return tr < .5 ? fechada : 0; });
    cada('triste', () => { const z = fundo(X, Y); Y = mist(268, Y, suave(tr * 2 - 1)); cabeca(z); return tr >= .5 ? fechada : 0; });
    cada('aberta', () => { const z = fundo(X, Y); Y = 252 + (Y - 252) * (.30 + .70 * ab); X = 326 + (X - 326) * (.93 + .07 * ab); cabeca(z); return aO; });
    cada('susto', (i, q) => { const z = fundo(q.cx, q.cy); X = q.cx + (X - q.cx) * (.45 + .5 * su); Y = q.cy + (Y - q.cy) * (.30 + .7 * su); cabeca(z); return oO * (1 - aO); });
    for (const [nome, l, al, an] of [['sobrancelhaE', -1, p.sE, p.aE], ['sobrancelhaD', 1, p.sD, p.aD]]) cada(nome, (i, q) => { const z = fundo(q.cx, q.cy) + .06; gira(q.cx, q.cy, -l * an); Y -= 9 * al; cabeca(z); });
    // tromba: a curva é somada ao longo da linha do meio, da raiz para a ponta
    for (let i = 0; i <= NT; i++) { const f = i / NT; TA[i] = p.t1 * suave(f / .40) + p.t2 * suave((f - .25) / .40) + p.t3 * suave((f - .50) / .42); if (!i) { TX[0] = eixo[0][0]; TY[0] = eixo[0][1]; } else { const dx = eixo[i][0] - eixo[i - 1][0], dy = eixo[i][1] - eixo[i - 1][1], g = (TA[i] + TA[i - 1]) / 2, c = Math.cos(g), n = Math.sin(g); TX[i] = TX[i - 1] + dx * c - dy * n; TY[i] = TY[i - 1] + dx * n + dy * c; } }
    const tromba = i => { const f = preso[i] * NT, k = Math.min(NT - 1, f | 0), t = f - k, cx = mist(eixo[k][0], eixo[k + 1][0], t), cy = mist(eixo[k][1], eixo[k + 1][1], t), g = mist(TA[k], TA[k + 1], t), c = Math.cos(g), n = Math.sin(g), dx = X - cx, dy = Y - cy; X = mist(TX[k], TX[k + 1], t) + dx * c - dy * n; Y = mist(TY[k], TY[k + 1], t) + dx * n + dy * c; cabeca(fundo(325, 212) + .55 * preso[i]); };
    const solta = 1 - .75 * suave((Math.abs(p.t1) + .5 * Math.abs(p.t2)) / .22); // longe da bochecha, a sombra da tromba enfraquece
    cada('sTromba', i => { tromba(i); return solta; }); cada('tromba', tromba);
    cada('coroa', () => { gira(323, 132, p.coR); Y += p.coY; X += p.yaw * K * .70; Y += p.pitch * K * .66; gira(PESCOCO[0], PESCOCO[1], p.rol); X += NX + p.hx; Y += NY + p.hy; });
  }
  function desenha() { if (fora) return; forma(); gl.viewport(0, 0, canvas.width, canvas.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.bindBuffer(gl.ARRAY_BUFFER, bPos); gl.bufferSubData(gl.ARRAY_BUFFER, 0, pos); gl.drawElements(gl.TRIANGLES, indices.length, gl.UNSIGNED_SHORT, 0); }
  // anda sempre em passos iguais, para dar o mesmo resultado em qualquer aparelho
  const DT = 1 / 180; let sobra = 0;
  function avanca(seg) { sobra += Math.min(seg, .1); while (sobra >= DT) { passo(DT); sobra -= DT; } }
  return { play, reelStop, avanca, desenha, tom: s.tom, pontos: N, onde(nome, k) { const q = peca[nome], i = q.ini + (k ?? 0); return [pos[i * 3], pos[i * 3 + 1]]; }, perto(nome, x, y) { const q = peca[nome]; let m = 0, d = 1e9; for (let i = q.ini; i < q.fim; i++) { const e = (X0[i] - x) ** 2 + (Y0[i] - y) ** 2; if (e < d) { d = e; m = i - q.ini; } } return m; }, conta(nome) { return peca[nome].fim - peca[nome].ini; }, forma, get humor() { return humor; }, vista, estado: p, zera() { for (const n of NOMES) p[n] = v[n] = 0; alto = 0; } };
}
