"""O céu do anoitecer pintado por conta, em qualquer resolução: anil no alto, lilás no meio e um clarão de pêssego atrás do King. As nuvens de volume (nuvens.py) entram depois."""
import cv2
import numpy as np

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


def pinta(q, y1=900):
    x, y = grade(q, 0, y1)
    arco = np.exp(-((x - 431) / 215) ** 2)                                   # o clarão sobe em arco atrás do King: a cor quente nunca atravessa o anil, segue o mesmo degradê
    v = y + 225 * arco * macio(40, 330, y) - 46 * (1 - arco) * macio(200, 430, y)
    img = degrade([(0, '#17114e'), (90, '#271d70'), (190, '#46369a'), (280, '#7356b8'), (345, '#ae7cc4'), (398, '#e097b8'), (446, '#f8b2a2'), (505, '#ffd0a4'), (590, '#ffe7c2'), (900, '#ffe7c2')], v)
    s = np.random.default_rng(7)                                             # poucas estrelas, só no alto
    for k in range(70):
        sx, sy = s.uniform(0, W), s.random() ** 1.4 * 190
        r, forte = s.uniform(.5, .95), s.uniform(.2, .8) * (1 - sy / 260)
        i0, i1, j0, j1 = (int(v) for v in (max(0, (sy - 6) * q), (sy + 6) * q + 1, max(0, (sx - 6) * q), (sx + 6) * q + 1))
        dx, dy = x[i0:i1, j0:j1] - sx, y[i0:i1, j0:j1] - sy
        img[i0:i1, j0:j1] += (np.exp(-(dx * dx + dy * dy) / r ** 2) * forte)[..., None] * lin('#fff0dc')
    return img
