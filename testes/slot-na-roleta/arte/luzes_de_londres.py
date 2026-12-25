"""As luzes de Londres: a roda-gigante, desenhadas em cima da roda da prévia (cada luz nasce de uma parte dela), e o relógio do Big Ben aceso.

neon(): o aro é um tubo aceso só, contínuo, com as cores passando de uma para a outra. No jogo ele corre em volta da roda.
cabines(): as 28 cabines de vidro acesas por dentro, os raios claros e o cubo.
pernas(): um filete de luz em cada perna, do cubo até a mureta.
relogio(): os dois mostradores do render com luz amarela por trás, para quando chove.
Medidas da roda no quadro da prévia: cabines a 86 do centro, aro de 73 a 80, 32 raios.
"""
import numpy as np
import cv2
from PIL import Image

LADO, MEIO = 232, 116                                                   # a roda tem 184; sobra 24 de cada lado para o brilho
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


def neon(q=4):
    x, y = tela(q)
    r, volta = np.hypot(x - MEIO, y - MEIO), (np.arctan2(x - MEIO, MEIO - y) / (2 * np.pi)) % 1
    n = len(CORES)
    paleta = np.array([rgb(c) for c in CORES + CORES[:1]])
    cor = np.dstack([np.interp(volta * n, np.arange(n + 1), paleta[:, k]) for k in range(3)])
    d = np.abs(r - 76.5)
    passa = ((volta * 4) % 1) ** 5 * np.clip((1 - (volta * 4) % 1) * 40, 0, 1)      # quatro clarões que correm com o tubo, de cauda comprida
    claro = cor + (1 - cor) * .62
    return grava(junta([(cor, .20 * np.exp(-(d / 13) ** 2)), (cor, .55 * np.exp(-(d / 6.2) ** 2)), (cor * .93, np.clip((3.5 - d) * 2 + .5, 0, 1)),
                        (claro, np.clip((1.5 - d) * 1.1 + .5, 0, 1) * .85), (np.array([1., 1., .94]), np.exp(-(d / 2.6) ** 2) * passa * .95)]), q)


def cabines(q=6):
    x, y = tela(q)
    camadas = []
    traco, vidro, halo = np.zeros(x.shape), np.full(x.shape, 99.), np.zeros(x.shape)
    r = np.hypot(x - MEIO, y - MEIO)
    for i in range(32):
        a = 2 * np.pi * i / 32
        ao, fora = (x - MEIO) * np.cos(a) + (y - MEIO) * np.sin(a), np.abs((x - MEIO) * -np.sin(a) + (y - MEIO) * np.cos(a))
        traco = np.maximum(traco, np.clip(.62 - fora, 0, .5) * 2 * (ao > 5) * (ao < 73))
    for i in range(28):
        a = 2 * np.pi * i / 28
        vidro = np.minimum(vidro, np.hypot(x - MEIO - 86 * np.cos(a), y - MEIO - 86 * np.sin(a)))
    halo = np.exp(-(vidro / 6.4) ** 2)
    luz = .3 + .7 * np.clip((r - 8) / 60, 0, 1) ** 1.2                   # os raios acendem mais perto do aro, que é de onde a luz vem
    brilho = cv2.GaussianBlur(traco.astype('float32'), (0, 0), 1.7 * q)
    camadas += [(rgb('#ffcf7a'), brilho * luz * 1.1), (rgb('#fff6dc'), traco * luz)]
    camadas += [(rgb('#ffb52e'), halo * .62), (rgb('#e8861a'), np.clip((4.7 - vidro) * 2 + .5, 0, 1)), (rgb('#ffd35a'), np.clip((4.0 - vidro) * 2 + .5, 0, 1)),
                (rgb('#fff9df'), np.clip(1.15 - vidro / 3.5, 0, 1) ** .8)]
    camadas += [(rgb('#ffc85a'), np.exp(-(r / 12) ** 2) * .8), (rgb('#e8861a'), np.clip((6.2 - r) * 2, 0, 1)), (rgb('#ffe9a8'), np.clip((5.2 - r) * 2, 0, 1)), (rgb('#fffdf0'), np.exp(-(r / 3) ** 2))]
    return grava(junta(camadas), q)


PERNAS, CAIXA = (((134, 268), (88, 440)), ((134, 268), (180, 440))), (72, 256, 124, 160)      # do cubo ao chão, e o recorte: x, y, largura e altura


def pernas(q=6):
    x, y = tela(q, *CAIXA[2:])
    x, y, d = x + CAIXA[0], y + CAIXA[1], np.full(x.shape, 99.)
    for (a, b), (c, e) in PERNAS:
        t = np.clip(((x - a) * (c - a) + (y - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2), 0, 1)
        d = np.minimum(d, np.hypot(x - a - t * (c - a), y - b - t * (e - b)))
    vai = np.clip((y - 274) / 14, 0, 1) * np.clip((411 - y) / 5, 0, 1)      # acaba na mureta, que passa na frente
    cor = np.dstack([np.interp(y, (268, 335, 411), [rgb(c)[k] for c in ('#ffc94a', '#ff5aa0', '#8a4bff')]) for k in range(3)])
    return grava(junta([(cor, .5 * np.exp(-(d / 5) ** 2) * vai), (cor, np.clip((2.3 - d) * 2 + .5, 0, 1) * vai), (cor + (1 - cor) * .7, np.clip((.9 - d) * 2 + .5, 0, 1) * vai * .9)]), q)


RELOGIO, FRENTE, LADO_ESQ = (620, 148, 132, 132), (866.8, 468, 44.4), (800, 472.4, 7.6, 44)      # recorte no quadro; no render: mostrador da frente (x, y, raio) e o de lado (x, y, raios)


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
