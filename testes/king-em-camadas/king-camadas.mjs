// King Rico em camadas: o desenho aprovado, cortado em peças, movido por código.
// Um canvas, uma imagem (king-atlas.webp) e uma chamada de desenho por quadro.
// Medidas em unidades do desenho (640 × 640, y para baixo).
const lim = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const suave = v => { v = lim(v); return v * v * (3 - 2 * v); };
const mist = (a, b, t) => a + (b - a) * t;
const TAU = Math.PI * 2;

// De trás para a frente.
const ORDEM = ['sombraE', 'sombraD', 'sombra', 'sombraBracoE', 'sombraBracoD', 'orelhaE', 'orelhaD', 'forroE', 'forroD', 'asaE', 'asaD', 'capaE', 'capaD', 'corpo', 'sCaidoE', 'sCaidoD', 'caidoE', 'caidoD', 'abertoE', 'abertoD', 'sGola', 'gola', 'sRosto', 'branco', 'irisE', 'irisD', 'palpebraBaixo', 'palpebra', 'rosto', 'sorriso', 'triste', 'susto', 'aberta', 'sobrancelhaE', 'sobrancelhaD', 'sVersoE', 'sVersoD', 'versoE', 'versoD', 'sTromba', 'tromba', 'coroa', 'erguidoE', 'erguidoD', 'sBraco', 'bracoU', 'golaP', 'maoU'];
// Braço, capa e forro são um desenho só, o do lado direito de quem olha; os do outro lado são ele no espelho. As contas dos dois são feitas como se fossem o da direita, e o resultado é virado no fim.
const ESPELHO = 647; // duas vezes o meio do desenho

// Cada canal persegue o alvo da reação como mola: [força (rad/s), amortecimento, atraso em passos de 1/180 s].
// O atraso é a sobreposição do desenho animado: olho, cabeça, corpo, e por fim a ponta da tromba, a orelha e a capa.
const CANAIS = {
  lat: [9, .9, 9], agacha: [30, .75, 0], resp: [30, 1, 0], hx: [13, .7, 4], hy: [17, .62, 0], rol: [12, .62, 4], yaw: [13, .85, 4], pitch: [14, .8, 3],
  ox: [46, 1, 0], oy: [42, 1, 0], iri: [20, .7, 0], pE: [70, 1, 0], pD: [70, 1, 0], sE: [26, .75, 0], sD: [26, .75, 0], aE: [24, .85, 2], aD: [24, .85, 2],
  aberta: [30, .85, 0], triste: [26, 1, 0], susto: [34, .9, 0], sorri: [20, .9, 0], boc: [18, .7, 7], alta: [14, .9, 0], // `alta`: a boca aberta estica para baixo (bocejo)
  oE: [15, .3, 7], oD: [13.8, .3, 7], oE2: [10.5, .27, 15], oD2: [9.8, .27, 15], abE: [15, .55, 9], abD: [14, .55, 9],
  dE: [24, .62, 0], dD: [24, .62, 0], dE2: [17, .50, 6], dD2: [17, .50, 6], // orelha fechada na frente do rosto (0 aberta, 1 fechada): a base e a ponta
  t1: [10.4, .55, 7], t2: [9.5, .5, 13], t3: [8.8, .38, 26], roi: [21, .88, 0], mord: [30, .85, 0],
  br: [24, 1, 0], brA: [19, .5, 0], brE: [20, .42, 0], brM: [16, .36, 0], be: [22, 1, 12], beA: [17.6, .5, 12], beE: [18.6, .42, 12], beM: [15, .36, 12], // braço da direita e da esquerda: a altura (0 caído, 1 mão aberta, 2 erguido), o ângulo, o cotovelo e o punho. O da esquerda chega um tico depois
  est: [24, .42, 0], pan: [15, .26, 0], coY: [24, .32, 0], coR: [14, .3, 7], golaY: [21, .36, 0],
};
// Um lado chega um pouco depois do outro: rosto e orelhas não se mexem como espelho.
const BRACO = { E: ['be', 'beA', 'beE', 'beM'], D: ['br', 'brA', 'brE', 'brM'] };
const LADOS = { E: ['oE', 'oE2', 'abE', 'sE', 'aE'], D: ['oD', 'oD2', 'abD', 'sD', 'aD'] }, DEPOIS = 11;
// Gestos de um braço só: ora é um, ora é o outro. São escritos para o braço da direita; quando é a vez do outro, tudo vira no espelho.
const VIRA = new Set(['punho', 'plateia', 'wave']), TROCA = [['sE', 'sD'], ['aE', 'aD'], ['oE', 'oD'], ['oE2', 'oD2'], ['abE', 'abD'], ...BRACO.E.map((n, i) => [n, BRACO.D[i]])];
function vira(a, s) { for (const n of ['lat', 'rol', 'yaw', 'ox', 'coR']) a[n] = -a[n]; s.vao = -s.vao; for (const [e, d] of TROCA) { const v = a[e]; a[e] = a[d]; a[d] = v; } }
// Reações em que piscar no começo estragaria o que o olho está dizendo: até que segundo ele não pisca.
const SEMPISCAR = { quase: 1.3, surprise: 1.3, orelhas: 2.9, punho: 1.3, plateia: 1.6, danca: 3.5 };
const NOMES = Object.keys(CANAIS);
const REPOUSO = Object.fromEntries(NOMES.map(n => [n, 0]));

// Linha do meio da tromba, da testa à ponta.
const TROMBA = [[325, 208], [326, 226], [328, 243], [330, 260], [334, 277], [342, 292], [354, 304], [367, 308], [379, 302]];
const OMBRO = [436, 342], PESCOCO = [323, 296];
// Onde cada desenho do braço dobra: direção do braço, cotovelo, punho e onde cada dobra começa e acaba.
const DOBRA = {
  caido: { d: [.485, .875], e: [470, 375], m: [482, 422], zE: [42, 22], zM: [88, 15] },
  aberto: { d: [.6, .8], e: [450, 361], m: [463, 379], zE: [22, 17], zM: [50, 14] },
  erguido: { d: [.441, -.898], e: [450, 314], m: [465, 284], zE: [31, 22], zM: [64, 14] },
};
// Mão na boca: um desenho só de braço dobrado. O cotovelo fica junto do corpo e a ponta da unha persegue a boca, esteja a cabeça onde estiver.
const ROI = { cotovelo: [459.3, 383.8], unha: [368.6, 290.2], boca: [354, 268], liso: 70, dobra: [432, 335, .651, -.759], // dobra: por onde passa a linha entre braço e antebraço, e para que lado fica o braço
  // Dois caminhos entre a mão solta e a boca. Por baixo: o braço caído dobra no cotovelo até a mão subir (0 é o braço caído). Por cima: vem do braço erguido e volta para ele, que é como a mão sai da boca para a festa.
  // Em cada um: cotovelo, direção do antebraço (graus), comprimento, e a altura do caminho em que um desenho troca pelo outro. `alem`: quanto o braço erguido passa do ponto, para dentro, na hora da troca
  baixo: { e: [459, 381], g: 65, l: 98, troca: .54 }, cima: { e: [447, 350], g: 271, l: 122, troca: .5, alem: 60 } };
const ROI_L = Math.hypot(ROI.unha[0] - ROI.cotovelo[0], ROI.unha[1] - ROI.cotovelo[1]), ROI_G = Math.atan2(ROI.unha[1] - ROI.cotovelo[1], ROI.unha[0] - ROI.cotovelo[0]) + TAU, ROI_X = Math.cos(ROI_G), ROI_Y = Math.sin(ROI_G);
// Capa: cada lado é um pano que pende do ombro. A barra dourada e a borda de fora são duas correntes de três elos; o meio do pano fica entre elas.
const PANO = { y: [320, 345, 370, 400, 430, 470, 500, 530, 550, 570, 590, 606], dentro: [418, 419, 421.5, 425, 428.5, 432.5, 435.5, 441, 446.5, 455, 468, 481], fora: [440, 453, 459.5, 469, 479, 492.5, 503, 517, 531, 540, 541, 541] };
// Cada elo segue o de cima, mais mole e mais tarde: [força, amortecimento, quanto herda]. É isso que faz a onda descer do ombro até a barra.
const ELOS = [[13.5, .62, 0], [10.8, .48, .48], [8.3, .43, .42]], TOPO = 320, BARRA = 606, NP = 10, FIMDOPANO = .42; // daí em diante o pano resiste a abrir mais
// O alto do pano fica preso no braço, a esta distância do ombro (barra dourada, borda de fora), e o forro abre como cortina entre o corpo e a barra.
const PRESO = [40, 58], BAIXO = 11, ALTO = [418, 440], ASA = [404, 332, 608];
// Gola: a barra dourada dobra da pedra para o ombro. É a linha do meio dela, e quanto cada trecho gira com o ombro lá em cima (o desenho aprovado do braço erguido).
const GOLA = [[350, 344], [365, 346], [380, 344], [395, 338], [410, 332], [425, 328], [440, 327.5], [452, 332], [462, 341], [470, 352], [476, 364]], GOLA_SOBE = -62 * Math.PI / 180;
// Orelha que fecha na frente do rosto: dobra na beirada da cabeça, da coroa até embaixo da bochecha (altura; distância do meio do rosto), e vai para `PARA`, para dentro e um pouco para baixo.
// Em quantas unidades ela dá a volta; o ângulo dela fechada; de onde se olha (o que vem para a frente cresce); e a altura em que o alto dela se esconde debaixo da coroa. As mesmas contas de oficina/verso.py.
const TAPA = .905; // até onde as orelhas fecham para tapar os olhos
const DOBRADA = [[112, 124, 140, 158, 182, 206, 226, 244, 262, 282, 304, 330], [46, 53, 64, 73, 79, 84, 92, 97, 97, 90, 80, 72]], PARA = [.9578, -.2873], VOLTA = 32, FECHA = 2.52, OLHAR = 900, SOBCOROA = 134, NG = 20; // NG: em quantos trechos a gola dobra
const K = 13; // quanto o meio do rosto anda quando ele vira a cabeça
// Olhos: no desenho as duas íris ficam NARIZ unidades para dentro do meio do branco, e olhando para baixo ou para o lado isso virava vesgo. Olhando para quem joga ficam só JUNTA para dentro; fora daí andam paralelas, até LADO.
const NARIZ = 5.2, JUNTA = 2.4, LADO = 8.2;

export async function carregaKing(base = './') {
  const [dados, blob] = await Promise.all([fetch(base + 'king.json').then(r => r.json()), fetch(base + 'king-atlas.webp').then(r => r.blob())]);
  const img = new Image(); img.src = URL.createObjectURL(blob); await img.decode(); return { dados, img };
}

// ---------- reações: cada uma diz, a cada instante, para onde vai cada parte ----------
// Pulo de desenho animado: sobe freando, fica um instante no alto e cai mais depressa do que subiu.
const pulo = (t, ini, dur, alt) => { const p = (t - ini) / dur; return p <= 0 || p >= 1 ? 0 : alt * (p < .56 ? 1 - Math.pow(1 - p / .56, 2.3) : 1 - Math.pow((p - .56) / .44, 2.3)); };
const voo = (t, ini, dur) => lim((t - ini) / dur), arco = v => Math.sin(v * Math.PI); // 0 na decolagem, 1 no pouso
const entre = (t, a, b) => t >= a && t < b;
const vai = (t, a, b) => suave((t - a) / (b - a));

