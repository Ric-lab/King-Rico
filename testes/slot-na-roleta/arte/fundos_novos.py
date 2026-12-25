"""Os quatro lugares que a prévia não tem: Rio de Janeiro, Mediterrâneo (Acrópole e Coliseu), Dubai e Sydney.

Quem chama é fundos.py, que empresta as ferramentas (água, rua, piso, cola); as peças saem de novas/<lugar>.py. As regras são as mesmas:
chão do próprio lugar embaixo de cada peça, embaixo da roda só o piso do jogo, construção de traço simples e bicho pequeno e longe.
"""
import json

import cv2
import numpy as np
from PIL import Image, ImageDraw

import compose as c
from compose import H, W, lay_clouds, orb, over, ramp, rgb, smooth, stars, xx, yy
from fundos import FUNDO, INTEIRA, agua, chao, cola, liso, monte, moved, piso, riscos, rua


def serra(img, crista, cor, bruma, ate):
    """Montanha lisa ao longe: a silhueta e a bruma que sobe do pé."""
    linha = cv2.GaussianBlur(np.interp(np.arange(W), *zip(*crista)).astype('float32')[None], (0, 0), 9, borderType=cv2.BORDER_REPLICATE)
    return over(img, ramp([(float(linha.min()), cor), (ate, bruma)], yy), np.clip(yy - linha + .5, 0, 1) * (yy <= ate))


def largo(img, y0, tons, junta, forca=.5):
    """Praça de pedra: beira clara e lajes que fogem para longe."""
    t = (yy - y0).clip(0)
    fuga = (xx - 431.5) / (t + 90)
    juntas = np.minimum(np.abs(fuga * 3 - np.round(fuga * 3)) / 3 * (t + 90) / np.hypot(1, fuga), np.abs(t - 12 - 30 * np.round((t - 12) / 30).clip(0)))
    pedra = over(ramp([(y0, tons[0]), (y0 + 90, tons[1]), (FUNDO, tons[2])], yy), rgb(junta), np.clip(1.2 - juntas, 0, 1) * forca)
    return over(img, pedra, np.clip(yy - y0 + .5, 0, 1))


# Rio de Janeiro: o Cristo no alto do Corcovado, o Pão de Açúcar com o bondinho do outro lado da baía e, na frente, os Arcos da Lapa com o bonde de Santa Teresa.
CRISTO, ARCOS = (645, 327, 311), (-24, 382, 608)                        # meio, pé e altura; canto e largura
BONDINHO = ((206, 189), (94, 278))                                      # as duas pontas do cabo


def calcadao(size=.3):
    """As ondas de pedra portuguesa do calçadão de Copacabana."""
    def f(u, v):
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        k = v / size + .3 * np.sin(2 * np.pi * u / (size * 1.5))
        d = np.abs(k * 2 - np.round(k * 2)) / 2 * size * .6
        perto = np.clip(1.6 - px * 260, .25, 1)                          # lá longe a onda clareia, em vez de virar listra tremida
        return np.clip((.002 - d) / px + .5, 0, 1) * .5 * perto, .5 + np.where(np.floor(k * 2) % 2 == 0, -.44, .44) * perto
    return f


def rio(png, d, e):
    img = ramp([(0, '#0f8fdc'), (120, '#3fbdf0'), (240, '#a4e6ee'), (330, '#fff0b8'), (400, '#ffd894'), (1300, '#ffd49a')], yy)
    img = over(img, rgb('#fff3b0'), np.exp(-(((xx - CRISTO[0]) / 200) ** 2 + ((yy - 110) / 150) ** 2)) * .75)      # o clarão atrás do Cristo
    img = lay_clouds(img, [(-60, -40, 980, 420, False, .85)], '#ffffff', '#ffd9b0')
    baia = 372
    img = serra(img, [(0, 336), (60, 318), (130, 342), (250, 330), (330, 306), (400, 326), (470, 300), (560, 318), (863, 300)], '#7cb9dc', '#c4e4e6', baia)
    img = over(img, *moved(png, 'pao', INTEIRA))
    img = agua(img, baia, [(baia, '#8fe0e0'), (400, '#33b9d6'), (520, '#1d9ccb'), (900, '#1789bd')], '#f2fffb', '#0f7fb0', .55, 120)
    for (x0, y0), (x1, y1) in (BONDINHO,):                              # o cabo, com a barriga que o peso faz
        t = ((xx - x1) / (x0 - x1)).clip(0, 1)
        fio = y1 + (y0 - y1) * t + 10 * t * (1 - t)
        img = over(img, rgb('#3c4664'), np.clip(1.25 - np.abs(yy - fio) * .8, 0, 1) * (xx > x1) * (xx < x0) * .85)
    img = over(img, *moved(png, 'arvoredo', INTEIRA))
    x, y, w = ARCOS
    pe = y + 126
    img = largo(img, pe - 26, ('#f3d8b6', '#e6c19a', '#d9ab80'), '#a97a5c')
    img = over(img, rgb('#8a5a50'), np.exp(-((yy - pe + 6).clip(0) / 9) ** 1.3) * (yy > pe - 9) * .5)      # sombra no pé dos Arcos
    img = cola(img, png('arcos'), x, y - 17, w)
    img = c.place(img, png('cristo'), CRISTO[2], *CRISTO[:2])
    img = over(img, *moved(png, 'corcovado', (1, 431.5, 300, CRISTO[0], CRISTO[1] - 24)))      # a mata do morro esconde a ponta dos Arcos e abraça o mirante
    return piso(img, c.layer(png, 'frame'), '#1a3b48', '#eae0c8', calcadao(), glow='#fff0c8', shine=.2, vein=.04)


