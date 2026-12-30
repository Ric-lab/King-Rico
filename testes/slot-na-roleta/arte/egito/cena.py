"""A cena de sol do Egito, montada das pinturas do gerador: Gizé como ela é hoje (dono, 30/12: "vc fez tipo a pirâmide e esfinge de 5000 mil anos atrás kkk perfeitas e nao a atual").

python cena.py        lê gerada/partida.webp, gerada/esfinge.webp e gerada/moldura.png; grava em gerada/ a cena.webp e os recortes piramides.png e esfinge.png

partida.webp: as duas pirâmides de uma pintura, com as dunas e a moldura da cena de 29/12. O gerador pinta blocos enormes; aqui cada face ganha mais de cem fiadas finas e gastas, na luz que ela já tinha.
esfinge.webp: a Esfinge de frente na areia, 960 x 800, que entra em (64, 372) reduzida a 40%. O gerador insiste em pôr um resto de nariz: aqui a face atravessa plana, com a cicatriz.
As fotos da Esfinge de hoje serviram só para olhar; nada delas entrou na pintura.
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).parent / 'gerada'
W, H = 1152, 1200
CEU_LIMPO, HORIZONTE = 552, 540                 # a coluna de pontos, entre as duas pirâmides, em que só há céu, e até onde
CANTO, MEIO = (64, 372, 448, 692), 432          # onde entra a pintura da Esfinge, e o eixo dela na pintura
# O pedaço do revestimento liso que sobrou no alto da pirâmide grande. Dali para baixo é pedra nua.
REVESTIMENTO = ((863, 50), (720, 262), (742, 255), (757, 254), (776, 265), (797, 266), (815, 250), (834, 238), (850, 243), (866, 234), (878, 214), (888, 203), (900, 194), (914, 204), (932, 219), (950, 230), (964, 234), (976, 226))
DUNA = ((0, 1200), (0, 560), (250, 552), (296, 563), (330, 574), (366, 580), (390, 573), (416, 562), (436, 554), (452, 551), (500, 559), (530, 564), (548, 549), (571, 545), (650, 528), (720, 510), (800, 492), (870, 485), (905, 486),
        (930, 491), (960, 499), (1000, 505), (1040, 511), (1070, 519), (1086, 521), (1152, 521), (1152, 1200))
VOLTA = (((863.5, 40), (540, 540), (520, 620), (1118, 620), (1118, 440), (960, 170)), ((399, 310), (303, 548), (285, 590), (300, 620), (560, 620), (550, 540)))        # as duas pirâmides, com folga
# Cada face: ápice, as duas pontas da base, quantas fiadas, quantos blocos na base, o relevo e, se a beira não é reta, a volta dela com folga.
FACES = (
    ((863.5, 60), (560, 562), (962, 512), 104, 44, .95, ((863.5, 50), (863.5, 60), (962, 512), (968, 600), (520, 600), (560, 545), (690, 280))),
    ((863.5, 60), (962, 512), (1118, 480), 104, 24, .8, ((863.5, 50), (863.5, 60), (962, 512), (968, 600), (1118, 600), (1118, 480), (960, 180))),
    ((399, 326), (300, 580), (366, 592), 70, 12, .55, None),
    ((399, 326), (366, 592), (535, 565), 70, 26, .55, None))
# O contorno da Esfinge na pintura dela.
ESFINGE = ((440, 52), (418, 52), (386, 60), (359, 80), (340, 90), (319, 130), (289, 205), (255, 276), (261, 290), (288, 327), (319, 318), (340, 310), (332, 335), (312, 355), (294, 376), (290, 395), (279, 408), (279, 425), (268, 440), (274, 456),
           (270, 470), (274, 485), (261, 492), (260, 520), (255, 552), (264, 580), (304, 608), (374, 610), (384, 600), (479, 600), (480, 612), (524, 621), (564, 612), (594, 590), (606, 560), (602, 520), (600, 502), (606, 495), (596, 480), (598, 465),
           (588, 450), (592, 435), (574, 415), (578, 396), (564, 375), (534, 350), (534, 322), (569, 328), (608, 281), (579, 210), (534, 95), (519, 85), (492, 66))

borra = lambda v, s: cv2.GaussianBlur(v, (0, 0), s)


def sobe(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def forma(quinas, beira, medida=(W, H), z=3):
    m = Image.new('L', (medida[0] * z, medida[1] * z))
    ImageDraw.Draw(m).polygon([(x * z, y * z) for x, y in quinas], fill=255)
    return borra(np.asarray(m.resize(medida, Image.LANCZOS), 'f4') / 255, beira)


def grao(sorte, medida):
    """Ruído macio de média zero: `sx` e `sy` dizem o tamanho da mancha."""
    def faz(sx, sy):
        n = cv2.GaussianBlur(sorte.standard_normal(medida).astype('f4'), (0, 0), sigmaX=sx, sigmaY=sy)
        return (n - n.mean()) / n.std()
    return faz


def fiadas(a, ceu, moldura):
    """Troca só a pedra das pirâmides: a luz de cada face e o revestimento do alto continuam os da pintura."""
    sorte = np.random.default_rng(11)
    ruido = grao(sorte, (H, W))
    y, x = np.mgrid[:H, :W].astype('f4')
    pedra = np.clip((borra(np.clip((np.abs(a - ceu).max(2) - .05) / .10, 0, 1), 1.6) - .32) / .36, 0, 1)      # o contorno vem da própria pintura: o que não é céu
    livre = 1 - forma(DUNA, .8)
    inteiras = np.maximum(*[forma(q, .7) for q in VOLTA]) * pedra * livre * (1 - moldura)
    onde = livre * (1 - forma(REVESTIMENTO, .8)) * (1 - moldura) * (x < 1062 + 14 * (y < 440))
    sorteio = lambda i, j, k: np.modf(np.abs(np.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453))[0].astype('f4')
    fresta = lambda f, largo: np.exp(-(np.minimum(f, 1 - f) / largo) ** 2)
    for topo, esquerda, direita, quantas, blocos, relevo, volta in FACES:
        # ponto = topo + t (esquerda - topo) + s (direita - esquerda): t desce do ápice à base, e s anda ao longo da fiada
        A, B, C = (np.array(v, 'f4') for v in (topo, esquerda, direita))
        m = np.linalg.inv(np.array([B - A, C - B]).T)
        dx, dy = x - A[0], y - A[1]
        t, s = m[0, 0] * dx + m[0, 1] * dy, m[1, 0] * dx + m[1, 1] * dy
        v = t * quantas + ruido(60, 12) * .10 + ruido(5, 2) * .07          # nenhuma fiada é reta de régua
        fiada = np.floor(v).astype(int)
        qual = np.clip(fiada, 0, quantas + 39)
        u = s * blocos * sorte.uniform(.85, 1.25, quantas + 40)[qual] + sorte.uniform(0, 1, quantas + 40)[qual] * 7 + ruido(9, 2) * .12
        bloco = np.floor(u).astype(int)
        junta = .55 * fresta(v - fiada, .16) * (.6 + .6 * sorteio(fiada, bloco, 2)) + .30 * fresta(u - bloco, .09) * (sorteio(fiada, bloco, 3) > .25)
        degrau = np.exp(-((v - fiada - .30) / .16) ** 2)                    # o degrau de cada fiada pega sol em cima
        caiu = (sorteio(fiada, bloco, 4) > .965) * .22                      # bloco que caiu: buraco na sombra
        gasto = .5 + .5 * np.tanh(ruido(34, 20) * 1.1)                      # manchas em que a pedra está mais comida
        rel = 1 + relevo * (-.50 * junta + .20 * degrau + .20 * (sorteio(fiada, bloco, 1) - .5) - caiu - .16 * gasto * (.6 + ruido(2.2, 1.1)) + .09 * ruido(1.2, .8) + .05 * ruido(50, 20))
        rel = np.clip(rel, .35, 1.35)[..., None]
        face = forma(volta or (A, B, C), .6) * (onde if volta else livre)
        m = (face * pedra)[..., None]
        miolo = cv2.erode(m[..., 0], np.ones((5, 5)))
        luz = borra(a * miolo[..., None], 13) / (borra(miolo, 13)[..., None] + 1e-4)
        sobra = np.clip(face - m[..., 0], 0, 1)[..., None] * (cv2.dilate(pedra, np.ones((7, 7)))[..., None] > .5)
        a = a * (1 - m - sobra).clip(0, 1) + (luz * np.where(rel < 1, rel ** np.array([.80, 1.0, 1.18], 'f4'), rel)).clip(0, 1) * m + ceu * sobra      # a sombra da pedra é quente, e não cinza
    return a, inteiras


def rosto(z):
    """A Esfinge de hoje: sem nariz, com os olhos e a boca comidos pelo vento e os blocos das patas sem vermelho."""
    h, w = z.shape[:2]
    y, x = np.mgrid[:h, :w].astype('f4')
    ruido, parte = grao(np.random.default_rng(3), (h, w)), lambda q, b: forma(q, b, (w, h), 2)
    m = parte(((440, 140), (416, 140), (408, 168), (398, 190), (404, 202), (450, 202), (459, 190), (450, 168)), 3.2)[..., None]
    lisa = borra(z, 3.5)
    t = np.clip((x - 390) / 74, 0, 1)[..., None]
    plana = lisa[:, 388:394].mean(1, keepdims=True) * (1 - t) + lisa[:, 460:466].mean(1, keepdims=True) * t
    aspera = np.roll((z / (borra(z, 6) + 1e-3)).mean(2), (-262, -17), (0, 1))                                    # a rugosidade é a do peito dela mesma
    cova = lambda cx, cy, sx, sy, f: f * np.exp(-(((x - cx) / sx) ** 2 + ((y - cy) / sy) ** 2))
    rel = .95 + (aspera - 1) * .9 + .04 * ruido(2.5, 2) - cova(428, 184, 24, 7, .13) - cova(438, 160, 4, 10, .10) - cova(414, 193, 8, 4, .18) - cova(444, 192, 6, 4, .12) + cova(428, 174, 18, 3.5, .08)
    z = z * (1 - m) + (plana * rel[..., None] * np.array([1.05, 1.0, .92], 'f4')).clip(0, 1) * m
    olhos = np.clip(parte(((498, 132), (450, 132), (450, 158), (498, 158)), 4) + parte(((408, 132), (358, 132), (358, 158), (408, 158)), 4), 0, 1)[..., None]
    z = z * (1 - .6 * olhos) + borra(z, 2.6) * .6 * olhos
    patas = np.clip(parte(((606, 545), (479, 540), (479, 622), (606, 622)), 8) + parte(((384, 545), (252, 540), (252, 615), (384, 615)), 8), 0, 1)[..., None] * (z[..., :1] - z[..., 2:] > .08)
    return z * (1 - .55 * patas) + z.mean(2, keepdims=True) * np.array([1.17, 1.0, .80], 'f4') * .55 * patas


def assenta(f, z, ceu, moldura, piramides):
    """Põe a Esfinge no lugar, com a areia que sobe dos dois lados do corpo na cor das dunas em volta."""
    y, x = np.mgrid[:H, :W].astype('f4')
    limpa = (x > 69) & (y > 380) & (y < 564) & (x < 396 - (y - 326) * .414) & (moldura < .02)                     # onde estava o rascunho dela volta o céu
    limpa = borra(limpa.astype('f4'), .8)[..., None]
    f = f * (1 - limpa) + ceu * limpa
    x0, y0, x1, y1 = CANTO
    corte = np.s_[y0:y1, x0:x1]
    k, base, x, y, frente = cv2.resize(z, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA), f[corte].copy(), x[corte], y[corte], moldura[corte]
    corpo = forma([(a * .4, b * .4) for a, b in ESFINGE], .6, (x1 - x0, y1 - y0), 2)
    fora = np.clip((np.abs(k - np.median(k[:, 60:90], 1, keepdims=True)).max(2) - .04) / .08, 0, 1)
    corpo = corpo * np.where(y < 560, np.maximum(fora, cv2.erode(corpo, np.ones((9, 9)))), 1)
    linha = 560 + 3 * np.sin(x / 30) - 6 * sobe(x, 190, 300) + 8 * sobe(x, 285, 300)
    areia = np.clip((y - linha) / 3, 0, 1) * sobe(x, 66, 78) * (1 - sobe(x, 345, 400)) * (1 - sobe(y, 640, 686)) * (1 - corpo) * (1 - piramides[corte])
    chao = (k * np.array([.905, .690, .425], 'f4') / np.median(k[(areia > .9) & (frente < .02) & (y < 650)], 0)).clip(0, 1)
    longe = (np.clip((y - 566) / 4, 0, 1) * (1 - sobe(y, 600, 626)) * (1 - sobe(x, 150, 178)))[..., None]         # a duna do fundo, atrás da taça, é lisa
    chao = chao * (1 - longe) + cv2.GaussianBlur(chao, (0, 0), sigmaX=16, sigmaY=5) * longe
    base = base * (1 - areia[..., None]) + chao * areia[..., None]
    base = base * (1 - corpo[..., None]) + (k * np.array([1.03, 1.0, .95], 'f4')).clip(0, 1) * corpo[..., None]
    f[corte] = base * (1 - frente[..., None]) + f[corte] * frente[..., None]
    inteiro = np.zeros((H, W), 'f4')
    inteiro[corte] = corpo * (1 - frente)
    return f, inteiro


def main():
    abre = lambda nome: np.asarray(Image.open(AQUI / nome).convert('RGB'), 'f4') / 255
    olho = lambda v: Image.fromarray((v.clip(0, 1) * 255 + .5).astype('u1'))
    partida, moldura = abre('partida.webp'), np.asarray(Image.open(AQUI / 'moldura.png').convert('L'), 'f4') / 255
    coluna = partida[:, CEU_LIMPO - 6:CEU_LIMPO + 7].mean(1)
    alto = np.minimum(np.arange(H) / HORIZONTE, 1)
    ceu = np.stack([np.polyval(np.polyfit(alto[:HORIZONTE - 4], coluna[:HORIZONTE - 4, c], 4), alto) for c in range(3)], 1).astype('f4')[:, None].repeat(W, 1)
    cena, piramides = fiadas(partida, ceu, moldura)
    cena, esfinge = assenta(cena, rosto(abre('esfinge.webp')), ceu, moldura, piramides)
    olho(cena).save(AQUI / 'cena.webp', quality=93, method=6)
    olho(piramides).save(AQUI / 'piramides.png', optimize=True)
    olho(esfinge).save(AQUI / 'esfinge.png', optimize=True)


if __name__ == '__main__':
    main()
