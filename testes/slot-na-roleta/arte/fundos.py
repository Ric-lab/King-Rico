"""Os nove lugares recompostos para a slot redonda (tintas e peças são as da prévia, em compose.py).

ORIGEM=.../art-source/scenes python fundos.py /tmp/pecas pasta-de-saída [lugar ... | luzes | carrossel | bichos]
A roda redonda deixa livres os dois lados do King e os cantos de baixo. Cada lugar enche esse espaço com o próprio chão,
que desce do monumento até o piso: areia, pedra, neve ou água, e o que é típico do lugar toma o vão. Nada se apoia em nuvem
nem em gramado grande (pedidos do dono).
GRUPOS diz quanto cada lado cresceu e para onde foi; o jogo lê os mesmos números para o que se mexe (grupos.mjs).
"""
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.environ['ORIGEM'])
import compose as c
from compose import H, W, checker, deco, floor, gleam, harlequin, hill, lay_clouds, lit, lotus, octagons, orb, over, parquet, ramp, rgb, scales, smooth, star8, stars, tiles, xx, yy

# lugar: {d: monumento à direita, e: peça da esquerda}, cada um (escala, x e y de origem, x e y de destino)
GRUPOS = {
    'circus': dict(d=(1.65, 604, 36, 650, 28), e=(.92, 118, 260, 108, 250)),
    'egypt': dict(d=(1.4, 604, 22, 650, 20), e=(1.5, 40, 176, 44, 208)),
    'paris': dict(d=(1.72, 628, 8, 676, 14), e=(1.45, 150, 238, 172, 290)),
    'new-york': dict(d=(1.4, 634, 8, 672, 12), e=(1.27, 130, 330, 120, 396)),
    'fuji': dict(d=(1.3, 505, 68, 645, 58), e=(1.25, 678, 43, 165, 178)),
    'great-wall': dict(d=(1.5, 485, 150, 530, 178), e=(1.5, 485, 150, 530, 178)),
    'taj-mahal': dict(d=(1.55, 590, 26, 645, 24), e=(.96, 130, 192, 171, 498)),
    'london': dict(d=(1.3, 663.5, 199.5, 690, 300), e=(1.3, 134, 268, 170, 310)),
    'moscow': dict(d=(1.42, 590, 12, 622, 14), e=(1.6, 128, 200, 156, 206)),
}


def moved(png, part, k):
    """Peça do quadro inteiro (em qualquer resolução) crescida e levada para o lugar novo."""
    s, ax, ay, dx, dy = k
    im = Image.open(png(part)).convert('RGBA')
    a = np.array(im).astype('float32') / 255
    a[..., :3] *= a[..., 3:]
    q = s * W / im.width
    m = np.array([[q, 0, dx - s * ax + (q - 1) / 2], [0, q, dy - s * ay + (q - 1) / 2]], 'float32')
    a = cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_CUBIC if q > .7 else cv2.INTER_AREA).clip(0, 1)
    return (a[..., :3] / np.maximum(a[..., 3:], 1e-4)).clip(0, 1).astype(float), a[..., 3].astype(float)


def chao(img, *ondas):
    """O chão do lugar em ondas largas, como as dunas do Egito: cada uma é (crista, luz, sombra, fundura, semente)."""
    for k, (crista, luz, sombra, fundura, *semente) in enumerate(ondas):
        img = hill(img, crista, luz, sombra, fundura, *(semente or [k + 1]))
    return img


INTEIRA = (1, 0, 0, 0, 0)                                               # peça desenhada já nas medidas do quadro


def liso(img, y0, y1, *tons):
    """Atrás da roda o chão acalma num tom só, para a beira dela ficar limpa nas telas baixas."""
    return over(img, ramp(tons, yy), smooth(y0, y1, yy))