# Mediterrâneo: a Itália de um lado (o Coliseu entre pinheiros-mansos) e a Grécia do outro (a Acrópole com o Partenon e as casas brancas), com o mar na frente das duas.
BANDEIRAS, MASTROS = ((190, 262), (577, 152)), (322, 300)                # o alto de cada mastro (Itália e Grécia) e onde ele se apoia
COLISEU, CAIS = (166, 452, 336), 472                                     # meio, pé e largura; onde a praça acaba e começa a água


def meandro(casa=.036):
    """Faixas de mosaico grego: a chave de ângulos retos correndo entre dois filetes, em azul no mármore branco."""
    chave = ['111111', '000000', '111110', '100010', '101110', '100000', '111111', '000000', '111111'] + ['000000'] * 7
    d = 1 - np.array([[int(k) for k in fila] for fila in chave], 'float32')
    n, (h, w) = 12, d.shape
    alto = cv2.GaussianBlur(np.pad(np.kron(d, np.ones((n, n), 'float32')), n, mode='wrap'), (0, 0), 1.2)
    def f(u, v):
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        x, y = ((np.mod(k / casa, m) * n + n - .5).astype('float32') for k, m in ((u, w), (-v, h)))
        tom = cv2.remap(alto, x, y, cv2.INTER_LINEAR)
        perto = np.clip(1.6 - px / casa * 1.6, 0, 1)                     # longe demais para ler: vira a média
        return np.zeros_like(u), .06 + .88 * (d.mean() + (tom - d.mean()) * perto)
    return f


