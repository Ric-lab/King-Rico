"""O céu do fim de tarde pintado por conta, em qualquer resolução: degradê, clarões, fiapos de nuvem alta e estrelas. As nuvens de volume (nuvens.py) entram depois."""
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
    return (np.stack([np.interp(v, ks, cs[:, i]) for i in range(3)], -1) ** 2.2).astype('f4')


def fiapos(q, y0, y1, semente, comprido=11.):
    """Riscos de nuvem alta, finos e deitados."""
    s = np.random.default_rng(semente)
    h, w = round((y1 - y0) * q), round(W * q)
    out, amp = np.zeros((h, w), 'f4'), 1.
    cel = 90.
    for _ in range(6):
        g = s.random((max(2, int((y1 - y0) / cel * 3.4) + 3), max(2, int(W / cel / comprido * 3.4) + 3))).astype('f4')
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        amp, cel = amp * .55, cel / 1.9
    return (out - out.min()) / np.ptp(out)


def pinta(q, y1=900):
    x, y = grade(q, 0, y1)
    img = degrade([(0, '#140d58'), (80, '#2f1c94'), (165, '#6128b4'), (250, '#9838b6'), (330, '#c63c98'), (400, '#e8628e'), (448, '#ffa088'), (900, '#ffc898')], y)
    for cor, forca, cx, cy, rx, ry in (('#ff7ac8', .08, 666, 300, 210, 190), ('#ffa878', .36, 431, 356, 200, 120), ('#ffb27a', .05, 150, 400, 190, 110)):      # clarões do poente: atrás do King; quase nada atrás do castelo e do carrossel, para o muro claro e o toldo se soltarem do céu
        img += lin(cor) * forca * np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2))[..., None]
    f = fiapos(q, 0, 480, 12)
    forca = macio(.56, .80, f[:len(y)]) if len(f) >= len(y) else np.pad(macio(.56, .80, f), ((0, len(y) - len(f)), (0, 0)))
    altura = macio(20, 120, y) * (1 - macio(300, 430, y))
    img = img * (1 - (forca * altura * .34)[..., None]) + degrade([(0, '#7a55e0'), (150, '#d06ad8'), (300, '#ffb0c0')], y) * (forca * altura * .34)[..., None]
    s = np.random.default_rng(7)                                             # estrelas: muitas miúdas e poucas com brilho em cruz
    for k in range(260):
        sx, sy = s.uniform(0, W), s.random() ** 1.5 * 235
        r, forte = s.uniform(.45, .95), s.uniform(.25, 1.) * (1 - sy / 300)
        if k % 19 == 0:
            r, forte = s.uniform(1.1, 1.5), 1.3 * (1 - sy / 330)
        i0, i1, j0, j1 = (int(v) for v in (max(0, (sy - 9) * q), (sy + 9) * q + 1, max(0, (sx - 9) * q), (sx + 9) * q + 1))
        dx, dy = x[i0:i1, j0:j1] - sx, y[i0:i1, j0:j1] - sy
        b = np.exp(-(dx * dx + dy * dy) / r ** 2) * forte
        if k % 19 == 0:
            b = b + (np.exp(-np.abs(dx) / 2.2 - (dy / .35) ** 2) + np.exp(-np.abs(dy) / 2.2 - (dx / .35) ** 2)) * .6 * forte
        img[i0:i1, j0:j1] += b[..., None] * lin('#fff0dc') * 1.2
    return img