def espelho(img, cor, alfa, y0, forca, longe):
    """Reflexo na água do que está de pé na margem y0: vira de cabeça para baixo, ondula em faixas e some aos poucos."""
    t = (yy - y0).clip(0)
    x = (xx + np.sin(17 * np.log1p(t / 24) + xx / 190) * (1.5 + t * .035)).clip(0, W - 1).astype('float32')
    y = (y0 - 1 - t * .92).clip(0, H - 1).astype('float32')
    cor, alfa = (cv2.remap(cv2.GaussianBlur(k.astype('float32'), (0, 0), 2.4), x, y, cv2.INTER_LINEAR) for k in (cor, alfa))
    return over(img, cor, alfa * (t > 0) * np.exp(-t / longe) * forca)


def riscos(y0, y1=1322, semente=3, quantos=210):
    """Marolas: riscos deitados de pontas finas, sempre curtos e miúdos (longos e altos eles viram nuvem)."""
    sorte, a = np.random.default_rng(semente), np.zeros((H, W))
    for k in range(quantos):
        t = (y1 - y0) * ((k + sorte.random()) / quantos) ** 1.7
        meio, x, y = 12 + t * .042 + sorte.random() * (14 + t * .03), sorte.uniform(-20, W + 20), y0 + 5 + t
        alto = 1.1 + t * .0024
        r = np.s_[max(0, int(y - 9)):int(y + 10), max(0, int(x - meio)):max(0, int(x + meio) + 1)]
        q = 1 - ((xx[r] - x) / meio) ** 2
        curva = y + alto * .9 * np.sin((xx[r] - x) / meio * 2.6)
        a[r] = np.maximum(a[r], np.clip(alto * q.clip(0) - np.abs(yy[r] - curva) + .5, 0, 1) * (q > 0) * sorte.uniform(.55, 1))
    return a


def agua(img, y0, tons, brilho, fundo, forca=.55, longe=230):
    """Água parada de y0 até o piso: tons do céu, reflexo da margem e marolas."""
    t = (yy - y0).clip(0)
    img = np.where((t > 0)[..., None], espelho(ramp(tons, yy), img, np.ones((H, W)), y0, forca, longe), img)
    img = over(img, rgb(fundo), riscos(y0 + 6, semente=8, quantos=170) * .3)
    img = over(img, rgb(brilho), riscos(y0) * .5)
    return over(img, rgb(brilho), np.exp(-(t / 3.2) ** 2) * (t > 0) * .8)


def monte(img, x, y, rx, ry, tons, alfa=1., macio=0.):
    """Montinho deitado no chão (ilha, neve ou sombra no pé de uma peça): elipse com luz em cima, sombra embaixo e beira nítida ou macia."""
    k = 1 - ((xx - x) / rx) ** 2
    a = np.clip(np.sqrt(k.clip(0)) * ry - np.abs(yy - y) + .5, 0, 1) * (k > 0)
    a = cv2.GaussianBlur(a, (0, 0), macio) if macio else a
    return over(img, ramp([(y - ry + i * 2 * ry / (len(tons) - 1), t) for i, t in enumerate(tons)], yy), a * alfa)


def desce(img, png, parte, y, ate):
    """Pano listrado que continua reto até o chão: repete a última linha da peça, escurecendo aos poucos."""
    cor, a = moved(png, parte, INTEIRA)
    img = over(img, cor, a * (yy < y))
    return over(img, np.repeat(cor[y - 1:y], H, 0) * (1 - .3 * smooth(y, ate, yy))[..., None], np.repeat(a[y - 1:y], H, 0) * (yy >= y) * (yy < ate))


