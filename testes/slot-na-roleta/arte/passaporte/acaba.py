"""Acabamento da capa: linha escura fina entre as partes (como no escudo), letra balão do letreiro aprovado e a mesma receita das dez peças da fita (padrao.py).
O verde e o azul ganham a vivacidade que o escudo e a esmeralda têm; o verde é mais fundo e mais frio que o da esmeralda, para não confundir as duas.
python -B acaba.py entrada saida.png ou .webp [versao=capa|fita]      entrada = o mesmo nome dado a capa.py"""
import io
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur, zoom
from medidas import FITA, K, PALAVRAS, QA, QB, S, fx, gy, op
ARTE = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ARTE))
from padrao import OURO, VERMELHO, de_lab, padrao, para_lab, rampa
from simbolos import BASE, coroa as desenha, enquadra
FONTE = subprocess.check_output(['git', 'show', f'{BASE}:art-source/king-rico-letreiros/lilita-one.ttf'], cwd=ARTE)      # Lilita One, licença OFL, a mesma do letreiro do jogo
ent, sai = sys.argv[1:3]; TAM, ENCAIXE = 1.14, float(op.get('encaixe', .35))      # tamanho da coroa, e em que altura do aro a base assenta: 1 é a beira de fora, 0 o meio do ouro, -1 a beira do azul
VERDE = np.array([(0, 152, 8), (10, 152, 20), (20, 151, 34), (30, 150, 44), (40, 149, 52), (50, 148, 57), (60, 147, 58), (75, 146, 45), (90, 144, 20), (100, 140, 4)], float)
AZUL = np.array([(0, 296, 10), (10, 296, 36), (20, 296, 58), (30, 292, 61), (40, 283, 57), (50, 274, 54), (60, 266, 50), (70, 256, 45), (85, 244, 24), (100, 235, 3)], float)
le = lambda n: np.asarray(Image.open(f'{ent}-{n}.png').convert('RGBA'), float) / 255
im = le('luz'); H, W = im.shape[:2]; m1, m2, m3, m4 = (le(n) for n in ('m1', 'm2', 'm3', 'm4')); conta, rubi = m4[..., 0], m4[..., 1]; U = H / 1180                  # U: medida das linhas, a mesma nas duas versões
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
verde, azul = m1[..., 1], m1[..., 2]; moldura, aro, terra = m2[..., 0], m2[..., 1], m3[..., 0]; c = im[..., :3].copy()
im[..., 3] = np.clip((blur(im[..., 3], 1.1) - .5) * 2.2 + .5, 0, 1)                     # beirada de fora lisa
L = para_lab(c)[..., 0]; L = np.where(L > 76, 76 + (L - 76) * .38, L); c = c + (de_lab(np.stack([L, *rampa(L, OURO)], -1)) - c) * terra[..., None]      # os continentes, de frente para a luz, estouravam em branco

# ---- linha escura entre as partes: em volta de cada peça de ouro, por fora, e mais fina entre ouro e ouro
def linha(m, largura, cor, forca, onde=None):
    """escurece uma beirada de `largura` milésimos por fora da peça m"""
    global c
    d = edt(zoom(blur(m, .7), 2, order=1, grid_mode=True, mode='nearest') < .5).reshape(H, 2, W, 2).mean((1, 3)) / 2; a = np.clip(largura * U + .5 - d, 0, 1) * (1 - m); a = blur(a, .35 * U) * forca
    if onde is not None: a = a * np.clip(onde, 0, 1)
    c = c * (1 - a[..., None]) + rgb(cor) * a[..., None]
def sombra(m, dx, dy, borra, forca, onde, cor='#04140a'):
    global c
    q = np.roll(np.roll(m, round(dy * U), 0), round(dx * U), 1); a = blur(q, borra * U) * forca * np.clip(onde, 0, 1) * (1 - m); c = c * (1 - a[..., None]) + rgb(cor) * a[..., None]