function parado(a, s) {
  const t = s.t, w = t * 1.3, r = t * TAU / 3.4;
  a.resp = Math.sin(r) + .18 * Math.sin(2 * r); // enche mais depressa do que esvazia
  a.lat = 2.4 * Math.sin(t * .62 - .4);
  a.yaw = .20 * Math.sin(t * .55) + .08 * Math.sin(t * 1.27 + 1); a.pitch = .07 * Math.sin(t * .83 + 2);
  a.rol = .020 * Math.sin(t * .62 + .5); a.hy = -1.6 * Math.sin(r - .7); a.golaY = -1.2 * Math.sin(r - .3);
  a.t1 = .12 * Math.sin(w); a.t2 = .14 * Math.sin(w - .8); a.t3 = .16 * Math.sin(w - 1.6);
  a.oE = .035 * Math.sin(w * .9 + .3); a.oD = .035 * Math.sin(w * .9 - .5); a.abE = a.abD = .10 * Math.sin(w * .9);
  a.oE2 = a.oE; a.oD2 = a.oD;
}
// Pequenas cenas do parado: uma de cada vez, com descanso entre elas e nunca a mesma duas vezes seguidas. Os olhos chegam antes da cabeça.
const janela = (u, a, b, c, d) => vai(u, a, b) * (1 - vai(u, c, d));
const CENAS = {
  // troca o peso de perna e fica um pouco assim
  peso: [3.4, (a, u, l) => { const e = janela(u, 0, .55, 2.6, 3.3); a.lat += 11 * l * e; a.rol -= .040 * l * e; a.agacha += 3 * e; a.yaw += .28 * l * e; a.ox += .3 * l * e; }],
  // fareja: a ponta da tromba se ergue e procura, os olhos vão junto
  fareja: [2.4, (a, u) => { const e = janela(u, .06, .36, 1.75, 2.2), o = janela(u, 0, .16, 1.55, 1.8), g = Math.sin(lim((u - .5) / 1.2) * TAU * 2); a.ox += .60 * o; a.oy += .55 * o; a.t1 -= .10 * e; a.t2 -= .20 * e; a.t3 -= (.62 + .20 * g) * e; a.hy -= (2.5 + 1.8 * g) * e; a.yaw += .22 * e; a.sE += .5 * e; a.sD += .5 * e; }],
  // abana as orelhas duas vezes, de olho meio fechado
  abana: [2.3, (a, u) => { const e = janela(u, 0, .12, 1.45, 1.9), g = Math.sin(lim((u - .05) / 1.5) * TAU * 2); a.oE += .24 * g * e; a.oD += .24 * g * e; a.oE2 += .30 * g * e; a.oD2 += .30 * g * e; a.abE -= .5 * g * e; a.abD -= .5 * g * e; a.pE += .42 * e; a.pD += .42 * e; a.boc += .8 * e; a.sorri += e; a.pitch -= .18 * e; a.rol += .03 * e; }],
  // enche o peito e solta o ar
  suspira: [3.0, (a, u) => { const i = janela(u, 0, .9, 1.05, 1.35), o = janela(u, 1.05, 1.5, 2.3, 2.9); a.resp = mist(a.resp, 1.9, i); a.resp = mist(a.resp, -1.3, o); a.hy += -6 * i + 5 * o; a.pitch += -.25 * i + .22 * o; a.sE += .5 * i; a.sD += .5 * i; a.pE += .38 * o; a.pD += .38 * o; a.golaY += -4 * i + 3 * o; a.t3 += .18 * o - .15 * i; a.oE -= .08 * o; a.oD -= .08 * o; a.sorri += o; a.boc += .5 * o; }],
  // balança os dois braços de um lado para o outro, como quem espera a vez
  bracos: [2.7, (a, u, l) => { const e = janela(u, 0, .35, 1.95, 2.5), g = l * Math.sin(u * TAU / .92), h = l * Math.sin(u * TAU / .92 + .7); a.brA += (-.10 - .24 * g) * e; a.beA += (-.10 + .24 * g) * e; a.lat += 5 * h * e; a.rol += .028 * h * e; a.agacha += 3 * Math.abs(g) * e; a.ox += .35 * h * e; a.yaw += .22 * h * e; a.boc += .7 * e; a.sorri += e; }],
  // olha para a própria coroa e dá uma ajeitada
  coroa: [2.4, (a, u) => { const o = janela(u, 0, .12, 1.35, 1.5), e = janela(u, .12, .40, 1.5, 1.9), t = entre(u, .70, .80) ? 1 : 0; a.oy -= 1.05 * o; a.ox += .10 * o; a.pitch -= .30 * e; a.sE += .9 * e; a.sD += .9 * e; a.hy += t ? -26 : 2 * e; a.boc += .7 * janela(u, .95, 1.15, 1.9, 2.3); a.sorri += janela(u, .95, 1.15, 1.9, 2.3); }],
  // olha para quem joga, chega perto e ergue as sobrancelhas
  amigo: [2.2, (a, u, l) => { const e = janela(u, .05, .35, 1.6, 2.1); a.ox *= 1 - e; a.oy *= 1 - e; a.yaw *= 1 - e; a.pitch += .16 * e; a.hy += 3 * e; a.rol += .060 * l * e; a.boc += e; a.sorri += e; a.iri += .5 * e; const o = janela(u, .55, .7, 1.2, 1.4); a.sE += o; a.sD += o; }],
};
export const NCENAS = Object.keys(CENAS);
// Olhos que passeiam, piscadas, a orelha que se mexe sozinha e as pequenas cenas: só no parado, em horas sorteadas.
function vidaPropria(a, s) {
  const o = s.olhar, c = s.cena, n = c.nome ? .25 : 1; a.ox += (o.x + o.dx) * n; a.oy += (o.y + o.dy) * n; a.yaw += o.x * .30 * n; a.pitch += o.y * .22 * n; a.rol += o.x * .012 * n;
  const f = s.orelha, q = s.t - f.em; if (!c.nome && q >= 0 && q < .5) { const v = Math.sin(lim(q / .5) * TAU) * .20 * (1 - q); if (f.lado < 0) { a.oE += v; a.oE2 += v; a.abE += .5 * Math.sin(lim(q / .3) * Math.PI); } else { a.oD += v; a.oD2 += v; a.abD += .5 * Math.sin(lim(q / .3) * Math.PI); } }
  if (c.nome) CENAS[c.nome][1](a, s.t - c.em, c.lado);
}

// Depois do bocejo: olho pesado e orelha caída. A cabeça vai descendo, ele quase dorme, leva um sustinho e volta a cochilar, até alguém tocar na tela.
function sono(a, s) {
  const q = (s.u + 1.2) % 8.4, cai = vai(q, 1.4, 5.6) * (1 - vai(q, 5.72, 5.86)), acorda = janela(q, 5.72, 5.84, 6.5, 7.6);
  a.resp *= 1.3; a.lat *= .6; a.yaw *= .4; a.hy += 6 + 10 * cai - 8 * acorda; a.pitch += .26 + .34 * cai - .36 * acorda; a.rol += .030 + .045 * cai - .03 * acorda; a.agacha = 2 + 4 * cai;
  a.pE = a.pD = lim(.46 + .54 * vai(q, 1.8, 4.4) * (q < 5.72 ? 1 : 0) - .46 * acorda); a.sE = a.sD = -.15 + 1.05 * acorda; a.aE = a.aD = -.14 * (1 - acorda); a.iri = -.4 * acorda; a.oy = .30 * (1 - acorda); a.ox = .5 * acorda * Math.sin((q - 5.8) * 5);
  const o = -.22 - .05 * cai + .34 * acorda; a.oE += o; a.oD += o; a.oE2 += o * 1.4; a.oD2 += o * 1.4; a.abE = a.abD = .6 - 1.1 * acorda; a.t3 += .22 * (1 - acorda);
}