def circus(png, d, e):
    img = ramp([(0, '#2f249a'), (100, '#7a3ad0'), (210, '#e65ab4'), (330, '#ff8f8a'), (460, '#ffb888'), (1300, '#ffbe92')], yy)
    img = stars(img, 130, 90, 21)
    img = over(img, rgb('#ffd8a0'), np.exp(-(((xx - d[3]) / 290) ** 2 + ((yy - 230) / 140) ** 2)) * .7)
    img = lay_clouds(img, [(-60, -30, 980, 420, True, .5)], '#ffd8d0', '#c65ac0')
    far, a = moved(png, 'tents', (1.3, 604, 241, 618, 322))
    img = over(img, over(far, rgb('#ff9ab0'), smooth(180, 330, yy) * .4), a * .95)
    for y, r, q in ((130, 220, .3), (200, 90, .35)):
        img = gleam(img, d[3], y, r, '#ffd890', q)
    img = chao(img, ([(0, 352), (330, 330), (863, 336)], '#ffcf96', '#e8787a', 300))
    img = liso(img, 640, 900, (640, '#f0967c'), (1322, '#ffc48c'))      # serragem do picadeiro
    img = desce(img, png, 'palco', 748, 1240)
    wheel, a = moved(png, 'monument', d)
    base = d[4] + d[0] * (207 - d[2])
    img = over(img, wheel, a * (1 - smooth(base + 1, base + 5, yy)))
    img = png.away(img)                                                 # o balão flutua aqui
    img = desce(img, png, 'tenda', 748, 1240)
    img = over(img, *moved(png, 'mureta', INTEIRA))
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#4a0a4a', '#a8248c', harlequin(), glow='#ffc0e0', shine=.3)


def egypt(png, d, e):
    img = ramp([(0, '#3a2a9e'), (90, '#8a3fc0'), (190, '#ee5f9c'), (300, '#ff9a5c'), (430, '#ffb968'), (700, '#ffc87c'), (1300, '#ffb872')], yy)
    img = stars(img, 110, 60, 11)
    img = orb(img, 492, 196, 50, '#fff3c0', '#ffc24a', 110)
    img = lay_clouds(img, [(-60, -40, 980, 420, True, .55), (-160, 60, 1100, 420, False, .45)], '#ffd0a8', '#d85ab4')
    img = over(img, *moved(png, 'monument', d))
    img = over(img, rgb('#ff9f66'), smooth(200, 320, yy) * .38 * (1 - np.exp(-((xx - 650) / 96) ** 2)))
    img = png.away(img)                                                 # a caravana passa aqui, atrás da crista
    img = chao(img, ([(0, 338), (190, 346), (330, 330), (470, 312), (600, 302), (740, 304), (863, 316)], '#ffd489', '#e8843e', 130, 1),
               ([(0, 432), (170, 410), (330, 418), (520, 440), (700, 408), (863, 378)], '#ffc06e', '#dd6f44', 190, 5),
               ([(0, 520), (150, 548), (330, 600), (520, 600), (720, 540), (863, 498)], '#ffc878', '#d8683e', 190, 9))
    img = liso(img, 620, 760, (330, '#ffb968'), (700, '#ffc87c'), (1300, '#ffb872'))
    img = chao(img, ([(0, 1196), (180, 1236), (430, 1280), (690, 1232), (863, 1190)], '#ffcf80', '#d8703e', 170, 3))
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#062f45', '#17809a', lotus(), glow='#ffe0a0', shine=.3, vein=.06)


def paris(png, d, e):
    img = ramp([(0, '#4b46cf'), (120, '#9a58d8'), (270, '#ff7fb4'), (450, '#ffae8c'), (1300, '#ffc48c')], yy)
    img = over(img, rgb('#ffe9a8'), np.exp(-(((xx - 620) / 260) ** 2 + ((yy - 380) / 160) ** 2)) * .8)
    img = lay_clouds(img, [(-60, -30, 980, 420, False, .8), (-160, 200, 1100, 420, True, .55)], '#fff0d8', '#f07ab4')
    pe, praca = d[4] + d[0] * 262, 452
    city, a = moved(png, 'city', INTEIRA)
    img = over(img, over(city, rgb('#f58fb4'), .24 + .2 * smooth(380, 470, yy)), a)
    img = over(img, ramp([(praca, '#f7bfa6'), (560, '#e3a09a'), (900, '#d5929a'), (1322, '#eab29c')], yy), np.clip(yy - praca, 0, 1))
    img = c.place(img, png('monument'), d[0] * 262, d[3], pe)
    img = monte(img, 200, 507, 112, 9, ['#a85f86', '#b86c88'], .55, 3)      # sombra no pé do Arco
    img = c.place(img, png('arco'), 204, 186, 510)
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#5a1038', '#9c2a5c', tiles(.33, turn=45), glow='#ffb8a8')