def mediterranean(png, d, e):
    img = ramp([(0, '#0f53c4'), (120, '#2f86e6'), (240, '#8fcaf5'), (330, '#ffeecb'), (400, '#ffdda6'), (1300, '#ffdcae')], yy)
    img = lay_clouds(img, [(-60, -40, 980, 420, True, .95), (-160, 90, 1100, 380, False, .4)], '#ffffff', '#f7cfae')
    mar = 356
    img = serra(img, [(0, 330), (90, 318), (190, 334), (300, 306), (380, 292), (470, 318), (560, 330), (863, 330)], '#86b4e0', '#c9dff0', mar)
    img = agua(img, mar, [(mar, '#8fd8ec'), (430, '#4fc0dc'), (520, '#38aedb'), (660, '#2a8fd2'), (900, '#2474c0')], '#f4feff', '#1467b0', .5, 120)
    x, pe, w = COLISEU
    terra = np.clip(yy - pe + 34, 0, 1) * np.clip(CAIS - yy + .5, 0, 1)   # a praça de travertino e a beira do cais
    longe = (yy - pe + 90).clip(1)
    fuga = (xx - 431.5) / longe
    juntas = np.clip(1.1 - np.minimum(np.abs(fuga * 4 - np.round(fuga * 4)) / 4 * longe, np.abs(yy - pe - 6)), 0, 1)
    img = over(img, over(ramp([(pe - 34, '#f0cf9e'), (CAIS, '#ffe7bd')], yy), rgb('#c39468'), juntas * .5), terra)
    img = over(img, ramp([(CAIS - 3, '#fff7e2'), (CAIS + 3, '#f0d2a2'), (CAIS + 4, '#c99a6c'), (CAIS + 20, '#8f6a5c')], yy), np.clip(yy - CAIS + 4, 0, 1) * np.clip(CAIS + 20 - yy, 0, 1))
    img = over(img, rgb('#0d4488'), np.exp(-((yy - CAIS - 20).clip(0) / 11) ** 1.2) * (yy > CAIS + 20) * .5)
    img = monte(img, x + 14, pe - 2, w * .53, 15, ['#a8704c', '#a8704c'], .5, 4)
    im = Image.open(png('coliseu'))
    a, b, c1, d1 = im.getbbox()
    q = w / (c1 - a)
    img = cola(img, png('coliseu'), x - (a + c1) / 2 * q, pe + 4 - d1 * q, im.width * q)
    for u, v in ((106, 456), (277, 446)):
        img = monte(img, u + 18, v, 26, 3.4, ['#8f5f44', '#8f5f44'], .5, 2)
    img = over(img, *moved(png, 'pinheiros', INTEIRA))
    img = over(img, *moved(png, 'acropole', (1, 0, 0, 0, 16)))          # um pouco mais baixo, para a engrenagem não tapar o frontão
    for (x, y), pe in zip(BANDEIRAS, MASTROS):                           # os mastros das duas bandeiras (o pano balança em vida.mjs)
        img = over(img, ramp([(y, '#fff6e0'), (pe, '#c9b49a')], yy), np.clip(1.5 - np.abs(xx - x), 0, 1) * (yy > y) * (yy < pe))
        img = over(img, rgb('#f2b430'), np.clip(3.1 - np.hypot(xx - x, yy - y), 0, 1))
    return piso(img, c.layer(png, 'frame'), '#1c57b0', '#eef2f4', meandro(), glow='#fff2d0', shine=.18, vein=.04)


# Dubai à noite: o hotel-palácio dourado, meio cassino, de um lado; o Burj Khalifa e o hotel em forma de vela do outro; e o lago das fontes na frente.
BEIRA = 502                                                              # onde o passeio acaba e começa o lago


def arabesco(size=.5):
    """Estrela de oito pontas e cruz em fio de ouro no mármore roxo."""
    def f(u, v):
        a, b = np.abs((u / size) % 1 - .5), np.abs((v / size) % 1 - .5)
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        estrela = np.minimum(np.maximum(a, b), (a + b) / 1.4142)
        fio = lambda r, meia: np.clip((meia - np.abs(estrela - r) * size) / px + .5, 0, 1)
        miolo = np.clip((.075 - estrela) * size / px + .5, 0, 1)
        perto = np.clip(1.6 - px * 330, 0, 1)                            # lá longe o fio some, em vez de virar chuvisco
        return np.zeros_like(u), np.clip(np.maximum(np.maximum(fio(.335, .0052), fio(.17, .0036)), miolo) * .92 * perto + np.where(estrela < .335, .0, .09), 0, 1)
    return f


def dubai(png, d, e):
    img = ramp([(0, '#0b0838'), (110, '#1d1266'), (230, '#4a1f98'), (330, '#9c35a0'), (410, '#f0687e'), (470, '#ffa65c'), (1300, '#ffb45a')], yy)
    img = stars(img, 250, 150, 9)
    for x, y, rx, ry, cor, forca in ((172, 470, 260, 210, '#ffb03a', .55), (668, 470, 190, 330, '#8f7bff', .4)):      # o clarão dos dois lados
        img = over(img, rgb(cor), np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2) * 1.6) * forca)
    img = png.away(img)                                                  # os holofotes e os fogos passam aqui, atrás dos prédios
    cor, a = moved(png, 'predios', INTEIRA)
    img = over(img, over(cor, rgb('#c04fa4'), smooth(330, 480, yy) * .55 + .12), a)
    img = over(img, *moved(png, 'vela', INTEIRA))
    img = over(img, *moved(png, 'khalifa', INTEIRA))
    pe = 464
    t = (yy - pe).clip(0)                                                # o passeio de pedra clara, iluminado, em que tudo pisa
    longe = t + 60
    fuga = (xx - 431.5) / longe
    juntas = np.clip(1.1 - np.minimum(np.abs(fuga * 3 - np.round(fuga * 3)) / 3 * longe, np.minimum(np.abs(t - 9), np.abs(t - 22))), 0, 1)
    img = over(img, over(ramp([(pe, '#8a4a7c'), (pe + 14, '#c9825f'), (BEIRA, '#f0b56a')], yy), rgb('#6a2f6a'), juntas * .5), np.clip(yy - pe + .5, 0, 1) * np.clip(BEIRA - yy + .5, 0, 1))
    img = monte(img, 172, 468, 160, 7, ['#4a1a4a', '#4a1a4a'], .55, 3)
    img = over(img, *moved(png, 'palacio', INTEIRA))
    img = over(img, *moved(png, 'palmeiras', INTEIRA))
    img = agua(img, BEIRA + 9, [(BEIRA, '#5a2a9c'), (590, '#33208a'), (760, '#1f176e'), (900, '#1a1360')], '#ffc98a', '#140c50', .8, 130)
    img = over(img, ramp([(BEIRA - 1, '#fff0b8'), (BEIRA + 2, '#ffc24a'), (BEIRA + 4, '#a8562e'), (BEIRA + 11, '#4a1f58')], yy), np.clip(yy - BEIRA + 2, 0, 1) * np.clip(BEIRA + 11 - yy, 0, 1))
    img = over(img, rgb('#ffb84a'), np.exp(-(np.abs(yy - BEIRA) / 7) ** 1.3) * .35)
    return piso(img, c.layer(png, 'frame'), '#2a0f5e', '#ffbe3c', arabesco(), glow='#c86bff', shine=.3, vein=.025)


