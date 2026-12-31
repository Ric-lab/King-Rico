"""Os tambores e sinos que a biblioteca não traz prontos, feitos de toques gravados dela com a altura mudada:
conga mais grave vira dum de darbuca, conga que sobe de tom vira o bayan da tabla, sino de prato bem mais lento vira gongo.
O didjeridu é um sopro gravado com a boca por cima, vogal por vogal; o coro do samba ganha do mesmo jeito o "lá" e o "iá".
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
# bateria de samba. O surdo é o bumbo de concerto afinado mais alto, com pele de tom por cima; o repique e o tamborim saem dos tambores de marcha
REPIQUE, BUMBAO = (128, 96), (128, 59)


def surdo(st, soa):
    """st: semitons acima do dó mais grave; soa: quanto a mão deixa a pele cantar."""
    return toque(lambda k: soma((amostra((8, 116, 64), st + .6, soa=soa, forca=k), 1), (amostra((0, 117, 48), st - 7, soa=soa * .6, forca=k), .5), (amostra((*BUMBAO, 61), st - 8, soa=soa * .7, forca=k), .4), (amostra((*REPIQUE, 72), -5 + st * .4, soa=.06, forca=k), .35)))


def naipe(faz, gente=3, espalha=.005, afina=.5, jeitos=3):
    """Vários tocando juntos: cada um chega um tiquinho antes ou depois, com a pele um pouco mais alta ou mais baixa."""
    sorte = np.random.default_rng(gente * 100 + jeitos)
    grupos = [[(int(d * SR), st) for d, st in zip(np.sort(sorte.uniform(0, espalha, gente)), sorte.uniform(-afina, afina, gente))] for _ in range(jeitos)]

    @functools.lru_cache(maxsize=400)
    def junto(v, j):
        sons = [(d, faz(115 if v > .75 else 85, st)) for d, st in grupos[j]]
        y = np.zeros(max(d + len(x) for d, x in sons))
        for d, x in sons:
            y[d:d + len(x)] += x
        return y / np.abs(y).max() * v
    vez = np.random.default_rng(jeitos)
    return lambda v=1.: junto(v, int(vez.integers(jeitos)))


surdo_primeira, surdo_segunda, surdo_corte = surdo(0, .7), surdo(7, .34), surdo(12, .18)      # dó grave no tempo 2, sol que responde no 1, dó de cima que corta
caixa = toque(lambda k: amostra('caixa_banda', 0, forca=k))
caixa_leve = toque(lambda k: amostra('caixa_banda', 0, soa=.06, forca=k))
repique = toque(lambda k: soma((amostra((*REPIQUE, 84), 1, soa=.13, forca=k), 1), (amostra((*REPIQUE, 85), 0, soa=.03, forca=k), .35)))
repique_aro = toque(lambda k: soma((amostra((*REPIQUE, 85), 0, soa=.06, forca=k), 1), (amostra((*REPIQUE, 84), 3, soa=.08, forca=k), .6)))
tamborim = naipe(lambda k, st: soma((amostra('bongo', 2 + st, forca=k), 1), (amostra((*REPIQUE, 85), st, soa=.03, forca=k), .4)))
pandeiro_polegar = toque(lambda k: soma((amostra('conga', -5, soa=.1, forca=k), 1), (amostra('pandeirola', 0, soa=.05), .3)))
pandeiro_tapa = toque(lambda k: soma((amostra(CONGA_MUDA, 2, soa=.05, forca=k), .8), (amostra('pandeirola', 0, soa=.1), .7)))
platinela = toque(lambda k: amostra('pandeirola', 0, forca=k))
ganza = toque(lambda k: amostra((128, 0, 70), -3, forca=k))
agogo = toque(lambda k: amostra('agogo', .78, soa=.12, forca=k))               # sol
agogo_grave = toque(lambda k: amostra('agogo_grave', .79, soa=.15, forca=k))   # dó
# a cuíca fala: a fina sobe para a nota, a grossa cai para ela
cuica_fina = toque(lambda k: amostra('cuica', 1.1, soa=.13, forca=k))
cuica_longa = toque(lambda k: amostra('cuica', 4.1, ((0, -3), (.1, 0), (.3, 0), (.5, -4)), soa=.3, forca=k))
cuica_grossa = toque(lambda k: amostra('cuica', -8, ((0, 5), (.05, 2.5), (.14, 0)), soa=.12, forca=k))

# coro de samba: as vozes da biblioteca só dizem "á" e "u"; a boca por cima faz o l do "lá" e o i do "iá" (Hz, dB sobre a voz gravada)
BOCA = dict(l=((0, 0), (300, 0), (520, -5.5), (900, -6.5), (1200, -4.5), (1800, -10), (5000, -12), (9000, -13)), i=((0, .5), (300, 1.5), (520, -5.5), (900, -8.5), (1600, -6.5), (2100, 1.5), (2900, 2.5), (3600, 1), (9000, 0)))
COMECO = .05                                                            # segundos de consoante antes do tempo


@functools.lru_cache(maxsize=None)
def canto(nota, dura, silaba='l', de=0., forca=105):
    """Uma nota cantada em 'lá' (l) ou 'iá' (i), com começo COMECO segundos antes do tempo; de: semitons até a nota anterior, de onde a voz escorrega."""
    n = int((COMECO + dura + .06) * SR)
    x, sorte = np.zeros((n, 2)), np.random.default_rng(int(nota * 100 + dura * 1000))
    for programa, v in ((52, 1.), (53, .8)):
        for k in range(2):
            pula = .2 + .05 * k                                         # o começo da gravação, que incha devagar, fica de fora
            t = np.arange(0, dura + pula + .2, .005)
            st = de * (.5 + .5 * np.cos(np.pi * np.clip((t - pula - COMECO + .04) / .07, 0, 1)))
            if dura > .5:
                st = st + .12 * np.clip((t - pula - .3) / .3, 0, 1) * np.sin(2 * np.pi * (5.3 + .4 * k) * t + k)
            y = banda().toca([(0., COMECO + dura + pula + .2, nota, forca, tuple(zip(t.tolist(), st.tolist())))], 0, programa, COMECO + dura + pula + .6)[int(pula * SR):]
            d = int(sorte.uniform(0, .012) * SR)
            x[d:] += y[:n - d] / np.abs(y).max() * v * (.75 if k else 1)
    quadro, salto = 1024, 256
    janela, f = np.hanning(quadro + 1)[:-1, None], np.fft.rfftfreq(quadro, 1 / SR)
    fecha, abre_em = np.interp(f, *zip(*BOCA[silaba])) - (4 if silaba == 'l' else 1), .06 if silaba == 'l' else .085
    x, y = np.pad(x, ((quadro, quadro + 4 * salto), (0, 0))), np.zeros((n + 2 * quadro + 4 * salto, 2))
    for i in range(0, len(x) - quadro, salto):
        a = np.clip(((i - quadro / 2) / SR - COMECO + .008) / abre_em, 0, 1)
        y[i:i + quadro] += np.fft.irfft(np.fft.rfft(x[i:i + quadro] * janela, axis=0) * 10 ** (fecha * (1 - a * a * (3 - 2 * a)) / 20)[:, None], quadro, axis=0) * janela
    t = np.arange(n) / SR
    y = y[quadro:quadro + n] * (np.clip(t / .03, 0, 1) * np.clip((COMECO + dura + .015 - t) / .055, 0, 1))[:, None]
    return y / np.abs(y).max()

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