def new_york(png, d, e):
    img = ramp([(0, '#1b1d78'), (120, '#4a2fae'), (250, '#a848c0'), (390, '#ff7a94'), (470, '#ffb070'), (1300, '#ff9c6a')], yy)
    img = stars(img, 200)
    img = lay_clouds(img, [(-60, 90, 980, 400, False, .55)], '#ffc6a8', '#b04fc0')
    mar = 462
    city, a = moved(png, 'skyline', e)
    city = np.maximum(city, rgb('#4a2f7e'))                             # vão entre prédios é sombra roxa, nunca preto
    img = over(img, over(city, rgb('#ff9a80'), smooth(330, mar + 60, yy) * .5), a * (yy <= mar))
    img = agua(img, mar, [(mar, '#f08a9c'), (520, '#c062b4'), (640, '#8449c0'), (960, '#4a38a8'), (1322, '#2a2f86')], '#ffd0a0', '#3a2a94')
    pe, antes = d[4] + d[0] * 330, img
    img = c.place(img, png('monument'), d[0] * 330, d[3], pe)
    img = espelho(img, img, (np.abs(img - antes).max(2) > .004) * 1., pe - 2, .6, 90)
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#101a52', '#2c4bb0', deco, glow='#ff9ad0', shine=.35)


def fuji(png, d, e):
    img = ramp([(0, '#3aa6ee'), (130, '#86cdf6'), (270, '#ffd6dc'), (410, '#ffc0b0'), (1300, '#ffd0c0')], yy)
    img = lay_clouds(img, [(-60, -50, 980, 420, True, .9)], '#fffaf2', '#ffb0c8')
    lago = 392
    img = over(img, *moved(png, 'mountain', d))
    img = over(img, rgb('#ffd0d8'), smooth(300, lago, yy) * .3)
    img = agua(img, lago, [(lago, '#ffd4d4'), (470, '#b7ccf0'), (640, '#74b0ec'), (980, '#4c94e0'), (1322, '#3a80d6')], '#fff4f4', '#3f78c8', .7, 260)
    antes = img
    img = monte(img, 128, 516, 168, 33, ['#fff2dc', '#d9c3b8', '#a98fa6'])      # ilhota do pagode: beira de areia e um tapete de grama
    img = monte(img, 128, 511, 160, 31, ['#b4e070', '#7cc45e', '#3f9c62'])
    img = over(img, *moved(png, 'pagoda', e))
    if png.on:
        img = lit(img, (100, 250, 240, 500), '#ffb84a', 5, .45)
    img = espelho(img, img, (np.abs(img - antes).max(2) > .004) * 1., 546, .55, 60)
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#6e0f1c', '#c4262c', scales(.3), glow='#ffb0a0', vein=0)


