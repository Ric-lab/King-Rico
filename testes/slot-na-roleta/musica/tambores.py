"""Os tambores e sinos que a biblioteca não traz prontos, feitos de toques gravados dela com a altura mudada:
conga mais grave vira dum de darbuca, conga que sobe de tom vira o bayan da tabla, sino de prato bem mais lento vira gongo.
"""
import functools

import numpy as np

from banda import SR, amostra


def soma(*partes):
    y = np.zeros(max(len(x) for x, _ in partes))
    for x, v in partes:
        y[:len(x)] += x * v
    return y


def toque(f):
    """A mesma batida sai da gaveta; v é a força, de 0 a 1."""
    return functools.lru_cache(maxsize=400)(lambda v=1.: f(115 if v > .75 else 85) * v)


def anel(f, modos, soa, n=24000):
    """A nota da pele da tabla: carregada no meio, ela dá harmônicos inteiros."""
    t = np.arange(n) / SR
    return sum(a * np.exp(-t / (soa / q ** .5)) * np.sin(2 * np.pi * f * q * t) for q, a in modos) * np.minimum(1, t / .002)


CONGA_ALTA, CONGA_MUDA = (128, 0, 63), (128, 0, 62)
# darbuca: grave no meio da pele, estalo na borda, dedo solto
dum = toque(lambda k: amostra('conga', -5, soa=.3, forca=k))
tek = toque(lambda k: soma((amostra('bongo', 2, forca=k), 1), (amostra('pandeirola', 0, soa=.05), .14)))
ka = toque(lambda k: .6 * amostra(CONGA_MUDA, 3, forca=k))
# tabla: a mão direita tem nota (dó), a esquerda sobe de tom com a palma
tabla_na = toque(lambda k: soma((amostra(CONGA_ALTA, .7, forca=k), 1), (anel(262, ((1, .2), (2, 1), (3, .75), (4, .3), (5, .15)), .12), .3)))
tabla_tin = toque(lambda k: soma((amostra(CONGA_ALTA, .3, forca=k), .7), (anel(262, ((1, 1), (2, .5), (3, .2)), .2), .35)))
tabla_te = toque(lambda k: .6 * amostra(CONGA_MUDA, 4.5, forca=k))
tabla_ge = toque(lambda k: amostra('conga', -10, ((0, 0), (.05, 0), (.22, 5), (.6, 6)), soa=.32, forca=k))
# tambores grandes do Japão e da China: bumbo de concerto com a pele de um tom
taiko = toque(lambda k: soma((amostra((8, 116, 64), 0, forca=k), .7), (amostra((0, 117, 48), 0, forca=k), .7), (amostra('taiko_agudo', 0, forca=k), .25)))
taiko_agudo = toque(lambda k: soma((amostra((0, 117, 60), 0, forca=k), .8), (amostra('tambor_alto', 0, forca=k), .4)))
# sinos
rin = toque(lambda k: amostra((0, 14, 84), -19, dura=4., forca=k))
dedos = toque(lambda k: amostra((0, 14, 84), -5, soa=.25, forca=k))
gongo = toque(lambda k: amostra('cupula', -24, dura=3., forca=k))