export const REACOES = {
  idle: { dur: Infinity, faz(a, s) { parado(a, s); if (s.tom.sono) return sono(a, s); if (s.vida && !s.tom.ginga) vidaPropria(a, s); if (s.tom.sorri) { a.sorri = 1; a.boc = Math.max(a.boc, .5); } if (s.tom.ginga) { const h = suave(s.u / .8), v = Math.sin(s.u * 3.1); a.lat += 6 * h * v; a.rol -= .05 * h * v; a.yaw += .15 * h * v; a.agacha += 4 * h * Math.abs(v); a.oE += .10 * h * Math.sin(s.u * 6.2); a.oD += .10 * h * Math.sin(s.u * 6.2); a.boc = .6 * h; } } },

  // Olhando as fitas: a cabeça desce para a máquina e acompanha a fita que vai parar.
  root: { dur: Infinity, faz(a, s) {
    parado(a, s); const e = vai(s.u, 0, .26), c = s.coluna - 1;
    a.pitch = .74 * e; a.oy = 1.12 * e; a.ox = .62 * c * e; a.yaw = .55 * c * e; a.rol = .035 * c * e; a.lat = 5 * c * e; a.hy = 5 * e; a.iri = .15 * e;
    a.sE = a.sD = .25 * e; a.oE = a.oD = .06 * e; a.abE = a.abD = -.45 * e; a.oE2 = a.oD2 = .08 * e; a.t1 = a.t1 * .5 - .08 * c; a.t3 = a.t3 * .6 - .16 * e;
  } },

  // Quase: puxa o ar, abre as orelhas, ergue a mão e se debruça sobre a última fita. Os olhos chegam lá antes da cabeça.
  quase: { dur: 2.1, mao: 1, faz(a, s) {
    parado(a, s); const u = s.u, ar = janela(u, 0, .16, .30, .50), vem = vai(u, .30, .62), fim = 1 - vai(u, 1.80, 2.1), v = vem * fim, o = vai(u, .20, .36) * fim, tenso = vai(u, .5, 1.8) * fim;
    a.resp = mist(1.6 * ar, .2, vem); a.hy = -10 * ar + 9 * v; a.agacha = -5 * ar + 5 * v; a.est = .45 * ar - .12 * v; a.pitch = -.35 * ar + .66 * v; a.yaw = .46 * v; a.lat = (9 + 4 * tenso) * v; a.rol = .048 * v;
    a.oy = -.15 * ar + .88 * o; a.ox = .70 * o; a.iri = -.75 * ar + (.2 + .4 * tenso) * v; a.sE = a.sD = 1.25 * ar + (.95 + .25 * tenso) * v; a.aE = a.aD = -.10 * v; a.susto = .9 * ar + (.42 + .2 * tenso) * v;
    a.oE = a.oD = .30 * ar + (.18 + .09 * tenso) * v; a.oE2 = a.oD2 = .34 * ar + (.21 + .11 * tenso) * v; a.abE = a.abD = -1 * ar - (.8 + .25 * tenso) * v;
    a.t1 = -.10 * ar + .10 * v; a.t2 = -.05 * v; a.t3 = -.35 * ar - (.60 + .35 * tenso) * v; a.br = a.be = u > .04 && u < 1.86 ? 1 : 0; a.brA = -.34 * ar - (.12 + .14 * tenso) * v; a.beA = -.30 * ar - (.02 + .10 * tenso) * v;
  } },

  // Roendo a unha: o suspense mais demorado. A tromba sai da frente, a mão vai à boca e ele morde devagar; olha para quem joga e volta a morder.
  unha: { dur: 3.3, faz(a, s) {
    parado(a, s); const u = s.u, fim = 1 - vai(u, 2.96, 3.3), o = vai(u, 0, .10) * fim, e = vai(u, .10, .50) * fim, tr = vai(u, 0, .16) * (1 - vai(u, 2.92, 3.2)), voce = janela(u, 1.66, 1.78, 2.22, 2.34), m = Math.max(arco(voo(u, .72, .40)), arco(voo(u, 1.22, .40)), arco(voo(u, 2.44, .40)));
    a.roi = u > .24 && u < 2.88 ? 1 : 0; a.mord = m;
    a.pitch = (.46 - .16 * voce) * e + .16 * m; a.hy = 8 * e + 3 * m; a.yaw = .30 * e; a.rol = (-.030 - .012 * m) * e; a.lat = 4 * e; a.agacha = (6 + 2 * m) * e; a.est = -.20 * e; a.resp = .4 * e; a.golaY = -3 * e;
    a.ox = mist(.72, .05, voce) * o; a.oy = mist(.82, -.10, voce) * o; a.iri = -.25 * e; a.sE = a.sD = (.55 + .35 * voce - .15 * m) * e; a.aE = a.aD = -.52 * e; a.triste = u > .16 && u < 3.05 ? 1 : 0; a.aberta = (.52 - .34 * m) * vai(u, .32, .46) * (1 - vai(u, 2.88, 3.02));
    a.oE = a.oD = -.10 * e + .09 * m; a.oE2 = a.oD2 = -.16 * e + .12 * m; a.abE = a.abD = .35 * e; a.t1 = a.t1 * .4 + (.52 - .04 * m) * tr; a.t2 = a.t2 * .4 + (.85 - .08 * m) * tr; a.t3 = a.t3 * .4 + (.90 - .22 * m) * tr;
  } },

  // Não aguento olhar: ele tapa os olhos com as orelhas (a testa e a tromba continuam à vista), abre uma fresta para espiar a última fita com os dois olhos, tapa de novo e espia outra vez, mais aberto.
  orelhas: { dur: 3.2, faz(a, s) {
    parado(a, s); const u = s.u, ar = janela(u, 0, .08, .14, .26), fim = 1 - vai(u, 2.84, 2.98), e = vai(u, .14, .34) * fim, um = janela(u, .58, .70, 1.16, 1.24), dois = janela(u, 1.82, 1.96, 2.70, 2.84), ve = Math.max(um, dois), aperta = Math.max(arco(voo(u, .30, .26)), arco(voo(u, 1.26, .28)));
    const e2 = vai(u, .18, .38) * fim; a.dE = a.dE2 = e * (TAPA - .090 * um - .130 * dois); a.dD = a.dD2 = e2 * (TAPA - .090 * um - .130 * dois); a.dE2 += .02 * aperta; a.dD2 += .02 * aperta;
    a.oE = a.oD = .26 * ar - (.05 + .10 * aperta) * e; a.oE2 = a.oD2 = .30 * ar - (.05 + .12 * aperta) * e; a.abE = a.abD = -1 * ar;
    a.hy = -9 * ar + (7 + 4 * aperta - 3 * ve) * e; a.agacha = -5 * ar + (7 + 5 * aperta - 2 * ve) * e; a.est = .4 * ar - (.22 + .22 * aperta) * e; a.pitch = -.3 * ar + (.34 + .20 * aperta + .10 * ve) * e; a.golaY = -5 * e;
    a.yaw = (.08 + .06 * ve) * e; a.rol = (.030 * um - .035 * aperta) * s.lado * e; a.lat = 4 * um * s.lado * e; a.resp = 1.5 * ar + .3 * e;
    a.ox = (.10 + .62 * ve) * e; a.oy = (.20 + .66 * ve) * e; a.iri = -.6 * ar + (.15 - .45 * ve) * e; a.sE = a.sD = 1.2 * ar + (.15 + .85 * ve) * e; a.aE = a.aD = -.40 * e; a.pE = a.pD = e > .5 && ve < .35 ? 1 : 0; a.susto = .85 * ar; a.triste = u > .20 && u < 2.96 ? 1 : 0; a.aberta = (.40 - .16 * ve) * vai(u, .24, .36) * fim;
    a.t1 = a.t1 * .5 + .06 * e; a.t2 *= .5; a.t3 = a.t3 * .5 - .35 * ar + (.42 - .50 * ve) * e; a.brA = .10 * e;
  } },

  // Prêmio: agacha, dois pulinhos para os lados, orelhas batendo, tromba balançando e as mãos abertas.
  happy: { dur: 1.7, mao: 1, faz(a, s) {
    parado(a, s); const u = s.u, l = s.lado, f = 1 - vai(u, 1.3, 1.7), pre = u < .10, g = s.tom.forca, A = voo(u, .10, .38), B = voo(u, .56, .32), d = (A < 1 ? 2 * A - 1 : 1 - 2 * B) * l * (1 - vai(u, .90, 1.2));
    s.pulo = Math.max(pulo(u, .10, .38, 28 * g), pulo(u, .56, .32, 16 * g)); s.vao = 10 * l * (A - B);
    a.agacha = pre ? 13 : entre(u, .48, .56) ? 12 : entre(u, .88, .96) ? 7 : 0; a.est = pre ? -.4 : 0; a.pitch = pre ? .40 : -.42 * f; a.hy = pre ? 5 : -3 * f;
    a.rol = .085 * d; a.yaw = .36 * d; a.ox = (u < .34 ? .45 : u < .78 ? -.45 : 0) * l * f;
    a.aberta = (u > .05 ? 1 : 0) * f; a.boc = u > .08 ? f : 0; a.iri = u > .08 ? .5 * f : 0; a.sE = a.sD = pre ? -.4 : .85 * f; a.pE = a.pD = pre ? 1 : 0;
    a.t1 = (.05 - .18 * d) * f; a.t2 = -.10 * d * f; a.t3 = -.26 * f;
    const o = (entre(u, .10, .30) ? .17 : entre(u, .30, .50) ? -.13 : entre(u, .56, .73) ? .15 : entre(u, .73, .92) ? -.09 : 0); a.oE = a.oD = o; a.oE2 = a.oD2 = o * 1.15; a.abE = a.abD = -.5 * f;
    a.br = u > .05 && u < 1.24 ? 1 : 0; a.be = u > .05 && u < 1.12 ? 1 : 0; a.brA = (-.05 - .20 * arco(A) - .14 * arco(B)) * f; a.beA = (-.05 - .14 * arco(A) - .20 * arco(B)) * f;
  } },

  // Prêmio grande: os dois braços erguidos socando o ar, dois ou três pulos altos de um lado para o outro, coroa saltando e capa abrindo.
  cheer: { dur: 2.0, mao: 2, faz(a, s) {
    parado(a, s); const n = s.tom.forca > 1.2 ? 3 : 2, u = s.u, P = .60, V = .51, ini = .14, fimP = ini + n * P, f = 1 - vai(u, fimP + .22, fimP + .62), pre = u < ini, k = Math.floor((u - ini) / P), no = !pre && k < n, q = no ? u - ini - k * P : 0, w = lim(q / V), l = s.lado;
    const X = n === 3 ? [0, 1, -1, 0] : [0, 1, 0], D = l * (no ? Math.sign(X[k + 1] - X[k]) : pre ? 1 : 0), d = no ? D * (2 * w - 1) : -.8 * D;
    s.pulo = no ? pulo(q, 0, V, [84, 68, 50][k] * lim(s.tom.forca, .8, 1.12)) : 0; s.vao = no ? 14 * l * mist(X[k], X[k + 1], w) : 0; REACOES.cheer.dur = fimP + .66;
    a.agacha = pre ? 18 : no ? (q > V ? 15 : q > .11 && q < .34 ? 10 : -5) : u < fimP + .08 ? 9 : 0; a.est = pre ? -.55 : 0; a.pitch = pre ? .5 : -.60 * f; a.hy = pre ? 8 : -4 * f; a.pE = a.pD = pre ? 1 : 0;
    a.rol = .090 * d; a.yaw = .40 * d; a.aberta = (u > .08 ? 1.08 : 0) * f; a.boc = u > .1 ? f : 0; a.iri = u > .1 ? .6 * f : 0; a.sE = a.sD = pre ? -.5 : 1.05 * f;
    a.t1 = pre ? .1 : -.22 * d; a.t2 = -.14 * d; a.t3 = (pre ? .2 : -.22) * f;
    const o = no ? (q < .21 ? .15 : q < .47 ? .06 : -.18) : 0; a.oE = a.oD = o; a.oE2 = a.oD2 = o * 1.2; a.abE = a.abD = pre ? .5 : -.7 * f;
    a.br = a.be = u > .07 && u < fimP + .40 ? 2 : 0; a.brA = no ? .34 - .44 * arco(w) : .26 * f; a.beA = no ? .28 - .34 * arco(w) : .22 * f;
  } },

  // Ganhou joia, escudo ou carimbo, sem dinheiro: puxa a mão erguida para baixo uma vez, com vontade e de olho fechado, e sorri para quem joga.
  punho: { dur: 1.75, mao: 2, faz(a, s) {
    parado(a, s); const u = s.u, olha = janela(u, 0, .08, .16, .26), puxa = vai(u, .34, .44) * (1 - vai(u, 1.32, 1.55)), bate = arco(voo(u, .36, .30)), f = 1 - vai(u, 1.36, 1.75), v = janela(u, .74, .90, 1.36, 1.60);
    a.br = u > .06 && u < 1.42 ? 2 : 0; a.brA = -.06 * (1 - puxa) + .50 * puxa + .16 * bate; a.brE = -.34 * puxa - .14 * bate; a.brM = -.10 * puxa;
    a.agacha = (entre(u, .02, .12) ? 8 : 0) - 5 * janela(u, .14, .24, .32, .40) + 14 * bate + 2 * puxa; a.est = .25 * janela(u, .14, .24, .32, .40) - .45 * bate; a.hy = 3 * olha - 5 * janela(u, .16, .26, .32, .42) + 9 * bate; a.pitch = .55 * olha + .42 * bate - .12 * v; a.oy = .95 * olha * (1 - puxa);
    a.rol = .055 * puxa + .040 * v; a.lat = 6 * puxa; a.yaw = -.12 * puxa; a.pE = a.pD = entre(u, .38, .62) ? 1 : 0; a.sE = a.sD = .5 * v + .3 * f - .3 * bate; a.aberta = .95 * janela(u, .20, .30, .66, .82); a.sorri = u > .28 ? f : 0; a.boc = u > .28 ? f : 0; a.iri = .4 * v;
    a.oE = a.oD = .15 * janela(u, .14, .24, .34, .44) - .10 * bate; a.oE2 = a.oD2 = 1.2 * a.oE; a.abE = a.abD = -.35 * puxa; a.t1 = -.10 * puxa; a.t3 = -.24 * f;
  } },

  // Três prêmios seguidos: a mão vai para trás da orelha, ele pende para quem joga e pede mais barulho; ouve, aprova e pula.
  plateia: { dur: 2.7, mao: 2, faz(a, s) {
    parado(a, s); const u = s.u, e = janela(u, .06, .26, 1.52, 1.72), abre_ = Math.max(arco(voo(u, .52, .34)), arco(voo(u, .98, .34))), A = voo(u, 1.80, .42), f = janela(u, 1.60, 1.76, 2.34, 2.70); s.pulo = pulo(u, 1.80, .42, 40 * lim(s.tom.forca, .8, 1.3));
    a.br = u > .04 && u < 2.36 ? 2 : 0; a.brA = .10 * e + (.24 - .36 * arco(A)) * f; a.brE = -.10 * e; a.brM = -.10 * e - .12 * abre_;
    a.lat = 13 * e; a.rol = (.115 + .030 * abre_) * e + .045 * (1 - 2 * A) * f; a.yaw = -.42 * e; a.hx = 3 * e; a.hy = (3 + 3 * abre_) * e - 3 * f; a.agacha = 5 * e + (entre(u, 1.70, 1.80) ? 13 : entre(u, 2.22, 2.32) ? 9 : 0); a.pitch = -.10 * e - .40 * f;
    a.ox = .85 * e; a.oy = -.30 * e; a.sE = a.sD = (.6 + .5 * abre_) * e + .8 * f; a.sorri = Math.max(e, f); a.boc = .55 * e + f; a.aberta = 1.05 * f; a.iri = .5 * f;
    a.oD = (.17 + .11 * abre_) * e + .12 * f; a.oD2 = (.20 + .20 * abre_) * e + .14 * f; a.abD = -(.9 + .8 * abre_) * e - .5 * f; a.oE = -.13 * e + .12 * f; a.oE2 = -.18 * e + .14 * f; a.abE = .3 * e - .5 * f; a.t1 = -.14 * e; a.t2 = -.08 * e; a.t3 = -.30 * Math.max(e, f);
  } },

  // O maior prêmio de todos: a dança dele, em tempos de 0,42 s. Quatro passos de lado com a coroa saltando em cada um, duas palmas com as orelhas e um salto alto de braços erguidos, com a coroa caindo de volta no lugar.
  danca: { dur: 4.1, mao: 2, faz(a, s) {
    parado(a, s); const u = s.u, l = s.lado, T = .42, ini = .16, k = Math.floor((u - ini) / T), q = u - ini - k * T, w = lim(q / T), P = ini + 4 * T, G = P + 2 * T, passos = entre(u, ini, P), palmas = entre(u, P, G), fim = 1 - vai(u, 3.62, 4.05), bate = Math.exp(-(((w - .02) / .16) ** 2)) + Math.exp(-(((w - 1.02) / .16) ** 2));
    const lado = l * (k % 2 ? -1 : 1), vira = mist(-lado, lado, suave(w / .55)), S = voo(u, G + .14, .62), pre = u < ini || entre(u, G, G + .14);
    a.br = a.be = u > .06 && u < 3.66 ? 2 : 0; a.aberta = u > .10 ? 1.05 * fim : 0; a.boc = u > .12 ? fim : 0; a.iri = u > .12 ? .55 * fim : 0; a.sE = a.sD = .95 * fim; a.t3 = -.20 * fim; a.abE = a.abD = -.6 * fim;
    if (pre) { a.agacha = 17; a.est = -.5; a.pitch = .45; a.hy = 7; a.pE = a.pD = u < ini ? 1 : 0; a.sE = a.sD = -.4; a.brA = a.beA = .30; }
    else if (passos) { // o quadril vai para um lado e a cabeça responde para o outro; pisa na batida e a coroa salta
      s.pulo = pulo(q, .05, T - .10, 26); s.vao = 17 * mist(k ? -lado : 0, lado, suave(voo(q, .05, T - .10))); a.lat = 24 * vira; a.agacha = 14 * bate - 3; a.rol = -.150 * vira; a.yaw = .70 * vira; a.ox = .5 * vira; a.hy = 6 * bate; a.pitch = -.35 + .30 * bate; a.coY = -36 * arco(w); a.coR = .14 * vira; a.brA = .26 * bate - .26 * vira; a.beA = .26 * bate + .26 * vira; a.brE = -.22 * vira; a.beE = .22 * vira; a.brM = -.16 * vira; a.beM = .16 * vira; a.t1 = .30 * vira; a.t2 = .22 * vira; a.oE = a.oD = .16 - .30 * bate; a.oE2 = a.oD2 = .20 - .40 * bate;
    } else if (palmas) { // as duas orelhas abrem para trás e batem na frente do rosto, em cima do tempo
      const f = janela(w, .08, .16, .50, .58); s.pulo = pulo(q, .10, .26, 20); s.vao = k === 4 ? -17 * l * (1 - suave(voo(q, .10, .26))) : 0; a.dE = a.dD = 1.02 * f; a.dE2 = a.dD2 = 1.06 * f; a.oE = a.oD = .22 * (1 - f) - .08 * f; a.oE2 = a.oD2 = .28 * (1 - f) - .08 * f; a.abE = a.abD = -1.2 * (1 - f); a.agacha = 13 * (1 - f) - 5 * f; a.hy = 4 * (1 - f) - 5 * f; a.pitch = -.20; a.coY = -26 * arco(lim((w - .56) / .44)); a.pE = a.pD = f > .5 ? 1 : 0; a.rol = .050 * lado; a.brA = a.beA = .34 - .40 * f; a.lat = 0;
    } else { const pousa = entre(u, G + .76, G + .88), pose = vai(u, G + .60, G + .90) * fim; s.pulo = pulo(u, G + .14, .62, 88 * lim(s.tom.forca, .9, 1.1)); s.vao = 0; a.agacha = S < 1 ? -5 : pousa ? 18 : 0; a.pitch = -.70 * fim; a.hy = -5 * fim; a.rol = -.075 * pose * l; a.lat = -6 * pose * l; a.yaw = -.18 * pose * l; a.brA = (.24 - .42 * arco(S)) * fim; a.beA = (.20 - .38 * arco(S)) * fim; a.coY = -36 * arco(lim(S * 1.05)); a.oE = a.oD = (S < .45 ? .18 : S < 1 ? -.20 : .10) * fim; a.oE2 = a.oD2 = 1.25 * a.oE; a.abE = a.abD = -.8 * fim; }
  } },

  // Sem prêmio: orelhas caem, tromba escorre, suspira e já olha para você de novo.
  sad: { dur: 1.25, faz(a, s) {
    parado(a, s); const u = s.u, l = s.lado, e = janela(u, 0, .12, .92, 1.25), volta = vai(u, .58, .76), o = vai(u, .50, .60);
    a.pitch = mist(.50, .12, volta) * e; a.hy = 9 * e; a.rol = -.050 * l * e; a.agacha = 7 * e; a.est = -.45 * e; a.lat = -3 * l * e; a.yaw = -.16 * l * e; a.resp = -1.2 * e; a.golaY = 5 * e; a.brA = .07 * e;
    a.sE = a.sD = .10 * e; a.aE = a.aD = -.46 * e; a.triste = e; a.iri = .8 * e; a.pE = a.pD = mist(.44, .22, volta) * e; a.oy = mist(.62, -.05, o) * e;
    a.oE = a.oD = -.24 * e; a.oE2 = a.oD2 = -.34 * e; a.abE = a.abD = .75 * e; a.t1 = .10 * e; a.t2 = .10 * e; a.t3 = .62 * e;
  } },

  // Vilão: susto curto, um pulinho no lugar, orelhas abertas, as duas mãos abertas.
  surprise: { dur: 1.1, mao: 1, faz(a, s) {
    parado(a, s); const u = s.u, e = janela(u, 0, .06, .76, 1.05); s.pulo = pulo(u, .02, .30, 24);
    a.pitch = -.55 * e; a.hy = -9 * e; a.est = .3 * e; a.rol = -.045 * e; a.susto = e; a.iri = -1 * janela(u, 0, .05, .45, .75); a.sE = a.sD = 1.35 * e; a.oE = a.oD = .30 * e; a.oE2 = a.oD2 = .36 * e; a.abE = a.abD = -1.1 * e; a.t1 = -.14 * e; a.t3 = -.58 * e; a.agacha = entre(u, .32, .40) ? 9 : 0; a.oy = .3 * e; a.br = a.be = u > .01 && u < .70 ? 1 : 0; a.brA = -.42 * e; a.beA = -.36 * e;
  } },

  // ---- gestos pequenos, entre os giros ----
  // Ele nunca pisca com um olho só (dono, 31/12: "a piscada com 1 olho só é mt estranha"): quando fecha, fecha os dois.
  // Torcida: olha para a slot e dá dois pulinhos, o primeiro com um braço erguido e o segundo com os dois.
  torce: { dur: 2.1, faz(a, s) {
    parado(a, s); const u = s.u, l = s.lado, olha = janela(u, 0, .2, .42, .55), f = 1 - vai(u, 1.75, 2.1), A = voo(u, .52, .38), B = voo(u, 1.0, .38), d = (A < 1 ? 2 * A - 1 : 1 - 2 * B) * l * vai(u, .38, .50) * (1 - vai(u, 1.38, 1.6)); s.pulo = Math.max(pulo(u, .52, .38, 26), pulo(u, 1.0, .38, 24)); s.vao = 9 * l * (A - B); a.agacha = entre(u, .43, .52) || entre(u, .90, 1.0) || entre(u, 1.38, 1.46) ? 10 : 0;
    a.pitch = .7 * olha - .35 * (1 - olha) * f; a.oy = 1.05 * olha; a.hy = 5 * olha; a.br = u > .42 && u < 1.6 ? 2 : 0; a.be = u > .88 && u < 1.6 ? 2 : 0; a.brA = u > .42 ? (.30 - .36 * (arco(A) + arco(B))) * f : 0; a.beA = u > .88 ? (.28 - .34 * arco(B)) * f : 0; a.aberta = u > .5 ? .8 * f : 0; a.boc = u > .5 ? .9 * f : 0; a.sE = a.sD = .6 * f; a.rol = .075 * d; a.yaw = .3 * d; a.t1 = -.18 * d; a.t3 = -.22 * f; a.abE = a.abD = -.4 * f;
  } },
  // Expectativa: inclina para a slot e acompanha de um lado ao outro.
  espera: { dur: 1.5, faz(a, s) { parado(a, s); const u = s.u, h = janela(u, 0, .24, 1.12, 1.42), g = Math.sin(u * 4.4) * s.lado, o = Math.sin(u * 4.4 + .45) * s.lado; a.pitch = .68 * h; a.oy = 1.05 * h; a.ox = .6 * o * h; a.yaw = .45 * g * h; a.rol = .03 * g * h; a.hy = 5 * h; a.sE = a.sD = .35 * h; a.t3 = -.20 * h; a.abE = a.abD = -.35 * h; } },
  // Voltou uma parte da aposta: acena de leve com a cabeça, sorrindo de olho fechado.
  pisca: { dur: 1.1, faz(a, s) { parado(a, s); const u = s.u, h = arco(lim(u / .6)); a.hy = 6 * h; a.pitch = .30 * h; a.rol = .050 * h * s.lado; a.pE = a.pD = entre(u, .16, .44) ? 1 : 0; a.sE = a.sD = .5 * h; a.t1 = -.14 * h; a.t3 = -.20 * h; a.sorri = h; a.boc = .8 * h; } },
  // Voltou uma parte, depois de prêmio: aprova duas vezes com a cabeça.
  assente: { dur: 1.15, faz(a, s) { parado(a, s); const u = s.u, h = u < .9 ? Math.abs(Math.sin(u / .45 * Math.PI)) * (u < .45 ? 1 : .65) : 0, e = 1 - vai(u, .85, 1.1); a.hy = 8 * h; a.pitch = .55 * h; a.rol = .025 * s.lado * h; a.sE = a.sD = .35 * e; a.pE = a.pD = entre(u, .38, .50) ? 1 : 0; a.t3 = -.22 * h; a.sorri = e; a.boc = .7 * e; } },
  // Olha para a slot, demora um pouco e volta sorrindo para quem joga.
  olha: { dur: 1.5, faz(a, s) { parado(a, s); const u = s.u, e = janela(u, .04, .28, .80, 1.0), o = janela(u, 0, .12, .70, .80); a.pitch = .7 * e; a.oy = 1.05 * o; a.hy = 5 * e; a.yaw = -.35 * s.lado * e; a.rol = -.03 * s.lado * e; a.sE = a.sD = .25 * e; a.t3 = -.18 * e; a.pE = a.pD = entre(u, .84, .94) ? 1 : 0; a.sorri = u > .95 ? 1 : 0; a.boc = u > .95 ? .8 : 0; } },
  // Dá de ombros: os dois sobem, as mãos abrem e ele fecha os olhos um instante.
  ombro: { dur: 1.0, mao: 1, faz(a, s) { parado(a, s); const u = s.u, h = janela(u, 0, .14, .56, .84); a.agacha = -13 * h; a.hy = 6 * h; a.rol = .110 * h * s.lado; a.lat = -3 * h * s.lado; a.oE = a.oD = -.08 * h; a.oE2 = a.oD2 = -.12 * h; a.br = a.be = u > .03 && u < .66 ? 1 : 0; a.brA = -.34 * h; a.beA = -.32 * h; a.pE = a.pD = entre(u, .16, .46) ? 1 : 0; a.sE = a.sD = .8 * h; a.aE = a.aD = -.22 * h; a.triste = .8 * h; a.t1 = .08 * h; a.t3 = .25 * h; a.golaY = -9 * h; } },
  // Balança a cabeça de um lado ao outro; a tromba e as orelhas vão atrás. Termina sorrindo.
  nega: { dur: 1.6, faz(a, s) { parado(a, s); const u = s.u, h = janela(u, 0, .12, 1.00, 1.22), g = Math.sin(u / .56 * TAU) * s.lado, o = Math.sin(u / .56 * TAU + .6) * s.lado; a.ox = .55 * o * h; a.yaw = 1.85 * g * h; a.rol = .060 * g * h; a.lat = 7 * g * janela(u, 0, .12, .80, 1.00); a.pitch = .25 * h; a.hy = 4 * h; a.aE = a.aD = -.22 * h; a.triste = .9 * h; a.t1 = -.30 * g * h; a.t2 = -.20 * g * h; a.oE = a.oD = -.14 * h; a.oE2 = -.18 * h + .20 * g * h; a.oD2 = -.18 * h - .20 * g * h; a.brA = -.10 * g * janela(u, 0, .12, .66, .86); a.beA = .10 * g * janela(u, 0, .12, .70, .92); a.sorri = u > 1.2 ? 1 : 0; a.boc = u > 1.2 ? .7 : 0; } },
  // Sem prêmio, mas animado para o próximo: olha a slot e dá um pulinho.
  anima: { dur: 1.35, faz(a, s) { parado(a, s); const u = s.u, olha = janela(u, 0, .18, .32, .44), f = janela(u, .36, .46, 1.0, 1.35), A = voo(u, .42, .38); s.pulo = pulo(u, .42, .38, 22); a.agacha = entre(u, .33, .42) ? 9 : entre(u, .80, .88) ? 8 : 0; a.pitch = .7 * olha - .3 * f; a.oy = 1.05 * olha; a.hy = 5 * olha; a.br = a.be = u > .36 && u < .98 ? 2 : 0; a.brA = (.30 - .36 * arco(A)) * f; a.beA = (.27 - .33 * arco(A)) * f; a.aberta = .75 * f; a.boc = .9 * f; a.sE = a.sD = .6 * f; a.rol = .055 * (2 * A - 1) * s.lado * f; a.t1 = -.10 * f; a.t3 = -.22 * f; a.abE = a.abD = -.35 * f; } },

  // Muito tempo parado: boceja e se espreguiça com os dois braços, a tromba sai da frente, as orelhas caem e o olho fica pesado (depois dele vem `tom.sono`).
  boceja: { dur: 4.4, faz(a, s) {
    parado(a, s); const u = s.u, pesa = vai(u, 0, .60), i = janela(u, .45, 1.35, 2.15, 2.60), o = janela(u, 2.20, 2.70, 3.30, 3.90), boca = janela(u, .74, 1.24, 2.10, 2.42), sai = janela(u, .36, .74, 2.24, 2.66), cai = vai(u, 1.9, 2.8), m = Math.max(arco(voo(u, 2.95, .26)), arco(voo(u, 3.30, .26)));
    a.resp = 2.0 * i - 1.2 * o; a.hy = -9 * i + 9 * o + 5 * cai; a.pitch = .16 * pesa - .62 * i + .26 * o; a.rol = -.050 * i * s.lado + .030 * cai * s.lado; a.est = .30 * i - .22 * o; a.agacha = -5 * i + 5 * o; a.golaY = -5 * i + 3 * o;
    a.pE = a.pD = Math.max(.42 * pesa, i, m ? .62 : 0); a.sE = a.sD = .95 * i - .10 * cai; a.aE = a.aD = -.22 * i - .16 * cai; a.aberta = 1.1 * boca; a.alta = boca; a.triste = .85 * boca; a.iri = -.2 * pesa; a.oy = .30 * cai; a.boc = .9 * m;
    a.t1 = .54 * sai; a.t2 = .74 * sai; a.t3 = .40 * sai + .20 * cai; a.oE = a.oD = .16 * i - .24 * cai; a.oE2 = a.oD2 = .20 * i - .34 * cai; a.abE = a.abD = -.5 * i + .7 * cai;
    a.br = 2 * janela(u, .60, 1.25, 2.15, 2.85); a.be = 2 * janela(u, .66, 1.32, 2.20, 2.92); a.brA = -.16 * boca; a.beA = -.12 * boca;
  } },

  // Tchau: o braço sobe, o aceno nasce no cotovelo e a mão vai atrás; o corpo pende para o outro lado.
  wave: { dur: 2.0, mao: 2, faz(a, s) {
    parado(a, s); const u = s.u, e = janela(u, 0, .16, 1.60, 1.95), aceno = v => v > .18 && v < 1.62 ? -Math.sin((v - .18) * TAU * 1.5) * (1 - vai(v, 1.38, 1.62)) : 0, w = aceno(u); a.br = u > .02 && u < 1.62 ? 2 : 0; a.brA = .20 * e + .10 * w; a.brE = .33 * w; a.brM = .20 * aceno(u - .08);
    a.lat = -7 * e + 1.5 * w; a.rol = .070 * e + .022 * w; a.yaw = .25 * e; a.pitch = -.2 * e; a.hy = -2.5 * Math.abs(w); a.aberta = .8 * e; a.boc = e; a.iri = .4 * e; a.sE = a.sD = .7 * e; a.t1 = (-.20 - .05 * w) * e + a.t1; a.t3 = -.4 * e; a.oD = .20 * e; a.oD2 = .22 * e; a.oE = .05 * e; a.abE = -.4 * e; a.abD = -.1 * e;
  } },
};
// Os outros nomes que o jogo já usa caem na reação mais próxima.
const APELIDO = { tap: 'happy', dance: 'cheer', nail: 'unha' };