def great_wall(png, d, e):
    img = ramp([(0, '#2f8fe6'), (110, '#7cc6f2'), (240, '#ffe9c4'), (400, '#ffdca8'), (1300, '#ffe6bc')], yy)
    img = lay_clouds(img, [(-60, -60, 980, 420, True, 1.)], '#ffffff', '#ffd3b4')
    far, a = moved(png, 'sierras', (1.15, 431, 100, 431, 100))
    img = over(img, far, a)
    img = over(img, rgb('#fff0d2'), smooth(110, 380, yy) * .5)
    muro, a = moved(png, 'monument', INTEIRA)                           # a muralha dá a volta na roda
    mato = np.clip((muro[..., 1] - np.maximum(muro[..., 0], muro[..., 2])) * 6, 0, 1)
    muro = over(muro, muro.mean(2, keepdims=True) * .55 + rgb('#8fa878') * .52, mato * .62)     # o mato fica apagado: quem aparece é o tijolo
    img = over(img, muro, a)
    img = over(img, *c.layer(png, 'frame'))
    tall = 452                                                          # a seda acaba onde a roda começa
    flag = c.banner(46, tall)[0]
    for side in (1, -1):
        cloth, x, y = flag[:, ::side], (3 if side > 0 else W - 49), 176
        hang = np.zeros((H, W))
        hang[y:y + tall, x:x + 46] = cloth[..., 3]
        shade = cv2.GaussianBlur(np.roll(hang, (8, 3 * side), (0, 1)), (0, 0), 4) * (np.where(xx < W / 2, xx, W - 1 - xx) < 50)
        img = over(img, rgb('#5a2410'), shade * .5)
        img[y:y + tall, x:x + 46] = over(img[y:y + tall, x:x + 46], cloth[..., :3], cloth[..., 3])
        rod = np.clip(1 - np.abs(yy[:, :1] - y) / 5, 0, 1) ** .5 * np.ones((1, W))
        reach = (xx < 54) if side > 0 else (xx > W - 55)
        img = over(img, np.where((yy < y)[..., None], rgb('#ffe9a0'), rgb('#c8780c')), (rod > .3) * reach)
    return floor(img, 1322, '#0b4a3c', '#1f9070', octagons(), glow='#ffe6a0', vein=.05)


def taj_mahal(png, d, e):
    img = ramp([(0, '#122a86'), (130, '#2457b4'), (250, '#4f8fd0'), (360, '#ffc9a8'), (1300, '#ffd2a6')], yy)
    img = stars(img, 260)
    img = orb(img, d[3], 134, 138, '#fff0c4', '#8fb8ff', 100, .07)
    img = lay_clouds(img, [(-60, 60, 980, 420, True, .55)], '#ffe3d6', '#7f8fdc')
    pe = round(d[4] + d[0] * 200)
    img = chao(img, ([(0, pe - 8), (430, pe - 12), (863, pe - 8)], '#b4dc94', '#5aa884', 80))
    img = c.place(img, png('monument'), d[0] * 200, d[3], pe)
    if png.on:
        img = lit(img, (500, 150, 790, pe), '#ffb84a', 6, .5)
    img = chao(img, ([(0, pe + 3), (863, pe + 3)], '#a4dc8c', '#2f9a78', 230, 5))
    beira = np.abs(xx - d[3]) - (36 + (yy - pe) * .5)                   # o espelho d'água vem do portal até quem olha
    poco = agua(img, pe + 7, [(pe, '#ffdcc6'), (420, '#b4c8f0'), (560, '#78a6e6'), (1322, '#3f74c4')], '#fff4e6', '#3a6cc0', .85, 300)
    img = over(img, rgb('#fff6ea'), (yy > pe + 3) * (yy < 656) * np.clip(8 + (yy - pe) * .03 - beira, 0, 1))
    img = over(img, poco, (yy > pe + 7) * (yy < 642) * np.clip(.5 - beira, 0, 1))
    img = chao(img, ([(0, 440), (160, 446), (330, 500), (430, 620), (520, 900), (863, 1200)], '#9ad884', '#2f9674', 170, 7))
    img = liso(img, 660, 800, (660, '#5cb488'), (900, '#4aa884'), (1322, '#3c9a7e'))
    img = chao(img, ([(0, 1190), (180, 1232), (430, 1290), (690, 1230), (863, 1186)], '#9ad884', '#2a8a70', 170, 3))
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#07404a', '#1b9c98', star8(), glow='#ffe0b0', shine=.3, vein=.05)


