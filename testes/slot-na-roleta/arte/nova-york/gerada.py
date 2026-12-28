"""Das pinturas do gerador de imagem para o jogo: Nova York em cada hora do dia, o que passa na frente das nuvens, as luzes, os dois barcos e as medidas.

python gerada.py saída

As fontes estão em gerada/ (pinturas de 1152 x 1200, que cobrem de 0 a 899 do quadro) e os pedidos feitos ao gerador, em gerada/pedidos.json. Quem pinta é arte/parque/pinta.py.
As nuvens são as mesmas de Londres (roda-clouds.webp), e o dia corre no mesmo relógio (`cidade`, em vida.mjs).
"""
import importlib.util
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

ARTE = Path(__file__).parents[1]
sys.path += [str(ARTE / 'parque'), str(ARTE.parent)]
from jogo import TELA, grava, justa, no_quadro, olho, recorta       # noqa: E402
receita = importlib.util.spec_from_file_location('londres', ARTE / 'londres' / 'gerada.py')
londres = importlib.util.module_from_spec(receita)
receita.loader.exec_module(londres)
bordas, no_jogo, sobe, W, H, FUNDO, NUVENS = londres.bordas, londres.no_jogo, londres.sobe, londres.W, londres.H, londres.FUNDO, londres.NUVENS

AQUI = Path(__file__).parent / 'gerada'
P = 1152 / W                                                                # pontos da pintura por ponto do quadro
KX, KY = TELA[0] / W, TELA[1] / H
ATE = round(FUNDO * KY) - 5                                                 # a pintura vai até o degrau dourado; dali para baixo é o piso
ALTO = 640                                                                  # de que altura do quadro piso.webp começa
AGUA_X = (114, 244, 374, 504, 634, 714)                                       # onde a beira da água foi medida, e a altura dela em cada pintura
AGUA = {
    'cena.webp': (685.5, 685, 684, 681.2, 681, 681),
    'noite.webp': (704.5, 705, 703.5, 701, 702, 701.5),
    'forte.webp': (702.8, 702, 701.5, 697.3, 696.6, 696.6),
    'ocaso.webp': (696.8, 695.8, 694.2, 691.8, 692, 691),
    'aurora.webp': (696.2, 695, 693.5, 690.8, 690.8, 690.3),
    'chuva.webp': (702.8, 702.8, 701.2, 698.4, 698.4, 698.8),
}
COLUNAS = (                                                                  # degraus e losangos das colunas na pintura: a da esquerda e a da direita
    {'degraus': [(0, 172, 33.5, 181), (0, 180, 31, 222), (0, 221, 48.5, 233), (0, 232, 46, 276), (0, 275, 63, 285), (0, 284, 61.5, 340), (60, 320, 71.5, 340), (0, 334, 74.6, 1200)],
     'losangos': [((71.5, 319), (78.3, 351), (72.5, 378), (65, 351))]},
    {'degraus': [(1123, 171, 1152, 181), (1124, 180, 1152, 222), (1107.5, 221, 1152, 233), (1108, 232, 1152, 275), (1092, 274, 1152, 284), (1093.5, 283, 1152, 340), (1083, 320, 1094, 340), (1079.8, 334, 1152, 1200)],
     'losangos': [((1083, 319), (1090.5, 350), (1083.5, 377), (1078.7, 350))]},
)
SORTE = (5, 8)                                                              # quais janelas acendem em cada coluna
FUSTE, FAIXA = 76, 428                                                      # largura da coluna na pintura e de quantos em quantos pontos o desenho dela se repete
# As horas que entram por cima do sol manso: a pintura, a cor lisa que cobre o piso do jogo, com quanto dela, e a luz que bate no tijolo dos prédios das pontas.
# A luz foi medida no pedestal da estátua, que é pedra cinza em todas as pinturas, e puxada um pouco para o claro, porque os prédios das pontas estão perto de quem olha.
HORAS = {
    'noon': ('forte.webp', (255, 250, 232, .06), (1.40, 1.44, 1.40)),
    'dusk': ('ocaso.webp', (70, 22, 88, .30), (.80, .56, .74)),
    'night': ('noite.webp', (10, 14, 52, .58), (.25, .31, .62)),
    'storm': ('chuva.webp', (10, 14, 52, .58), (.42, .56, .84)),
    'dawn': ('aurora.webp', (126, 112, 190, .18), (1.12, 1.12, 1.42)),
}
MANSO = (.90, .84, .88)                                                      # no sol manso a luz vem de trás da cidade: a frente dos prédios das pontas fica um pouco na sombra e a quina de dentro doura
VEU = {'dawn': (226, 200, 238, .15)}                                         # a neblina do amanhecer, também na frente deles
ACESAS = ('dusk', 'night', 'storm')                                          # as horas em que há gente em casa
# O pedestal da estátua, degrau por degrau, na pintura; e a força dos holofotes em cada altura dele.
PEDESTAL = [(818, 404), (955, 404), (955, 443), (973, 443), (973, 458), (962, 476), (952, 488), (959, 588), (970, 603), (981, 603), (981, 621), (1020, 621), (1020, 657), (1061, 657), (1061, 692),
            (740, 692), (740, 657), (765, 640), (778, 621), (801, 621), (801, 598), (812, 590), (816, 575), (820, 572), (822, 488), (814, 486), (802, 462), (807, 443), (824, 443), (818, 430)]