# Sydney: a ponta de terra dos cangurus de um lado, a Ópera do outro, e a Harbour Bridge ao fundo da baía.
MAE, PLACA = (112, 528, 1.12), (232, 396)                                # a mãe canguru: x, pé e tamanho; o meio da placa


def telhas(size=.3):
    """Telhas em V, como as que cobrem as velas da Ópera."""
    def f(u, v):
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        largo = size * 1.7
        t = np.abs((u / largo) % 1 - .5)
        k = v / size - t * 1.15
        d = np.abs(k * 2 - np.round(k * 2)) / 2 * size * .8
        dobra = np.minimum(t, .5 - t) * largo
        perto = np.clip(1.6 - px * 260, .25, 1)
        return np.clip((.0035 - np.minimum(d, dobra + .0012)) / px + .5, 0, 1) * .45 * perto, .5 + np.where(np.floor(k * 2) % 2 == 0, -.4, .42) * perto
    return f


def sydney(png, d, e):
    img = ramp([(0, '#0a7fd6'), (120, '#2fb0f0'), (250, '#96dcf6'), (350, '#fff2cc'), (410, '#ffe0a6'), (1300, '#ffdca4')], yy)
    img = lay_clouds(img, [(-60, -50, 980, 400, False, .95), (-200, 60, 1100, 360, True, .55)], '#ffffff', '#cfe0f4')
    mar = 408
    img = serra(img, [(0, 390), (80, 382), (160, 392), (260, 386), (360, 378), (470, 388), (560, 384), (863, 372)], '#7fb9b4', '#bfe2d4', mar)
    cor, a = moved(png, 'cidade', INTEIRA)
    img = over(img, over(cor, rgb('#cfeaf6'), .3 + .4 * smooth(300, 420, yy)), a)
    cor, a = moved(png, 'ponte', INTEIRA)
    img = over(img, over(cor, rgb('#cfeaf6'), .16), a)
    img = agua(img, mar, [(mar, '#9febe6'), (440, '#4fd3da'), (520, '#1fb6cf'), (640, '#149cc2'), (900, '#1086b4')], '#f6fffb', '#0b7ca6', .38, 90)
    cor, a = moved(png, 'opera', INTEIRA)
    pe = (a > .5) * yy
    pe = pe.max(0)                                                       # a linha em que o cais encontra a água, coluna por coluna
    img = over(img, rgb('#0a6f96'), np.exp(-((yy - pe).clip(0) / 9) ** 1.2) * (yy > pe - 2) * (pe > 0) * .6)
    img = over(img, cor, a)
    img = chao(img, ([(0, 456), (66, 453), (150, 449), (250, 443), (320, 443), (370, 470), (420, 560), (480, 900), (863, 1800)], '#ffdc93', '#df9550', 170, 4))
    img = over(img, *moved(png, 'placa', INTEIRA))
    bicho = Image.open(png('pulo-09')).convert('RGBA')
    bicho = bicho.crop(bicho.getbbox())
    a = np.array(bicho.resize((29, round(29 * bicho.height / bicho.width)), Image.LANCZOS).getchannel('A')) / 255.
    x, y = PLACA[0] - a.shape[1] // 2, PLACA[1] - a.shape[0] // 2
    r = np.s_[y:y + a.shape[0], x:x + a.shape[1]]
    img[r] = over(img[r], rgb('#2a2430'), a)
    img = over(img, *moved(png, 'terra', INTEIRA))
    x, y, k = MAE
    img = monte(img, x - 6, y - 1, 44, 6, ['#a0552e', '#a0552e'], .55, 2)
    img = cola(img, png('mae-00'), x - 52 * k, y - 76 * k, 86 * k)
    return piso(img, c.layer(png, 'frame'), '#c4683c', '#ffe2b4', telhas(), glow='#fff0d0', shine=.2, vein=.04)