def london(png, d, e):
    img = ramp([(0, '#1c64d2'), (140, '#55a6f4'), (290, '#b9defa'), (430, '#ffe9bd'), (1300, '#ffe0b4')], yy)
    img = lay_clouds(img, [(-60, -60, 980, 420, False, 1.), (-160, 200, 1100, 420, True, .7)], '#ffffff', '#c9d2f4')
    rua, rio = 472, 502
    far, a = moved(png, 'horizon', INTEIRA)
    img = over(img, over(far, rgb('#d3e4fb'), .3 + .35 * smooth(400, rua, yy)), a * (yy <= rua))
    img = png.away(img)                                                 # a roda gira aqui, atrás das pernas
    img = over(img, *moved(png, 'eye', e))
    s, ax, ay, dx, dy = d
    whole = c.place(img, png('monument'), 420 * s, dx + s * (472 - ax), dy + s * (430 - ay))
    k = smooth(330, 420, xx)[..., None]                                 # a ala esquerda do Parlamento sai: ali fica a roda-gigante
    img = img * (1 - k) + whole * k
    cais = np.clip(yy - rua, 0, 1) * (yy <= rio)                        # avenida na beira do rio: o ônibus passa em cima dela
    img = over(img, ramp([(rua, '#fff3d4'), (rua + 6, '#f4d6a0'), (rio, '#c99a68')], yy), cais)
    img = agua(img, rio, [(rio, '#cfe4ee'), (590, '#86c0ea'), (860, '#4c97da'), (1322, '#2f72c4')], '#ffffff', '#2f6cb8', .42, 170)
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#1c2a5e', '#c9cbe6', checker(), glow='#fff0d0', shine=.25, vein=.05)


NEVE = ('#ffffff', '#b3b6ee')


def moscow(png, d, e):
    img = ramp([(0, '#17348c'), (110, '#3c62d4'), (230, '#9b92f0'), (350, '#ffb6d2'), (480, '#ffd6cc'), (1300, '#ffd9cc')], yy)
    img = stars(img, 150, 80, 7)
    img = over(img, rgb('#ffe0e8'), np.exp(-(((xx - d[3]) / 250) ** 2 + ((yy - 210) / 150) ** 2)) * .6)
    img = lay_clouds(img, [(-60, -40, 980, 420, True, .55)], '#ffffff', '#c9a6e8')
    img = over(img, *moved(png, 'monument', d))
    if png.on:
        img = lit(img, (470, 110, 830, 340), '#ffb84a', 5, .45)
    img = png.away(img)                                                 # os sinos balançam aqui, dentro dos arcos
    tower, a = moved(png, 'belfry', e)
    img = over(img, over(tower, rgb('#b9b4f2'), .2), a)
    pe = d[4] + d[0] * (258 - d[2])
    img = chao(img, ([(0, 430), (150, 424), (300, 400), (430, pe + 6), (640, pe - 4), (863, pe - 8)], *NEVE, 170, 5),
               ([(0, 520), (150, 540), (330, 600), (520, 600), (720, 500), (863, 452)], *NEVE, 220, 9))
    img = liso(img, 660, 820, (660, '#dcdcfa'), (900, '#d6d6f8'), (1322, '#d0d0f6'))
    pes = ((655, 442, 20), (702, 484, 28), (764, 540, 40))              # matrioscas na neve: sombra macia atrás, um pouco de neve no pé
    for x, y, r in pes:
        img = monte(img, x + r * .35, y - 1, r * 1.35, r * .26, ['#7f7fd2', '#7f7fd2'], .6, 2.5)
    bonecas, a = moved(png, 'matrioscas', INTEIRA)
    img = over(img, bonecas, a)
    for x, y, r in pes:
        neve = monte(img, x, y + r * .1, r * 1.12, r * .13, ['#ffffff', '#ffffff', '#e2e1fb'], 1., 1.2)
        img = over(img, neve, 1 - a * (xx > x + r * 1.02))
    img = chao(img, ([(0, 1190), (180, 1232), (430, 1290), (690, 1230), (863, 1186)], *NEVE, 190, 3))
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#4c1a10', '#c8742a', parquet(), glow='#fff0c0', shine=.3, vein=.05)


