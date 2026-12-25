"""Os tambores e sinos que a biblioteca não traz prontos, feitos de toques gravados dela com a altura mudada:
conga mais grave vira dum de darbuca, conga que sobe de tom vira o bayan da tabla, sino de prato bem mais lento vira gongo.
O didjeridu é um sopro gravado com a boca por cima, vogal por vogal.
"""
import functools

import numpy as np

from banda import SR, amostra, banda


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
# batucada: o surdo ganha o meio que o alto-falante do celular consegue tocar
surdo = toque(lambda k: soma((amostra('surdo', 0, forca=k), .8), (amostra('conga', -8, soa=.4, forca=k), .7), (amostra((0, 117, 48), 0, forca=k), .35)))
surdo_mudo = toque(lambda k: soma((amostra('surdo_mudo', 3, soa=.12, forca=k), .7), (amostra('conga', -4, soa=.1, forca=k), .6)))
tamborim = toque(lambda k: soma((amostra('bongo', 7, soa=.07, forca=k), 1), (amostra('aro', 5, soa=.03, forca=k), .25)))
pandeiro_polegar = toque(lambda k: soma((amostra('bongo_grave', -5, soa=.16, forca=k), 1), (amostra('pandeirola', 0, soa=.05), .2)))
pandeiro_tapa = toque(lambda k: soma((amostra(CONGA_MUDA, 5, soa=.05, forca=k), 1), (amostra('pandeirola', 0, soa=.09), .45)))

# bilma: as duas varas de madeira que acompanham o didjeridu; mais graves que a clave, que soa como moeda caindo
varas = toque(lambda k: soma((amostra('claves', -7, forca=k), 1), (amostra('bloco', -3, forca=k), .6)))

VOGAIS = dict(u=(300, 750), o=(430, 980), a=(680, 1350), i=(300, 2000))


def didjeridu(segundos, silabas, silaba, nota=38):
    """Bordão de didjeridu com a duração exata pedida, que emenda nele mesmo.

    O zumbido dos lábios vem de trompa e sax barítono gravados numa nota só; por cima, a boca muda de vogal no ritmo.
    silabas: uma vogal por passo de `silaba` segundos, maiúscula quando a língua ataca; o desenho se repete até o fim.
    """
    n, quantas = round(segundos * SR), round(segundos / silaba)
    folego = segundos / round(quantas / 8)                               # a cada oito sílabas, um sopro novo
    x = np.random.default_rng(3).standard_normal(n) * .15                # o ar que escapa
    for programa in (60, 67):
        y = banda().toca([(k * folego, folego * .99, nota, 90, ()) for k in range(round(segundos / folego))], 0, programa, segundos + 2).mean(1)
        z = y[:n].copy()
        z[:len(y) - n] += y[n:]
        x += z / z.std()
    quadro, salto = 2048, 256
    m = (n + quadro) // salto + 1
    lugar = (np.arange(m) * salto / SR / silaba) % quantas
    k, r = lugar.astype(int), lugar % 1
    voz = [silabas[j % len(silabas)] for j in range(quantas)]
    chega = np.clip(r / .45, 0, 1)
    chega = chega * chega * (3 - 2 * chega)
    anda = lambda alvo: alvo[k - 1] * (1 - chega) + alvo[k] * chega
    a1, a2 = (anda(np.array([VOGAIS[v.lower()][j] for v in voz], float)) for j in (0, 1))
    forca = np.array([1. if v.isupper() else .62 for v in voz])
    nivel = anda(forca) * (1 - .35 * np.exp(-(r / .06) ** 2) * (forca[k] > .9))      # a língua corta o ar um instante antes do ataque
    f = np.fft.rfftfreq(quadro, 1 / SR)[None]
    pico = lambda centro, largo: np.exp(-((f - centro[:, None]) / np.reshape(largo, (-1, 1))) ** 2)
    boca = .25 + pico(a1, 144 + a1 * .26) + pico(a2, 176 + a2 * .16) + .35 * pico(a2 + 1100, 260.) + .9 * np.exp(-((f - 73) / 45) ** 2)
    boca = boca / (1 + (f / 5200) ** 4) * nivel[:, None]
    x = np.resize(np.concatenate([x[-quadro // 2:], x[:-quadro // 2]]), n + 3 * quadro)          # dá a volta para as pontas emendarem
    y, janela = np.zeros(n + 3 * quadro), np.hanning(quadro + 1)[:-1]
    for j in range(m):
        i = j * salto
        y[i:i + quadro] += np.fft.irfft(np.fft.rfft(x[i:i + quadro] * janela) * boca[j], quadro) * janela
    y = y[quadro // 2:quadro // 2 + n]
    return y / np.abs(y).max()
