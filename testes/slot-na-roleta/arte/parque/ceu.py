"""O céu do anoitecer pintado por conta, em qualquer resolução: azul-violeta no alto, rosa no meio, um clarão dourado atrás do King e poucas nuvens finas, deitadas."""
import cv2
import numpy as np

from paleta import ARCO, CEU, FIOS
from revela import desrevela

W, H = 863, 1823


def lin(cor):
    c = np.array([int(cor.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], 'f4') / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype('f4')


macio = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


def grade(q, y0, y1):
    """Os pontos do quadro no meio de cada pixel."""
    y, x = np.mgrid[0:round((y1 - y0) * q), 0:round(W * q)].astype('f4')
    return (x + .5) / q, (y + .5) / q + y0


def degrade(tons, v):
    ks = [k for k, _ in tons]
    cs = np.array([lin(c) for _, c in tons]) ** (1 / 2.2)                 # mistura no olho, não na luz: sem faixa suja no meio
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator(ks, cs)
    return (f(np.clip(v, ks[0], ks[-1])).clip(0, None) ** 2.2).astype('f4')


def fios(x, y):
    """Nuvens finas e compridas: quanto cada ponto tem de nuvem."""
    s = np.random.default_rng(3)
    ruido = 0
    for k, (dx, dy, peso) in enumerate(((150, 15, .5), (62, 7, .3), (26, 3.4, .2))):                      # ruído esticado na horizontal, em três tamanhos
        n = s.random((round((y[-1, 0] + 40) / dy) + 4, round(W / dx) + 4)).astype('f4')
        ruido = ruido + peso * cv2.remap(n, x / dx + 1 + .35 * np.sin(y / 31 + k), y / dy + 1 + x / 420, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    a = np.zeros(x.shape, 'f4')
    for cx, cy, larga, alta, sobe, forca in FIOS:
        u, v = (x - cx) / larga, (y - cy + sobe * (x - cx) / larga) / alta
        a = np.maximum(a, forca * np.exp(-np.abs(u) ** 2.6 - np.abs(v) ** 2.2))
    return (a * macio(.40, .72, ruido))[..., None]


def pinta(q, y1=900):
    x, y = grade(q, 0, y1)
    arco = np.exp(-((x - 431) / ARCO[0]) ** 2)                               # o clarão sobe em arco atrás do King: a cor quente nunca atravessa o violeta, segue o mesmo degradê
    v = y + ARCO[1] * arco * macio(40, 330, y) - 46 * (1 - arco) * macio(200, 430, y)
    a = fios(x, y)
    img = desrevela(degrade(CEU, v) * (1 - a) + degrade(CEU, v + 90) * a)       # a nuvem tem a cor que o céu só ganha mais embaixo
    s = np.random.default_rng(7)                                             # poucas estrelas, só no alto
    for k in range(70):
        sx, sy = s.uniform(0, W), s.random() ** 1.4 * 190
        r, forte = s.uniform(.5, .95), s.uniform(.2, .8) * (1 - sy / 260)
        i0, i1, j0, j1 = (int(v) for v in (max(0, (sy - 6) * q), (sy + 6) * q + 1, max(0, (sx - 6) * q), (sx + 6) * q + 1))
        dx, dy = x[i0:i1, j0:j1] - sx, y[i0:i1, j0:j1] - sy
        img[i0:i1, j0:j1] += (np.exp(-(dx * dx + dy * dy) / r ** 2) * forte)[..., None] * lin('#fff0dc')
    return img
