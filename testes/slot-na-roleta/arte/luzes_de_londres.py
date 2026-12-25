"""Londres: a roda-gigante, apagada e acesa no mesmo traço, o relógio do Big Ben e as janelas do palácio acesos e o 30 St Mary Axe.

roda_de_dia(), pernas_de_dia(): a roda apagada, como ela fica com sol (pedido do dono, 25/12).
neon(): o aro é um tubo aceso só, contínuo, com as cores passando de uma para a outra. No jogo ele corre em volta da roda.
cabines(): as cabines de vidro acesas por dentro, a treliça e os raios claros e o cubo.
pernas(): um filete de luz em cada perna, do cubo até a mureta.
janelas(): as janelas do Palácio de Westminster acesas, em três grupos.
predio(): o 30 St Mary Axe de dia e com o céu fechado.
relogio(): os dois mostradores do render com luz amarela por trás, para quando chove.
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


def roda_de_dia(q=6):
    """A roda apagada: aço branco de contorno azulado, treliça entre os dois aros, raios finos e cabines de vidro. Tem 184 de lado."""
    x, y, r = polar(q, 184)
    raios, trelica, cab = esqueleto(x, y)
    dentro = lambda d, w: np.clip((w - d) * q + .5, 0, 1)
    fio, sombra, aco = rgb('#5b77b4'), rgb('#8ea4d2'), rgb('#fbfcff')
    vidro = np.dstack([np.interp(cab, (0, 1.6, 3.7), [rgb(c)[k] for c in ('#dff3ff', '#a5d3fa', '#4f93dc')]) for k in range(3)])
    return grava(junta([(sombra, dentro(raios, .62)), (sombra, dentro(trelica, .6)), (fio, dentro(np.abs(r - DENTRO), 1.55)), (aco, dentro(np.abs(r - DENTRO), .8)),
                        (fio, dentro(cab, 6.)), (fio, dentro(np.abs(r - ARO), 2.7)), (aco, dentro(np.abs(r - ARO), 1.9)), (aco, dentro(cab, 5.1)), (vidro, dentro(cab, 3.7)),
                        (fio, dentro(r, 7.4)), (aco, dentro(r, 6.4)), (rgb('#7fa2e0'), dentro(r, 3.4)), (rgb('#e6f0ff'), dentro(r, 1.8))]), q, 1.9)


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
    d = np.min([risco(x, y, a, b) for a, b in PERNAS], 0) - np.interp(y, (268, 440), (0, 1.3))
    r = np.hypot(x - PERNAS[0][0][0], y - PERNAS[0][0][1])
    dentro = lambda d, w: np.clip((w - d) * q + .5, 0, 1)
    fio, chao = rgb('#5b77b4'), dentro(y, 432.5)
    return grava(junta([(fio, dentro(d, 2.7) * chao), (rgb('#e3eafb'), dentro(d, 1.9) * chao), (rgb('#ffffff'), dentro(d, 1.) * chao),
                        (fio, dentro(r, 7.4)), (rgb('#fbfcff'), dentro(r, 6.4)), (rgb('#7fa2e0'), dentro(r, 3.4)), (rgb('#e6f0ff'), dentro(r, 1.8))]), q)


RELOGIO, FRENTE, LADO_ESQ = (648, 148, 132, 132), (866.8, 468, 44.4), (800, 472.4, 7.6, 44)      # recorte no quadro; no render: mostrador da frente (x, y, raio) e o de lado (x, y, raios)


def relogio(png, grupo, q=4):
    """Os mostradores acesos: disco amarelo mais claro no meio, com os riscos e o aro das horas do próprio render por cima, e a luz que se espalha na pedra."""
    s, _, _, dx, dy = grupo
    k = 420 * s / 884                                                    # a mesma escala de fundos.london
    a = np.array(Image.open(png).convert('RGB')).astype('float32') / 255
    n = a.shape[1] / 1000
    x, y = tela(q, *RELOGIO[2:])
    u, v = 866 + (x + RELOGIO[0] - dx) / k, 468 + (y + RELOGIO[1] - dy) / k
    cena = cv2.remap(a, (u * n - .5).astype('float32'), (v * n - .5).astype('float32'), cv2.INTER_CUBIC).clip(0, 1)
    escuro = np.clip((.80 - cena.mean(2)) / .42, 0, 1)
    r = np.hypot(u - FRENTE[0], v - FRENTE[1]) / FRENTE[2]
    e = np.hypot((u - LADO_ESQ[0]) / LADO_ESQ[2], (v - LADO_ESQ[1]) / LADO_ESQ[3])
    frente, lado = np.clip((1 - r) * FRENTE[2] * k * q + .5, 0, 1), np.clip((1 - e) * LADO_ESQ[2] * k * q + .5, 0, 1) * np.clip((cena[..., 2] - .3) * 6 + escuro, 0, 1)
    tom = lambda d: np.dstack([np.interp(d, (0, .55, 1), [rgb(c)[i] for c in ('#fff6bd', '#ffe571', '#ffc842')]) for i in range(3)])
    longe = ((r - 1) * FRENTE[2] * k).clip(0)
    tinta = rgb('#4a2608')
    return grava(junta([(rgb('#ffb636'), .62 * np.exp(-(longe / 9) ** 1.3)), (rgb('#ffa62a'), .34 * np.exp(-(longe / 24) ** 1.6)), (rgb('#ffb636'), .5 * np.exp(-((e - 1).clip(0) / .5) ** 1.3)),
                        (tom(e), lado), (tinta, lado * escuro), (tom(r), frente), (tinta, frente * escuro * (r < .98))]), q)


PALACIO, ANDARES = (436, 344, 260, 112), ((753, 796.5), (810, 854), (875, 919))      # recorte no quadro; no render: de que altura a que altura vai cada fila de janelas


def janelas(png, grupo, desde, grupos=3, q=6):
    """As janelas do Palácio de Westminster acesas (pedido do dono, 25/12): cada vão escuro do render vira vidro com luz quente por trás. Saem em grupos, para acender e apagar aos poucos."""
    s, _, _, dx, dy = grupo
    k = 420 * s / 884
    a = np.array(Image.open(png).convert('RGB')).astype(int)
    n = a.shape[1] / 1000
    x, y = tela(q, *PALACIO[2:])
    x, y = x + PALACIO[0], y + PALACIO[1]
    sorte = np.random.default_rng(3)
    vidro, halo = ([np.zeros(x.shape) for _ in range(grupos)] for _ in range(2))
    claro = np.zeros(x.shape)
    for v0, v1 in ANDARES:
        escura = a[round((v0 + v1) / 2 * n), :, 0] < 214
        bordas = np.flatnonzero(np.diff(escura.astype(int)))
        fila = [(u0 / n + 2.2, u1 / n + .6) for u0, u1 in zip(bordas, bordas[1:]) if escura[u0 + 1] and 12 < (u1 - u0) / n < 22 and desde < u0 / n and u1 / n < 800]
        ordem = np.concatenate([sorte.permutation(grupos) for _ in range(len(fila) // grupos + 1)])
        for (u0, u1), g in zip(fila, ordem):
            meio, alto, l, h = dx + ((u0 + u1) / 2 - 866) * k, dy + ((v0 + v1) / 2 - 468) * k, (u1 - u0) / 2 * k, (v1 - v0) / 2 * k
            fx, fy = l - np.abs(x - meio), h - np.abs(y - alto)
            cheio = np.clip(fx * q + .5, 0, 1) * np.clip(fy * q + .5, 0, 1)
            cheio *= 1 - .5 * np.clip(.9 - np.abs(y - alto + h * .25) * 1.4, 0, 1)      # a travessa do caixilho
            vidro[g] = np.maximum(vidro[g], cheio)
            claro = np.maximum(claro, cheio * np.clip(1 - np.hypot((x - meio) / l, (y - alto - h * .2) / h) * .8, 0, 1))
            halo[g] = np.maximum(halo[g], np.exp(-(np.hypot(np.clip(-fx, 0, None), np.clip(-fy, 0, None)) / 3.2) ** 1.4))
    cor = np.dstack([np.interp(claro, (0, .8), (rgb('#ffbf45')[i], rgb('#fff2ae')[i])) for i in range(3)])
    return [grava(junta([(rgb('#ffae3a'), o * .42), (cor, w)]), q) for w, o in zip(vidro, halo)]


def predio(dia, noite, aparece):
    """O 30 St Mary Axe de dia, e na sombra da chuva com algumas salas acesas. aparece vale 0 onde a mureta passa na frente dele."""
    d, n = (np.array(Image.open(p).convert('RGBA')).astype('float32') / 255 for p in (dia, noite))
    acesa = np.clip((np.abs(n[..., :3] - d[..., :3]).max(2) - .12) * 8, 0, 1)
    n[..., :3] += (rgb('#1b2850') - n[..., :3]) * (.36 * (1 - acesa))[..., None]
    saida = []
    for a in (d, n):
        a[..., :3] *= a[..., 3:]
        a = cv2.resize(a, aparece.shape[::-1], interpolation=cv2.INTER_AREA)
        a[..., :3] /= np.maximum(a[..., 3:], 1e-4)
        a[..., 3] *= aparece
        saida.append(Image.fromarray((a.clip(0, 1) * 255 + .5).astype('uint8')))
    return saida
