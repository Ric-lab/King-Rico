"""Os nove lugares recompostos para a slot redonda (tintas e peças são as da prévia, em compose.py).

ORIGEM=.../art-source/scenes python fundos.py /tmp/pecas pasta-de-saída [lugar ... | luzes | carrossel | enfeites | festa | trem | ganges]
Regras do dono: embaixo da máquina só aparece o piso do jogo, que vai até atrás da roda; toda peça pisa num chão visível
(rua, areia, neve, cais ou jardim), nunca em nuvem nem em gramado grande; de preferência construção de traço simples, e
bicho ou gente só pequeno, longe e discreto; partir do que já está bom na prévia.
GRUPOS diz quanto cada lado cresceu e para onde foi; o jogo lê os mesmos números para o que se mexe (grupos.mjs),
mais a crista por onde anda a caravana e o lugar das luzinhas do pinheiro.
"""
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.environ['ORIGEM'])
import compose as c
from bandeira import bandeira
from chuva import nuvem_carregada
from franca import francesa
from luzes_de_londres import cabines, janelas, neon, pernas, pernas_de_dia, predio, relogio, roda_de_dia
from compose import H, W, checker, deco, floor, gleam, harlequin, hill, lay_clouds, lit, lotus, octagons, orb, over, parquet, ramp, rgb, scales, smooth, star8, stars, tiles, xx, yy