# Só estes trechos da cena passam na frente do que se mexe (nuvem, duna, moldura): viram recorte com transparência.
def coberta(city):
    box = {'london': (40, 174, 228, 362), 'egypt': (40, 176, 240, 290), 'moscow': (76, 234, 180, 302)}[city]
    s, ax, ay, dx, dy = GRUPOS[city]['e']
    return [round(v) for v in (dx + s * (box[0] - ax), dy + s * (box[1] - ay), dx + s * (box[2] - ax), dy + s * (box[3] - ay))]


def scene(city, folder, on, probe=None):
    def part(name):
        if name == 'bank':
            return folder / 'bank-cloud.png'
        off = folder / f'{city}-{name}_off.png'
        return off if not on and off.exists() else folder / f'{city}-{name}.png'
    part.on = on
    part.away = lambda img, seen=1.: img if probe is None else np.ones_like(img) * probe
    g = GRUPOS[city]
    return globals()[city.replace('-', '_')](part, g['d'], g['e'])


def luzes(folder, out):
    """Janelas que acendem: a mesma conta de life.py, com os nomes e os lugares daqui."""
    code = (Path(os.environ['ORIGEM']) / 'life.py').read_text()
    for old, new in (("f'life-{name}.webp'", "f'roda-{name}.webp'"), ("core[200:380, :200] = diff[200:380, :200]", "core[260:450, :125] = diff[260:450, :125]"),
                     ("core[200:380, 720:] = diff[200:380, 720:]", "core[260:450, 738:] = diff[260:450, 738:]"),
                     ("(Path(__file__).parents[2] / 'prototypes/circus-preview/place-lights.mjs')", "(out / 'luzes.mjs')")):
        assert old in code, old
        code = code.replace(old, new)
    code = code.replace("if place == 'fuji':", "if place == 'nenhum':")            # o Fuji daqui não tem lanterna de papel
    sys.argv = ['life.py', str(folder), str(out)]
    space = {'__name__': 'life', '__file__': __file__}
    exec(compile(code, 'life.py', 'exec'), space)
    space['lights']('new-york', 'fuji', 'taj-mahal', 'moscow', 'paris')


def bichos(folder, out):
    """O que se mexe e só existe no teste: barcos, baleia, carpa, esguicho, pavão, ônibus e roda-gigante."""
    def grava(nome, peca, size, recorte=None, q=86):
        im = Image.open(folder / f'{peca}.png').convert('RGBA')
        im = im.crop([round(v * im.width) for v in recorte]) if recorte else im
        im.resize(size, Image.LANCZOS).save(out / f'roda-{nome}.webp', quality=q, method=6)
        print(nome, (out / f'roda-{nome}.webp').stat().st_size)
    grava('boat', 'new-york-veleiro', (168, 180)); grava('ferry', 'new-york-balsa', (248, 132)); grava('whale', 'fuji-baleia', (344, 224)); grava('koi', 'fuji-carpa', (184, 128))
    grava('fan', 'taj-mahal-pavao', (416, 308)); grava('peacock', 'taj-mahal-pavao_corpo', (416, 308)); grava('bus', 'london-bus', (216, 128)); grava('eye', 'london-wheel', (340, 340))
    n, w = 20, 140
    folha = Image.new('RGBA', (w * (n + 1), w))                          # o último quadro fica vazio: é a pausa entre um sopro e outro
    for k in range(n):
        folha.paste(Image.open(folder / f'fuji-esguicho-{k:02d}.png').convert('RGBA').resize((w, w), Image.LANCZOS), (w * k, 0))
    folha.save(out / 'roda-spout.webp', quality=80, method=6)
    print('spout', (out / 'roda-spout.webp').stat().st_size)