HOLOFOTE = ((404, 442, 444, 476, 486, 588, 592, 620, 624, 656, 660, 692), (.30, .46, .40, .22, .34, .80, .48, .42, .34, .28, .20, .10))
# Pedaços que servem de marca para pôr uma hora em cima da outra: as colunas, os dois arranha-céus, a estátua e o pedestal. A água muda a cada pintura e não serve.
MARCAS = ((0, 160, 80, 420), (0, 400, 80, 640), (0, 620, 80, 860), (0, 840, 80, 1080), (0, 1000, 80, 1200), (130, 180, 296, 420), (130, 400, 296, 690), (296, 320, 366, 690),
          (380, 500, 560, 690), (600, 500, 760, 690), (815, 10, 955, 230), (812, 2, 880, 112), (850, 84, 946, 190), (296, 320, 366, 500), (150, 184, 246, 340), (825, 200, 955, 420), (790, 395, 985, 600), (730, 580, 1070, 705),
          (1072, 160, 1152, 420), (1072, 400, 1152, 640), (1072, 620, 1152, 860), (1072, 840, 1152, 1080), (1072, 1000, 1152, 1200))
PREDIOS = (100, 296, 268, 512)                                               # o pedaço do quadro em que janela acende e apaga: o Empire State, o Chrysler e os vizinhos
COROA = (160, 180, 266, 400)                                                 # a coroa do Empire State na pintura
TOCHA = (631.5, 38., 62.)                                                    # meio da chama no quadro e até onde vai o clarão dela
LUZ_DA_COROA = ((.36, .66, 1.), (1., .38, .48))                               # a pintura já traz o branco dourado; por cima passam o azul e o vermelho, como o prédio de verdade se veste
FRENTE = [[0, 112, 62, NUVENS - 112], [138, 138, 52, NUVENS - 138], [604, 4, 112, NUVENS - 4], [768, 170, 14, NUVENS - 170], [814, 118, 49, NUVENS - 118]]      # coluna, Empire State, estátua, a ponta do One World Trade Center e a outra coluna
VOO = [[3, 128, .42, 150000, .30, .6], [0, 104, .62, 132000, .78, .7], [2, 40, .62, 96000, .47, .9], [1, 18, .8, 84000, .12, .85], [4, 62, .56, 104000, .97, .85]]
TOCO = (1398, 1420)                                                         # na altura do jogo, a ponta de um friso da coluna antiga que sobrava no piso
PE = (0, round(ATE / KY, 2), 72, round(1328 - ATE / KY, 2))                   # o pé da coluna, abaixo do degrau, no quadro
BARCO, BALSA = ('veleiro', 545, 70., 1., 528, [57, 420]), ('balsa', 285, 106., 1.35, 527, [440, 806])      # a fonte, a linha da água nela, a largura no quadro, quanto ela é esticada para cima, a altura do rio em que navega e o trecho
abre = lambda nome: np.asarray(Image.open(AQUI / nome).convert('RGB'), 'f4') / 255