GRUPOS = {lugar: dict(d=INTEIRA, e=INTEIRA) for lugar in ('rio', 'mediterranean', 'dubai', 'sydney')}


def solta(cor, alfa):
    """Imagem transparente a partir de cor (h, w, 3) e alfa de 0 a 1."""
    return Image.fromarray((np.dstack([np.broadcast_to(cor, (*alfa.shape, 3)), alfa]).clip(0, 1) * 255 + .5).astype('uint8'))


def gaivota(quadros=12, w=80, h=68, fino=6):
    """Gaivota branca vista de lado: as asas batem do quadro 0 (no alto) ao baixo e de volta."""
    folha = Image.new('RGBA', (w * quadros, h))
    for k in range(quadros):
        bate = np.cos(2 * np.pi * k / quadros)
        im = Image.new('RGBA', (w * fino, h * fino))
        lapis = ImageDraw.Draw(im)
        q = lambda x, y: ((w / 2 + x) * fino, (h * .53 + y + 2.2 * bate) * fino)
        def asa(lado, cor, ponta):
            s = 1 if lado > 0 else .82
            cot, fim = (5 + 3 * s, -14 * bate - 3), (-13 - 5 * (1 - bate), -(31 * bate) - 2 + 3 * (1 - abs(bate)))
            base = [(8, -1.5), (cot[0] + 4, cot[1] - 1.5 * bate), (fim[0], fim[1] * s), (cot[0] - 11, cot[1] + 4.4), (-8, 0)]
            lapis.polygon([q(*p) for p in base], fill=cor)
            a, b = base[2], ((base[1][0] + base[2][0]) / 2, (base[1][1] + base[2][1]) / 2)
            d = ((base[3][0] + base[2][0]) / 2, (base[3][1] + base[2][1]) / 2)
            lapis.polygon([q(*a), q(a[0] + (b[0] - a[0]) * .5, a[1] + (b[1] - a[1]) * .5), q(a[0] + (d[0] - a[0]) * .5, a[1] + (d[1] - a[1]) * .5)], fill=ponta)
        asa(-1, (206, 220, 238, 255), (120, 134, 160, 255))
        corpo = [q(15 * np.cos(a) * (1 if np.cos(a) > 0 else 1.15), 4.6 * np.sin(a) * (1 - .35 * (np.cos(a) < 0) * -np.cos(a))) for a in np.linspace(0, 2 * np.pi, 40)]
        lapis.polygon([q(-14, -1.4), q(-22, -3), q(-22, 2.6), q(-13, 2)], fill=(232, 240, 250, 255))
        lapis.polygon(corpo, fill=(255, 255, 255, 255))
        x, y = q(15, -2.6)
        lapis.ellipse([x - 4.6 * fino, y - 4.2 * fino, x + 4.6 * fino, y + 4.2 * fino], fill=(255, 255, 255, 255))
        lapis.polygon([q(18.6, -3.6), q(25, -1.6), q(18.4, -.6)], fill=(255, 172, 40, 255))
        x, y = q(16.4, -3.6)
        lapis.ellipse([x - .9 * fino, y - .9 * fino, x + .9 * fino, y + .9 * fino], fill=(70, 60, 80, 255))
        asa(1, (248, 252, 255, 255), (140, 154, 178, 255))
        folha.paste(im.resize((w, h), Image.LANCZOS), (w * k, 0))
    return folha