def carrossel(folder, out, w=104, h=130):
    """Cavalos (48 rumos em duas filas de 24) e a sanefa que passa na frente deles, no tamanho novo do carrossel."""
    folha = Image.new('RGBA', (w * 24, h * 2))
    for k in range(48):
        a = np.array(Image.open(folder / f'circus-horse-{k:02d}.png').convert('RGBA').crop((0, 22, 176, 242)).resize((w, h), Image.LANCZOS)).astype(float)
        fundo = max(0, -np.cos(np.pi * k / 24))                          # do outro lado, na sombra (a mesma conta de life.py)
        a[..., :3] = a[..., :3] * (1 - .3 * fundo) + np.array([150, 60, 130]) * .3 * fundo
        folha.paste(Image.fromarray(a.astype('uint8')), (w * (k % 24), h * (k // 24)))
    folha.save(out / 'roda-horse.webp', quality=62, alpha_quality=70, method=6)
    d = GRUPOS['circus']['d']
    s, ax, ay, dx, dy = d
    cena = np.array(Image.open(folder / 'circus.webp').convert('RGB')).astype('float32')
    cena = np.dstack([cena, moved(lambda part: folder / f'circus-{part}.png', 'monument', d)[1] * 255]).astype('float32')
    capa = np.zeros((round(96 * s), round(240 * s), 4), 'float32')
    for (x0, y0, x1, y1), (u, v) in (((484, 108, 724, 123), (0, 0)), ((570, 110, 638, 186), (0, 18))):     # sanefa e miolo, como em life.py
        yk, xk = np.mgrid[:round((y1 - y0) * s), :round((x1 - x0) * s)].astype('float32')
        r = np.s_[round(v * s):round(v * s) + yk.shape[0], round(u * s):round(u * s) + yk.shape[1]]
        capa[r] = cv2.remap(cena, xk + dx + s * (x0 - ax), yk + dy + s * (y0 - ay), cv2.INTER_CUBIC)[:capa[r].shape[0]]
    Image.fromarray((capa.clip(0, 255) + .5).astype('uint8')).save(out / 'roda-carousel.webp', quality=90, method=6)
    print(*(f'{n} {(out / f"roda-{n}.webp").stat().st_size}' for n in ('horse', 'carousel')))


if __name__ == '__main__':
    folder, out = Path(sys.argv[1]), Path(sys.argv[2])
    if sys.argv[3:] == ['luzes']:
        sys.exit(luzes(folder, out))
    if sys.argv[3:] == ['bichos']:
        sys.exit(bichos(folder, out))
    if sys.argv[3:] == ['carrossel']:
        sys.exit(carrossel(folder, out))
    for city in sys.argv[3:] or GRUPOS:
        c.finish(scene(city, folder, False), out / f'roda-{city}.webp')
        c.finish(scene(city, folder, False), folder / f'{city}.webp') if city in ('circus', 'london', 'egypt', 'moscow') else None
        if city in ('london', 'egypt', 'moscow'):
            seen = (scene(city, folder, False, 1.) - scene(city, folder, False, 0.)).mean(2).clip(0, 1)
            box = coberta(city)
            im = Image.open(folder / f'{city}.webp').convert('RGB').crop(box)
            im.putalpha(Image.fromarray((255 - seen * 255 + .5).astype('uint8')).crop(box))
            im.save(out / f'roda-cover-{city}.webp', quality=90, method=6)
        if any(folder.glob(f'{city}-*_off.png')):
            for on in (True, False):
                c.finish(scene(city, folder, on), folder / f"{city}-{'acesa' if on else 'apagada'}.png")
        print(city, (out / f'roda-{city}.webp').stat().st_size, flush=True)
    medidas = {k: {**v, **({'cobre': coberta(k)} if k in ('london', 'egypt', 'moscow') else {})} for k, v in GRUPOS.items()}
    (out / 'grupos.mjs').write_text('// Gerado por fundos.py: d é o lado do monumento, e é o lado esquerdo (escala, origem x e y, destino x e y no quadro).\nexport const GRUPOS=' + json.dumps(medidas) + ';\n')