def no_lugar(p, base, linha, voltas=5):
    """O gerador devolve a cena uns pontos fora do lugar a cada vez. Aqui cada hora volta para cima da cena de sol, senão a cidade anda quando uma vira a outra.
    Os passos se somam num mapa só, e a pintura é lida uma vez, no fim."""
    a = bordas(base)
    h, w = p.shape[:2]
    y, x = np.mgrid[:h, :w].astype('f4')
    mapa, pega = np.dstack([x, y]), lambda m, onde: cv2.remap(m, onde[..., 0], onde[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    for volta in range(voltas):
        b, onde = bordas(pega(p, mapa)), []
        for x0, y0, x1, y1 in MARCAS:
            janela = np.outer(np.hanning(y1 - y0), np.hanning(x1 - x0)).astype('f4')
            (dx, dy), certeza = cv2.phaseCorrelate(a[y0:y1, x0:x1], b[y0:y1, x0:x1], janela)
            coluna = x1 == 80 or x0 == 1072                                     # as janelas dela se repetem: longe do lugar, ela engana
            if certeza > .12 and max(abs(dx), abs(dy)) < ((30, 9, 5, 3, 3) if coluna else (30, 16, 8, 6, 4))[volta]:
                onde.append(((x0 + x1) / 2, (y0 + y1) / 2, dx, dy, certeza))
        onde = np.array(onde)
        print('  marcas', len(onde), 'desvio', np.abs(onde[:, 2:4]).mean(0).round(2), 'maior', np.abs(onde[:, 2:4]).max(0).round(2), flush=True)
        # primeiro o encaixe da tela inteira; depois o que sobra em cada marca, espalhado em volta dela
        m = np.c_[onde[:, :2], np.ones(len(onde))]
        peso = onde[:, 4:] ** .5
        ajuste = np.linalg.lstsq(m * peso, onde[:, 2:4] * peso, rcond=None)[0]
        sobra = onde[:, 2:4] - m @ ajuste
        campo, soma = np.zeros((h, w, 2), 'f4'), np.full((h, w), 1e-3, 'f4')
        for (cx, cy, *_, certeza), s in zip(onde, sobra):
            g = np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * (80 if volta < 3 else 45) ** 2)) * certeza
            campo += g[..., None] * s.astype('f4')
            soma += g
        campo = campo / soma[..., None] + np.dstack([x, y, np.ones_like(x)]) @ ajuste.astype('f4')
        # a beira da água é reta de coluna a coluna e não serve de marca: ela é medida em cada pintura e levada para a da cena de sol
        if volta == voltas - 1:
            mapa = pega(mapa, np.dstack([x, y]) + campo)
            lados = np.arange(w)
            certa = np.interp(lados, AGUA_X, AGUA['cena.webp'])
            aqui = np.array([np.interp(np.interp(mapa[int(certa[c]), c, 0], AGUA_X, linha), mapa[560:800, c, 1], np.arange(560, 800)) for c in lados])
            falta = nd.gaussian_filter1d(aqui - certa, 12) * np.interp(lados, (76, 96, 730, 760), (0, 1, 1, 0))
            print('  beira da água', falta[100:741:80].round(1), flush=True)
            mapa = pega(mapa, np.dstack([x, y + (falta * np.exp(-((y - certa) / 70) ** 2)).astype('f4')]))
        else:
            mapa = pega(mapa, np.dstack([x, y]) + campo)
    return cv2.remap(p, mapa[..., 0], mapa[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)


def colunas():
    """O recorte das duas colunas, de cima a baixo da pintura: são degraus retos e losangos, então ele é desenhado, sem depender da cor do céu."""
    z = 4
    m = Image.new('L', (1152 * z, 1200 * z))
    d = ImageDraw.Draw(m)
    for lado in COLUNAS:
        for x0, y0, x1, y1 in lado['degraus']:
            d.rectangle((x0 * z, y0 * z, x1 * z - 1, y1 * z - 1), fill=255)
        for quina in lado['losangos']:
            d.polygon([(a * z, b * z) for a, b in quina], fill=255)
    return np.asarray(m.resize((1152, 1200), Image.LANCZOS), 'f4') / 255


def fuste(cena, de, ate):
    """As colunas continuam para baixo com o desenho delas mesmas, que se repete de faixa em faixa. Devolve a cor e o recorte, na largura da tela."""
    v = (np.arange(de, ate) + .5) / KY * P
    while (v > 1108).any():
        v = np.where(v > 1108, v - FAIXA, v)
    u = (np.arange(TELA[0]) + .5) / KX * P
    g = cv2.GaussianBlur(cena, (0, 0), .35)
    onde = np.meshgrid((u - .5).astype('f4'), (v - .5).astype('f4'))
    return cv2.remap(g, *onde, cv2.INTER_CUBIC).clip(0, 1), cv2.remap(colunas(), *onde, cv2.INTER_LINEAR)[..., None]


def chao(cena, nome=None):
    """O piso do jogo, com as colunas e os pedestais no acabamento da pintura, na luz da hora."""
    y0 = round(ALTO * KY)
    fim = np.zeros((TELA[1], TELA[0], 3), 'f4')
    fim[y0:] = cv2.resize(abre('piso.webp'), (TELA[0], TELA[1] - y0), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    *cor, quanto = HORAS[nome][1] if nome else (0, 0, 0, 0)
    fim = fim * (1 - quanto) + np.array(cor, 'f4') / 255 * quanto
    pe = round(1262 * KY)
    largo = round(FUSTE / P * KX)
    f, m = fuste(cena, ATE - 8, pe)
    fim[ATE - 8:pe] = fim[ATE - 8:pe] * (1 - m) + f * m
    # o pedestal, pintado à parte, e a sombra dele no piso
    c0, c1 = round(1254 * KY), round(1263 * KY)                               # a ponta do pedestal antigo que sobrava
    for lado in (slice(largo - 1, round(74 * KX)), slice(TELA[0] - round(74 * KX), TELA[0] - largo + 3)):
        fim[c0:c1, lado] = fim[c0 - 3:c0, lado].mean(0)
        fim[TOCO[0]:TOCO[1], lado] = np.linspace(fim[TOCO[0] - 3:TOCO[0], lado].mean(0), fim[TOCO[1]:TOCO[1] + 3, lado].mean(0), TOCO[1] - TOCO[0])
    x1, a0, a1 = round(71 * KX), round(1256 * KY), round(1326 * KY)
    c = (cv2.resize(abre('pedestal.webp'), (x1, a1 - a0), interpolation=cv2.INTER_AREA) * np.array(HORAS[nome][2] if nome else 1, 'f4')).clip(0, 1)
    m = cv2.resize(np.asarray(Image.open(AQUI / 'pedestal.png').convert('L'), 'f4') / 255, (x1, a1 - a0), interpolation=cv2.INTER_AREA)[..., None]
    for lado in (slice(0, x1), slice(TELA[0] - x1, TELA[0])):
        cc, mm = (c, m) if lado.start == 0 else (c[:, ::-1], m[:, ::-1])
        fim[a0:a1, lado] = fim[a0:a1, lado] * (1 - mm) + cc * mm
    return fim


def hora(p, cena):
    """A cidade noutra hora, no tamanho do jogo, com as colunas já na luz daquela hora."""
    alto = round(1200 / P * KY)
    m = cv2.resize(colunas(), (TELA[0], alto), interpolation=cv2.INTER_AREA)[:ATE, :, None]
    return no_jogo(sem_sobra(p), alto)[:ATE] * (1 - m) + no_jogo(cena, alto)[:ATE] * m


def media(v, onde, sigma):
    """A média em volta de cada ponto, só com os pontos que valem."""
    onde = onde.astype('f4')
    return cv2.GaussianBlur(v * onde[..., None], (0, 0), sigma) / (cv2.GaussianBlur(onde, (0, 0), sigma)[..., None] + 1e-4)


def ilumina(cena, p, sol, nome):
    """As colunas na luz de uma hora. O tijolo é sempre o mesmo; o que muda é a luz. Onde ela bate (a quina que olha para o sol baixo, a face na sombra) sai da pintura daquela hora,
    comparada com a do sol; a cor e a força são as de HORAS. O vidro muda junto com o que o gerador pintou, porque ele reflete o céu."""
    saida = cena.copy()
    for espelho in (1, -1):
        c, q, s = (v[:, ::espelho][:, :FUSTE + 12] for v in (cena, p, sol))
        m = colunas()[:, ::espelho][:, :FUSTE + 12]
        vidro = np.zeros(m.shape, 'f4')
        for a, b, d, e in vidros(sol[:, ::espelho]):
            vidro[b:e, a:d] = 1
        dentro = m > .97
        tijolo = dentro & (cv2.dilate(vidro, np.ones((5, 5))) == 0)
        luz = media(q, tijolo, 2.2) / (media(s, tijolo, 2.2) + .02)
        luz = luz / np.median(luz[340:1000][tijolo[340:1000]], 0)
        luz = 1 + (luz.clip(.45, 2.6) - 1) * np.array([1., .9, .8], 'f4')
        reflexo = (media(q, vidro > 0, 5) / (media(s, vidro > 0, 5) + .02)).clip(.12, 2.2)
        # abaixo da água a coluna se repete até o pedestal: ali a luz só muda de lado a lado, senão a repetição aparece
        desce = sobe(np.arange(1200), 540, 680)[:, None, None]
        for v, onde in ((luz, tijolo), (reflexo, vidro > 0)):
            peso = onde[680:1108].astype('f4')[..., None]
            faixa = (v[680:1108] * peso).sum(0) / (peso.sum(0) + 1e-3)
            cheia = peso.sum(0)[:, 0] > 20
            faixa = np.stack([np.interp(np.arange(len(cheia)), np.where(cheia)[0], faixa[cheia, k]) for k in range(3)], 1)
            v[:] = v * (1 - desce) + faixa[None] * desce
        g = cv2.GaussianBlur(vidro, (0, 0), .7)[..., None]
        novo = c * (luz * np.array(HORAS[nome][2], 'f4') * (1 - g) + reflexo * g)
        *neblina, tanta = VEU.get(nome, (0, 0, 0, 0))
        novo = novo * (1 - tanta) + np.array(neblina, 'f4') / 255 * tanta
        novo = np.where(novo > .8, .8 + .2 * np.tanh((novo - .8) / .2), novo)                 # o claro dobra antes de estourar
        saida[:, ::espelho][:, :FUSTE + 12] = c * (1 - m[..., None]) + novo * m[..., None]
    return saida


def manso(cena):
    """As colunas no sol manso, que nasce baixo, atrás do King."""
    m = colunas()
    dentro = cv2.distanceTransform((m > .5).astype('u1'), cv2.DIST_L2, 5)
    x = np.arange(cena.shape[1], dtype='f4')
    perto = np.where(x < 576, x / FUSTE, (1151 - x) / FUSTE).clip(0, 1)[None]                     # só a quina que olha para o meio da tela
    quina = np.exp(-(dentro - 1).clip(0) / 2.6) * sobe(perto, .55, .85) + .22 * perto ** 3
    novo = cena * np.array(MANSO, 'f4') * (1 + quina[..., None] * np.array([.62, .46, .10], 'f4'))
    return cena * (1 - m[..., None]) + novo.clip(0, 1) * m[..., None]


def repete(cena):
    """O fim da pintura da coluna passa a ser igual ao começo da faixa, como dali para baixo."""
    m = colunas()[1108:, :, None]
    cena[1108:] = cena[1108:] * (1 - m) + cena[1108 - FAIXA:1200 - FAIXA] * m
    return cena


def sem_sobra(p, ate=330):
    """No alto das colunas, uns pontos da coluna pintada nesta hora sobram em volta do recorte: ali volta a ser céu."""
    m = colunas()[:ate + 60]
    perto = cv2.dilate((m > .02).astype('u1'), np.ones((27, 27))).astype('f4')
    q, livre = p[:ate + 60], 1 - perto
    borra = lambda v: cv2.GaussianBlur(v, (0, 0), 16)
    ceu = borra(q * livre[..., None]) / (borra(livre)[..., None] + 1e-5)
    peso = cv2.GaussianBlur(cv2.erode(perto, np.ones((5, 5))), (0, 0), 1.5) * (1 - sobe(np.arange(ate + 60), ate - 30, ate))[:, None]
    p = p.copy()
    p[:ate + 60] = q * (1 - peso[..., None]) + ceu * peso[..., None]
    return p


def vidros(cena):
    """As janelas da coluna: caixa de cada uma na pintura, achadas pelo azul do vidro."""
    z = (cena[:, :FUSTE] * 255).astype('u1')
    hsv = cv2.cvtColor(z, cv2.COLOR_RGB2HSV)
    azul = ((hsv[..., 0] > 95) & (hsv[..., 0] < 125) & (hsv[..., 1] > 110)).astype('u1')
    azul[:360] = 0
    azul = cv2.morphologyEx(azul, cv2.MORPH_OPEN, np.ones((7, 7)))
    juntos, n = nd.label(azul)
    return [(s[1].start, s[0].start, s[1].stop, s[0].stop) for s in nd.find_objects(juntos) if s[0].stop - s[0].start > 9 and s[1].stop - s[1].start > 12]


def janela(h, w, tipo):
    """Uma janela com gente em casa: a lâmpada em cima, a sombra do caixilho e, em algumas, a cortina descida. O dourado é o das janelas do Empire State."""
    v, u = np.mgrid[:h, :w].astype('f4')
    v, u = (v + .5) / h, (u + .5) / w
    luz = 1.02 - .50 * v ** 1.2 - .75 * (u - .5) ** 2
    if tipo == 1:                                                              # cortina até o meio
        luz = np.where(v < .46, luz * .74, luz + .10)
    if tipo == 2:                                                              # só um abajur
        luz = .62 * luz + .22 * np.exp(-((u - .62) ** 2 + (v - .62) ** 2) / .05)
    beira = np.minimum(np.minimum(u * w, (1 - u) * w) / 2.6, np.minimum(v * h / 4., (1 - v) * h / 2.)).clip(0, 1)
    luz = (luz * (.50 + .50 * beira)).clip(0, 1.05)
    return np.dstack([np.interp(luz, (0, .3, .6, .85, 1.05), k) for k in ((.10, .52, .95, 1., 1.), (.06, .24, .60, .82, .93), (.10, .12, .20, .42, .66))]).astype('f4')


def moradores(sol):
    """Quem está em casa em cada coluna: as janelas que ficam acesas (pintadas em cada hora) e as que acendem e apagam (a folha). A da direita é contada no espelho."""
    casa = []
    for lado, espelho in enumerate((1, -1)):
        sorte = np.random.default_rng(SORTE[lado])
        todas = [c for c in vidros(sol[:, ::espelho]) if c[1] < 1108 and not c[1] < 829 < c[3]]           # a que o pedestal corta fica apagada
        ordem, tipos = sorte.permutation(len(todas)), sorte.choice(3, len(todas), p=(.5, .28, .22))
        n = len(todas)
        ficam = [(*todas[k], tipos[k]) for k in sorted(ordem[:round(n * .30)])]
        # dali para baixo a faixa se repete, e com ela as que ficam acesas; as que mudam, não
        resto = [(a, b + FAIXA * k, c, d + FAIXA * k, tipos[q]) for q in ordem[round(n * .30):] for a, b, c, d in [todas[q]] for k in range(3 if b > 680 else 1) if d + FAIXA * k < round(1262 * P) - 4]
        mudam = [resto[k] for k in sorted(sorte.permutation(len(resto))[:round(len(resto) * .30)])]
        casa.append((ficam, mudam))
        print('janelas da coluna:', n, 'ficam', len(ficam), 'mudam', len(mudam))
    return casa


def clarao(acesas, medida):
    """A luz que sai das janelas e bate no tijolo em volta, mais no peitoril do que em cima."""
    m = np.zeros(medida, 'f4')
    for a, b, c, d, tipo in acesas:
        m[b:d, a:c] = (1, .85, .6)[tipo]
    return cv2.GaussianBlur(m, (0, 0), 5) * .55 + np.roll(cv2.GaussianBlur(m, (0, 0), 3), 4, 0) * .35


def acende(cena, casa):
    """Pinta nas colunas as janelas que ficam acesas."""
    for espelho, (ficam, _) in zip((1, -1), casa):
        c = cena[:, ::espelho][:, :FUSTE + 12]
        m = colunas()[:, ::espelho][:, :FUSTE + 12]
        brilho = (clarao(ficam, c.shape[:2]) * m)[..., None]
        c[:] = 1 - (1 - c) * (1 - brilho * np.array([.42, .22, .05], 'f4'))
        for a, b, c1, d, t in ficam:
            c[b:d, a:c1] = janela(d - b, c1 - a, t)
    return cena


def folha_das_janelas(casa):
    """As janelas que acendem e apagam: uma folha para cada coluna, a da direita no espelho."""
    y0, y1, folhas = 366, round(1262 * P), []
    for _, mudam in casa:
        f = np.zeros((y1, FUSTE, 4), 'f4')
        brilho = clarao(mudam, f.shape[:2]) * .42
        f[..., :3], f[..., 3] = np.array([1., .56, .18], 'f4') * brilho[..., None], brilho
        for a, b, c, d, t in mudam:
            f[b:d, a:c] = np.dstack([janela(d - b, c - a, t), np.ones((d - b, c - a), 'f4')])
        folhas.append(f[y0:].clip(0, 1))
    return folha_de(folhas, (FUSTE, y1 - y0)), [0, round(y0 / P, 2), round(FUSTE / P, 2), round((y1 - y0) / P, 2), round(W - FUSTE / P, 2)]


def pes(cenas):
    """O pé das colunas, do degrau ao fim do pedestal, na luz de cada hora: a da esquerda e a da direita, hora por hora, lado a lado. O sol manso vem primeiro."""
    x, y0, y1, quina = round(PE[2] * KX), ATE, round((PE[1] + PE[3]) * KY), round(1255 * KY) - ATE
    folhas = []
    for nome, cena in cenas.items():
        fim = chao(cena, nome)[y0:y1]
        f = np.dstack([fim, np.ones(fim.shape[:2], 'f4')])
        fora = round((FUSTE / P + 1) * KX)
        f[:quina, fora:TELA[0] - fora] = 0
        folhas += [f[:, :x], f[:, -x:]]
    return Image.fromarray(olho(np.hstack(folhas)))


def holofotes(p, dia, quanto):
    """À noite o pedestal é aceso junto com a estátua, de baixo para cima; na pintura ele tinha ficado no escuro. A pedra é a do sol forte."""
    m = Image.new('L', (1152 * 4, 1200 * 4))
    ImageDraw.Draw(m).polygon([(x * 4, y * 4) for x, y in PEDESTAL], fill=255)
    m = np.asarray(m.resize((1152, 1200), Image.LANCZOS), 'f4') / 255
    x, y = np.arange(1152, dtype='f4'), np.arange(1200, dtype='f4')
    forca = np.interp(y, *HOLOFOTE)[:, None] * (1 - .35 * (np.abs(x - 888) / 170).clip(0, 1) ** 2)[None]
    luz = dia * np.array([1., .93, .78], 'f4') * (cv2.GaussianBlur(forca.astype('f4'), (0, 0), 1.5) * m * quanto)[..., None]
    p = 1 - (1 - p) * (1 - luz.clip(0, .95))
    # e o reflexo dele no rio, curto e quebrado pela onda da própria pintura
    agua = luz[692:592:-1] * np.linspace(.55, 0, 100, dtype='f4')[:, None, None] ** 1.2
    onda = (p[693:793].mean(2) / (cv2.GaussianBlur(p[693:793].mean(2), (0, 0), 9) + .01)).clip(.5, 1.6)[..., None]
    p[693:793] = 1 - (1 - p[693:793]) * (1 - (cv2.GaussianBlur(agua, (0, 0), 5) * onda).clip(0, .8))
    return p


def limpa(p):
    """Na chuva o gerador deixou estrelas e pingos parados no céu fechado. Quem chove é o jogo."""
    corte = np.asarray(Image.open(AQUI / 'frente.png').convert('L'), 'f4') / 255
    longe = np.zeros(p.shape[:2], 'f4')
    longe[:len(corte)] = 1 - cv2.dilate(np.maximum(corte, colunas()[:len(corte)]), np.ones((23, 23)))
    lisa = np.dstack([cv2.medianBlur((p[..., k] * 255).astype('u1'), 13) for k in range(3)]).astype('f4') / 255
    risco = cv2.dilate(sobe((p - lisa).max(2), .012, .035), np.ones((3, 3)))
    peso = (cv2.GaussianBlur(risco, (0, 0), 1) * longe.clip(0, 1) * (1 - sobe(np.arange(len(p)), 500, 540))[:, None])[..., None]
    p = p * (1 - peso) + lisa * peso
    # e uma nuvem ainda rosada do pôr do sol
    rosa = (sobe(p[..., 0] - p[..., 2] * .86, 0, .10) * longe.clip(0, 1) * (1 - sobe(np.arange(len(p)), 360, 430))[:, None])[..., None]
    return p * (1 - rosa) + p.mean(2, keepdims=True) * np.array([.80, .96, 1.24], 'f4') * rosa


def viva(cena):
    """As colunas ganham luz e cor: na pintura elas saíram pardas, e as do jogo sempre foram de terracota viva."""
    m = colunas()[..., None]
    cinza = cena.mean(2, keepdims=True)
    cor = np.clip(cinza + (cena - cinza) * 1.32, 0, 1) ** .86 * np.array([1.10, 1.0, .98], 'f4')
    return cena * (1 - m) + cor.clip(0, 1) * m


def azul(p):
    """O céu e a água da noite num azul fundo, sem chegar ao preto; o que já é claro fica como está."""
    escuro = (1 - sobe(p.max(2, keepdims=True), .10, .55)) ** 1.5
    y = np.linspace(0, 1, p.shape[0], dtype='f4')[:, None, None]
    return 1 - (1 - p) * (1 - escuro * np.array([.050, .062, .185], 'f4') * (1.1 - .35 * y))


def verde(p):
    """Solta o barco do fundo verde: quanto se vê de cada ponto e a cor sem o reflexo do verde."""
    sobra = p[..., 1] - np.maximum(p[..., 0], p[..., 2])
    alfa = 1 - sobe(cv2.GaussianBlur(sobra, (0, 0), .6), .10, .55)
    juntos, quantos = nd.label(alfa > .5)
    maior = 1 + np.argmax(nd.sum(alfa > .5, juntos, range(1, quantos + 1)))
    alfa = alfa * nd.binary_dilation(juntos == maior, iterations=3)
    cor = p.copy()
    cor[..., 1] = np.minimum(cor[..., 1], np.maximum(cor[..., 0], cor[..., 2]) * 1.02)
    return cor, alfa


def barco(saida, nome, fonte, agua, largo, estica, y, trecho):
    """O barco de dia e o mesmo aceso, com `largo` pontos do quadro. Devolve o que `navega` (vida.mjs) lê: largura, altura, linha da água (o fim do casco à vista), escala, altura no rio e trecho."""
    dia, alfa = verde(abre(fonte + '.webp'))
    ys, xs = np.where(alfa > .5)
    x0, x1, y0, y1 = xs.min() - 3, xs.max() + 4, ys.min() - 3, agua
    alto = round(float(largo * estica * (y1 - y0) / (x1 - x0)), 2)
    medida = (round(largo * 2), round(alto * 2))
    for p, final in ((dia, ''), (verde(no_barco(abre(fonte + '-noite.webp'), dia))[0], '-lit')):
        folha = np.dstack([p * alfa[..., None], alfa])[y0:y1, x0:x1]
        folha = cv2.resize(folha, medida, interpolation=cv2.INTER_AREA)
        folha[..., :3] = np.clip(folha[..., :3] / np.maximum(folha[..., 3:], 1e-4), 0, 1)
        folha[..., :3] = np.clip(folha[..., :3] + (folha[..., :3] - cv2.GaussianBlur(folha[..., :3], (0, 0), .8)) * .3, 0, 1)
        grava(saida / f'roda-{nome}{final}.webp', Image.fromarray(olho(folha)), 14_000, (88, 84, 80), alpha_quality=92)
    return [largo, alto, alto, 1, y, trecho]


def no_barco(p, dia):
    """O barco aceso volta para cima do barco de dia."""
    for _ in range(2):
        (dx, dy), _c = cv2.phaseCorrelate(bordas(dia), bordas(p), np.outer(np.hanning(p.shape[0]), np.hanning(p.shape[1])).astype('f4'))
        p = cv2.warpAffine(p, np.float32([[1, 0, dx], [0, 1, dy]]), p.shape[1::-1], flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)
    return p


def janelas(noite):
    """Separa das janelas acesas da noite as que vão acender e apagar. Devolve quem apaga essas janelas numa pintura e três folhas lado a lado, cada uma com a sua turma acesa."""
    x0, y0, x1, y1 = (round(v * P) for v in PREDIOS)
    z = noite[y0:y1, x0:x1]
    ouro = z[..., 0] - z[..., 2] * .75
    luz = ouro - cv2.morphologyEx(cv2.GaussianBlur(ouro, (0, 0), .5), cv2.MORPH_OPEN, np.ones((9, 9)))
    y, x = np.mgrid[y0:y1, x0:x1]
    corpo = ((y > 396) & (x < 296)) | ((y > 545) & (x >= 296))                 # as coroas têm a luz delas
    acesa = sobe(luz, .10, .30) * corpo
    juntos, n = nd.label(acesa > .35)
    tam = nd.sum(acesa > .35, juntos, range(n + 1))
    sorte = np.random.default_rng(28)
    turma = np.where((tam >= 3) & (tam < 160), sorte.choice(4, n + 1, p=(.46, .18, .18, .18)), 0)
    turma[0] = 0
    print('janelas', n, np.bincount(turma))
    dono = turma[nd.grey_dilation(juntos, size=(3, 3))]
    folhas, todas = [], np.zeros(z.shape[:2] + (1,), 'f4')
    for k in (1, 2, 3):
        m = cv2.GaussianBlur((dono == k).astype('f4'), (0, 0), .6)[..., None]
        todas = np.maximum(todas, m)
        halo = cv2.GaussianBlur(m[..., 0], (0, 0), 3.2)[..., None] * .30
        cor = np.clip(z * 1.12 + .03, 0, 1) * m + np.array([1., .72, .34], 'f4') * halo * (1 - m)
        folhas.append(np.dstack([cor, m + halo * (1 - m)]))

    def apaga(p):
        p, q = p.copy(), p[y0:y1, x0:x1]
        parede = np.dstack([cv2.medianBlur((q[..., c] * 255).astype('u1'), 11) for c in range(3)]).astype('f4') / 255
        p[y0:y1, x0:x1] = q * (1 - todas) + (parede * .9 + q * .1) * todas
        return p
    return apaga, folha_de(folhas, (x1 - x0, y1 - y0)), [round(v / P, 2) for v in (x0, y0, x1 - x0, y1 - y0)]


def folha_de(folhas, medida):
    """Folhas do mesmo tamanho lado a lado, com a cor separada da transparência."""
    menor = (round(medida[0] / P * KX), round(medida[1] / P * KY))
    f = np.hstack([cv2.resize(v.astype('f4'), menor, interpolation=cv2.INTER_AREA) for v in folhas])
    f[..., :3] = np.clip(f[..., :3] / np.maximum(f[..., 3:], 1e-4), 0, 1)
    return Image.fromarray(olho(f))


def coroa(noite):
    """A luz da coroa do Empire State, que muda de cor devagar, como no prédio de verdade: a claridade é a da própria pintura."""
    x0, y0, x1, y1 = COROA
    z = noite[y0:y1, x0:x1]
    y, x = np.mgrid[y0:y1, x0:x1].astype('f4')
    lum = cv2.GaussianBlur(z.max(2), (0, 0), .5)
    ceu = np.median(z[:, :6].max(2), 1)[:, None]
    forma = sobe(lum - ceu, .06, .30) * sobe(-y, -393, -389)
    folhas = []
    for cor in LUZ_DA_COROA:
        a = forma * (.25 + .75 * lum) * .80
        halo = cv2.GaussianBlur(a, (0, 0), 7) * .35
        tom = np.array(cor, 'f4') * (.50 + .50 * lum[..., None] ** 2) + .16 * lum[..., None] ** 6
        folhas.append(np.dstack([tom.clip(0, 1) * a[..., None] + np.array(cor, 'f4') * (halo * (1 - a))[..., None], a + halo * (1 - a)]))
    return folha_de(folhas, (x1 - x0, y1 - y0)), [round(v / P, 2) for v in (x0, y0, x1 - x0, y1 - y0)]


def main(saida):
    saida = Path(saida)
    pintada = abre('cena.webp')
    tijolo = viva(pintada)
    cena = repete(manso(tijolo))
    casa, cenas = moradores(pintada), {None: cena}
    fim = chao(cena)
    fim[:ATE] = no_jogo(cena, round(1200 / P * KY))[:ATE]
    grava(saida / 'roda-new-york.webp', Image.fromarray(olho(fim)), 200_000, (88, 86, 84, 82, 80, 76))
    # O que passa na frente das nuvens: uma folha só, da largura do quadro, e no jogo só entram os pedaços que elas atravessam. Uma para o sol manso, outra para o sol forte.
    folha = justa((0, 0, W, NUVENS))
    corte = np.asarray(Image.open(AQUI / 'frente.png').convert('L'), 'f4') / 255
    corte = np.maximum(corte, colunas()[:len(corte)])
    frente = cv2.resize(corte, (TELA[0], round(len(corte) / P * KY)), interpolation=cv2.INTER_AREA)
    capa = lambda p, nome: grava(saida / nome, recorta(p, frente, folha), 40_000, (88, 84, 80, 76), alpha_quality=90)
    capa(fim, 'roda-cover-new-york.webp')
    fora = {}
    luzes, fora['colunas'] = folha_das_janelas(casa)
    grava(saida / 'roda-pillar-lit.webp', luzes, 30_000, (86, 82, 78, 74), alpha_quality=88)
    for nome, (fonte, *_) in HORAS.items():
        print(nome)
        p = no_lugar(abre(fonte), noite if nome == 'storm' else pintada, AGUA[fonte])      # a chuva foi pintada em cima da noite e se parece mais com ela
        if nome == 'night':
            noite = p
            apaga, luzes, fora['janelas'] = janelas(p)
            grava(saida / 'roda-lights-new-york.webp', luzes, 60_000, (86, 82, 78, 74), alpha_quality=88)
            luzes, fora['coroa'] = coroa(p)
            grava(saida / 'roda-empire.webp', luzes, 20_000, (86, 82, 78), alpha_quality=88)
        if nome in ('night', 'storm'):                                          # a chuva é pintada em cima da noite: as janelas são as mesmas
            p = apaga(p)
        cenas[nome] = ilumina(tijolo, p, pintada, nome)
        cenas[nome] = repete(acende(cenas[nome], casa) if nome in ACESAS else cenas[nome])
        if nome == 'night':
            p = azul(p)
        if nome == 'storm':
            p = limpa(p)
        if nome in ('night', 'storm'):
            p = holofotes(p, forte, .92 if nome == 'night' else .80)
        if nome == 'noon':
            forte = p
        if nome == 'noon':                                                      # a água do sol forte saiu quase de piscina
            agua = sobe(np.arange(1200), 680, 694)[:, None, None]
            p = p * (1 - .30 * agua) + (p.mean(2, keepdims=True) * .55 + np.array([.10, .36, .46], 'f4') * .45) * .30 * agua
        p = hora(p, cenas[nome])
        grava(saida / f'roda-new-york-{nome}.webp', Image.fromarray(olho(p)), 100_000, (84, 82, 80, 76, 72, 68, 64))
        if nome == 'noon':
            capa(p, 'roda-cover-new-york-noon.webp')
    grava(saida / 'roda-pillar-hours.webp', pes(cenas), 70_000, (86, 84, 82, 78, 74), alpha_quality=80)
    fora = dict(nuvens=dict(json.loads((ARTE / 'cenas' / 'londres.mjs').read_text().split('LONDRES=')[1].rstrip(';\n'))['nuvens'], voo=VOO), frente=dict(folha=no_quadro(folha)[2:], pecas=FRENTE), **fora, tocha=TOCHA, barco=barco(saida, 'boat', *BARCO), balsa=barco(saida, 'ferry', *BALSA),
                degrau=round(ATE / KY, 2), pes=[*PE[1:], len(cenas) * 2], piso={n: '#%02x%02x%02x%02x' % (*h[1][:3], round(h[1][3] * 255)) for n, h in HORAS.items()})
    (saida / 'nova-york.mjs').write_text('// Gerado por arte/nova-york/gerada.py: o que se mexe em Nova York, em pontos do quadro (863 × 1823).\nexport const NOVA_YORK=' + json.dumps(fora) + ';\n')


if __name__ == '__main__':
    main(sys.argv[1])