def bandeirola(qual, quadros=12, w=72, h=52):
    """Bandeira pequena ao vento, presa pela esquerda: a onda corre do mastro para a ponta. qual: 'italia' ou 'grecia'."""
    m, n = 220, 146                                                      # o pano, esticado
    v, u = np.mgrid[:n, :m] / np.array([n, m])[:, None, None]
    if qual == 'italia':
        pano = np.where((u < 1 / 3)[..., None], rgb('#12a05a'), np.where((u < 2 / 3)[..., None], rgb('#fffaf0'), rgb('#e8303c')))
    else:
        azul = (np.floor(v * 9) % 2 == 0)
        canto = (u < .37) & (v < 5 / 9)
        cruz = canto & ((np.abs(u - .185) < .037) | (np.abs(v - 2.5 / 9) < .5 / 9))
        pano = np.where((np.where(canto, ~cruz, azul))[..., None], rgb('#1c62d0'), rgb('#ffffff'))
    folha = Image.new('RGBA', (w * quadros, h))
    y, x = np.mgrid[:h * 4, :w * 4] / 4.
    for k in range(quadros):
        t = ((x - 2) / (w - 8)).clip(-1, 2)
        fase = 2 * np.pi * (t * 1.25 - k / quadros)
        solto = np.clip(t, 0, 1) ** .7
        topo = 6 + 3.4 * solto * np.sin(fase) + 3 * t.clip(0) ** 2
        alto = 37 + .8 * solto * np.cos(fase)
        r = (y - topo) / alto
        cor = cv2.remap(pano.astype('float32'), (t * m - .5).clip(0, m - 1).astype('float32'), (r * n - .5).clip(0, n - 1).astype('float32'), cv2.INTER_LINEAR)
        luz = 1 + .2 * solto * np.cos(fase + .5)
        a = ((t > 0) & (t < 1) & (r > 0) & (r < 1)).astype('float32')
        im = solta((cor * luz[..., None]).clip(0, 1), a)
        a4 = np.array(im).astype('float32')
        a4[..., :3] *= a4[..., 3:] / 255
        a4 = cv2.resize(a4, (w, h), interpolation=cv2.INTER_AREA)
        a4[..., :3] /= np.maximum(a4[..., 3:] / 255, 1e-3)
        folha.paste(Image.fromarray((a4.clip(0, 255) + .5).astype('uint8')), (w * k, 0))
    return folha


CORES_DA_FESTA = (('#fff6d0', '#ffc43a', '#ff8a1a'), ('#ffe6fb', '#ff5ec4', '#d01fb0'), ('#e6fffb', '#4fe0f0', '#1f8cf0'))


def leque(w=132, h=170, f=4):
    """Fonte iluminada aberta em leque: um jato alto no meio e arcos de água que caem para os lados. Três cores, lado a lado."""
    folha = Image.new('RGBA', (w * 3, h))
    arcos = [(0, .97, .5)] + [(lado * x, y, .5 + .02 * k) for k, (x, y) in enumerate(((.15, .86), (.3, .68), (.44, .47))) for lado in (-1, 1)]      # onde cai (fração da largura), altura e o tanto do arco que aparece
    for k, (claro, meio, fundo) in enumerate(CORES_DA_FESTA):
        sorte = np.random.default_rng(8)
        agua, gotas = np.zeros((h * f, w * f), 'float32'), np.zeros((h * f, w * f), 'float32')
        q = lambda x, y: (int((w / 2 + x) * f * 8), int((h - 3 - y) * f * 8))
        for x, y, _ in arcos:
            fim = .56 if x == 0 else .9
            passos = np.linspace(0, fim, 40)
            onde = [(x * w * t / .9, 4 * y * (h - 8) * t * (1 - t)) for t in passos]
            for n, (a, b) in enumerate(zip(onde, onde[1:])):
                t = n / 39
                forca = 1 - .85 * max(0, (t - .45) / .55) ** 1.3
                cv2.line(agua, q(*a), q(*b), float(max(forca, 0)), max(1, round(f * (2.4 + 2.6 * t))), cv2.LINE_AA, 3)
            for t in sorte.uniform(.35, .98, 13):                        # gotas que se soltam
                gx, gy = x * w * t / .9 + sorte.normal(0, 3.4), 4 * y * (h - 8) * t * (1 - t) + sorte.normal(0, 4)
                cv2.circle(gotas, q(gx, max(gy, 3)), int(sorte.uniform(.8, 1.7) * f * 8), 1., -1, cv2.LINE_AA, 3)
        cv2.ellipse(agua, (int(w / 2 * f), int((h - 3) * f)), (int(13 * f), int(2.6 * f)), 0, 0, 360, 1., -1, cv2.LINE_AA)      # a espuma no pé
        pequeno = lambda m: cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
        nevoa = pequeno(cv2.GaussianBlur(agua, (0, 0), 5 * f))
        agua, gotas = pequeno(agua), pequeno(gotas)
        branco = np.clip(agua * 1.05, 0, 1) ** 1.6
        a = np.clip(np.maximum(agua * .96, gotas * .9) + nevoa * .75, 0, 1)
        folha.paste(solta(rgb(meio) * (1 - branco[..., None]) + rgb(claro) * branco[..., None], a), (w * k, 0))
    return folha