// o que o canvas mostra, em unidades do desenho: x, y, largura, altura. Dos dois lados cabe a capa aberta pelo braço erguido
export const VISTA = [-49, -130, 745, 780];
export function criaKing(canvas, { dados, img }, { vista = VISTA, semente = 7, vida = true } = {}) { // vida: falso para o parado sem olhar que passeia, piscada nem cenas
  const gl = canvas.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
  if (!gl) return null;
  // ---------- malha ----------
  const pecas = [], X0 = [], Y0 = [], UV = [], IDX = [];
  for (const nome of ORDEM) {
    const esp = !dados.pecas[nome], [x, y, w, h, u, v, passo, esc = 1] = dados.pecas[esp ? nome.slice(0, -1) + 'D' : nome], nx = passo ? Math.max(1, Math.round(w / passo)) : 1, ny = passo ? Math.max(1, Math.round(h / passo)) : 1, ini = X0.length;
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { X0.push(x + i * w / nx); Y0.push(y + j * h / ny); UV.push((u + i * w / nx / esc) / dados.largura, (v + j * h / ny / esc) / dados.altura); }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = ini + j * (nx + 1) + i, b = a + nx + 1; IDX.push(a, a + 1, b, b, a + 1, b + 1); }
    pecas.push({ nome, esp, ini, fim: X0.length, cx: x + w / 2, cy: y + h / 2 });
  }
  const N = X0.length, pos = new Float32Array(N * 3), peca = Object.fromEntries(pecas.map(p => [p.nome, p]));
  // capa: a altura de cada ponto no pano e o lugar dele entre a barra dourada (0) e a borda de fora (1)
  const valor = (xs, ys, v) => { let i = 1; while (i < xs.length - 1 && xs[i] < v) i++; return mist(ys[i - 1], ys[i], lim((v - xs[i - 1]) / (xs[i] - xs[i - 1]), -1, 2)); }, desce_ = new Float32Array(N), entre_ = new Float32Array(N);
  const lados = [['E', -1], ['D', 1]].map(([nome, l]) => { const bordas = [PANO.dentro, PANO.fora].map(b => Array.from({ length: NP + 1 }, (_, k) => { const y = mist(TOPO, BARRA, k / NP); return [valor(PANO.y, b, y), y]; }));
    for (const q of [peca['capa' + nome], peca['forro' + nome]]) for (let i = q.ini; i < q.fim; i++) { const y = Y0[i], d = valor(PANO.y, PANO.dentro, y), f = valor(PANO.y, PANO.fora, y); desce_[i] = lim((y - TOPO) / (BARRA - TOPO)) * NP; entre_[i] = q.nome[0] === 'f' ? .62 * suave(1 + (X0[i] - d) / 26) : lim((X0[i] - d) / (f - d), -.25, 1.15); }
    return { nome, l, canais: BRACO[nome], bordas, anda: [new Float32Array(NP * 2 + 2), new Float32Array(NP * 2 + 2)], ang: new Float64Array(6), vel: new Float64Array(6), alto: 0, velAlto: 0, giro: 0, veloz: 0, ergue: 0, puxa: 0, ombro: 0, GX: new Float32Array(NG + 1), GY: new Float32Array(NG + 1), GA: new Float32Array(NG + 1), atras: 1, naBoca: false }; });
  // forro aberto: a coluna (0 no corpo, 1 na barra dourada) e a altura no pano; braço dobrado: quanto cada ponto vai com o antebraço
  const peso = new Float32Array(N).fill(1); for (const q of [peca.asaE, peca.asaD]) { const [x, y, w, h] = dados.pecas.asaD; for (let i = q.ini; i < q.fim; i++) { entre_[i] = (X0[i] - x) / w; desce_[i] = (Y0[i] - y) / h * NP; } }
  for (const nome of ['bracoU', 'sBraco']) for (let i = peca[nome].ini; i < peca[nome].fim; i++) { const [cx, cy, nx, ny] = ROI.dobra, rx = X0[i] - ROI.cotovelo[0], ry = Y0[i] - ROI.cotovelo[1], frente = rx * ROI_X + ry * ROI_Y, volta = Math.atan2(Math.sin(Math.atan2(ry, rx) - 1.21), Math.cos(Math.atan2(ry, rx) - 1.21)), fora_ = lim(.5 + volta / 2.3), linha = Math.max(suave(.5 - ((X0[i] - cx) * nx + (Y0[i] - cy) * ny) / 16), suave((frente - 60) / 18)); peso[i] = mist(mist(fora_, suave(fora_), .4), linha, suave((Math.abs(volta) - 1.4) / .7)); }
  // tromba: a que altura da linha do meio cada ponto está preso
  const NT = 24, len = [0]; for (let i = 1; i < TROMBA.length; i++) len.push(len[i - 1] + Math.hypot(TROMBA[i][0] - TROMBA[i - 1][0], TROMBA[i][1] - TROMBA[i - 1][1]));
  const L = len.at(-1), meio = f => { const d = f * L; let i = 1; while (i < len.length - 1 && len[i] < d) i++; const k = (d - len[i - 1]) / (len[i] - len[i - 1]); return [mist(TROMBA[i - 1][0], TROMBA[i][0], k), mist(TROMBA[i - 1][1], TROMBA[i][1], k)]; };
  const eixo = Array.from({ length: NT + 1 }, (_, i) => meio(i / NT)), preso = new Float32Array(N);
  for (const nome of ['tromba', 'sTromba']) for (let i = peca[nome].ini; i < peca[nome].fim; i++) { let s = 0, w = 0; for (let k = 0; k <= NT * 3; k++) { const c = meio(k / NT / 3), q = Math.exp(-((c[0] - X0[i]) ** 2 + (c[1] - Y0[i]) ** 2) / 130); s += q * k / NT / 3; w += q; } preso[i] = w > 1e-9 ? s / w : (Y0[i] > 290 ? 1 : 0); }
  const TX = new Float32Array(NT + 1), TY = new Float32Array(NT + 1), TA = new Float32Array(NT + 1);

  // gola: a que altura da barra cada ponto está preso (0 na pedra, 1 na ponta do ombro)
  const lenG = [0]; for (let i = 1; i < GOLA.length; i++) lenG.push(lenG[i - 1] + Math.hypot(GOLA[i][0] - GOLA[i - 1][0], GOLA[i][1] - GOLA[i - 1][1]));
  const LG = lenG.at(-1), meioG = f => { const d = f * LG; let i = 1; while (i < lenG.length - 1 && lenG[i] < d) i++; const k = (d - lenG[i - 1]) / (lenG[i] - lenG[i - 1]); return [mist(GOLA[i - 1][0], GOLA[i][0], k), mist(GOLA[i - 1][1], GOLA[i][1], k)]; };
  const eixoG = Array.from({ length: NG + 1 }, (_, i) => meioG(i / NG));
  for (const nome of ['gola', 'sGola', 'golaP']) for (let i = peca[nome].ini; i < peca[nome].fim; i++) { const x = Math.max(X0[i], ESPELHO - X0[i]); let s = 0, w = 0; for (let k = 0; k <= NG * 3; k++) { const c = meioG(k / NG / 3), q = Math.exp(-((c[0] - x) ** 2 + (c[1] - Y0[i]) ** 2) / 260); s += q * k / NG / 3; w += q; } preso[i] = w > 1e-12 ? s / w : (x > 410 ? 1 : 0); }

  // ---------- WebGL ----------
  const uvs = new Float32Array(UV), indices = new Uint16Array(IDX); let bPos, fora = false;
  function prepara() {
    const sh = (tipo, src) => { const o = gl.createShader(tipo); gl.shaderSource(o, src); gl.compileShader(o); return o; }, prog = gl.createProgram();
    gl.attachShader(prog, sh(gl.VERTEX_SHADER, 'attribute vec3 p;attribute vec2 uv;uniform vec4 v;varying vec2 q;varying float a;void main(){q=uv;a=p.z;vec2 c=(p.xy-v.xy)/v.zw*2.-1.;gl_Position=vec4(c.x,-c.y,0.,1.);}'));
    // conta fina: no celular a conta média tem 10 bits e erraria meio ponto numa folha de 1024, e o desenho tremeria
    gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, '#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\nuniform sampler2D t;varying vec2 q;varying float a;void main(){gl_FragColor=texture2D(t,q)*a;}'));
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
  const s = { vida, t: 0, u: 0, pressa: 1, pulo: 0, coluna: 0, vao: 0, lado: 1, tom: { forca: 1, sorri: false, ginga: 0, bis: false, sono: 0 }, olhar: { x: 0, y: 0, dx: 0, dy: 0, salto: .8, ate: 1.4 }, orelha: { em: 2.2, lado: 1 }, porCima: false, cena: { nome: '', em: 3.2, lado: 1 } };
  const HIST = 40, hist = Object.fromEntries(NOMES.map(n => [n, new Float32Array(HIST)])); let agulha = 0;
  let humor = 'idle', piscaEm = 1.1, pisca = 9, alto = 0, velAlto = 0, queda = 0, velQueda = 0, andar = 0, velAndar = 0, vez = 0, ultima = '';
  const piscada = () => { if (pisca > 1) { pisca = 0; piscaEm = Math.max(piscaEm, s.t + 1.4); } };
  // Voltar ao parado espera a reação acabar; `ja` corta (a mão desce da boca pelo caminho de sempre).
  function play(nome, ja) { const n = REACOES[nome] ? nome : APELIDO[nome] || 'idle'; if (n === 'idle' && !ja && isFinite(REACOES[humor].dur)) return; if (n === 'root' && humor !== 'root') s.coluna = 0; queda = alto; velQueda = velAlto; humor = n; s.u = 0; s.pressa = 1; if (isFinite(REACOES[n].dur)) s.lado = vez++ % 2 ? -1 : 1; s.cena = { nome: '', em: s.t + 2.6, lado: 1 }; if ((n === 'root' || n === 'olha' || n === 'espera') && acaso() < .5) piscada(); }
  function reelStop(c) { if (humor !== 'root') return; s.coluna = Math.min(2, c + 1); v.hy += 95; v.oE -= 2.2; v.oD -= 2.2; v.t3 -= 1.6; v.golaY += 20; }

  // quanto o alto do pano já andou com o braço: 0 é a barra dourada, 1 é a borda de fora. Com a mão na boca vale o braço dobrado; no caminho, a mistura dos dois
  const NABOCA = .62, abre = g => g > 0 ? Math.sin(Math.min(g * .95, 1.75)) : .5 * g;
  const noBraco = (e, g) => { const c = Math.cos(g), n = -Math.sin(g), s = Math.max(0, abre(g)), ax = .485 * c - .875 * n, ay = .485 * n + .875 * c; return [s * (OMBRO[0] + PRESO[e] * ax - BAIXO * ay - ALTO[e]), s * Math.min(0, OMBRO[1] + PRESO[e] * ay + BAIXO * ax - TOPO)]; };
  const prende = (q, e) => { const [x, y] = noBraco(e, q.ergue), k = q.l > 0 ? lim(p.roi) : 0; if (!k) return [x, y]; const [u, w] = noBraco(e, NABOCA); return [mist(x, u, k), mist(y, w, k)]; };
  function passo(dt) {
    s.t += dt; s.u += dt * s.pressa; const r = REACOES[humor]; if (s.u >= r.dur) { humor = s.seguinte || 'idle'; s.u = 0; s.pressa = 1; }
    for (const n of NOMES) a[n] = 0; s.pulo = 0; s.vao = 0;
    if (humor === 'idle' && !s.tom.sono && s.t > s.cena.em) { if (!s.cena.nome) { const l = NCENAS.filter(n => n !== ultima); ultima = l[Math.floor(acaso() * l.length)]; s.cena = { nome: ultima, em: s.t, lado: acaso() < .5 ? -1 : 1 }; } else if (s.t - s.cena.em > CENAS[s.cena.nome][0]) s.cena = { nome: '', em: s.t + 2.4 + 3 * acaso(), lado: 1 }; }
    REACOES[humor].faz(a, s); if (s.lado < 0 && VIRA.has(humor)) vira(a, s);
    // a mão vai para a boca saindo de onde estiver, e sai dela para onde a reação seguinte pedir
    if (a.roi > .5 && p.roi < .02) s.porCima = p.br > 1.5; else if (a.roi < .5 && p.roi > .9) s.porCima = !!REACOES[humor].mao;
    // piscar vale em qualquer reação, menos na hora de arregalar os olhos
    if (s.u < (SEMPISCAR[humor] || 0)) { pisca = 9; piscaEm = Math.max(piscaEm, s.t + .2); }
    if (vida && s.t > piscaEm) { pisca = 0; piscaEm = s.t + 2.2 + 2.6 * acaso() - (acaso() < .22 ? 1.9 : 0); } pisca += dt;
    const fecha = pisca < .10 ? 1 : 0; a.pE = Math.max(a.pE, fecha); a.pD = Math.max(a.pD, fecha); if (fecha) { a.sE -= .22; a.sD -= .22; }
    if (s.t > s.olhar.ate) { const q = acaso(), x = s.olhar.x; s.olhar = q < .5 ? { x: 0, y: 0, ate: s.t + 1.6 + 1.6 * acaso() } : { x: (q < .75 ? -1 : 1) * (.55 + .4 * acaso()), y: .5 * acaso() - .1, ate: s.t + .7 + .7 * acaso() }; s.olhar.dx = s.olhar.dy = 0; s.olhar.salto = s.t + .5; if (vida && humor === 'idle' && Math.abs(s.olhar.x - x) > .5 && acaso() < .6) piscada(); }
    if (s.t > s.olhar.salto) { s.olhar.dx = .3 * acaso() - .15; s.olhar.dy = .2 * acaso() - .1; s.olhar.salto = s.t + .5 + .9 * acaso(); } // o olho vivo nunca fica cravado
    if (s.t > s.orelha.em + .6) s.orelha = { em: s.t + 1.6 + 2.6 * acaso(), lado: acaso() < .5 ? -1 : 1 };
    // o pulo é balística; se a reação troca no ar, ele termina de cair
    if (queda > 0 || velQueda > 0) { velQueda -= 1700 * dt; queda = Math.max(0, queda + velQueda * dt); if (!queda) velQueda = 0; }
    const novo = Math.max(s.pulo, queda), vel = (novo - alto) / dt, dv = lim(vel - velAlto, -900, 900), batida = novo < .01 && alto > .01 ? Math.max(0, -velAlto) : 0; alto = novo; velAlto = vel; const vaiAndar = (s.vao - andar) * Math.min(1, dt * 40); andar += vaiAndar;
    // estica na velocidade, amassa na batida; a barriga desce depois
    a.est += .9 * lim(Math.abs(vel) / 900); v.est -= batida * .030; v.pan += batida * .020 + lim(dv, -300, 300) * .010;
    // o que é mole sente o tranco do corpo: orelha, tromba, coroa, capa e gola chegam depois
    v.oE -= dv * .0052; v.oD -= dv * .0052; v.oE2 -= dv * .0080; v.oD2 -= dv * .0080; v.t2 += dv * .0012; v.t3 += dv * .0026; v.hy += dv * .16; v.golaY += dv * .10;
    a.coR = -p.rol * .35;
    // o cotovelo e a mão ficam para trás quando o braço arranca, e passam do ponto quando ele para
    for (const q of lados) { const [, , E, M] = q.canais; a[E] -= lim(q.veloz * .036, -.55, .55); a[M] -= lim((q.veloz + v[E]) * .026, -.45, .45); }
    const tarde = LADOS[s.lado > 0 ? 'D' : 'E'];
    for (const n of NOMES) { const f = hist[n], d = CANAIS[n][2] + (tarde.includes(n) ? DEPOIS : 0); f[agulha] = a[n]; if (d) a[n] = f[(agulha - d + HIST) % HIST]; } agulha = (agulha + 1) % HIST;
    const hyAntes = v.hy, latAntes = v.lat, rolAntes = v.rol, yawAntes = v.yaw;
    for (const n of NOMES) { const [w, z] = CANAIS[n]; v[n] += (w * w * (a[n] - p[n]) - 2 * z * w * v[n]) * dt; p[n] += v[n] * dt; }
    // por cima: o braço erguido espera na posição da troca até a mão chegar nela (ou sair dela)
    if (s.porCima && p.roi > .02 && (a.roi < .5) === (p.roi > ROI.cima.troca)) { p.br = 2; v.br = 0; }
    // coroa: solta da cabeça quando ela freia subindo, e volta a assentar (nunca entra na testa)
    v.coY -= lim((v.hy - hyAntes) + dv * .30, -60, 60) * -.75; if (p.coY > 0) { p.coY = 0; if (v.coY > 0) v.coY *= -.25; }
    // inércia: a cabeça arranca, e tromba, orelhas e coroa ficam para trás
    const dl = v.lat - latAntes, dr = v.rol - rolAntes, dy = v.yaw - yawAntes; v.t1 += dl * .008 + dy * .03 - dr * .12; v.t2 += dl * .006 + dy * .04 - dr * .20; v.t3 += dl * .006 + dy * .05 - dr * .32;
    v.oD += dr * .45; v.oE -= dr * .45; v.oD2 += dr * .85; v.oE2 -= dr * .85; v.coR -= dr * .5;
    const ar = lim(-velAlto / 420, -.30, 1), va = vaiAndar / dt, tranco = dl + lim(va - velAndar, -40, 40); velAndar = va;
    for (const q of lados) { const [b, A] = q.canais, br = lim(p[b], 0, 2), g = -(28 * Math.min(br, 1) + 98 * Math.max(0, br - 1)) * Math.PI / 180 + p[A], ro = q.l > 0 ? p.roi : 0; q.veloz = (g - q.giro) / dt; q.giro = g;
      // o ombro sobe com o braço e empurra a gola, que está apoiada nele: vai junto, sem atraso
      q.ombro = mist(Math.pow(lim(-g / 2.2, 0, 1.1), 1.15), .32, suave((ro - .25) / .45));
      // capa: o alto do pano está preso no braço e vai com ele na hora; o resto pende dali e chega depois. O corpo que anda deixa o pano para trás; na queda o ar abre os dois lados
      q.ergue = -g + (q.l > 0 && s.porCima ? ROI.cima.alem * Math.PI / 180 * lim(p.roi) : 0); q.puxa = mist(abre(q.ergue), abre(NABOCA), lim(ro));
      const alto_ = prende(q, 0)[0], vAlto = (alto_ - q.alto) / dt, arranco = lim(vAlto - q.velAlto, -120, 120); q.alto = alto_; q.velAlto = vAlto;
      for (let e = 0; e < 2; e++) for (let k = 0; k < 3; k++) { const i = e * 3 + k, [w, z, herda] = ELOS[k], r = e ? .94 : 1, sopro = (.008 + .009 * k) * Math.sin(s.t * .9 - k * .7 - (q.l > 0 ? 0 : 1.1) - e * .4);
        const alvo = (k ? herda * q.ang[i - 1] : (e ? .36 : .42) * q.puxa) + sopro + (e ? 1 : .5) * (.04 + .06 * k) * ar + .0022 * p.agacha * (1 - k * .5);
        q.vel[i] += (w * w * r * r * (alvo - q.ang[i]) - 2 * z * w * r * q.vel[i]) * dt - q.l * tranco * (.0042 + .0018 * k) - arranco * (.0050 + .0012 * k) + (e ? 1 : .5) * batida * .0007 * k - 700 * Math.max(0, q.ang[i] - FIMDOPANO) * dt; q.ang[i] = lim(q.ang[i] + q.vel[i] * dt, -.35, .70); } }
  }

  // quanto cada íris sai de onde está no desenho: as duas andam juntas
  const olhoX = l => LADO * p.ox + l * (NARIZ - JUNTA * (1 - .85 * lim(1.4 * Math.max(Math.abs(p.ox), Math.abs(p.oy)))));
  // ---------- forma ----------
  let X = 0, Y = 0;
  const gira = (cx, cy, g) => { const c = Math.cos(g), n = Math.sin(g), dx = X - cx, dy = Y - cy; X = cx + dx * c - dy * n; Y = cy + dx * n + dy * c; };
  const alturaLat = y => Math.pow(lim((600 - y) / 255, 0, 1.25), 1.15);
  // O que só depende do lugar do ponto no desenho parado fica pronto numa tabela: no celular a conta de cada quadro cai pela metade.
  const TR = new Float64Array(N * 8), Z0 = new Float64Array(N), FIXO = new Float64Array(N * 4), LONGE = new Float64Array(N);
  for (let i = 0; i < N; i++) { const x = X0[i], y = Y0[i], m = Math.exp(-(((y - 445) / 72) ** 2)), abaixo = suave((612 - y) / 60);
    TR.set([alturaLat(y), (x - 323) * .0040 * m, (x - 323) * .009 * Math.exp(-(((y - 415) / 80) ** 2)), -(x - 323) * .036 * abaixo, suave((612 - y) / 95), -2.6 * suave((566 - y) / 200), -.060 * Math.max(0, 612 - y), 7 * Math.exp(-(((x - 323) / 80) ** 2) - (((y - 458) / 58) ** 2))], i * 8); }
  const troncoDe = i => { const k = i * 8; X = X0[i] + p.lat * TR[k] + p.agacha * TR[k + 1] + p.resp * TR[k + 2] + p.est * TR[k + 3]; Y = Y0[i] + p.agacha * TR[k + 4] + p.resp * TR[k + 5] + p.est * TR[k + 6] + p.pan * TR[k + 7]; };
  function tronco() {
    const x = X, y = Y, h = alturaLat(y), m = Math.exp(-(((y - 445) / 72) ** 2)), b = suave((566 - y) / 200);
    X = x + p.lat * h + (x - 323) * (.0040 * p.agacha * m + .009 * p.resp * Math.exp(-(((y - 415) / 80) ** 2)) - .036 * p.est * suave((612 - y) / 60));
    Y = y + p.agacha * suave((612 - y) / 95) - 2.6 * p.resp * b - .060 * p.est * Math.max(0, 612 - y) + 7 * p.pan * Math.exp(-(((x - 323) / 80) ** 2) - (((y - 458) / 58) ** 2));
  }
  // rosto: o meio anda mais que a borda, como numa bola
  const fundo = (x, y) => Math.sqrt(Math.max(0, 1 - ((x - 323) / 116) ** 2 - ((y - 205) / 118) ** 2));
  let NX = 0, NY = 0, cR = 1, nR = 0; const ZT = fundo(325, 212);
  function cabeca(z) { const dx = 323 + (X - 323) * (1 - .030 * p.est) + p.yaw * K * z - PESCOCO[0], dy = 296 - (296 - Y) * (1 + .045 * p.est) + p.pitch * K * z - PESCOCO[1]; X = PESCOCO[0] + dx * cR - dy * nR + NX + p.hx; Y = PESCOCO[1] + dx * nR + dy * cR + NY + p.hy; }
  for (let i = 0; i < N; i++) Z0[i] = fundo(X0[i], Y0[i]);
  // orelhas: distância da raiz, quanto dela, a curva e a parte de baixo
  for (const [nome, l] of [['sombraE', -1], ['sombraD', 1], ['orelhaE', -1], ['orelhaD', 1], ['sVersoE', -1], ['sVersoD', 1], ['versoE', -1], ['versoD', 1]]) for (let i = peca[nome].ini; i < peca[nome].fim; i++) { let q = 0; for (let v = 0; v < 12; v++) q = (l * (X0[i] - 323) - valor(DOBRADA[0], DOBRADA[1], Y0[i] - PARA[1] * q)) / PARA[0]; LONGE[i] = q; const d = l * (X0[i] - 323 - l * 70), k = lim(d / 172, 0, 1.1); FIXO.set([d, k, suave(k * 1.25), suave((Y0[i] - 205) / 105)], i * 4); }
  // rosto: bochecha, canto da boca e queixo
  for (let i = peca.rosto.ini; i < peca.rosto.fim; i++) { const x = X0[i], y = Y0[i], e = x < 323, cx = (x - (e ? 282 : 364)) / 25; FIXO.set([Math.exp(-cx * cx - ((y - 227) / 15) ** 2), Math.exp(-(((x - (e ? 266 : 382)) / 26) ** 2) - (((y - 256) / 24) ** 2)), suave((y - 256) / 46), e ? -1 : 1], i * 4); }
  const FI = Math.PI / 180, manso = (g, alto, baixo) => g > 0 ? alto * Math.tanh(g / alto) : baixo * Math.tanh(g / baixo); // orelha tem fim de curso

  // orelha fechando: até onde ela já deu a volta, a cada 8 unidades da raiz para a ponta (para o lado, para a frente e o ângulo)
  const PV = 8, NV = 24, dobras = [0, 1].map(() => ({ f: 0, x: new Float64Array(NV + 1), z: new Float64Array(NV + 1), g: new Float64Array(NV + 1), poe(a, b) {
    a = lim(a, -.12, 1.10); b = lim(b, -.12, 1.10); if (Math.abs(a) + Math.abs(b) < .004) { this.f = 0; return; } this.f = lim(a); let g = 0;
    for (let i = 1; i <= NV; i++) { const s = i * PV, n = FECHA * (a * suave(s / VOLTA) + (b - a) * suave((s - 20) / 130)); this.x[i] = this.x[i - 1] + PV * (Math.cos(n) + Math.cos(g)) / 2; this.z[i] = this.z[i - 1] + PV * (Math.sin(n) + Math.sin(g)) / 2; this.g[i] = g = n; } } }));

  function forma() {
    const sobe = -alto; cR = Math.cos(p.rol); nR = Math.sin(p.rol); X = PESCOCO[0]; Y = PESCOCO[1]; tronco(); NX = X - PESCOCO[0]; NY = Y - PESCOCO[1];
    // peça que não aparece agora (`ve` falso) sai de cena uma vez e não custa mais nada
    const cada = (nome, f, ve = true) => { const q = peca[nome]; if (!ve) { if (!q.sumida) { pos.fill(0, q.ini * 3, q.fim * 3); q.sumida = true; } return; } q.sumida = false;
      for (let i = q.ini, j = i * 3; i < q.fim; i++, j += 3) { X = X0[i]; Y = Y0[i]; const al = f(i, q); pos[j] = (q.esp ? ESPELHO - X : X) + andar; pos[j + 1] = Y + sobe; pos[j + 2] = al === undefined ? 1 : al; } };
    // sombra macia do corpo: o alto dela vai com a cabeça e com a coroa, para não sobrar uma coroa escura atrás quando ele se abaixa
    cada('sombra', () => { const y = Y, c = suave((270 - y) / 90), sx = X + p.lat * .7 * alturaLat(y), sy = y + p.agacha * .5; if (c) { cabeca(-.1); X = mist(sx, X, c); Y = mist(sy, Y, c) + p.coY * suave((150 - y) / 30); } else { X = sx; Y = sy; } Y += 13 + alto * .25; });
    // orelhas: a frente fica atrás da cabeça; o verso só existe quando ela fecha, e passa por cima do rosto
    dobras[0].poe(p.dE, p.dE2); dobras[1].poe(p.dD, p.dD2);
    const orelha = (nome, l, cai, tras) => { const D = dobras[l < 0 ? 0 : 1], f = D.f, o1 = l < 0 ? p.oE : p.oD, o2 = l < 0 ? p.oE2 : p.oD2, ab = l < 0 ? p.abE : p.abD; cada(nome, i => {
      const rx = 323 + l * 70, ry = 176, k = FIXO[i * 4 + 1], k2 = FIXO[i * 4 + 2], baixo = FIXO[i * 4 + 3]; let d = FIXO[i * 4], al, z = -.30;
      if (f) { const q = LONGE[i]; if (q > 0) { const j = Math.min(NV - 1, q / PV | 0), u = q / PV - j, g = 1 + mist(D.z[j], D.z[j + 1], u) / OLHAR, m = mist(D.x[j], D.x[j + 1], u) - q; d = (l * (X - 323) + PARA[0] * m) * g - 70; Y = 205 + (Y + PARA[1] * m - 205) * g; Y += .9 * f * Math.max(0, SOBCOROA - Y); al = suave((mist(D.g[j], D.g[j + 1], u) - 1.35) / .30); z += 1.25 * f * suave(q / 60); } else al = 0; if (!tras) al = cai ? 1 - lim(f * 1.6) : 1 - al; }
      X = rx + l * (d > 0 ? d * (1 - .15 * ab * k2 + .09 * l * p.yaw) : d); Y += -7 * ab * k * (1 - baixo) * -1 + 5 * ab * baixo * k; X += l * 9 * (o2 - o1) * baixo * (1 - k) * 2;
      gira(rx, ry, -l * manso(mist(o1, o2, k), .30, .52) * (.25 + .75 * k2) * (1 - 1.5 * f)); cabeca(z); if (tras > 1) { X -= l * 5; Y += 9; al *= suave((f - .5) / .4); } Y += cai && cai + alto * .25; return al;
    }, !tras || f > .5); };
    orelha('sombraE', -1, 13); orelha('sombraD', 1, 13); orelha('orelhaE', -1, 0); orelha('orelhaD', 1, 0);
    cada('corpo', troncoDe);
    // um lado inteiro: capa, forro, braço e a parte dele na gola
    const lado = q => {
    const S = q.nome, dir = q.l > 0, [bR, bA, bE, bM] = q.canais.map(n => p[n]), ergue = q.ergue, br = lim(bR, 0, 2), ox = OMBRO[0], oy = OMBRO[1]; X = ox; Y = oy; tronco(); const ombro = 11 * suave(br / 1.1) * (1 - suave((br - 1.35) / .65)), ddx = X - ox - .15 * ombro, ddy = Y - oy - ombro;
    // o pano pende da parte de baixo do braço solto: o que ficaria por cima dele não aparece
    const bX = .485 * Math.cos(ergue) + .875 * Math.sin(ergue), bY = -.485 * Math.sin(ergue) + .875 * Math.cos(ergue), vale = dir ? 1 - lim(p.roi * 3) : 1, sobBraco = () => { const x = X - ox - ddx, y = Y - oy - ddy, t = x * bX + y * bY, d = x * bY - y * bX; return 1 - vale * suave((d - 3) / 9) * suave((t + 6) / 12) * (1 - suave((t - 88) / 16)); };
    // capa: soma o giro de cada elo, do ombro para a barra. A borda de fora ainda escorrega um pouco ao longo do braço
    for (let e = 0; e < 2; e++) { const o = q.anda[e], b = q.bordas[e]; let [x, y] = prende(q, e); o[0] = x; o[1] = y;
      for (let k = 1; k <= NP; k++) { const f = lim((k - .5) / NP * 3 - .5, 0, 2), i = Math.min(1, f | 0), g = -mist(q.ang[e * 3 + i], q.ang[e * 3 + i + 1], suave(f - i)), c = Math.cos(g) - 1, n = Math.sin(g), dx = b[k][0] - b[k - 1][0], dy = b[k][1] - b[k - 1][1]; x += dx * c - dy * n; y += dx * n + dy * c; o[k * 2] = x; o[k * 2 + 1] = y; } }
    const pende = (i, forro) => { const k = Math.min(NP - 1, desce_[i] | 0) * 2, f = desce_[i] - k / 2, [d, o] = q.anda, u = entre_[i], x = mist(d[k], d[k + 2], f), y = mist(d[k + 1], d[k + 3], f); troncoDe(i); if (forro) { X += x * u; Y += y * u; } else { X += mist(x, mist(o[k], o[k + 2], f), u); Y += mist(y, mist(o[k + 1], o[k + 3], f), u); } };
    // forro aberto: estica do corpo até a barra dourada, e só existe quando o braço abre a capa
    { const [d] = q.anda, b = q.bordas[0], al = suave((d[NP] - 5) / 13), fundo_ = 9 * lim(d[NP * 2] / 90); cada('asa' + S, i => { const k = Math.min(NP - 1, desce_[i] | 0), f = desce_[i] - k, r = desce_[i] / NP, u = entre_[i]; X = mist(ASA[0], mist(b[k][0], b[k + 1][0], f) + 7 - 14 * suave((r - .84) / .14), u); Y = mist(mist(ASA[1], ASA[2], r), mist(b[k][1], b[k + 1][1], f), u); tronco(); X += mist(d[k * 2], d[k * 2 + 2], f) * u; Y += mist(d[k * 2 + 1], d[k * 2 + 3], f) * u + fundo_ * 4 * u * (1 - u) * r * r - 15 * suave((u - .30) / .70) * suave((r - .50) / .45); return al * sobBraco(); }, al >= .004); }
    cada('forro' + S, i => pende(i, true)); cada('capa' + S, i => { pende(i); return sobBraco(); });
    // braço solto: caído (0), mão aberta (1), erguido (2); a troca acontece no meio do giro, num quadro só, com a mão à mesma distância do ombro nos dois desenhos
    const balanco = (dir ? p.oD : p.oE) * .10 - p.lat * .004;
    // mão na boca: onde estão o cotovelo e a unha agora
    const ro = dir ? lim(p.roi) : 0, cima = dir && s.porCima, F = cima ? ROI.cima : ROI.baixo, naBoca = ro >= F.troca, rb = lim((ro - F.troca) / (1 - F.troca)), pend = cima ? bA : bA - 28 * FI * br + balanco, fe = suave(cima ? rb : ro * 1.15), cP = Math.cos(cima ? 0 : pend), nP = Math.sin(cima ? 0 : pend), ex = mist(ox + (F.e[0] - ox) * cP - (F.e[1] - oy) * nP, ROI.cotovelo[0], fe), ey = mist(oy + (F.e[0] - ox) * nP + (F.e[1] - oy) * cP, ROI.cotovelo[1], fe);
    X = ROI.boca[0]; Y = ROI.boca[1]; cabeca(fundo(X, Y)); const EX = ex + ddx, EY = ey + ddy, bx = X - EX, by = Y - EY, gM = Math.atan2(by, bx) + TAU, gA = mist(F.g * FI + pend, gM, cima ? rb : ro), comp = mist(F.l, Math.hypot(bx, by) + 5 * p.mord, suave(rb));
    const aA = !naBoca && br < .5 ? 1 : 0, aC = !naBoca && br >= 1.5 ? 1 : 0, aB = naBoca ? 0 : 1 - aA - aC, dobra = cima || !ro ? 0 : gA - F.g * FI - pend;
    const braco = (nome, g, al, puxa = 0) => { const q = DOBRA[nome === 'sCaido' ? 'caido' : nome]; cada(nome + S, () => {
      if (q) { const d = (X - ox) * q.d[0] + (Y - oy) * q.d[1], z = puxa * lim(d / q.zM[0]); X += q.d[0] * z; Y += q.d[1] * z; const m = suave((d - q.zM[0]) / q.zM[1] / 2 + .5), e = suave((d - q.zE[0]) / q.zE[1] / 2 + .5); if (m) gira(q.m[0], q.m[1], lim(bM, -.6, .6) * m); if (e) gira(q.e[0], q.e[1], (lim(bE, -.7, .7) + (nome === 'erguido' ? 0 : dobra)) * e); }
      gira(ox, oy, g); X += ddx; Y += ddy; return al; }, al >= .004); };
    const sB = (1 - suave((br - .08) / .40)) * (1 - suave(ro / .25)); cada('sombraBraco' + S, () => { gira(ox, oy, -28 * FI * br + bA + balanco); X += ddx; Y += ddy + 13 + alto * .25; return sB; }, sB > 0);
    const gC = -28 * FI * br + bA + balanco; braco('sCaido', gC, aA * (1 - suave(br / .3)) * (1 - suave(ro / .2)), -24 * suave(br * 2)); braco('caido', gC, aA, -24 * suave(br * 2)); braco('aberto', (br < 1 ? 28 * (1 - br) : -98 * (br - 1)) * FI + bA, aB, 17 * suave(Math.abs(br - 1) * 2)); braco('erguido', 98 * FI * (2 - br) + bA - (cima ? F.alem * FI * ro : 0), aC, -14 * suave((2 - br) * 2));
    const baixo = 1 - lim(q.ombro / .30), atras = q.atras = cima ? suave((ro - .70) / .22) : 1;
    // braço dobrado: o braço de cima fica com o corpo, o antebraço gira no cotovelo e só a parte lisa dele muda de comprimento
    q.naBoca = naBoca; if (dir) for (const [nome, dx, dy, al] of [['sBraco', -5, 9, suave((ro - .5) / .4)], ['bracoU', 0, 0, 1], ['maoU', 0, 0, 1]]) cada(nome, i => { const w = peso[i], capuz = (1 - w) * suave((340 - Y) / 12) * (1 - atras), rx = X - ROI.cotovelo[0], ry = Y - ROI.cotovelo[1], t = ry * ROI_X - rx * ROI_Y, g = mist(ROI_G, gA, w), c = Math.cos(g), n = Math.sin(g); let d = rx * ROI_X + ry * ROI_Y; d += w * (comp - ROI_L) * lim(d / ROI.liso); X = EX + dx + d * c - t * n - 3 * baixo * (1 - w); Y = EY + dy + d * n + t * c + 13 * baixo * (1 - w); return al * (1 - capuz); }, naBoca);
    const om = q.ombro - .11 * aB * suave((br - 1.1) / .4), { GX, GY, GA } = q; for (let i = 0; i <= NG; i++) { const f = i / NG; GA[i] = om * GOLA_SOBE * suave(f / .66); if (!i) { GX[0] = eixoG[0][0]; GY[0] = eixoG[0][1]; } else { const dx = eixoG[i][0] - eixoG[i - 1][0], dy = eixoG[i][1] - eixoG[i - 1][1], g = (GA[i] + GA[i - 1]) / 2, c = Math.cos(g), n = Math.sin(g); GX[i] = GX[i - 1] + dx * c - dy * n; GY[i] = GY[i - 1] + dx * n + dy * c; } }
    };
    // no espelho, o que ia para um lado vai para o outro
    const espelha = () => { p.lat = -p.lat; p.rol = -p.rol; p.yaw = -p.yaw; nR = -nR; NX = -NX; }; espelha(); lado(lados[0]); espelha(); lado(lados[1]);
    // gola: acompanha o peito e abre passagem para o braço erguido, cada metade com o seu ombro
    const { naBoca, atras } = lados[1]; for (const nome of ['sGola', 'gola', 'golaP']) cada(nome, i => { const x0 = X, y0 = Y, q = x0 > 345 ? lados[1] : x0 < 302 ? lados[0] : null; let vx = 0, vy = 0; if (q) { const { GX, GY, GA } = q, x = q.l > 0 ? X : ESPELHO - X, f = preso[i] * NG, k = Math.min(NG - 1, f | 0), u = f - k, cx = mist(eixoG[k][0], eixoG[k + 1][0], u), cy = mist(eixoG[k][1], eixoG[k + 1][1], u), g = mist(GA[k], GA[k + 1], u), c = Math.cos(g), n = Math.sin(g), dx = x - cx, dy = Y - cy; vx = q.l * (mist(GX[k], GX[k + 1], u) + dx * c - dy * n - x); vy = mist(GY[k], GY[k + 1], u) + dx * n + dy * c - Y; } const borda = Math.abs(x0 - 323) / 150; troncoDe(i); X += vx; Y += vy + p.golaY * (.35 + .65 * borda) * .8; if (nome === 'golaP') return lim((x0 - 402) / 6) * lim((y0 - 298) / 8) * atras; }, nome !== 'golaP' || naBoca); // com a mão na boca, a ponta da gola passa por cima do ombro (só dela para baixo: acima, o queixo cobre a gola)
    // cabeça
    const queixo = suave((p.hy + 5 * p.pitch - .5 * p.golaY - 1) / 12); cada('sRosto', () => { cabeca(.2); return queixo; }, queixo > 0); // a sombra do queixo na gola só existe com a cabeça baixa
    const olhoY = p.oy > 0 ? 10.5 * p.oy : 7 * p.oy;
    cada('branco', i => { cabeca(Z0[i]); });
    for (const [nome, l] of [['irisE', -1], ['irisD', 1]]) cada(nome, (i, q) => { const z = fundo(q.cx, q.cy), g = 1 + .13 * p.iri; X = q.cx + (X - q.cx) * g + olhoX(l); Y = q.cy + (Y - q.cy) * g + olhoY; cabeca(z); });
    const desce = Math.max(0, p.oy) * .10;
    cada('palpebraBaixo', i => { const l = X < 323 ? p.pE : p.pD; cabeca(Z0[i]); return suave((l - .72) / .22); }, Math.max(p.pE, p.pD) > .72);
    cada('palpebra', i => { const e = X < 323, q = lim((e ? p.pE : p.pD) + desce, 0, 1.02), t = lim((X - (e ? 285 : 360)) / 24, -1, 1), z = Z0[i], yc = 201.5 + 9.5 * (1 - t * t), yt = 192 - 21 * Math.sqrt(1 - t * t); Y += (1 - q) * (yt - 7 - yc); cabeca(z); return q < .02 ? 0 : 1; });
    // boca: o risco do sorriso achata e vira, e a boca aberta cresce a partir dele
    const ab = lim(p.aberta, 0, 1.12), su = lim(p.susto, 0, 1.1), tr = lim(p.triste);
    // rosto: a bochecha sobe e empurra a pálpebra de baixo (é o que faz o olho sorrir); o queixo desce com a boca
    cada('rosto', i => { const k = i * 4, t = FIXO[k + 1]; Y += -p.boc * (6.2 * FIXO[k] + 2.6 * t) + (4.5 * ab + 3 * su + 11 * p.alta) * FIXO[k + 2]; X += p.boc * FIXO[k + 3] * 1.6 * t; cabeca(Z0[i]); });
    const aO = suave((ab - .04) / .16), oO = suave(su / .25), fechada = (1 - aO) * (1 - oO), some = suave(Math.abs(tr - .5) / .3); // na virada o risco fica reto e fino demais: some ali
    cada('sorriso', i => { const z = Z0[i], t = (X - 326) / 49; Y = mist(Y, 268, suave(tr * 2)); Y -= 3.2 * p.sorri * t * t; cabeca(z); return fechada * some; }, tr < .5 && fechada * some > 0);
    cada('triste', i => { const z = Z0[i]; Y = mist(268, Y, suave(tr * 2 - 1)); cabeca(z); return fechada * some; }, tr >= .5 && fechada * some > 0);
    cada('aberta', i => { const x0 = X, z = Z0[i], t = (X - 326) / 49; Y = 252 + (Y - 252) * (.30 + .70 * ab) * (1 + .38 * p.alta) + 11 * tr * t * t - 3 * tr; /* com medo os cantos descem e os dentes ficam à mostra */ X = 326 + (X - 326) * (.93 + .07 * ab); cabeca(z); return aO * (1 - suave((p.roi - .80) / .15) * suave((x0 - 361) / 9)); }, aO > 0); // o canto da boca atrás da mão não aparece por cima das unhas
    cada('susto', (i, q) => { const z = fundo(q.cx, q.cy); X = q.cx + (X - q.cx) * (.45 + .5 * su); Y = q.cy + (Y - q.cy) * (.30 + .7 * su); cabeca(z); return oO * (1 - aO); }, oO * (1 - aO) > 0);
    for (const [nome, l, al, an] of [['sobrancelhaE', -1, p.sE, p.aE], ['sobrancelhaD', 1, p.sD, p.aD]]) cada(nome, (i, q) => { const z = fundo(q.cx, q.cy) + .06; gira(q.cx, q.cy, -l * an); Y -= 9 * al; cabeca(z); });
    orelha('sVersoE', -1, 0, 2); orelha('sVersoD', 1, 0, 2); orelha('versoE', -1, 0, 1); orelha('versoD', 1, 0, 1);
    // tromba: a curva é somada ao longo da linha do meio, da raiz para a ponta
    for (let i = 0; i <= NT; i++) { const f = i / NT; TA[i] = p.t1 * suave(f / .40) + p.t2 * suave((f - .25) / .40) + p.t3 * suave((f - .50) / .42); if (!i) { TX[0] = eixo[0][0]; TY[0] = eixo[0][1]; } else { const dx = eixo[i][0] - eixo[i - 1][0], dy = eixo[i][1] - eixo[i - 1][1], g = (TA[i] + TA[i - 1]) / 2, c = Math.cos(g), n = Math.sin(g); TX[i] = TX[i - 1] + dx * c - dy * n; TY[i] = TY[i - 1] + dx * n + dy * c; } }
    const tromba = i => { const f = preso[i] * NT, k = Math.min(NT - 1, f | 0), t = f - k, cx = mist(eixo[k][0], eixo[k + 1][0], t), cy = mist(eixo[k][1], eixo[k + 1][1], t), g = mist(TA[k], TA[k + 1], t), c = Math.cos(g), n = Math.sin(g), dx = X - cx, dy = Y - cy; X = mist(TX[k], TX[k + 1], t) + dx * c - dy * n; Y = mist(TY[k], TY[k + 1], t) + dx * n + dy * c; cabeca(ZT + .55 * preso[i]); };
    const solta = 1 - .75 * suave((Math.abs(p.t1) + .5 * Math.abs(p.t2)) / .22); // longe da bochecha, a sombra da tromba enfraquece
    cada('sTromba', i => { tromba(i); return solta; }); cada('tromba', tromba);
    cada('coroa', () => { gira(323, 132, p.coR); Y += p.coY - 7.4 * p.est; X += p.yaw * K * .70; Y += p.pitch * K * .66; gira(PESCOCO[0], PESCOCO[1], p.rol); X += NX + p.hx; Y += NY + p.hy; });
  }
  function desenha() { if (fora) return; forma(); gl.viewport(0, 0, canvas.width, canvas.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.bindBuffer(gl.ARRAY_BUFFER, bPos); gl.bufferSubData(gl.ARRAY_BUFFER, 0, pos); gl.drawElements(gl.TRIANGLES, indices.length, gl.UNSIGNED_SHORT, 0); }
  // anda sempre em passos iguais, para dar o mesmo resultado em qualquer aparelho
  const DT = 1 / 180; let sobra = 0;
  function avanca(seg) { sobra += Math.min(seg, .1); while (sobra >= DT) { passo(DT); sobra -= DT; } }
  return { play, reelStop, avanca, desenha, cena(nome, lado = 1) { humor = 'idle'; s.cena = { nome: CENAS[nome] ? nome : '', em: s.t, lado }; }, tom: s.tom, pontos: N,
    // o que ele faz quando uma reação com fim acaba (sem nada, volta ao parado); quanto a reação de agora corre (1 é o tempo normal dela); e se está só parado, sem gesto
    set segue(nome) { s.seguinte = nome; }, set pressa(v) { s.pressa = v; }, get calmo() { return humor === 'idle' && !s.cena.nome && !s.tom.ginga; },
    // onde está agora um ponto do desenho parado, numa peça que não dobra (a coroa)
    ponto(nome, x, y) { const [px, py, w, h] = dados.pecas[nome], i = peca[nome].ini * 3, a = (x - px) / w, b = (y - py) / h; return [0, 1].map(k => pos[i + k] + a * (pos[i + 3 + k] - pos[i + k]) + b * (pos[i + 6 + k] - pos[i + k])); },
    onde(nome, k) { const q = peca[nome], i = q.ini + (k ?? 0); return [pos[i * 3], pos[i * 3 + 1]]; }, perto(nome, x, y) { const q = peca[nome]; if (q.esp) x = ESPELHO - x; let m = 0, d = 1e9; for (let i = q.ini; i < q.fim; i++) { const e = (X0[i] - x) ** 2 + (Y0[i] - y) ** 2; if (e < d) { d = e; m = i - q.ini; } } return m; }, conta(nome) { return peca[nome].fim - peca[nome].ini; }, forma, get humor() { return humor; }, get chao() { return [andar, alto]; }, vista, estado: p, get iris() { return [olhoX(-1) + NARIZ, olhoX(1) - NARIZ]; }, // onde cada íris está, contado do meio do branco dela
     zera() { for (const n of NOMES) { p[n] = v[n] = 0; hist[n].fill(0); } alto = andar = 0; for (const q of lados) { q.ang.fill(0); q.vel.fill(0); q.puxa = q.ergue = q.giro = q.veloz = 0; } } };
}
