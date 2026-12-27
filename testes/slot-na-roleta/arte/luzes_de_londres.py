"""Londres: as luzes da roda-gigante e as pernas dela. A roda apagada é pintada e tem as mesmas medidas (arte/londres/gerada.py).

neon(): o aro é um tubo aceso só, contínuo, com as cores passando de uma para a outra. No jogo ele corre em volta da roda.
cabines(): as cabines de vidro acesas por dentro, a treliça e os raios claros e o cubo.
pernas(), pernas_de_dia(): um filete de luz em cada perna, do cubo até a mureta, e as mesmas pernas apagadas.
"""
import numpy as np
import cv2
from PIL import Image

LADO = 232                                                             # a roda tem 184; sobra 24 de cada lado para o brilho
CORES = ('#ff2a8d', '#ff7a2e', '#ffc21f', '#ff5a6e', '#d63dff', '#6a4dff', '#2f9dff', '#8a4bff')
rgb = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255.


def tela(q, larga=LADO, alta=LADO):
    y, x = (np.mgrid[:round(alta * q), :round(larga * q)] + .5) / q
    return x, y


def junta(camadas):
    """Empilha (cor, transparência) de trás para a frente."""
    cor, alfa = 0., 0.
    for c, a in camadas:
        a = np.clip(a, 0, 1)[..., None]
        soma = a + alfa * (1 - a)
        cor = (c * a + cor * alfa * (1 - a)) / np.maximum(soma, 1e-5)
        alfa = soma
    return np.dstack([np.broadcast_to(cor, alfa.shape[:2] + (3,)), alfa]).clip(0, 1)


def grava(im, q, final=2):
    h, w = im.shape[:2]
    im = im.astype('float32').copy()
    im[..., :3] *= im[..., 3:]
    im = cv2.resize(im, (round(w / q * final), round(h / q * final)), interpolation=cv2.INTER_AREA)
    im[..., :3] /= np.maximum(im[..., 3:], 1e-4)
    return Image.fromarray((im.clip(0, 1) * 255 + .5).astype('uint8'))


# A roda, em medidas da prévia, com o centro em 0: aro, aro de dentro, por onde passam as cabines e quantas são. A de dia e a acesa usam o mesmo traço.
ARO, DENTRO, CABINE, QUANTAS = 77.5, 69.5, 85.4, 24


ACO = rgb('#53658f'), rgb('#7386ad'), rgb('#a9b9d6')                      # contorno, raios e treliça, e a face do aço


def polar(q, lado):
    x, y = tela(q, lado, lado)
    x, y = x - lado / 2, y - lado / 2
    return x, y, np.hypot(x, y)


def risco(x, y, a, b):
    """Distância de cada ponto até o segmento de a a b."""
    d = np.subtract(b, a)
    t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1)
    return np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1])


def esqueleto(x, y):
    """Distância até os raios, até a treliça entre os dois aros e até a cabine mais perto."""
    p = lambda r, k, n: (r * np.cos(2 * np.pi * k / n), r * np.sin(2 * np.pi * k / n))
    raios = np.min([risco(x, y, p(6, k, QUANTAS), p(DENTRO, k, QUANTAS)) for k in range(QUANTAS)], 0)
    n = QUANTAS * 2
    trelica = np.min([risco(x, y, p(DENTRO, k + v, n), p(ARO, k + .5, n)) for k in range(n) for v in (0, 1)], 0)
    cabines_ = np.min([np.hypot(x - a, y - b) for a, b in (p(CABINE, k, QUANTAS) for k in range(QUANTAS))], 0)
    return raios, trelica, cabines_


def neon(q=4):
    x, y, r = polar(q, LADO)
    volta = (np.arctan2(x, -y) / (2 * np.pi)) % 1
    n = len(CORES)
    paleta = np.array([rgb(c) for c in CORES + CORES[:1]])
    cor = np.dstack([np.interp(volta * n, np.arange(n + 1), paleta[:, k]) for k in range(3)])
    d = np.abs(r - ARO)
    passa = ((volta * 4) % 1) ** 5 * np.clip((1 - (volta * 4) % 1) * 40, 0, 1)      # quatro clarões que correm com o tubo, de cauda comprida
    claro = cor + (1 - cor) * .66
    return grava(junta([(cor, .20 * np.exp(-(d / 13) ** 2)), (cor, .52 * np.exp(-(d / 5.6) ** 2)), (cor * .95, np.clip((2.9 - d) * q + .5, 0, 1)),
                        (claro, np.clip((1.2 - d) * 1.4 + .5, 0, 1) * .9), (np.array([1., 1., .94]), np.exp(-(d / 2.4) ** 2) * passa * .95)]), q, 1.6)