def fogo(n=200):
    """Um estouro de fogos de artifício aberto, em três cores: riscos de luz que caem um pouco na ponta."""
    folha = Image.new('RGBA', (n * 3, n))
    for k, (claro, meio, fundo) in enumerate(CORES_DA_FESTA):
        sorte = np.random.default_rng(20 + k)
        f = 3
        luz, nucleo = np.zeros((n * f, n * f), 'float32'), np.zeros((n * f, n * f), 'float32')
        for anel, (raios, alcance) in enumerate(((22, .94), (15, .66), (9, .38))):
            for i in range(raios):
                a = 2 * np.pi * (i + .5 * (anel % 2)) / raios + sorte.uniform(-.06, .06)
                l = alcance * sorte.uniform(.88, 1.) * n * f / 2 * .94
                pts = []
                for s in np.linspace(.3 if anel < 2 else .1, 1, 18):
                    pts.append((n * f / 2 + np.cos(a) * l * s, n * f / 2 + np.sin(a) * l * s + 11 * f * s ** 2.6 * alcance))
                for j, (p, q) in enumerate(zip(pts, pts[1:])):
                    forca = (.18 + .82 * (j / 17) ** 1.5)
                    cv2.line(luz, tuple(int(v * 8) for v in p), tuple(int(v * 8) for v in q), float(forca), max(1, round(f * (1. + 1.3 * j / 17))), cv2.LINE_AA, 3)
                cv2.circle(nucleo, tuple(int(v * 8) for v in pts[-1]), int(2.5 * f * 8), 1., -1, cv2.LINE_AA, 3)
        brilho = cv2.GaussianBlur(np.maximum(luz, nucleo), (0, 0), 4 * f)
        a = np.clip(np.maximum(luz * .97, nucleo) + brilho * 1.2, 0, 1)
        cor = rgb(meio) * (1 - np.clip(nucleo + luz * .55, 0, 1))[..., None] + rgb(claro) * np.clip(nucleo + luz * .55, 0, 1)[..., None]
        folha.paste(Image.fromarray(np.dstack([cv2.resize((cor * 255).astype('float32'), (n, n), interpolation=cv2.INTER_AREA), cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA) * 255]).clip(0, 255).astype('uint8')), (n * k, 0))
    return folha


def asa_delta(w=112, h=64, f=6):
    """Asa-delta amarela, verde e azul, com o piloto deitado embaixo."""
    im = Image.new('RGBA', (w * f, h * f))
    d = ImageDraw.Draw(im)
    q = lambda *p: [(x * f, y * f) for x, y in p]
    d.line(q((60, 20), (50, 47)), fill=(90, 96, 130, 255), width=f)
    d.line(q((60, 20), (74, 47)), fill=(90, 96, 130, 255), width=f)
    d.line(q((50, 47), (74, 47)), fill=(90, 96, 130, 255), width=f)
    d.polygon(q((104, 16), (60, 8), (2, 21), (30, 24), (52, 22), (78, 27)), fill=(255, 206, 40, 255))      # a vela, em gomos
    d.polygon(q((60, 8), (2, 21), (30, 24), (52, 22)), fill=(20, 168, 92, 255))
    d.polygon(q((60, 8), (52, 22), (68, 24.4), (80, 11.4)), fill=(255, 206, 40, 255))
    d.polygon(q((104, 16), (80, 11.4), (68, 24.4), (78, 27)), fill=(34, 104, 214, 255))
    d.line(q((104, 16), (60, 8), (2, 21)), fill=(255, 250, 236, 255), width=round(1.3 * f))
    d.polygon(q((36, 42), (66, 40), (67, 45), (38, 46)), fill=(232, 74, 60, 255))
    x, y = 71 * f, 42 * f
    d.ellipse([x - 4.4 * f, y - 4.2 * f, x + 4.4 * f, y + 4.2 * f], fill=(255, 250, 236, 255))
    return im.resize((w, h), Image.LANCZOS)