# lugar: {d: monumento à direita, e: peça da esquerda}, cada um (escala, x e y de origem, x e y de destino)
GRUPOS = {
    'circus': dict(d=(1.65, 604, 36, 650, 28), e=(.5, 118, 260, 436, 84)),
    'egypt': dict(d=(1.4, 604, 22, 650, 20), e=(1.5, 40, 176, 44, 208)),
    'paris': dict(d=(1.72, 628, 8, 676, 14), e=(1.45, 150, 238, 172, 290)),
    'new-york': dict(d=(1.4, 634, 8, 672, 12), e=(1.27, 130, 330, 120, 396)),
    'fuji': dict(d=(1.3, 505, 68, 645, 58), e=(1, 0, 0, 0, 0)),
    'great-wall': dict(d=(1.5, 485, 150, 530, 178), e=(1.5, 485, 150, 530, 178)),
    'taj-mahal': dict(d=(1.55, 590, 26, 645, 24), e=(1, 0, 0, 0, 0)),
    'london': dict(d=(1.076, 663.5, 199.5, 718, 214), e=(.6, 134, 268, 246, 334.3)),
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


def cola(img, arquivo, x, y, w):
    """Cola um recorte inteiro no quadro, com o canto em (x, y) e largura w, exatamente no lugar pedido."""
    a = np.array(Image.open(arquivo).convert('RGBA')).astype('float32') / 255
    a[..., :3] *= a[..., 3:]
    n = int(a.shape[1] / w)
    if n > 2:                                                           # peça muito maior que o lugar: primeiro a média de n × n pontos, para não serrilhar
        a = a[:a.shape[0] // n * n, :a.shape[1] // n * n].reshape(a.shape[0] // n, n, a.shape[1] // n, n, 4).mean((1, 3))
    q = w / a.shape[1]
    a = cv2.warpAffine(a, np.array([[q, 0, x + (q - 1) / 2], [0, q, y + (q - 1) / 2]], 'float32'), img.shape[1::-1], flags=cv2.INTER_LINEAR).clip(0, 1)
    return over(img, (a[..., :3] / np.maximum(a[..., 3:], 1e-4)).clip(0, 1), a[..., 3])


def chao(img, *ondas):
    """O chão do lugar em ondas largas, como as dunas do Egito: cada uma é (crista, luz, sombra, fundura, semente)."""
    for k, (crista, luz, sombra, fundura, *semente) in enumerate(ondas):
        img = hill(img, crista, luz, sombra, fundura, *(semente or [k + 1]))
    return img


INTEIRA = (1, 0, 0, 0, 0)                                               # peça desenhada já nas medidas do quadro
FUNDO, PE = 900, 1322                                                   # onde o piso encontra o cenário (atrás da roda) e onde a moldura pisa


def piso(img, moldura, *cores, fundo=FUNDO, **jeito):
    """O piso do jogo vai até atrás da máquina: embaixo da roda só aparece ele. A moldura fica em pé em cima, com sombra e reflexo."""
    img = floor(img, fundo, *cores, mirror=.16, **jeito)                # quase sem reflexo do cenário: lá atrás é a mesma cor daqui
    img = over(img, ramp([(fundo - 4, '#fff0a8'), (fundo, '#f0a024'), (fundo + 5, '#7a3d06')], yy), np.clip(5 - np.abs(yy - fundo), 0, 1))
    cor, a = moldura
    a = a * np.clip(PE - yy, 0, 1)
    t = (yy - PE).clip(0)
    linha = (PE - 2 - t * 1.6).clip(0, H - 1).astype('float32')
    reflexo, quanto = (cv2.GaussianBlur(cv2.remap(k.astype('float32'), xx.astype('float32'), linha, cv2.INTER_LINEAR), (0, 0), sigmaX=5, sigmaY=13) for k in (cor * a[..., None], a))
    forca = .45 * (1 - np.clip(t / 330, 0, 1)) ** 1.4 * (yy >= PE)
    img = img * (1 - quanto * forca)[..., None] + reflexo * forca[..., None]
    pe = a[PE - 6:PE - 5] * np.exp(-(t / 15) ** 1.5) * (yy >= PE)          # sombra de contato, mais escura colada na base
    img = over(img, rgb(cores[0]) * .25, cv2.GaussianBlur(pe.astype('float32'), (0, 0), 3) * .75)
    return over(img, cor, a)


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


# Circo: um chão só, de coluna a coluna, com a tenda e o carrossel de pé nele (POR-QUE-FUNCIONA.md).
TENDA = (1.03, 164, 490.9, 165, 487.5)                                      # tamanho, x e pé da peça, x e pé no quadro
PIPOCA = (.3, 431.5, 484, 100, 563)
PRACA = 448                                                             # onde a praça encontra o parque lá do fundo
MURETA = (513, 543)                                                     # a mureta do picadeiro, que atravessa a tela inteira; a tenda e o carrossel terminam antes dela, com chão à vista no meio (dono, 25/12)
TRILHO = [(20, 372), (52, 270), (86, 226), (122, 262), (166, 372), (208, 300), (246, 238), (286, 262), (330, 352), (384, 396), (440, 380)]      # a montanha-russa: por onde passa o trilho, no quadro
VAGAO = 27                                                              # distância entre os carros do trem
TREM = 5200                                                             # quanto o trem da montanha-russa leva para atravessar, em milissegundos


def trilho_do_circo(n=240):
    sys.path.insert(0, str(Path(__file__).with_name('novas')))
    from clay import curve
    return np.array([q[:2] for q in curve([(*q, 0) for q in TRILHO], n // (len(TRILHO) - 1))])


def risca(linhas, grossura, q=4):
    """Traços lisos no quadro: cada linha é uma lista de pontos (x, y)."""
    a = np.zeros((620 * q, W * q), 'uint8')
    for l in linhas:
        cv2.polylines(a, [np.round((np.array(l) * q + q / 2) * 16).astype('int32')], False, 255, max(1, round(grossura * q)), cv2.LINE_AA, 4)
    a = cv2.resize(a, (W, 620), interpolation=cv2.INTER_AREA) / 255.
    return np.pad(a, ((0, H - 620), (0, 0)))


def cheia(pontos, q=4):
    a = np.zeros((620 * q, W * q), 'uint8')
    cv2.fillPoly(a, [np.round(np.array(pontos) * q * 16).astype('int32')], 255, cv2.LINE_AA, 4)
    return np.pad(cv2.resize(a, (W, 620), interpolation=cv2.INTER_AREA) / 255., ((0, H - 620), (0, 0)))


def parque(img):
    """O parque ao longe em silhueta violeta, como os prédios de Paris: a montanha-russa cheia, de poucas travessas, e a fila de barracas com janelinhas acesas."""
    t = trilho_do_circo()
    alto = lambda x: float(np.interp(x, t[:, 0], t[:, 1]))
    corpo = ramp([(220, '#a552c4'), (340, '#b05ac0'), (PRACA, '#cc70b4')], yy)
    img = over(img, corpo, cheia([(t[0, 0], PRACA + 4), *t, (t[-1, 0], PRACA + 4)]) * .62)
    xs = range(22, 440, 22)
    img = over(img, rgb('#8a43b4'), risca([[(x, alto(x)), (x, PRACA + 4)] for x in xs], 2.6) * .55)
    img = over(img, rgb('#8a43b4'), risca([[(a, y), (a + 22, y - 44 * (1 if k % 2 else -1) * .5)] for k, a in enumerate(xs) for y in range(250, PRACA, 44) if y - 24 > max(alto(a), alto(a + 22))], 1.6) * .4)
    img = over(img, rgb('#7a2f9e'), risca([t + (0, 3.5)], 4.4))
    img = over(img, rgb('#ff8fa0'), risca([t], 2.8))
    for k, x in enumerate(range(33, 440, 22)):
        img = gleam(img, x, alto(x) - 1, 7, '#ffd890', .55)
        img = over(img, rgb('#fff6d0'), np.clip(2.9 - np.hypot(xx - x, yy - alto(x) + 1), 0, 1))
    for x, topo, larg, cor in ((62, 398, 58, '#9a4fb4'), (300, 392, 74, '#9a4fb4'), (372, 404, 60, '#a85ab2'), (430, 396, 66, '#9a4fb4')):      # barracas
        img = over(img, rgb(cor), cheia([(x - larg / 2, topo + 26), (x, topo), (x + larg / 2, topo + 26)]))
        img = over(img, rgb('#c06ab4'), cheia([(x - larg * .42, topo + 26), (x + larg * .42, topo + 26), (x + larg * .42, PRACA + 4), (x - larg * .42, PRACA + 4)]))
        img = over(img, rgb('#ffd27a'), cheia([(x - larg * .24, topo + 34), (x + larg * .24, topo + 34), (x + larg * .24, PRACA - 6), (x - larg * .24, PRACA - 6)]))
    return img


def praca(img):
    """Chão calmo, num tom quente só, com as juntas correndo para o fundo, e a mureta azul do picadeiro de lado a lado."""
    a, b = MURETA
    t = (yy - PRACA).clip(0)
    fuga = (xx - 431.5) / (t + 60)
    placas = np.minimum(np.abs(fuga * 2.4 - np.round(fuga * 2.4)) / 2.4 * (t + 60), np.abs(yy - np.where(yy < b, PRACA + 19, b + 38 * np.round((yy - b) / 38).clip(1))))
    chao = over(ramp([(PRACA, '#ffc79a'), (b, '#ffd3a0'), (FUNDO, '#f6b487')], yy), rgb('#d98a78'), np.clip(1.2 - placas, 0, 1) * .5)
    img = over(img, chao, np.clip(yy - PRACA + .5, 0, 1))
    return over(img, rgb('#a8508a'), np.exp(-(t / 5) ** 1.2) * (yy >= PRACA) * .35)


def picadeiro(img):
    a, b = MURETA
    dentro = lambda y0, y1: np.clip(yy - y0 + .5, 0, 1) * np.clip(y1 - yy + .5, 0, 1)
    img = over(img, rgb('#a8508a'), np.exp(-((yy - b).clip(0) / 9) ** 1.2) * (yy >= b - 1) * .5)            # sombra dela na praça
    img = over(img, ramp([(a, '#5a48d8'), (b, '#3426a0')], yy), dentro(a, b))
    img = over(img, ramp([(a - 5, '#fff3b8'), (a - 1, '#f6b530'), (a + 4, '#a8590c')], yy), dentro(a - 5, a + 4))
    img = over(img, ramp([(b - 4, '#ffd95e'), (b + 1, '#b8660f')], yy), dentro(b - 4, b + 1))
    meio = (a + b) / 2 + 1
    ang, estrela = np.arange(10) * np.pi / 5, []
    for x in range(26, W, 54):
        q = np.where(np.arange(10) % 2 == 0, 9.5, 4.1)
        estrela.append(cheia(np.stack([x + q * np.sin(ang), meio - q * np.cos(ang)], 1)))
    return over(img, rgb('#ffd84a'), np.maximum.reduce(estrela))


def circus(png, d, e):
    img = ramp([(0, '#2a2090'), (100, '#6430bc'), (200, '#c24cbe'), (300, '#fa78ac'), (430, '#ffb08a'), (1300, '#ffbe92')], yy)
    img = stars(img, 170, 110, 21)
    img = over(img, rgb('#ffd8a0'), np.exp(-(((xx - d[3]) / 290) ** 2 + ((yy - 230) / 140) ** 2)) * .6)
    img = lay_clouds(img, [(-60, -30, 980, 420, True, .5)], '#ffd8d0', '#b04fc4')
    far, a = moved(png, 'tents', (1.3, 604, 241, 618, 322))
    img = over(img, over(far, rgb('#c86ac0'), smooth(180, 330, yy) * .4), a * .95 * (xx > 600))      # só a da direita: as outras sobravam aos pedaços atrás do King
    for y, r, q in ((130, 220, .3), (200, 90, .35)):
        img = gleam(img, d[3], y, r, '#ffd890', q)
    img = parque(img)
    img = png.away(img)                                                 # o trem passa aqui, atrás da tenda
    img = praca(img)
    s, _, _, x, pe = TENDA
    img = monte(img, x + 8, pe - 8, 138 * s, 12, ['#b0587e', '#b0587e'], .55, 5)      # sombra no pé da tenda e do carrossel
    img = over(img, *moved(png, 'tenda', TENDA))
    img = monte(img, 650, 480, 288, 14, ['#b0587e', '#b0587e'], .6, 5)
    img = over(img, *moved(png, 'palco', INTEIRA))
    wheel, a = moved(png, 'monument', d)
    base = d[4] + d[0] * (207 - d[2])
    img = over(img, wheel, a * (1 - smooth(base + 1, base + 5, yy)))
    img = picadeiro(img)
    s, _, _, x, pe = PIPOCA
    img = monte(img, x + 8, pe + 2, 175 * s, 9, ['#a8508a', '#a8508a'], .6, 4)
    img = over(img, *moved(png, 'pipoca', PIPOCA))
    moldura, a = c.layer(png, 'frame')
    return piso(img, (moldura * rgb('#d89ab0'), a), '#4a0a4a', '#a8248c', harlequin(), glow='#ffc0e0', shine=.3)      # moldura mais escura que a cena


TRILHA = [(0, 432), (170, 410), (330, 418), (520, 440), (700, 408), (863, 378)]
ESFINGE = (110, 386, 1.2)                                               # onde ela fica: x, pé e tamanho (pontos do quadro por medida da peça); ao fundo, menor que as duas pirâmides, com o rosto no vão entre a coluna e a pirâmide


def egypt(png, d, e):
    img = ramp([(0, '#3a2a9e'), (90, '#8a3fc0'), (190, '#ee5f9c'), (300, '#ff9a5c'), (430, '#ffb968'), (700, '#ffc87c'), (1300, '#ffb872')], yy)
    img = stars(img, 110, 60, 11)
    img = orb(img, 492, 196, 50, '#fff3c0', '#ffc24a', 110)
    img = lay_clouds(img, [(-60, -40, 980, 420, True, .55), (-160, 60, 1100, 420, False, .45)], '#ffd0a8', '#d85ab4')
    img = over(img, *moved(png, 'piramides', d))
    img = over(img, rgb('#ff9f66'), smooth(200, 330, yy) * .34)
    img = chao(img, ([(0, 338), (190, 346), (330, 330), (470, 312), (600, 302), (740, 304), (863, 316)], '#ffd489', '#e8843e', 130, 1))
    x, pe, s = ESFINGE
    img = monte(img, x + 62, pe + 10, 62 * s, 7, ['#a8483c', '#a8483c'], .5, 4)
    img = cola(img, png('esfinge'), x - 78 * s, pe - 90 * s, 156 * s)
    img = chao(img, ([(0, pe + 17), (60, pe + 13), (x, pe + 11), (240, pe + 15), (330, pe + 28), (430, pe + 50), (863, pe + 60)], '#ffcb7c', '#e58c4a', 120, 3))      # a duna da frente cobre o pé da base
    img = png.away(img)                                                 # a caravana atravessa a tela aqui, na crista da segunda duna
    img = chao(img, (TRILHA, '#ffc06e', '#dd6f44', 190, 5), ([(0, 520), (150, 548), (330, 600), (520, 600), (720, 540), (863, 498)], '#ffc878', '#d8683e', 190, 9))
    img = liso(img, 620, 760, (330, '#ffb968'), (700, '#ffc87c'), (1300, '#ffb872'))
    return piso(img, c.layer(png, 'frame'), '#062f45', '#17809a', lotus(), glow='#ffe0a0', shine=.3, vein=.06)


def rua(img, y0, tons, meio='#fff0d0', faixa=(480, 560), nitida=False):
    """Rua atravessada: calçada de lá, asfalto com a linha do meio e calçada de cá, com as pedras fugindo para longe. nitida: juntas de traço cheio, mesmo as bem deitadas."""
    a, b = faixa
    pedra, junta, asfalto = tons
    fuga = (xx - 431.5) / (yy - y0 + 60).clip(1)                        # as juntas da calçada correm para o fundo da cena
    placas = np.minimum(np.abs(fuga * 3 - np.round(fuga * 3)) / 3 * (yy - y0 + 60).clip(1) / (np.hypot(1, fuga) if nitida else 1), np.abs(yy - np.where(yy < a, y0 + 13, b + 34 * np.round((yy - b) / 34).clip(1))))
    calcada = over(ramp([(y0, pedra[0]), (a, pedra[1]), (b, pedra[0]), (FUNDO, pedra[1])], yy), rgb(junta), np.clip(1.2 - placas, 0, 1) * .55)
    img = over(img, calcada, np.clip(yy - y0 + .5, 0, 1))
    chao = ramp([(a, asfalto[0]), (b, asfalto[1])], yy) * (.95 + .1 * c.noise((H, W), 26, 6, 3))[..., None]
    img = over(img, chao, np.clip(yy - a, 0, 1) * np.clip(b - yy, 0, 1))
    img = over(img, rgb(meio), np.clip(2.6 - np.abs(yy - (a + b) / 2), 0, 1) * np.clip(27 - np.abs((xx + 14) % 86 - 43), 0, 1))
    for y, alto in ((a, 5), (b, 6)):                                    # meio-fio: quina clara e sombra embaixo
        img = over(img, ramp([(y - 1, '#fff6e2'), (y + alto - 1, '#d9a892')], yy), np.clip(yy - y + 1, 0, 1) * np.clip(y + alto - yy, 0, 1))
        img = over(img, rgb('#3f2c5c'), np.clip(yy - y - alto + 1, 0, 1) * np.exp(-((yy - y - alto).clip(0) / 5) ** 1.2) * (.5 if y == a else .22))
    return img


def paris(png, d, e):
    img = ramp([(0, '#4b46cf'), (120, '#9a58d8'), (270, '#ff7fb4'), (450, '#ffae8c'), (1300, '#ffc48c')], yy)
    img = over(img, rgb('#ffe9a8'), np.exp(-(((xx - 620) / 260) ** 2 + ((yy - 380) / 160) ** 2)) * .8)
    img = lay_clouds(img, [(-60, -30, 980, 420, False, .8), (-160, 200, 1100, 420, True, .55)], '#fff0d8', '#f07ab4')
    pe, calcada = d[4] + d[0] * 262, 446
    city, a = moved(png, 'city', INTEIRA)
    img = over(img, over(city, rgb('#f58fb4'), .24 + .2 * smooth(380, 470, yy)), a)
    img = rua(img, calcada, (('#ffd9b4', '#f0b9a0'), '#c98a92', ('#8f76a6', '#75608f')))
    img = monte(img, 690, 466, 118, 7, ['#9a5a78', '#9a5a78'], .5, 3)      # sombra no pé da torre e do Arco
    img = c.place(img, png('monument'), d[0] * 262, d[3], pe)
    img = monte(img, 172, 469, 112, 8, ['#9a5a78', '#9a5a78'], .6, 3)
    img = c.place(img, png('arco'), 212, 170, 470)
    return piso(img, c.layer(png, 'frame'), '#5a1038', '#9c2a5c', tiles(.33, turn=45), glow='#ffb8a8')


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
    return piso(img, c.layer(png, 'frame'), '#101a52', '#2c4bb0', deco, glow='#ff9ad0', shine=.35)


# Fuji. A Skytree fica lá longe, acesa: meio e pé dela (a encosta do Fuji esconde a base). Os dois maneki-neko ficam em segundo plano, na beira do cais:
# meio de cada pedestal, chão em que o gato senta, pontos por medida da escultura e o recorte dela (os números de novas/fuji.py).
TORRE, HALO = (240, 370), (7., .8, .97)                                 # halo: largura e força da luz no céu em volta e quanto da torre passa pelo ar
GATOS, SENTA, GATO = {'e': 150, 'd': 713}, 424, 1.25
QUADRO, ACENO, PASSOS = (-64, 64, -68, 120), {'e': (0, 48, 28, 116), 'd': (-16, 48, 28, 116)}, 14


def cais(img, y0):
    """Cais de pedra na beira do lago: borda mais clara e lajes que fogem para longe."""
    t = (yy - y0).clip(0)
    fuga = (xx - 431.5) / (t + 90)
    juntas = np.minimum(np.abs(fuga * 3 - np.round(fuga * 3)) / 3 * (t + 90) / np.hypot(1, fuga), np.abs(t - 14 - 32 * np.round((t - 14) / 32).clip(0)))
    pedra = over(ramp([(y0, '#fbf1ee'), (y0 + 13, '#f1e0df'), (y0 + 15, '#e9d6d8'), (700, '#d0b5c1'), (FUNDO, '#c7a9b8')], yy), rgb('#9a7a90'), np.clip(1.2 - juntas, 0, 1) * .55)
    img = over(img, rgb('#33559c'), np.exp(-((y0 - yy).clip(0) / 5) ** 1.3) * .4)      # a sombra da borda na água
    return over(img, pedra, np.clip(yy - y0 + .5, 0, 1))


def fuji(png, d, e, gatos=True, luz=''):
    img = ramp([(0, '#2f97ea'), (150, '#64b9f4'), (260, '#9fcdf6'), (340, '#f6c9dc'), (400, '#ffc0b4'), (1300, '#ffd0c0')], yy)
    img = lay_clouds(img, [(-60, -50, 980, 420, True, .9)], '#fffaf2', '#ffb0c8')
    lago, (x, pe) = 392, TORRE
    torre = cola(np.zeros((H, W, 3)), png(f'skytree{luz}'), x - 30, pe - 208, 60).max(2)
    aura = cv2.GaussianBlur((torre > .02).astype('float32'), (0, 0), HALO[0]) * HALO[1]
    img = 1 - (1 - img) * (1 - aura[..., None] * rgb('#9fd4ff' if luz else '#e3b4ff'))                 # a luz da torre no céu em volta
    img = over(img, cola(img, png(f'skytree{luz}'), x - 30, pe - 208, 60), np.full((H, W), HALO[2]))  # um pouco de céu por cima: ela está longe
    img = over(img, *moved(png, 'mountain', d))
    img = over(img, rgb('#ffd0d8'), smooth(300, lago, yy) * .3)
    img = agua(img, lago, [(lago, '#ffd4d4'), (470, '#b7ccf0'), (640, '#74b0ec'), (980, '#4c94e0'), (1322, '#3a80d6')], '#fff4f4', '#3f78c8', .7, 260)
    img = cais(img, 490)
    for lado in GATOS if gatos else ():
        img = monte(img, GATOS[lado] + 4, SENTA + 66 * GATO - 1, 47 * GATO, 5, ['#6e4f72', '#6e4f72'], .55, 3)
        x, y, w, _ = caixa(lado, *QUADRO)
        img = cola(img, png(f'neko_{lado}'), x, y, w)
    return piso(img, c.layer(png, 'frame'), '#6e0f1c', '#c4262c', scales(.3), glow='#ffb0a0', vein=0)


URSO, PANDA = (698, 141.1, .28), (-42, 78, -5, 111)                     # onde o panda senta (x, pé e tamanho de cada medida da escultura) e o recorte dele: x0, x1, z0, z1

PANO = (64, 96)                                                         # o pano da bandeira do dragão, em pontos do quadro, antes de encolher
BANDEIRAS = ((589, 328, 40, 60), (667, 356, 48, 72))                    # uma na passagem, mais ao fundo, e outra na torre do panda (dono, 25/12): meio, alto, largura e altura. Cada parede tem a sua; acabam antes da roda


def enfeites_da_muralha(folder):
    """O meio de cada lanterna das casinhas, como saiu do Blender, e o lugar do panda e das bandeiras no quadro: x, y, largura e altura."""
    x0, x1, z0, z1 = PANDA
    return dict(lanternas=json.loads((folder / 'great-wall-monument.json').read_text())['lanternas'],
                bandeiras=[[x - w / 2, y, w, h] for x, y, w, h in BANDEIRAS],
                panda=[round(v, 1) for v in (URSO[0] + x0 * URSO[2], URSO[1] - z1 * URSO[2], (x1 - x0) * URSO[2], (z1 - z0) * URSO[2])])


def paredes(img):
    """Separa as três paredes da direita, que pareciam uma só (dono, 25/12): a passagem fica recuada, na sombra da torre do panda e do próprio beiral, e a torre escurece onde o muro do caminho sai dela."""
    torre, beiral, muro = 626.2 - (yy - 250) * .0145, 252, 693.3        # onde cada parede encontra a outra, no quadro
    dentro = lambda a, b: np.clip(xx - a + .5, 0, 1) * np.clip(b - xx + .5, 0, 1)
    passagem = dentro(480, torre) * np.clip(yy - beiral + .5, 0, 1)
    recuo = .28 + .34 * np.exp(-(torre - xx).clip(0) / 13) + .26 * np.exp(-(yy - beiral).clip(0) / 9)
    img = over(img, rgb('#7a3d1c'), passagem * recuo)
    return over(img, rgb('#7a3d1c'), dentro(640, muro) * smooth(318, 372, yy) * .34 * np.exp(-(muro - xx).clip(0) / 9))


def varao(img, onde):
    """O varão dourado de uma bandeira, com uma bola em cada ponta, e a sombra dela na pedra. O pano é peça solta: balança por código."""
    x, y, w, h = onde
    a = cv2.resize(bandeira(*PANO)[..., 3], (w, h), interpolation=cv2.INTER_AREA)
    pano = np.zeros((H, W), 'float32')
    pano[y + 5:y + 5 + h, x - w // 2 + 4:x + w // 2 + 4] = a
    img = over(img, rgb('#4a2008'), cv2.GaussianBlur(pano, (0, 0), 3.2) * .5)
    ponta = w / 2 + 4
    sombra = np.clip(3.6 - np.abs(yy - y - 4), 0, 1) * np.clip(ponta + 2 - np.abs(xx - x - 2), 0, 1)
    img = over(img, rgb('#4a2008'), cv2.GaussianBlur(sombra.astype('float32'), (0, 0), 1.6) * .6)
    img = over(img, ramp([(y - 2.6, '#a8620a'), (y - 1.2, '#fff2b0'), (y + .6, '#f5b52e'), (y + 2.8, '#8a4a06')], yy), np.clip(3. - np.abs(yy - y), 0, 1) * np.clip(ponta - np.abs(xx - x), 0, 1))
    for s in (-1, 1):
        r = np.hypot(xx - x - s * ponta, yy - y)
        luz = np.hypot(xx - x - s * ponta + 1.4, yy - y + 1.6)
        img = over(img, ramp([(0, '#fff6c8'), (2.2, '#ffcf4a'), (4.6, '#d98a14'), (6.4, '#8a4a06')], luz), np.clip(5.2 - r, 0, 1))
    return img


def great_wall(png, d, e):
    img = ramp([(0, '#2f8fe6'), (110, '#7cc6f2'), (240, '#ffe9c4'), (400, '#ffdca8'), (1300, '#ffe6bc')], yy)
    img = lay_clouds(img, [(-60, -60, 980, 420, True, 1.)], '#ffffff', '#ffd3b4')
    far, a = moved(png, 'sierras', (1.15, 431, 100, 431, 100))
    img = over(img, far, a)
    img = over(img, rgb('#fff0d2'), smooth(110, 380, yy) * .5)
    muro, a = moved(png, 'monument', INTEIRA)                           # a muralha dá a volta na roda
    img = paredes(over(img, muro, a))
    for x, y in enfeites_da_muralha(png('monument').parent)['lanternas']:      # a luz das lanternas se espalha em volta
        longe = np.hypot(xx - x, yy - y)
        img = 1 - (1 - img) * (1 - rgb('#ff8a3a') * (.17 * np.exp(-(longe / 20) ** 1.7) * (1 - np.exp(-(longe / 13) ** 4)))[..., None])
    for onde in BANDEIRAS:
        img = varao(img, onde)
    img = piso(img, c.layer(png, 'frame'), '#0b4a3c', '#1f9070', octagons(), glow='#ffe6a0', vein=.05)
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
    return img


def jardim(img, x0, fuga, pe, travessa):
    """O jardim do Taj em linhas retas: espelho d'água com borda de mármore, passeio de arenito dos dois lados e outro que atravessa."""
    t = (yy - fuga).clip(1)
    lado = np.abs(xx - x0) / t                                          # 0 no meio da água; cresce para os lados
    a, b = travessa
    corte = np.floor(np.log(t) * 9) % 2                                 # faixas de corte da grama, cada vez mais largas para cá
    img = over(img, ramp([(pe, '#a6dc88'), (430, '#74c676'), (620, '#4fae74'), (FUNDO, '#3c9a70')], yy) * (1 - .05 * corte)[..., None], np.clip(yy - pe + .5, 0, 1))
    seca = np.clip(yy - pe - 2, 0, 1) * np.clip(b - yy, 0, 1)
    def faixa(de, ate, tons, sombra=0.):
        nonlocal img
        k = np.clip((lado - de) * t + .5, 0, 1) * np.clip((ate - lado) * t + .5, 0, 1)
        img = over(img, ramp([(pe, tons[0]), (560, tons[1])], yy) * (1 - sombra * np.exp(-((lado - de) * t / 5).clip(0) ** 1.4))[..., None], k * seca)
    faixa(.47, .78, ('#ffd9bb', '#f2ae8e'), .18)                        # passeio
    juntas = np.clip(1.1 - np.abs((np.log(t) * 7) % 1 - .5) * t / 3.5, 0, 1) * (lado > .47) * (lado < .78)
    img = over(img, rgb('#c97f6c'), juntas * seca * .45)
    faixa(.40, .47, ('#fffaf0', '#fff2e0'))                             # borda de mármore
    v = (pe - 1 - (yy - pe).clip(0) * 1.9).clip(0, H - 1).astype('float32')      # água parada: o Taj inteiro de cabeça para baixo
    poco = cv2.remap(cv2.GaussianBlur(img.astype('float32'), (0, 0), 5), (x0 + (xx - x0) * .8).astype('float32'), v, cv2.INTER_LINEAR)
    poco = over(ramp([(pe, '#ffe6d0'), (385, '#9cc4f4'), (470, '#5f9ae2')], yy), poco, np.full((H, W), .4))
    poco = over(poco, rgb('#fff4e6'), riscos(pe + 10, semente=5, quantos=150) * .35)
    img = over(img, poco, np.clip((.40 - lado) * t + .5, 0, 1) * np.clip(yy - pe - 3, 0, 1) * np.clip(a + 1 - yy, 0, 1))
    img = over(img, rgb('#274f8e'), np.clip((.40 - lado) * t + .5, 0, 1) * np.exp(-((.40 - lado) * t / 4).clip(0) ** 1.3) * (yy > pe + 3) * (yy < a) * .45)
    fuga2 = (xx - x0) / (yy - 300).clip(1)                              # passeio que atravessa, onde pisa o quiosque
    laje = over(ramp([(a, '#ffd6b6'), (b, '#eeaa8c')], yy), rgb('#c97f6c'), np.clip(1.1 - np.minimum(np.abs(fuga2 * 4 - np.round(fuga2 * 4)) / 4 * (yy - 300).clip(1), np.abs(yy - (a + b) / 2 + 3)), 0, 1) * .45)
    img = over(img, laje, np.clip(yy - a + .5, 0, 1) * np.clip(b - yy + .5, 0, 1))
    for y, alto in ((a, 4), (b, 7)):                                    # beiras de mármore
        img = over(img, ramp([(y, '#fffaf0'), (y + alto, '#e6c4b0')], yy), np.clip(yy - y + .5, 0, 1) * np.clip(y + alto - yy + .5, 0, 1))
    return over(img, rgb('#1f6a56'), np.clip(yy - b - 7, 0, 1) * np.exp(-((yy - b - 7).clip(0) / 7) ** 1.2) * .4)


GANGE = (.88, 165, 417, 168, 414)                                       # a margem do Ganges à esquerda (tamanho, x e linha da água na peça e no quadro)

CHAMAS = (50, 344, 330, 72)                                             # o recorte das chamas da escadaria; o jogo usa o mesmo em vida.mjs


def do_taj(x0, fuga):
    """Onde é rio (1) e onde é jardim (0): a beira do jardim segue a mesma fuga do passeio e fica atrás do King e da roda."""
    return np.clip(x0 - 1.45 * (yy - fuga) - xx + .5, 0, 1)


def taj_mahal(png, d, e):
    img = ramp([(0, '#122a86'), (130, '#2457b4'), (250, '#4f8fd0'), (360, '#ffc9a8'), (1300, '#ffd2a6')], yy)
    img = stars(img, 260)
    img = orb(img, d[3], 134, 138, '#fff0c4', '#8fb8ff', 100, .07)
    img = lay_clouds(img, [(-60, 60, 980, 420, True, .55)], '#ffe3d6', '#7f8fdc')
    pe, fuga = round(d[4] + d[0] * 200), 262
    copa = np.zeros((H, W))                                             # arvoredo ao longe: só a silhueta, na bruma
    for k in range(34):
        x, r = k * 27 - 14, 13 + 7 * np.sin(k * 2.4) + 4 * np.sin(k * 5.1)
        copa = np.maximum(copa, np.clip(r - np.hypot(xx - x, (yy - pe - 1) * 1.05) + .5, 0, 1))
    img = over(img, ramp([(pe - 26, '#8fc8b8'), (pe, '#74b8a0')], yy), copa * (yy < pe + 3))
    img = c.place(img, png('monument'), d[0] * 200, d[3], pe)
    if png.on:
        img = lit(img, (500, 150, 790, pe), '#ffb84a', 6, .5)
    img = jardim(img, d[3], fuga, pe, (456, 500))
    for y in (347, 364, 389, 425):                                      # ciprestes em fila, acompanhando o passeio
        for s in (-1, 1):
            x, h = d[3] + s * .93 * (y - fuga), .58 * (y - fuga)
            img = monte(img, x + h * .16, y - 1, h * .27, h * .06, ['#1f6a56', '#1f6a56'], .45, 1.5)
            img = c.place(img, png('cipreste'), h, x, y)
    margem, a = moved(png, 'gange', GANGE)
    margem = over(margem, rgb('#8f86e0'), .04 + .20 * (1 - smooth(200, 350, yy)))      # a noite azula o que está longe
    img = over(img, margem, a)
    y0, rio = GANGE[4], do_taj(d[3], fuga)
    noite = agua(img, y0, [(y0, '#8fb6ff'), (450, '#4f8cec'), (520, '#2c66d2'), (640, '#1f4db0'), (900, '#1a3f96')], '#d8e8ff', '#1a43a0', .5, 60)
    noite = over(noite, rgb('#ffc46a'), riscos(y0 + 4, y0 + 130, 12, 110) * .7)      # o ouro das janelas na água
    beira = np.clip(6.5 - np.abs(d[3] - 1.45 * (yy - fuga) - xx - 2), 0, 1) * (yy > y0)
    img = over(img, noite, rio * (yy > y0))
    img = over(img, ramp([(y0, '#fffaf0'), (640, '#e6c4b0')], yy), beira)
    return piso(img, c.layer(png, 'frame'), '#07404a', '#1b9c98', star8(), glow='#ffe0b0', shine=.3, vein=.05)


PALACIO = 333                                                           # onde o Parlamento acaba no render (0 a 1000): num pilar que fica atrás do King em qualquer tela


def parlamento(png):
    """O render do Parlamento segue para a esquerda até sair do quadro. Aqui ele acaba num pilar atrás do King: daquele lado ficam só a roda-gigante e o céu."""
    im = Image.open(png('monument')).convert('RGBA')
    k = im.width / 1000
    a = np.array(im).astype('float32') / 255
    a[..., :3] *= a[..., 3:]
    a[:, :round(PALACIO * k)] = 0
    u0, u1, v, passo = (round(n * k) for n in (494, 588, 735, 116))      # a torre do meio aparecia só como uma lasca atrás da orelha do King: ali o telhado segue reto
    a[:v, u0:u1] = a[:v, u0 + passo:u1 + passo]
    return a, k


def nuvens(w=980, h=436):
    """As nuvens pintadas da prévia numa tira que emenda nela mesma, para andarem no céu de Londres sem fim nem corte."""
    a, luz = (cv2.GaussianBlur(k.astype('float32'), (0, 0), .9) for k in c.clouds())
    alto, largo = a.shape
    y, x = np.mgrid[:alto, :largo]
    a = np.clip((a - .1) / .9, 0, 1) * np.clip((y - 30) / 40, 0, 1) * np.clip((alto - 8 - y) / 40, 0, 1)
    a = a * (1 - np.clip(1 - (np.minimum(x, largo - 1 - x) / 60) ** 2 - (y / 85) ** 2, 0, 1) ** .3)      # sem os capitéis que apareciam nos cantos da pintura
    m = 90                                                              # a ponta direita se funde com a esquerda
    t = np.linspace(0, 1, m)[None]
    fecha = lambda k: np.hstack([k[:, :m] * t + k[:, -m:] * (1 - t), k[:, m:-m]]).astype('float32')
    a, luz = (cv2.resize(np.hstack([k] * 3), (3 * w, h + 40), interpolation=cv2.INTER_CUBIC)[20:-20, w:2 * w].clip(0, 1) for k in map(fecha, (a, luz)))
    tom = np.clip((luz - .45) / .4, 0, 1)[..., None]
    a = a * np.minimum(1, np.minimum(np.arange(h), np.arange(h)[::-1]) / 36)[:, None]
    return Image.fromarray((np.dstack([rgb('#c9d2f4') * (1 - tom) + rgb('#ffffff') * tom, a]) * 255 + .5).astype('uint8'))


def mureta(img, y0, y1):
    """Mureta de pedra no fim da calçada de lá: vãos rebaixados, capa clara e um pilarete a cada tanto."""
    vao = np.clip(5.2 - np.abs((xx + 4) % 16 - 8), 0, 1) * np.clip(yy - y0 - 4, 0, 1)
    img = over(img, over(ramp([(y0, '#f7dfb2'), (y1, '#dcb680')], yy), rgb('#b98d5c'), vao * .55), np.clip(yy - y0, 0, 1) * np.clip(y1 - yy, 0, 1))
    pilar = np.clip(8.5 - np.abs((xx + 22) % 96 - 48), 0, 1)
    img = over(img, ramp([(y0 - 8, '#fff0cc'), (y1, '#e6c08a')], yy), pilar * np.clip(yy - y0 + 8, 0, 1) * np.clip(y1 - yy, 0, 1))
    capa = np.maximum(np.clip(yy - y0 + 3, 0, 1) * np.clip(y0 + 3 - yy, 0, 1), np.clip(11.5 - np.abs((xx + 22) % 96 - 48), 0, 1) * np.clip(yy - y0 + 12, 0, 1) * np.clip(y0 - 7 - yy, 0, 1))
    return over(img, rgb('#fff6de'), capa)


def atras_da_mureta(x, y, y0=436):
    """1 onde se vê o que fica atrás da mureta, 0 onde ela tapa: a capa corrida e os pilaretes, nas medidas de mureta()."""
    poste = np.abs((x + 22) % 96 - 48)
    tapa = lambda meia, topo: np.clip(meia + .5 - poste, 0, 1) * np.clip(y - topo + .5, 0, 1)
    return (1 - np.clip(y - y0 + 3.5, 0, 1)) * (1 - np.maximum(tapa(11, y0 - 12), tapa(8, y0 - 8)))


GHERKIN = (67, 178, 92, 266)                                            # o 30 St Mary Axe no canto esquerdo, atrás da mureta, que tapa o pé dele (dono, 25/12): x, y, largura e altura


def london(png, d, e):
    img = ramp([(0, '#1f6fd8'), (140, '#5aa9f0'), (290, '#b5dcf6'), (430, '#ffe6b8'), (1300, '#ffe0b4')], yy)
    img = png.away(img)                                                 # as nuvens passam aqui; a roda-gigante inteira é do jogo (rodaAcesa, em vida.mjs)
    x, y, w, h = GHERKIN
    img = cola(img, png('gherkin'), x, y, w)
    img = mureta(img, 436, 458)
    s, ax, ay, dx, dy = d
    a, k = parlamento(png)
    q = 420 * s / (884 * k)                                             # o relógio do render fica em (866, 468) e cai no ponto dos ponteiros
    m = np.array([[q, 0, dx - 866 * k * q], [0, q, dy - 468 * k * q]], 'float32')
    a = cv2.warpAffine(cv2.GaussianBlur(a, (0, 0), .35 / q) if q < .8 else a, m, (W, H), flags=cv2.INTER_AREA).clip(0, 1)
    img = over(img, (a[..., :3] / np.maximum(a[..., 3:], 1e-4)).clip(0, 1), a[..., 3])
    img = rua(img, 456, (('#fff0cf', '#ecd2a4'), '#c9a87a', ('#8d96b6', '#737da0')), faixa=(486, 566), nitida=True)
    for y in (497, 502):                                                # a faixa amarela dupla de rua inglesa
        img = over(img, rgb('#ffd23c'), np.clip(1.5 - np.abs(yy - y), 0, 1) * .95)
    return piso(img, c.layer(png, 'frame'), '#1c2a5e', '#c9cbe6', checker(), glow='#fff0d0', shine=.25, vein=.05)


NEVE = ('#ffffff', '#b3b6ee')
PINHEIRO = (744, 512, 150)                                              # onde fica o pinheiro de Ano-Novo: x, pé e altura


def cordoes():
    """Os cordões de lâmpadas do Ano-Novo da Praça Vermelha, em pontos do quadro: a beira, os arcos e a base do campanário, e festões no muro da catedral."""
    s, ax, ay, dx, dy = GRUPOS['moscow']['e']
    ali = lambda x, y: (dx + s * (x - ax), dy + s * (y - ay))
    fios = [[ali(x, 241) for x in np.linspace(69, 187, 15)]]
    fios += [[ali(x - 17.5 * np.cos(np.pi * i / 8), 264 - 17.5 * np.sin(np.pi * i / 8)) for i in range(9)] for x in (92, 128, 164)]
    fios += [[ali(x + 29 * i / 6, 304 + 4 * 6.5 * (i / 6) * (1 - i / 6)) for i in range(7)] for x in (70, 99, 128, 157)]
    fios += [[(x + 43 * i / 6, 322 + 4 * 15 * (i / 6) * (1 - i / 6)) for i in range(7)] for x in (494, 537, 580, 623, 666, 709)]
    return fios


def acende(img, fios, r=2.5):
    """Fio fino e lâmpadas quentes, cada uma com o seu halo."""
    fio, luz = np.zeros((H, W), 'float32'), np.zeros((H, W), 'float32')
    for f in fios:
        cv2.polylines(fio, [np.round(np.array(f) * 16).astype('int32')], False, 1., 1, cv2.LINE_AA, 4)
        for x, y in f:
            k = np.s_[int(y) - 6:int(y) + 8, int(x) - 6:int(x) + 8]
            luz[k] = np.maximum(luz[k], np.clip(r + .5 - np.hypot(xx[k] - x, yy[k] - y), 0, 1))
    img = over(img, rgb('#8a4a2c'), fio * .7)
    img = over(img, rgb('#ffb33c'), np.clip(cv2.GaussianBlur(luz, (0, 0), 5) * 3.2, 0, .8))
    return over(img, rgb('#fff6cf'), luz)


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
    s, ax, ay, dx, dy = e
    for k in range(5):                                                  # as cinco janelas de baixo ficam acesas
        x, y = dx + s * (82 + 23 * k - ax), dy + s * (321 - ay)
        u, v = np.abs(xx - x), yy - y
        vidro = ramp([(y - 14, '#fff3b8'), (y + 14, '#ffb648')], yy) * (1 - .55 * np.clip(1.6 - np.minimum(u, np.abs(v + 2)), 0, 1))[..., None]
        img = over(img, vidro, np.clip(s * 7 - u + .5, 0, 1) * np.clip(s * 9 - np.abs(v) + .5, 0, 1))
    img = acende(img, cordoes())
    pe = d[4] + d[0] * (258 - d[2])
    img = chao(img, ([(0, 430), (150, 424), (300, 400), (430, pe + 6), (640, pe - 4), (863, pe - 8)], *NEVE, 170, 5),
               ([(0, 520), (150, 540), (330, 600), (520, 600), (720, 500), (863, 452)], *NEVE, 220, 9))
    for x, y, rx, ry in ((156, 432, 150, 34), (640, 372, 190, 26)):       # a luz das lâmpadas no pé, em cima da neve
        img = over(img, rgb('#ffd58a'), np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2)) * (yy > np.interp(xx, (0, 150, 300, 430, 640, 863), (430, 424, 400, pe + 6, pe - 4, pe - 8))) * .5)
    img = liso(img, 660, 820, (660, '#dcdcfa'), (900, '#d6d6f8'), (1322, '#d0d0f6'))
    x, y, h = PINHEIRO
    img = over(img, rgb('#ffe08a'), np.exp(-(((xx - x) / 26) ** 2 + ((yy - y + h * .95) / 26) ** 2)) * .75)      # a estrela acesa
    img = monte(img, x + 16, y - 2, h * .42, h * .075, ['#7f7fd2', '#7f7fd2'], .6, 3)      # sombra na neve e um montinho no tronco
    img = c.place(img, png('pinheiro'), h, x, y)
    img = monte(img, x - 1, y + 1, h * .21, h * .03, ['#fbfbff', '#eeeefe', '#d3d5f7'], 1., 2.6)
    return piso(img, c.layer(png, 'frame'), '#4c1a10', '#c8742a', parquet(), glow='#fff0c0', shine=.3, vein=.05)


# Só estes trechos da cena passam na frente do que se mexe (nuvem, duna, moldura): viram recorte com transparência.
def do_trem(n=40):
    """Por onde cada um dos três carros do trem anda no quadro: (x, y, inclinação), em n + 1 momentos iguais, devagar nas cristas e depressa nas descidas."""
    x, y = (trilho_do_circo() - (0, 2)).T
    anda = np.hypot(np.diff(x), np.diff(y))
    t = np.concatenate([[0], np.cumsum(anda / np.sqrt(26 + (y[1:] - y.min())))])
    t /= t[-1]
    q = np.linspace(0, 1, n + 1)
    longe = np.concatenate([[0], np.cumsum(anda)])
    onde = lambda d: (np.interp(d, longe, x) + np.minimum(d, 0) * .6, np.interp(d, longe, y) - np.minimum(d, 0) * .8)      # antes do começo, segue a rampa
    carros = []
    for k in range(3):                                                   # engatados: a distância no trilho é sempre a mesma
        d = np.interp(q, t, longe) - k * VAGAO
        (xa, ya), (xb, yb) = onde(d - 6), onde(d + 6)
        carros.append([[round(float(v), 1) for v in linha] for linha in zip(*onde(d), np.degrees(np.arctan2(yb - ya, xb - xa)))])
    return carros


def coberta(city):
    if city == 'circus':
        return [0, 180, 330, 470]                                       # a coluna, a tenda e a praça, na frente da montanha-russa
    if city == 'egypt':
        return [0, 296, W, 456]                                         # a duna da caravana e as colunas, de um lado ao outro
    if city == 'dubai':
        return [0, 0, W, 470]                                           # os prédios, o palácio e as colunas, na frente dos fogos
    if city == 'london':
        return [0, 0, W, 436]                                           # tudo o que fica na frente do céu, até a mureta
    box = {'moscow': (76, 234, 180, 302)}[city]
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


def pesa(img, path, q):
    """Acabamento de compose.finish com a qualidade pedida."""
    c.finish(img, path.with_suffix('.png'))
    Image.open(path.with_suffix('.png')).save(path, quality=q, method=6)
    path.with_suffix('.png').unlink()


def luzes(folder, out):
    """Janelas que acendem: a mesma conta de life.py, com os nomes e os lugares daqui."""
    code = (Path(os.environ['ORIGEM']) / 'life.py').read_text()
    for old, new in (("f'life-{name}.webp'", "f'roda-{name}.webp'"), ("core[200:380, :200] = diff[200:380, :200]", "core[260:450, :125] = diff[260:450, :125]"),
                     ("core[200:380, 720:] = diff[200:380, 720:]", "core[260:450, 738:] = diff[260:450, 738:]"),
                     ("(Path(__file__).parents[2] / 'prototypes/circus-preview/place-lights.mjs')", "(out / 'luzes.mjs')")):
        assert old in code, old
        code = code.replace(old, new)
    sys.argv = ['life.py', str(folder), str(out)]
    space = {'__name__': 'life', '__file__': __file__}
    exec(compile(code, 'life.py', 'exec'), space)
    space['lights']('new-york', 'taj-mahal', 'moscow', 'paris')              # no Fuji quem acende é a Skytree (acenos)


def cometa(w=312, h=66):
    """Cometa do Taj: cabeça clara à direita (em 88% da largura), rabo de luz que afina e umas centelhas soltas."""
    y, x = np.mgrid[:h, :w].astype(float)
    cx, cy = w * .88, h / 2
    t, d = ((x - 6) / (cx - 6)).clip(0, 1), np.abs(y - cy)
    rabo = lambda grosso, forca: np.exp(-(d / (grosso * t ** .8 + .5)) ** 2) * t ** 1.5 * forca * np.clip((cx + 3 - x) / 12, 0, 1)
    disco = lambda raio, forca: np.exp(-(np.hypot(x - cx, y - cy) / raio) ** 2) * forca
    cor, alfa = np.zeros((h, w, 3)), np.zeros((h, w))
    camadas = [('#7cc0ff', rabo(15, .5)), ('#ffe39a', disco(21, .6)), ('#ffdc8a', rabo(8, .85)), ('#fffbe8', rabo(3.4, 1.)), ('#ffffff', np.clip(disco(9.5, 1.7), 0, 1))]
    for u, v, r in ((66, 19, 5), (104, 49, 6), (146, 13, 6.5), (180, 53, 5.5), (214, 14, 5)):
        a, b = np.abs(x - u), np.abs(y - v)
        camadas.append(('#fff6d0', np.exp(-(a * b) / 1.6) * np.clip(1 - (a + b) / r, 0, 1) * (.35 + .6 * u / w)))
    for tom, a in camadas:
        soma = a + alfa * (1 - a)
        cor = (rgb(tom) * a[..., None] + cor * (alfa * (1 - a))[..., None]) / np.maximum(soma, 1e-4)[..., None]
        alfa = soma
    return Image.fromarray((np.dstack([cor, alfa]).clip(0, 1) * 255 + .5).astype('uint8'))


def tsuru(quadros=12, w=88, h=72, fino=6):
    """Tsuru de papel dobrado batendo as asas, de asa erguida (quadro 0) a asa baixa e de volta: faces chapadas, cada uma com a luz da sua dobra."""
    folha = Image.new('RGBA', (w * quadros, h))
    giro, sobe = np.radians(33), np.radians(16)                          # visto de lado, um pouco de frente e de cima
    olho = np.array([[np.cos(giro), np.sin(giro), 0], [-np.sin(giro) * np.sin(sobe), np.cos(giro) * np.sin(sobe), np.cos(sobe)], [-np.sin(giro) * np.cos(sobe), np.cos(giro) * np.cos(sobe), -np.sin(sobe)]])
    luz = np.array([.35, -.45, .82]) / np.linalg.norm([.35, -.45, .82])
    faces = [('pescoco', 'alto', 'quilha'), ('rabo', 'alto', 'quilha'), ('pescoco', 'nuca', 'bico')] + [(a, b, q) for a in ('proa', 'popa') for b in ('esq', 'dir') for q in ('alto', 'quilha')]
    faces += [f for l in 'ed' for f in (('frente' + l, 'ponta' + l, 'fim' + l), ('frente' + l, 'fim' + l, 'tras' + l))]
    for k in range(quadros):
        bate = np.cos(2 * np.pi * k / quadros)
        asa, corpo = np.radians(26 + 36 * bate), np.array([0, 0, -1.6 * bate])      # o corpo sobe quando a asa desce
        p = dict(alto=(0, 0, 7), proa=(9, 0, 1), popa=(-9, 0, 1), quilha=(0, 0, -6), esq=(0, 4.4, 1), dir=(0, -4.4, 1), pescoco=(24, 0, 17.6), nuca=(20.6, 0, 12.6), bico=(31, 0, 10.6), rabo=(-26, 0, 18))
        for l, y in (('e', 1), ('d', -1)):
            for n, x, r in (('frente', 9, 2.6), ('tras', -9.4, 2.6), ('ponta', .6, 34), ('fim', -8.4, 28)):
                p[n + l] = (x, y * r * np.cos(asa), 1.4 + r * np.sin(asa))
        pronto = []
        for f in faces:
            v = np.array([np.array(p[n], float) + corpo for n in f])
            q, n = v @ olho.T, np.cross(v[1] - v[0], v[2] - v[0])
            n = n / max(np.linalg.norm(n), 1e-6) * (-1 if n @ olho[2] > 0 else 1)
            pronto.append((q[:, 2].mean(), q, np.clip(.5 + .62 * (n @ luz), 0, 1)))
        im = Image.new('RGBA', (w * fino, h * fino))
        lapis = ImageDraw.Draw(im)
        for _, q, t in sorted(pronto, key=lambda f: -f[0]):
            cor = np.array([142, 164, 214]) * (1 - t) + 255 * t
            pontos = [(w * fino * .5 + x * 1.26 * fino, h * fino * .64 - y * 1.26 * fino) for x, y in q[:, :2]]
            lapis.polygon(pontos, fill=tuple(int(v) for v in cor))
            lapis.line(pontos + pontos[:1], fill=tuple(int(v * .9) for v in cor), width=2, joint='curve')
        folha.paste(im.resize((w, h), Image.LANCZOS), (w * k, 0))
    return folha


def fumaca(n=120):
    """Tufo de fumaça do Fuji: bolas fundidas de beira macia, brancas em cima e rosadas embaixo, sem névoa no pé (no céu azul ela aparecia cortada)."""
    y, x = np.mgrid[:n, :n].astype(float)
    d = np.full((n, n), 99.)
    for u, v, r in ((60, 64, 30), (36, 70, 19), (85, 70, 20), (48, 45, 21), (74, 47, 18)):
        b = np.hypot(x - u, y - v) - r
        h = np.clip(.5 + .5 * (d - b) / 9, 0, 1)
        d = d + (b - d) * h - 9 * h * (1 - h)
    alto = cv2.GaussianBlur((-d).clip(0).astype('float32'), (0, 0), 3)
    gy, gx = np.gradient(alto)
    luz = np.clip(.62 + .5 * (gx * .5 + gy * .85), 0, 1)
    cor = rgb('#f3bccb') * (1 - luz[..., None]) + rgb('#ffffff') * luz[..., None]
    return Image.fromarray((np.dstack([cor, np.clip((2 - d) / 7, 0, 1)]).clip(0, 1) * 255 + .5).astype('uint8'))


def recorte_torre():
    return [TORRE[0] - 30, TORRE[1] - 208, 60, 208 - 40]                 # a encosta esconde o resto


def lampadas(folder):
    """As lâmpadas da Skytree no quadro (x, y, leva em que pisca), só as que a encosta do Fuji não esconde."""
    encosta = moved(lambda nome: folder / f'fuji-{nome}.png', 'mountain', GRUPOS['fuji']['d'])[1]
    todas = [(TORRE[0] + x, round(TORRE[1] - z, 1), k) for x, z, k in json.loads((folder / 'fuji-skytree.json').read_text())]
    return [(x, y, k) for x, y, k in todas if encosta[round(y) - 1:round(y) + 3, round(x) - 2:round(x) + 3].max() < .02]


def caixa(lado, x0, x1, z0, z1):
    """Recorte da escultura do gato (x para a pata que acena, z para cima) no quadro: x, y, largura e altura."""
    m = 1 if lado == 'e' else -1
    return [round(GATOS[lado] + min(m * x0, m * x1) * GATO), round(SENTA - z1 * GATO), round((x1 - x0) * GATO), round((z1 - z0) * GATO)]


def acenos(folder, out):
    """As patas que acenam e a Skytree em azul. Cada passo é um remendo da cena pronta, transparente onde nada mudou: com a vida desligada tudo continua inteiro."""
    parte = lambda nome: folder / f'fuji-{nome}.png'
    vazia = fuji(parte, *GRUPOS['fuji'].values(), gatos=False)
    def acabada(tela):
        c.finish(tela, folder / 'passo.png')
        return np.array(Image.open(folder / 'passo.png')).astype(float)
    x, y, w, h = r = recorte_torre()
    roxa, azul = (acabada(t[y - 24:y + h + 24, x - 24:x + w + 24])[24:-24, 24:-24] for t in (vazia, fuji(parte, *GRUPOS['fuji'].values(), gatos=False, luz='_azul')))
    mudou = cv2.GaussianBlur(cv2.dilate((np.abs(azul - roxa).max(2) > 2).astype('uint8'), np.ones((3, 3), 'uint8')).astype('float32'), (0, 0), 1.2)
    Image.fromarray(np.dstack([azul, mudou * 255]).clip(0, 255).astype('uint8')).save(out / 'roda-skytree.webp', quality=88, method=6)
    print('skytree', r, (out / 'roda-skytree.webp').stat().st_size)
    for lado in GATOS:
        x, y, w, h = caixa(lado, *ACENO[lado])
        m = 24                                                          # sobra em volta, para o acabamento não sentir a beira
        def pronta(k):
            r = np.s_[y - m:y + h + m, x - m:x + w + m]
            u, v, larga, _ = caixa(lado, *QUADRO)
            tela = cola(vazia[r].copy(), parte(f'neko_{lado}'), u - x + m, v - y + m, larga)
            if k:
                tela[m:m + h, m:m + w] = cola(vazia[y:y + h, x:x + w].copy(), parte(f'neko_{lado}-aceno-{k:02d}'), 0, 0, w)
            return acabada(tela)[m:m + h, m:m + w]
        parada, folha = pronta(0), Image.new('RGBA', (w * PASSOS, h))
        for k in range(1, PASSOS):
            passo = pronta(k)
            mudou = cv2.dilate((np.abs(passo - parada).max(2) > 5).astype('uint8'), np.ones((5, 5), 'uint8')).astype('float32')
            mudou = cv2.GaussianBlur(cv2.morphologyEx(mudou, cv2.MORPH_CLOSE, np.ones((9, 9), 'uint8')), (0, 0), 1.1) * cv2.copyMakeBorder(np.ones((h - 4, w - 4), 'float32'), 2, 2, 2, 2, cv2.BORDER_CONSTANT)
            mudou *= np.clip((h - 2 - np.arange(h)) / 16, 0, 1)[:, None]        # embaixo a sombra do braço some aos poucos em vez de parar num risco
            folha.paste(Image.fromarray(np.dstack([passo, mudou * 255]).clip(0, 255).astype('uint8')), (w * k, 0))
        folha.save(out / f'roda-aceno-{lado}.webp', quality=84, alpha_quality=80, method=6)
        print('aceno', lado, (x, y, w, h), (out / f'roda-aceno-{lado}.webp').stat().st_size)
    (folder / 'passo.png').unlink()


def panda(folder, w=106, h=102):
    """Folha do panda comendo bambu, com uma sombra curta atrás dele para se destacar da casinha."""
    passos = sorted(folder.glob('great-wall-panda-??.png'))
    folha = Image.new('RGBA', (w * len(passos), h))
    for k, passo in enumerate(passos):
        urso = Image.open(passo).convert('RGBA').resize((w, h), Image.LANCZOS)
        sombra = Image.new('RGBA', (w, h), (74, 20, 10, 0))
        atras = np.roll(np.array(urso.getchannel('A')).astype('float32'), (3, 6), (0, 1))
        sombra.putalpha(Image.fromarray((cv2.GaussianBlur(atras, (0, 0), 3) * .55).astype('uint8')))
        folha.paste(Image.alpha_composite(sombra, urso), (w * k, 0))
    return folha


def enfeites(folder, out):
    """O que se mexe e só existe no teste: barquinhos de Nova York, as carpas e os tsurus do Fuji, o cometa do Taj Mahal, o panda e as bandeiras da Muralha, as nuvens e a chuva de Londres e a caravana, que aqui passa mais perto e perde a bruma."""
    panda(folder).save(out / 'roda-panda.webp', quality=88, method=6)
    print('panda', (out / 'roda-panda.webp').stat().st_size)
    pano = bandeira(*PANO)
    pano[..., :3] *= pano[..., 3:]
    pano = cv2.resize(pano, (PANO[0] * 2, PANO[1] * 2), interpolation=cv2.INTER_AREA)
    pano[..., :3] /= np.maximum(pano[..., 3:], 1e-4)
    Image.fromarray((pano.clip(0, 1) * 255 + .5).astype('uint8')).save(out / 'roda-flag.webp', quality=88, method=6)
    print('flag', (out / 'roda-flag.webp').stat().st_size)
    nuvens().save(out / 'roda-clouds.webp', quality=80, alpha_quality=80, method=6)
    print('clouds', (out / 'roda-clouds.webp').stat().st_size)
    nuvem_carregada().save(out / 'roda-storm.webp', quality=82, alpha_quality=85, method=6)
    print('storm', (out / 'roda-storm.webp').stat().st_size)
    cometa().save(out / 'roda-comet.webp', quality=88, method=6)
    print('comet', (out / 'roda-comet.webp').stat().st_size)
    tsuru().save(out / 'roda-tsuru.webp', quality=88, method=6)
    fumaca().save(out / 'roda-smoke.webp', quality=88, method=6)
    print('tsuru', (out / 'roda-tsuru.webp').stat().st_size)
    folha = Image.new('RGBA', (108 * 32, 112))
    for k in range(32):
        a = np.array(Image.open(folder / f'egypt-camel-{k:02d}.png').convert('RGBA').resize((108, 112), Image.LANCZOS)).astype(float)
        a[..., :3] = a[..., :3] * .93 + np.array([196, 88, 84]) * .07
        folha.paste(Image.fromarray((a + .5).astype('uint8')), (108 * k, 0))
    folha.save(out / 'roda-caravan.webp', quality=72, alpha_quality=80, method=6)
    print('caravan', (out / 'roda-caravan.webp').stat().st_size)
    for nome, peca, size in (('boat', 'new-york-veleiro', (168, 180)), ('ferry', 'new-york-balsa', (248, 132)), ('koi', 'fuji-carpa', (184, 128))):
        Image.open(folder / f'{peca}.png').convert('RGBA').resize(size, Image.LANCZOS).save(out / f'roda-{nome}.webp', quality=86, method=6)
        print(nome, (out / f'roda-{nome}.webp').stat().st_size)


def festa(folder, out):
    """A bandeira da França no vão do Arco e as peças de Londres: a roda-gigante apagada, as luzes do aro, das cabines e das pernas dela o relógio do Big Ben, as janelas do Palácio de Westminster
    e o 30 St Mary Axe (pede pecas.py london monument gherkin gherkin_noite)."""
    pecas = dict(france=francesa(), eye=roda_de_dia(), stand=pernas_de_dia(), neon=neon(), cabins=cabines(), legs=pernas(), clock=relogio(folder / 'london-monument.png', GRUPOS['london']['d']))
    pecas.update(zip(('windows-a', 'windows-b', 'windows-c'), janelas(folder / 'london-monument.png', GRUPOS['london']['d'], PALACIO)))
    x, y, w, h = GHERKIN
    v, u = (np.mgrid[:h * 2, :w * 2] + .5) / 2
    pecas.update(zip(('gherkin', 'gherkin-rain'), predio(folder / 'london-gherkin.png', folder / 'london-gherkin_noite.png', atras_da_mureta(u + x, v + y))))
    for nome, im in pecas.items():
        im.save(out / f'roda-{nome}.webp', quality=86, alpha_quality=88, method=6)
        print(nome, im.size, (out / f'roda-{nome}.webp').stat().st_size)


def lamparina(w=30, h=46, f=4):
    """A lamparina que as pessoas soltam no Ganges: tigelinha de barro com flores, chama e o clarão na água."""
    y, x = (np.mgrid[:h * f, :w * f] + .5) / f
    cx, agua_, cor, a = w / 2, 31., np.zeros((h * f, w * f, 3)), np.zeros((h * f, w * f))
    def poe(tom, k):
        nonlocal cor, a
        k = np.clip(k, 0, 1)
        n = k + a * (1 - k)
        cor = (rgb(tom) * k[..., None] + cor * (a * (1 - k))[..., None]) / np.maximum(n, 1e-6)[..., None]
        a = n
    dentro = lambda d, q=1.: np.clip(-d * f / q + .5, 0, 1)
    poe('#ffb040', np.clip(1 - np.hypot(x - cx, (y - 19)) / 14.5, 0, 1) ** 1.6 * .62)                      # clarão
    poe('#ffc860', np.exp(-((x - cx) / (3.4 + (y - agua_) * .12)) ** 2) * (y > agua_) * np.exp(-(y - agua_) / 6) * .8)     # reflexo
    poe('#0f2f7a', dentro(np.hypot((x - cx) / 9.6, (y - agua_ - .4) / 2.4) - 1, .3) * .45)
    for k in range(9):                                                   # pétalas em volta da borda
        u = -8 + 2 * k
        poe('#ff7a1c' if k % 2 else '#ffc62e', dentro(np.hypot(x - cx - u, y - (27.2 + (u / 8) ** 2 * -.9)) - 2.05))
    casca = np.maximum(np.hypot((x - cx) / 8.2, (y - 27.4) / 4.6) - 1, (27.4 - y) / 4)
    poe('#a8452a', dentro(casca, .22))
    poe('#d9703e', dentro(casca, .22) * np.clip(1 - np.abs(x - cx + 3) / 3.4, 0, 1) * .8)
    for k in range(7):
        poe('#ff4f8f' if k % 2 else '#ff9a2e', dentro(np.hypot(x - cx + 6 - 2 * k, y - 26.6) - 1.45))
    gota = lambda r, topo, pe: np.abs(x - cx) - r * np.sin(np.pi * np.clip((y - topo) / (pe - topo), 0, 1) ** 1.6)
    for tom, r, topo in (('#ff9a1e', 3.5, 11.5), ('#ffd84a', 2.5, 14.5), ('#fffbe0', 1.4, 18.)):
        poe(tom, dentro(gota(r, topo, 26.)) * (y > topo) * (y < 26))
    im = Image.fromarray((np.dstack([cor, a]).clip(0, 1) * 255 + .5).astype('uint8'))
    return im.resize((w * 3, h * 3), Image.LANCZOS)


def do_rio(folder, out):
    """O que se mexe no Ganges: o barco, a lamparina e as chamas da escadaria em três levas (pede pecas.py taj-mahal gange barco)."""
    from letreiro import leva
    s, ax, ay, dx, dy = GANGE
    pontos = [(dx + s * (x - ax), dy + s * (y - ay)) for x, y in json.loads((folder / 'taj-mahal-gange.json').read_text())]
    chamas = np.concatenate([leva([p for p in pontos[g::3]], 1.5, CHAMAS, 1.5) for g in range(3)], 1)
    pecas = dict(boat=Image.open(folder / 'taj-mahal-barco.png').convert('RGBA').resize((336, 144), Image.LANCZOS), diya=lamparina(), diyas=Image.fromarray((chamas + .5).astype('uint8')))
    for nome, im in pecas.items():
        nome = 'ganges-' + nome
        im.save(out / f'roda-{nome}.webp', quality=86, alpha_quality=88, method=6)
        print(nome, im.size, (out / f'roda-{nome}.webp').stat().st_size)


def vagoes(folder, out):
    """Os três carros da montanha-russa numa folha só (pede pecas.py circus carrinho)."""
    im = Image.open(folder / 'circus-carrinho.png').convert('RGBA').resize((342, 90), Image.LANCZOS)
    im.save(out / 'roda-train.webp', quality=88, alpha_quality=90, method=6)
    print('train', im.size, (out / 'roda-train.webp').stat().st_size)


def natal(folder):
    """Lugar de cada luzinha do pinheiro de Moscou no quadro: a mesma conta de compose.place."""
    x, y, h = PINHEIRO
    im = Image.open(folder / 'moscow-pinheiro.png')
    a, b, c_, d_ = im.getbbox()
    q = h / (d_ - b)
    return [(round(x + (u * im.width - (a + c_) / 2) * q, 1), round(y - h + (v * im.height - b) * q, 1), k) for u, v, k in json.loads((folder / 'moscow-pinheiro.json').read_text())]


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
    import fundos_novos as novos                                        # Rio, Mediterrâneo, Dubai e Sydney
    GRUPOS.update(novos.GRUPOS)
    globals().update({lugar: getattr(novos, lugar) for lugar in novos.GRUPOS})
    if sys.argv[3:] == ['luzes']:
        sys.exit(luzes(folder, out))
    if sys.argv[3:] == ['enfeites']:
        sys.exit(enfeites(folder, out) or novos.enfeites(folder, out))
    if sys.argv[3:] == ['novos']:                                      # só o que se mexe nos quatro lugares novos
        sys.exit(novos.enfeites(folder, out))
    if sys.argv[3:] == ['carrossel']:
        sys.exit(carrossel(folder, out))
    if sys.argv[3:] == ['festa']:
        sys.exit(festa(folder, out))
    if sys.argv[3:] == ['trem']:
        sys.exit(vagoes(folder, out))
    if sys.argv[3:] == ['ganges']:
        sys.exit(do_rio(folder, out))
    if sys.argv[3:] == ['acenos']:
        sys.exit(acenos(folder, out))
    for city in sys.argv[3:] or GRUPOS:
        cena = scene(city, folder, False)
        for q in (86, 82, 78, 74):                                      # cena muito detalhada perde um pouco de qualidade até caber no limite de peso do celular
            pesa(cena, out / f'roda-{city}.webp', q)
            if (out / f'roda-{city}.webp').stat().st_size < 250_000:
                break
        c.finish(scene(city, folder, False), folder / f'{city}.webp') if city in ('circus', 'london', 'egypt', 'moscow', 'dubai') else None
        if city in ('circus', 'london', 'egypt', 'moscow', 'dubai'):
            seen = (scene(city, folder, False, 1.) - scene(city, folder, False, 0.)).mean(2).clip(0, 1)
            box = coberta(city)
            im = Image.open(folder / f'{city}.webp').convert('RGB').crop(box)
            im.putalpha(Image.fromarray((255 - seen * 255 + .5).astype('uint8')).crop(box))
            im.save(out / f'roda-cover-{city}.webp', quality=90, method=6)
        if any(folder.glob(f'{city}-*_off.png')):
            for on in (True, False):
                c.finish(scene(city, folder, on), folder / f"{city}-{'acesa' if on else 'apagada'}.png")
        print(city, (out / f'roda-{city}.webp').stat().st_size, flush=True)
    novos.anota(folder, out)
    medidas = {k: {**v, **({'cobre': coberta(k)} if k in ('circus', 'london', 'egypt', 'moscow') else {})} for k, v in GRUPOS.items() if k not in novos.GRUPOS}
    linha = cv2.GaussianBlur(np.interp(np.arange(W), *zip(*TRILHA)).astype('float32')[None], (0, 0), 30, borderType=cv2.BORDER_REPLICATE)[0]      # a crista, como em compose.hill
    medidas['egypt']['crista'] = [(x, round(float(linha[min(x, W - 1)]), 1)) for x in range(0, W + 30, 30)]
    onde = lambda lado, x, z: [GATOS[lado] + (1 if lado == 'e' else -1) * x * GATO, SENTA - z * GATO]
    medidas['fuji'].update(aceno={lado: caixa(lado, *ACENO[lado]) for lado in GATOS}, medida=GATO, koban=onde('e', 10.5, 14.5), cristal=onde('d', 3.4, 13.6), torre=recorte_torre(), ponta=[TORRE[0], TORRE[1] - 199],
                           lampadas=lampadas(folder))
    medidas['circus'].update(pontos=do_trem(), passa=TREM)
    medidas['great-wall'].update(enfeites_da_muralha(folder))
    medidas['moscow']['natal'] = natal(folder) + [(round(x, 1), round(y, 1), k % 3) for f in cordoes() for k, (x, y) in enumerate(f)]
    (out / 'grupos.mjs').write_text('// Gerado por fundos.py: d é o lado do monumento, e é o lado esquerdo (escala, origem x e y, destino x e y no quadro).\nexport const GRUPOS=' + json.dumps(medidas) + ';\n')