def cabines(q=6):
    x, y, r = polar(q, LADO)
    raios, trelica, cab = esqueleto(x, y)
    dentro = lambda d, w: np.clip((w - d) * q + .5, 0, 1)
    luz = .35 + .65 * np.clip((r - 8) / 56, 0, 1) ** 1.2                 # os raios acendem mais perto do aro, que é de onde a luz vem
    vidro = np.dstack([np.interp(cab, (0, 2.2, 4.3), [rgb(c)[k] for c in ('#fffbe6', '#ffe58a', '#ffbe3c')]) for k in range(3)])
    creme = rgb('#fff3d0')
    return grava(junta([(rgb('#ffcf7a'), np.exp(-(raios / 2.6) ** 2) * luz * .35 * (r < DENTRO)), (creme, dentro(raios, .6) * luz), (creme, dentro(trelica, .55) * .6), (creme, dentro(np.abs(r - DENTRO), .9) * .9),
                        (rgb('#ffb02e'), np.exp(-(cab / 7.6) ** 2) * .66), (rgb('#c9701a'), dentro(cab, 5.6)), (vidro, dentro(cab, 4.7)),
                        (rgb('#ffc85a'), np.exp(-(r / 12) ** 2) * .8), (rgb('#c9701a'), dentro(r, 7.)), (rgb('#ffe9a8'), dentro(r, 6.)), (rgb('#fffdf0'), np.exp(-(r / 3) ** 2))]), q, 1.6)


PERNAS, CAIXA = (((134, 268), (88, 440)), ((134, 268), (180, 440))), (72, 256, 124, 184)      # do cubo ao chão, e o recorte: x, y, largura e altura


def pernas(q=6):
    x, y = tela(q, *CAIXA[2:])
    x, y, d = x + CAIXA[0], y + CAIXA[1], np.full(x.shape, 99.)
    for (a, b), (c, e) in PERNAS:
        t = np.clip(((x - a) * (c - a) + (y - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2), 0, 1)
        d = np.minimum(d, np.hypot(x - a - t * (c - a), y - b - t * (e - b)))
    vai = np.clip((y - 274) / 14, 0, 1) * np.clip((432 - y) / 5, 0, 1)      # acaba na mureta, que passa na frente
    cor = np.dstack([np.interp(y, (268, 345, 432), [rgb(c)[k] for c in ('#ffc94a', '#ff5aa0', '#8a4bff')]) for k in range(3)])
    return grava(junta([(cor, .5 * np.exp(-(d / 5) ** 2) * vai), (cor, np.clip((2.3 - d) * 2 + .5, 0, 1) * vai), (cor + (1 - cor) * .7, np.clip((.9 - d) * 2 + .5, 0, 1) * vai * .9)]), q)


def pernas_de_dia(q=6):
    """As duas pernas de aço apagadas: afinam para cima, com contorno azulado, e o eixo da roda na frente delas. Acabam na mureta."""
    x, y = tela(q, *CAIXA[2:])
    x, y = x + CAIXA[0], y + CAIXA[1]
    d = np.min([risco(x, y, a, b) for a, b in PERNAS], 0) - np.interp(y, (268, 440), (0, 1.1))
    r = np.hypot(x - PERNAS[0][0][0], y - PERNAS[0][0][1])
    dentro = lambda d, w: np.clip((w - d) * q + .5, 0, 1)
    (fio, _, aco), chao = ACO, dentro(y, 432.5)
    return grava(junta([(fio, dentro(d, 1.7) * chao), (aco * .92, dentro(d, 1.1) * chao), (aco + (1 - aco) * .5, dentro(d, .4) * chao),
                        (fio, dentro(r, 5.2)), (aco, dentro(r, 4.4)), (rgb('#d9a94a'), dentro(r, 2.6)), (rgb('#fff0c0'), dentro(r, 1.2))]), q)