TORRE = (588, 0, 160, 484)                                               # o Burj no quadro: x, y, largura e altura do recorte aceso
FEIXE = (90, 420)


def feixe():
    """Facho de holofote: nasce estreito embaixo e se abre e some lá em cima."""
    w, h = FEIXE
    y, x = np.mgrid[:h, :w].astype(float)
    t = (h - y) / h
    d = np.abs(x - w / 2 + .5) / (2 + 40 * t)
    return solta(rgb('#fff0c8') * (1 - t[..., None]) + rgb('#d9b8ff') * t[..., None], np.clip(1.2 - d * 1.2, 0, 1) ** 1.4 * (1 - t) ** 1.1 * .75)


def tiras(folder, nome, quadros, w, h):
    """Junta os quadros de uma animação numa folha só."""
    folha = Image.new('RGBA', (w * quadros, h))
    for k in range(quadros):
        folha.paste(Image.open(folder / f'{nome}-{k:02d}.png').convert('RGBA').resize((w, h), Image.LANCZOS), (w * k, 0))
    return folha


PULOS, MAES = 18, 8


def enfeites(folder, out):
    """O que se mexe nos quatro lugares."""
    def grava(im, nome, q=86):
        im.save(out / f'roda-{nome}.webp', quality=q, alpha_quality=88, method=6)
        print(nome, im.size, (out / f'roda-{nome}.webp').stat().st_size)
    def recorte(peca, w):
        im = Image.open(folder / f'{peca}.png').convert('RGBA')
        return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    grava(recorte('rio-bonde', 220), 'tram')
    grava(recorte('rio-bondinho', 110), 'cablecar')
    grava(asa_delta(), 'glider')
    grava(recorte('mediterranean-veleiro', 168), 'sail')
    grava(gaivota(), 'gull')
    grava(bandeirola('italia'), 'flag-italy')
    grava(bandeirola('grecia'), 'flag-greece')
    grava(leque(), 'fountain')
    grava(fogo(), 'fireworks', 80)
    grava(feixe(), 'beam')
    x, y, w, h = TORRE                                                   # o Burj todo aceso: só o que clareia, transparente no resto
    ligado, normal, palmeiras = (np.array(Image.open(folder / f'dubai-{n}.png').convert('RGBA').resize((W, H), Image.LANCZOS)).astype('float32')[y:y + h, x:x + w] for n in ('khalifa_on', 'khalifa', 'palmeiras'))
    mudou = np.clip((ligado[..., :3] - normal[..., :3]).max(2) / 60, 0, 1) * ligado[..., 3] / 255
    brilho = cv2.GaussianBlur(mudou, (0, 0), 2.2) * .55
    a = np.maximum(np.maximum(mudou, brilho), ligado[..., 3] / 255 * .34)      # e um véu dourado no vidro
    cor = np.where((mudou > .5)[..., None], ligado[..., :3], np.array([255, 206, 104], 'float32'))
    a = a * (1 - palmeiras[..., 3] / 255)                                 # as palmeiras ficam na frente
    grava(Image.fromarray(np.dstack([cor, a * 255]).clip(0, 255).astype('uint8')), 'tower')
    grava(recorte('sydney-balsa', 248), 'greenferry')
    grava(tiras(folder, 'sydney-pulo', PULOS, 140, 98), 'roo-hop', 84)
    grava(tiras(folder, 'sydney-mae', MAES, 202, 183), 'roo-mum', 84)


def medidas(folder):
    """Onde cada coisa se mexe, no quadro."""
    espelha = lambda pontos: [(round(x, 1), round(y, 1), k % 3) for k, (x, y) in enumerate(pontos)]
    moldura = json.loads((folder / 'dubai-frame.json').read_text())
    x, y, k = MAE
    pano = [[x + .4, y - .5] for x, y in BANDEIRAS]
    return {'mediterranean': dict(italia=pano[0], grecia=pano[1]), 'rio': dict(cabo=BONDINHO, trilho=[[0, 378.4], [535, 384.5]]),
            'dubai': dict(torre=TORRE, beira=BEIRA, colunas=[espelha(moldura), espelha([(W - x, y) for x, y in moldura])], palacio=espelha(json.loads((folder / 'dubai-palacio.json').read_text()))),
            'sydney': dict(mae=[round(x - 52 * k, 1), round(y - 76 * k, 1), round(86 * k, 1), round(78 * k, 1)])}