# ---- a coroa do jogo, desenhada (../coroa/coroa.mjs), encaixada no aro dourado, sem chegar ao globo (dono, 27/12: "o encaixe da coroa é na borda dourada e não no globo"): a base tem a curva do aro e assenta no ouro, que segue inteiro embaixo dela
k = TAM * S * K / 1140; meio, tubo = .360 * K * 1.080, .037 * K; raio = meio + ENCAIXE * tubo; curva = raio / k      # `curva` é o mesmo raio, em pontos do desenho da coroa
larg = round(k * 1140 / QB * H); q = np.asarray(desenha(larg, round(curva - np.sqrt(curva ** 2 - 348 ** 2) - 58)).convert('RGBa'), float) / 255
x0 = round((fx + QA / 2) / QA * W - larg / 2); y0 = round((QB / 2 - gy - raio) / QB * H - (907 + 15 - 96) / 1140 * larg)
globo = np.clip(aro + azul + terra, 0, 1); tinta = np.zeros((H, W, 4)); tinta[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = q; coroa = tinta[..., 3]; safira = np.clip((tinta[..., 2] - tinta[..., 0]) * 5, 0, 1)
verde, azul, moldura, aro, terra = (m * (1 - coroa) for m in (verde, azul, moldura, aro, terra))
ouro = np.clip(moldura + aro + coroa, 0, 1); capa = np.clip(verde, 0, 1)
sombra(ouro, 3, 6, 5, .55, capa); linha(np.clip(moldura + aro, 0, 1), 3.2, '#1c1204', .92, capa)
linha(aro, 2.6, '#0a1236', .75, azul * (1 - coroa)); linha(terra, 2.4, '#0a1646', .80, azul * (1 - coroa))
sombra(coroa, 1, 7, 5, .62, globo, '#5a2600'); q = tinta * (1 - np.clip(conta + rubi, 0, 1))[..., None]; c = c * (1 - q[..., 3:]) + q[..., :3]

fila = np.clip(conta + rubi, 0, 1); sombra(fila, 3, 6, 5, .50, 1 - fila); linha(fila, 2.8, '#1c1204', .92, 1 - fila); linha(rubi, 1.6, '#4a0a08', .60, conta)      # o rastro, por cima de tudo

# ---- letra balão do letreiro aprovado (art-source/king-rico-letreiros), com contorno escuro fino no lugar da chapa roxa
def letra(texto, cx, cy, larg, espaco=.0):
    global c
    Q = 3; f = ImageFont.truetype(io.BytesIO(FONTE), 400); w = lambda t: f.getbbox(t)[2] - f.getbbox(t)[0]
    soma = sum(w(t) if t != ' ' else 120 for t in texto) + 400 * (.045 + espaco) * (len(texto) - 1); tam = 400 * larg * W * Q / soma; f = ImageFont.truetype(io.BytesIO(FONTE), round(tam)); vao = tam * (.045 + espaco)
    larg_ = sum(w(t) if t != ' ' else tam * .30 for t in texto) + vao * (len(texto) - 1); alt = f.getbbox('I', anchor='ls'); h = -alt[1]; mg = round(tam * .22); N = Image.new('L', (round(larg_) + 2 * mg, h + 2 * mg)); d = ImageDraw.Draw(N); x = mg
    for t in texto:
        if t != ' ': b = f.getbbox(t, anchor='ls'); d.text((x - b[0], mg + h), t, 255, font=f, anchor='ls')
        x += (w(t) if t != ' ' else tam * .30) + vao
    m = np.asarray(N) > 127; u = tam / 176; dist = edt(m) - edt(~m); cresce = lambda r, s: blur((dist > -r * u).astype(float), s * u) > .5
    face = cresce(1.2, 2.0); dist = edt(face) - edt(~face); borda = cresce(5.4, 1.6); n = face.shape
    def luz(mask, largura):
        q = np.clip(edt(mask) / (largura * u), 0, 1); hh = blur(np.sqrt(1 - (1 - q) ** 2) * largura * u, 1.1 * u); gy, gx = np.gradient(hh); v = np.dstack([-gx, -gy, np.ones_like(hh)]); v /= np.linalg.norm(v, axis=2, keepdims=True)
        l = np.array([-.34, -.72, .60]); l /= np.linalg.norm(l); k = l + [0, 0, 1]; k /= np.linalg.norm(k); return v @ l, np.clip(v @ k, 0, 1)
    lin = np.where(face.any(1))[0]; t = np.clip((np.arange(n[0]) - lin[0]) / (lin[-1] - lin[0]), 0, 1); cor = np.dstack([np.interp(t, [0, .30, .62, 1], [rgb(q)[k] for q in ('#fffbe0', '#ffe95c', '#ffc31c', '#ff8a0a')]) for k in range(3)]).reshape(n[0], 1, 3)
    cor = np.broadcast_to(cor, n + (3,)).copy(); di, br = luz(face, 15); k = (di - .60)[..., None]; s = np.clip(-k * 1.15, 0, .62); cor = np.where(k > 0, cor + (1 - cor) * np.clip(k * 1.05, 0, 1), cor * (1 - s) + rgb('#ff8206') * s); cor = cor + (1 - cor) * np.clip(br[..., None] ** 30 * .9, 0, 1)
    def cola(mask, cor, dy=0, borra=0., forca=1.):
        global c
        a = blur(mask.astype(float), .32 * u + borra * u); q = np.dstack([np.broadcast_to(cor, n + (3,)) * a[..., None], a]).astype('f4'); lw, lh = round(n[1] / Q), round(n[0] / Q)
        q = np.dstack([np.asarray(Image.fromarray(q[..., i]).resize((lw, lh), Image.LANCZOS)) for i in range(4)]).clip(0, 1); x0 = round(cx * W - lw / 2); y0 = round(cy * H - lh / 2 + dy * U); al = q[..., 3:] * forca
        c[y0:y0 + lh, x0:x0 + lw] = c[y0:y0 + lh, x0:x0 + lw] * (1 - al) + q[..., :3] * forca
    cola(borda, rgb('#04140a'), 6, 3.0, .55); cola(borda, rgb('#1c1204')); cola(face, cor)

# ---- a receita das peças da fita; verde e azul com a vivacidade medida nas peças aprovadas
peca = Image.fromarray((np.dstack([c, im[..., 3]]).clip(0, 1) * 255 + .5).astype('uint8')); a = np.asarray(padrao(peca, ouro=True), float)
beira = np.clip(edt(im[..., 3] > .5) / (H * .0072) - .55, 0, 1)                     # o contorno escuro de fora continua quente, como nas outras peças
ouro_ = np.clip(moldura + aro + coroa + terra + conta - safira - rubi, 0, 1); livre = (1 - blur(ouro_, H / 2130)) * beira
verde, azul, rubi = (blur(np.clip(q * 1.4 - .2, 0, 1), H / 1520)[..., None] for q in (verde * (1 - fila), np.maximum(azul, safira) * (1 - fila), rubi)); r = a[..., :3] / 255; q = para_lab(r); L = q[..., 0]
L = L + (np.where(L > 44, 44 + (L - 44) * .34, L) - L) * rubi[..., 0]; q[..., 0] = L      # o miolo do rastro é vermelho cheio: claro demais, virava salmão
for onde, Rm in ((verde, VERDE), (azul, AZUL), (rubi, VERMELHO)): x, y = rampa(L, Rm); q = q + (np.stack([L, x, y], -1) - q) * onde * livre[..., None] * .92
c = de_lab(q)
for texto, y, larg, espaco in PALAVRAS: letra(texto, (fx + QA / 2) / QA, (QB / 2 - y) / QB, larg / QA, espaco)
peca = Image.fromarray(np.dstack([c * 255 + .5, a[..., 3]]).clip(0, 255).astype('uint8'))
if FITA: peca = enquadra(peca)
peca.save(sai, quality=95, method=6) if sai.endswith('.webp') else peca.save(sai)
