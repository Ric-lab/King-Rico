"""A bandeira do dragão pendurada na torre redonda da Muralha, no mesmo bordado dos estandartes das colunas (banner.py, da prévia).

Ela aparece com 3 cm na tela do celular: um dragão só, inteiro e de traço grosso, sem nuvenzinha em volta.
bandeira() devolve RGBA de 0 a 1, com banner.S pontos por ponto do quadro.
"""
import cv2
import numpy as np

import banner as b

S = b.S


def dragao(ink):
    """Corpo em S que sai da nuca, dá duas voltas e acaba numa cauda em chama."""
    corpo = [(21, 27), (12, 34), (13, 44), (24, 50), (40, 51), (51, 58), (49, 68), (36, 72), (24, 70), (16, 75), (18, 81)]
    raio = [5.2, 6.4, 6.9, 7.1, 7., 6.6, 6., 5., 3.8, 2.4, .8]
    way = b.smooth(corpo, 20)
    r = np.interp(np.linspace(0, len(raio) - 1, len(way)), np.arange(len(raio)), raio)
    d = np.gradient(way, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    fora = np.stack([d[:, 1], -d[:, 0]], 1)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
    em = lambda q: min(len(way) - 1, int(np.searchsorted(run, q * run[-1])))
    for q in np.arange(.05, .86, .075):                                  # crista de fogo, do lado de fora da curva
        i = em(q)
        a = way[i] + fora[i] * r[i] * .6
        ink.stroke([a, a + fora[i] * r[i] * .6 + d[i] * r[i] * .2, a + fora[i] * r[i] * .95 + d[i] * r[i] * .95], [r[i] * .42, r[i] * .3, .2], thick=1.3, fire=1.)
    for q, s in ((.2, -1), (.42, 1), (.62, 1), (.78, -1)):               # quatro patas curtas
        i = em(q)
        a = way[i] - fora[i] * r[i] * .4
        joelho = a + (s * 6.5, 5.)
        pata = joelho + (s * 1.5, 5.)
        ink.stroke([a, joelho, pata], [r[i] * .5, r[i] * .4, 2.], thick=1.8)
        for g in (-1, 0, 1):
            ink.stroke([pata, pata + (g * 2.2, 2.4), pata + (g * 3.4, 4.6)], [1.5, 1.2, .2], thick=1.)
    for k in (-1, 0, 1):
        ink.stroke([way[-14], way[-1] + (k * 4., 2.), way[-1] + (k * 6.5 + 2, 5.)], [1.6, 1.9, .2], thick=1.2, fire=1.)
    ink.stroke(way[::6], list(r[::6]), thick=5.6)
    for n, q in enumerate(np.arange(9, run[-1] - 20, 4.4)):              # escamas soltas, em fileiras alternadas
        i = em(q / run[-1])
        for k in ((-.56, 0., .56) if n % 2 else (-.28, .28)):
            c = way[i] + fora[i] * r[i] * k
            ink.scratch([c + fora[i] * r[i] * .19 - d[i] * .5, c + d[i] * 1.3, c - fora[i] * r[i] * .19 - d[i] * .5], .3)


def bandeira(w=64, h=96):
    ink = b.Ink(w, h)
    cx = w / 2
    dragao(ink)
    olhos = b.head(ink, 23.5, 25, .86)
    t = np.linspace(0, 2 * np.pi, 13)[:-1]
    ink.shape([(53 + 3.6 * np.cos(a), 40 + 3.6 * np.sin(a)) for a in t], thick=3.4)      # a pérola na frente da boca
    y, x = (np.mgrid[:h * S, :w * S] + .5) / S
    ponta = h - 11 - 9 * np.abs((x - cx) / cx)                           # acaba em bico, com franja
    pano = (y < ponta).astype(float)
    tom = np.clip(.3 + .55 * (.5 + .5 * np.sin(x / w * 2 * np.pi * 1.6 + .5 + y / 40)), 0, 1)[..., None]
    img = np.array([.62, .02, .07]) * (1 - tom) + np.array([.95, .11, .12]) * tom
    dentro = np.minimum(np.minimum(x, w - x), np.minimum(y - 1.5, (ponta - y) * .95))
    ink.height[(dentro > 1.) & (dentro < 3.4) & (ink.height == 0)] = 1.2
    alto = cv2.GaussianBlur(ink.height, (0, 0), S * .28)
    gy, gx = np.gradient(alto * S)
    luz = np.clip(.56 - .30 * (gx * .7 + gy) / np.sqrt(1 + gx ** 2 + gy ** 2) * 1.7, 0, 1)
    tinta = lambda *canais: np.stack([np.interp(luz, (0, .35, .62, 1), k) for k in canais], -1)
    ouro, fogo = tinta((.62, .96, 1., 1.), (.28, .64, .84, .97), (.02, .10, .24, .72)), tinta((.60, .98, 1., 1.), (.12, .42, .62, .88), (.02, .06, .12, .50))
    quente = cv2.GaussianBlur(ink.fire, (0, 0), S * .3)[..., None]
    ouro = ouro * (1 - quente) + fogo * quente
    ouro = ouro * (1 - .55 * cv2.GaussianBlur(ink.line, (0, 0), S * .1)[..., None])
    peca = (ink.height > 0).astype('float32')
    img = img * (1 - .55 * cv2.GaussianBlur(np.roll(peca, (round(1.4 * S), round(.8 * S)), (0, 1)), (0, 0), S * .7)[..., None])
    on = cv2.GaussianBlur(peca, (0, 0), S * .1)[..., None]
    img = img * (1 - on) + ouro * on
    for m, cor in zip(olhos, ((1., .98, .9), (.36, .16, .06))):          # olho castanho: preto no rosto ele estranhou na Esfinge
        a = (m / 255.)[..., None]
        img = img * (1 - a) + np.array(cor) * a
    franja = (y >= ponta) & (y < ponta + 9) & (x > 1) & (x < w - 1) & (.5 + .5 * np.sin(x * 2 * np.pi / 3) > .2)
    img = np.where(franja[..., None], np.clip(1 - (y - ponta) / 16, .5, 1)[..., None] * np.array([1., .76, .22]), img)
    return np.dstack([np.clip(img, 0, 1), np.clip(pano + franja, 0, 1)]).astype('float32')
