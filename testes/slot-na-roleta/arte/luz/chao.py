"""O piso só com três aros de luz, os pilares atrás deles e o chão do lugar continuando até lá (dono, 30/12: "Só deixa os 3 aros os pilares laterais por tras disso [...] imagino que o fundo precise continuar para ocupar o espaço que vai ficar livre").

python chao.py [lugar ...]      sem lugar, os quinze. Grava em ../cenas. Roda depois de aros.py: a pintura de entrada, já com a luz, é a do commit ANTES. Refez uma cena? python chao.py lugar=caminho.webp

Tudo vai dentro da própria pintura: nenhuma peça nova na tela. O que faz o chão parecer chão, e não parede, é continuar na perspectiva dele, sem esticar a pintura para baixo:
  praca  laje, areia ou reflexo deitado: cada ponto anda na linha que foge para o fundo da cena, e as fileiras vão se abrindo para quem olha
  agua   onda e duna têm altura, então não podem esticar: a água de perto é a mesma, mais perto, e a cor continua a de lá
  liso   terra, neve e solo da Lua: a cor continua, com o relevo baixo de cada um
  patio  a Muralha não tinha chão nenhum: entrou um pátio de pedra no pé dela
O pilar passa por trás do terceiro aro e o pé não aparece: ele ganha mais voltas do próprio desenho, sem esticar nada.
Londres, Nova York e Egito têm uma folha a mais por hora, com o chão e os pés dos pilares na luz daquela hora.
"""
import io
import json
import re
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

import aros
from aros import CENAS, H, RAIZ, W, lin, rgb, sobe, srgb

ANTES = 'dd2879e3'
ARO, MEIA = aros.AROS[2][:2]                                                 # o terceiro aro
TOPO, FIM = 893, 1417                                                        # a folha do chão de cada hora: de que altura até que altura do quadro
LARGA = 863                                                                  # e a largura dela, em pontos: a do quadro, para pesar pouco na memória do celular
LUZ_DO_ARO = 1350                                                            # de que altura começa a folha dos aros que acende com a cidade
HORAS = {'london': ('noon', 'dusk', 'night', 'storm', 'dawn'), 'new-york': ('noon', 'dusk', 'night', 'storm', 'dawn'), 'egypt': ('noon', 'dusk', 'night', 'dawn')}
# Chão: (jeito, de que altura ele começa a mudar, até onde a pintura de antes tem chão, altura do ponto de fuga).
CHAO = {'london': ('praca', 640, 889, 412), 'paris': ('praca', 612, 889, 386), 'fuji': ('praca', 560, 889, 400), 'rio': ('praca', 660, 889, 322), 'space': ('praca', 600, 889, 366), 'dubai': ('praca', 640, 889, 420),
        'moon': ('liso', 850, 889, 300), 'sydney': ('liso', 760, 889, 420), 'moscow': ('liso', 760, 889, 420), 'new-york': ('agua', 800, 889, 430), 'taj-mahal': ('agua', 800, 889, 540),
        'mediterranean': ('agua', 770, 889, 430), 'egypt': ('agua', 800, 889, 430), 'circus': ('agua', 900, 938, 560), 'great-wall': ('patio', 889, 889, 470)}
# Pilar: (largura até ali, [[altura, nova largura]...], onde ele acaba na pintura de antes). Medido na pintura; a direita é a esquerda espelhada.
PILAR = {'london': (55, [[1001, 58], [1029, 56], [1255, 61], [1263, 70], [1278, 69], [1306, 70]], 1322), 'new-york': (56, [[1262, 70], [1269, 67]], 1322),
         'egypt': (53, [[791, 59], [809, 70], [866, 65], [899, 53], [1024, 59], [1040, 66], [1077, 53], [1209, 60], [1222, 72], [1251, 68], [1267, 74], [1292, 77]], 1325),
         'circus': (43, [[1228, 50], [1261, 48], [1312, 52]], 1335), 'paris': (50, [[715, 59], [736, 50], [829, 49], [869, 50], [911, 59], [932, 50], [1108, 59], [1129, 50], [1262, 61], [1286, 65]], 1322),
         'fuji': (52, [[940, 54], [967, 52], [1195, 58], [1282, 66], [1300, 76]], 1322), 'great-wall': (50, [[1172, 61], [1190, 58], [1290, 66]], 1322), 'taj-mahal': (51, [[1206, 57], [1223, 54], [1232, 62], [1244, 69], [1276, 75]], 1322),
         'moscow': (51, [[822, 62], [844, 51], [1026, 62], [1050, 51], [1246, 65], [1290, 68]], 1322), 'rio': (58, [[1252, 70], [1264, 66]], 1322), 'mediterranean': (50, [[1220, 56], [1240, 60], [1267, 78]], 1322),
         'dubai': (62, [[1252, 74], [1263, 70]], 1322), 'sydney': (47, [[1258, 53], [1272, 60]], 1322), 'moon': (55, [[1112, 70], [1180, 79], [1262, 68], [1296, 76]], 1322), 'space': (53, [[798, 59], [832, 53], [987, 59], [1020, 53], [1185, 64], [1201, 61], [1301, 67]], 1322)}
# Onde acaba o que se aproveita do pilar pintado e o tamanho de uma volta do desenho dele: dali para baixo ele se repete, sem esticar nada, e passa por trás do piso sem mostrar o pé (dono, 30/12: "o pé dos pilares laterais inclusive pode estar escondido").
VOLTA = {'london': (1244, 230), 'paris': (1258, 196), 'fuji': (1192, 310), 'rio': (1249, 316), 'space': (1181, 188), 'dubai': (1249, 156), 'moon': (1108, 260), 'sydney': (1243, 265), 'moscow': (1242, 204.5), 'new-york': (1259, 321),
         'taj-mahal': (1138, 200), 'mediterranean': (1216, 310), 'egypt': (1206, 187), 'great-wall': (1169, 108), 'circus': (1224, 53)}


def antes(lugar, y):
    """De que altura da pintura de antes sai cada altura do pilar novo."""
    corte, volta = VOLTA[lugar]
    return np.where(y <= corte, y, corte - volta + (y - corte) % volta)


CHAO_ACABA = {'circus': 944, 'rio': 994}                                    # onde ficava o degrau dourado, quando não era em 896


def quadro(w, h):
    k = w / W
    y, x = np.mgrid[:h, :w].astype('f4')
    return k, (x + .5) / k, (y + .5) / k


def pega(img, k, x, y):
    return cv2.remap(img, (x * k - .5).astype('f4'), (y * k - .5).astype('f4'), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)


def borra(img, k, sx, sy):
    return cv2.GaussianBlur(img.astype('f4'), (0, 0), sigmaX=sx * k, sigmaY=sy * k, borderType=cv2.BORDER_REPLICATE)


def largura(lugar, y):
    larga, degraus, _ = PILAR[lugar]
    vai = np.full_like(y, larga)
    for a, b in degraus:
        vai = np.where(y >= a, b, vai)
    return vai


def recorta(img, lugar, k, x, y, ini):
    """O contorno de verdade do pilar (guirlanda, beiral, base): a tabela diz por onde ele passa e a cor diz onde ele acaba, para não vir junto um pedaço do piso de antes."""
    h, w = img.shape[:2]
    borda = np.minimum(x, W - x)
    larga = largura(lugar, y)
    a = np.clip((larga - borda) * k + .5, 0, 1)
    G, tudo = 2, round(130 * k)
    for topo, fim in ((ini - 30, CHAO_ACABA.get(lugar, 896) - 4), (CHAO_ACABA.get(lugar, 896) + 8, PILAR[lugar][2] - 1)):
        t0, t1 = round(topo * k), round(fim * k)
        if t1 - t0 < 40:
            continue
        for lado in (0, 1):
            corte = np.s_[t0:t1, :tudo] if not lado else np.s_[t0:t1, w - tudo:]
            pedaco = cv2.resize((img[corte] * 255).astype('u1'), None, fx=G, fy=G, interpolation=cv2.INTER_CUBIC)
            b, l = (cv2.resize(q[corte], (tudo * G, (t1 - t0) * G), interpolation=cv2.INTER_NEAREST) for q in (borda, larga))
            m = np.full(b.shape, cv2.GC_PR_BGD, 'u1')
            m[b < l] = cv2.GC_PR_FGD
            m[b < l - 9] = cv2.GC_FGD
            m[b < PILAR[lugar][0] - 4] = cv2.GC_FGD
            m[b > l + 5] = cv2.GC_BGD
            if lugar == 'paris':
                ys = cv2.resize(y[corte], m.shape[::-1], interpolation=cv2.INTER_LINEAR)
                p = np.abs(b - 79) - poste(ys)
                m[(p < 3) & (b > l)] = cv2.GC_PR_BGD
                m[(p < 0) & (b > l)] = cv2.GC_PR_FGD
                m[(p < -2) & (b > l)] = cv2.GC_FGD
            cv2.setRNGSeed(1)
            cv2.grabCut(pedaco, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
            f = np.isin(m, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype('u1')
            f = cv2.morphologyEx(cv2.morphologyEx(f, cv2.MORPH_OPEN, np.ones((3, 3), 'u1')), cv2.MORPH_CLOSE, np.ones((5, 5), 'u1'))
            f = cv2.GaussianBlur(cv2.erode(f, np.ones((3, 3), 'u1')).astype('f4'), (0, 0), 1.1)
            a[corte] = cv2.resize(f, (tudo, t1 - t0), interpolation=cv2.INTER_AREA)
    fio = CHAO_ACABA.get(lugar, 896)                                         # e nos outros o pilar ali tem a largura da tabela, para não vir uma lasca do degrau
    a = np.minimum(a, np.where((np.abs(y - fio) < 12) & (lugar != 'paris'), np.clip((np.minimum(larga, PILAR[lugar][0]) - borda) * k + .5, 0, 1), 1))
    if lugar == 'paris':                                                     # no degrau dourado a cor engana: ali o poste sai da medida dele
        a = np.maximum(a, np.clip((poste(y) - np.abs(borda - 79)) * k + .2, 0, 1) * (np.abs(y - 899) < 11))
    return a


def poste(y):
    """Os postes de Paris, em pé na frente do pilar: meio em 79, um ferro fino com bolas douradas e o pé largo."""
    meia = np.interp(y, [0, 925, 1100, 1180, 1195, 1287, 1300, 1330], [3.6, 3.8, 6, 8, 11.5, 12, 16.5, 16.5])
    for bola in (744, 911):
        meia = np.maximum(meia, np.sqrt((8.2 ** 2 - (y - bola) ** 2).clip(0)))
    return meia


def praca(img, k, x, y, de, ate, fuga):
    """O chão deitado: a altura de cada fileira cresce como em perspectiva, sem salto onde a pintura de antes acabava, e a largura acompanha a linha de fuga."""
    fim = 1424.
    t = ((y - de) / (fim - de)).clip(0, 1)
    p = (fim - de) / (ate - de)                                              # t*p perto do começo (igual à pintura), chegando em 1 cada vez mais devagar
    antes = de + (ate - de) * (1 - (1 - t) ** p) if p < 1 else de + (ate - de) * (p * t / (1 + (p - 1) * t))
    antes = np.where(y > de, antes, y)
    return pega(img, k, W / 2 + (x - W / 2) * np.where(y > de, (antes - fuga) / (y - fuga).clip(1), 1), antes)


def agua(img, k, x, y, de, ate, fuga, iguala=False, limite=W):
    """Onda, areia e pedra solta: a mesma textura mais perto, do mesmo formato, com a cor de onde a pintura acabava."""
    z = (1424 - fuga) / (ate - fuga)
    lado = np.where(x > W / 2, max(z, W / 2 / (limite - W / 2)), z)           # limite: dali para a direita a pintura tem um reflexo que não pode crescer junto
    perto = pega(img, k, W / 2 + (x - W / 2) / lado, np.where(y > de, fuga + (y - fuga) / z, y))
    if iguala:                                                               # sem isto a cor dava um salto na emenda
        parada = borra(img, k, 40, 18)
        fim = round((ate - 62) * k)
        parada[fim:] = parada[fim]
        perto = (perto + parada - borra(perto, k, 40, 30)).clip(0, 1)
    m = sobe(y, de, ate)[..., None]
    return img * (1 - m) + perto * m


def liso(img, k, x, y, de, ate, fuga, lugar):
    """Terra, neve ou solo da Lua: a cor de onde a pintura acabava, com ondulações baixas que se abrem para quem olha."""
    fim = round((ate - 62) * k)
    parada = borra(img, k, 60, 10)
    parada[fim:] = parada[fim]
    if lugar == 'moon':
        parada[fim:] = borra(img[round(600 * k):fim], k, 200, 60)[-1:].mean(1, keepdims=True)
    forca, luz, sombra = {'sydney': (.95, '#f79a4c', '#a93c14'), 'moscow': (.8, '#ffffff', '#a9aee6'), 'moon': (.55, '#f0ecff', '#6f67b0')}[lugar]
    d = (y - fuga) / (1424 - fuga)
    onda = np.sin(x / W * 5.1 / d.clip(.2) * .6 + 1.3) * 13 * d + np.sin(x / W * 11 + 4) * 7 * d
    v = np.log((y + onda - fuga).clip(20)) * 9.5
    fila = v - np.floor(v)
    acaso = np.random.default_rng(12).random(200)[np.floor(v).astype(int) % 200]
    corre = .5 + .5 * np.sin(x / W * (3 + 5 * acaso) + acaso * 40)                 # cada ondulação aparece num trecho e some no resto
    claro, escuro = np.exp(-(fila / .16) ** 1.2) * corre, np.exp(-((1 - fila) / .30) ** 1.2) * corre
    chao = parada + (rgb(luz) - parada) * (claro * .30 * forca)[..., None]
    chao = chao + (rgb(sombra) - chao) * (escuro * .22 * forca)[..., None]
    if lugar == 'moon':                                                      # crateras da própria pintura, do tamanho das que estão perto dela
        for (cx, cy, rx, ry), (px, py), z, vira in (((519, 701, 150, 58), (655, 1150), 1.3, 1), ((330, 641, 118, 40), (250, 1268), 1.7, -1), ((249, 785, 165, 62), (255, 1030), 1.1, -1), ((330, 641, 118, 40), (590, 1352), 1.3, 1)):
            u, w = (x - px) / z * vira, (y - py) / z
            alfa = 1 - sobe(np.hypot(u / rx, w / ry), .72, 1)
            chao = chao * (1 - alfa[..., None]) + pega(img, k, cx + u, cy + w) * alfa[..., None]
    m = sobe(y, de, ate)[..., None]
    return img * (1 - m) + chao * m


def patio(img, k, x, y, de, fuga, tons=('#cfa468', '#e8c48a'), junta='#8f6230'):
    """O pátio de pedra no pé da Muralha: lajes em fiadas desencontradas, com a sombra do muro em cima delas."""
    d = 1 / (y - fuga).clip(20)
    v, u = d * 6400, (x - W / 2) * d * 3.1
    fila = np.floor(v)
    dentro = v - fila
    s = u + .5 * (fila % 2)
    px, py = np.abs(np.gradient(u, axis=1)) + 1e-9, np.abs(np.gradient(v, axis=0)) + 1e-9
    linha = np.minimum(np.minimum(dentro, 1 - dentro) / py, np.abs(s - np.round(s)) / px) / k
    sorte = np.random.default_rng(4).random((97, 89))
    tom = sorte[fila.astype(int) % 97, np.floor(s + .5).astype(int) % 89]
    grao = cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, y.shape).astype('f4'), (0, 0), sigmaX=2.6 * k, sigmaY=1.5 * k)
    q = np.clip((y - de) / 420, 0, 1)[..., None]
    pedra = (rgb(tons[0]) * (1 - q) + rgb(tons[1]) * q) * (.9 + .17 * tom + .014 * grao / grao.std())[..., None]
    a = (np.clip(1.7 - linha, 0, 1) * .62)[..., None]
    pedra = pedra * (1 - a) + rgb(junta) * a
    pedra = pedra * (1 - .5 * np.exp(-((y - de).clip(0) / 26) ** .8)[..., None] * np.array([.7, .85, 1]))
    m = np.clip((y - de) * k + .5, 0, 1)[..., None]
    return img * (1 - m) + pedra * m


def beira(x):
    """A altura da beira de lá do terceiro aro, em cada ponto da largura: dali para a frente é piso."""
    q = ((x - W / 2) / W) ** 2 + 2.87 ** 2
    b, c = 1.2425 * 2.87 ** 2, (1.2425 * 2.87) ** 2 - (ARO + MEIA + .0017) ** 2
    return 760 + 1000 * q / (b + np.sqrt(b * b - q * c))


def cena(img, lugar, pilar=None, alfa=None):
    """img de 0 a 1, com o quadro inteiro. Devolve o que fica atrás do terceiro aro. pilar e alfa: os pilares daquela hora, quando não são os da pintura."""
    h, w = img.shape[:2]
    k, x, y = quadro(w, h)
    jeito, de, ate, fuga = CHAO[lugar]
    ini = min(de, 896)     # daqui para baixo o pilar é redesenhado
    limpa = img
    if lugar != 'circus':                                                    # o pilar, o que avança dele e o poste saem da pintura que vira chão
        limpa = img.copy()
        a = round((98 if lugar == 'paris' else max(b for q, b in [(0, PILAR[lugar][0])] + PILAR[lugar][1] if q < 896) + 3) * k)
        faixa = slice(round(ini * k), round(896 * k))
        limpa[faixa, :a] = borra(img[:, a:a + 4].mean(1, keepdims=True), k, .1, 2)[faixa]
        limpa[faixa, w - a:] = borra(img[:, w - a - 4:w - a].mean(1, keepdims=True), k, .1, 2)[faixa]
    fundo = patio(limpa, k, x, y, de, fuga) if jeito == 'patio' else liso(limpa, k, x, y, de, ate, fuga, lugar) if jeito == 'liso' else praca(limpa, k, x, y, de, ate, fuga) if jeito == 'praca' else agua(limpa, k, x, y, de, ate, fuga, lugar in ('taj-mahal', 'mediterranean', 'new-york'), 570 if lugar == 'new-york' else W)
    if lugar == 'circus':                                                    # os canteiros acabam na guia deles, inteiros
        m = np.clip((y - 942) * k + .5, 0, 1)[..., None]
        lado = sobe(np.abs(x - W / 2), 235, 262)[..., None]
        fundo = fundo * (1 - lado) + (img * (1 - m) + fundo * m) * lado
    onde = antes(lugar, y[:, 0])[:, None] * np.ones((1, w))
    if lugar == 'paris':                                                     # o poste é liso: ele cresce até sumir atrás do piso, com o pé escondido também
        onde = np.where(np.abs(np.minimum(x, W - x) - 79) < 17, np.where(y > 925, 925 + (y - 925) * (1178 - 925) / (1420 - 925), y), onde)
    desce = pega(img if pilar is None else pilar, k, x, onde)
    a = pega(recorta(img, lugar, k, x, y, ini) if alfa is None else alfa, k, x, onde)
    a = a * np.clip(y - ini + .5, 0, 1)
    tudo = fundo * (1 - a[..., None]) + desce * a[..., None]
    # a luz do terceiro aro no chão e nos pés que estão atrás dele
    v = 1000 / (y - 760).clip(20)
    d = (np.hypot((x - W / 2) / W * v, (v - 1.2425) * 2.87) - ARO - MEIA).clip(0)
    luz, g = lin(rgb(aros.LUZ)), ((.55 / (1 + (d / .03) ** 2) + .22 * np.exp(-d / .12)) * (y > 1150))[..., None]
    return srgb((lin(tudo) * (1 + 1.1 * g) + .3 * luz * g ** 1.5).clip(0, 1))


def le(nome, de=None):
    dado = de if de else io.BytesIO(subprocess.run(['git', '-C', str(RAIZ), 'show', f'{ANTES}:testes/slot-na-roleta/arte/cenas/{nome}.webp'], capture_output=True, check=True).stdout)
    return np.asarray(Image.open(dado)).astype('f4') / 255


def guarda(img, nome, q, teto, **mais):
    folha = CENAS / f'{nome}.webp'
    for q in range(q, 60, -3):
        Image.fromarray((img * 255 + .5).clip(0, 255).astype('u1'), 'RGBA' if img.shape[2] == 4 else 'RGB').save(folha, quality=q, method=6, **mais)
        if folha.stat().st_size <= teto:
            break
    print(f'{nome}: {img.shape[1]} x {img.shape[0]}, {folha.stat().st_size / 1024:.0f} KB (qualidade {q})', flush=True)


def pes(lugar, k, h, w, vez):
    """Nova York e Egito já tinham os pés dos pilares pintados em cada hora, com recorte."""
    nome, (y0, larga, alta, quantos, troca) = {'new-york': ('roda-pillar-hours', PES['new-york']), 'egypt': ('roda-column-hours', PES['egypt'])}[lugar]
    folha = le(nome)
    passo = folha.shape[1] / quantos
    cor, alfa = np.zeros((h, w, 3), 'f4'), np.zeros((h, w), 'f4')
    a, b, lw = round(y0 * k), round((y0 + alta) * k), round(larga * k)
    for lado in (0, 1):
        i = vez * 2 + (1 - lado if troca else lado)
        peca = cv2.resize(folha[:, round(i * passo):round((i + 1) * passo)], (lw, b - a), interpolation=cv2.INTER_AREA)
        fatia = slice(0, lw) if not lado else slice(w - lw, w)
        cor[a:b, fatia], alfa[a:b, fatia] = peca[..., :3], peca[..., 3]
    return cor, alfa


def prende(lugar):
    """O que acende nos pilares se repete com eles: as janelas de Paris e de Moscou e as de Nova York. Nada acende abaixo do terceiro aro."""
    arquivo = lambda f: subprocess.run(['git', '-C', str(RAIZ), 'show', f'{ANTES}:testes/slot-na-roleta/arte/cenas/{f}'], capture_output=True, text=True, check=True).stdout
    fim = float(beira(np.float64(50))) - 2
    if lugar == 'new-york':
        folha, (_, y0, _, alta, _) = le('roda-pillar-lit'), json.loads(re.search(r'"colunas": (\[[^]]*\])', arquivo('nova-york.mjs'))[1])
        nova, por = fim - y0, folha.shape[0] / alta
        ys = antes(lugar, y0 + (np.arange(round(nova * por)) + .5) / por)
        x, y = np.meshgrid(np.arange(folha.shape[1], dtype='f4'), ((ys - y0) * por - .5).astype('f4'))
        guarda(cv2.remap(folha, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 'roda-pillar-lit', 86, 90e3)
        arq = CENAS / 'nova-york.mjs'
        arq.write_text(re.sub(r'("colunas": \[[^,]*, [^,]*, [^,]*, )[^,]*', lambda m: f'{m[1]}{nova:.2f}', arq.read_text()))
        return
    (corte, volta), arq = VOLTA[lugar], CENAS / 'luzes.mjs'
    linha = next(l for l in arquivo('luzes.mjs').split('\n') if f"'{lugar}':" in l)
    lista = []
    for u, v, a, b, x, y in json.loads(re.search(r'list:(\[.*?\]\])', linha)[1]):
        lista.append([u, v, a, b, x, y])
        for n in range(1, 4):
            desce = round(y + n * volta)
            if (x < 60 or x > 780) and corte - volta - 5 < y < corte and desce < fim - 20:
                lista.append([u, v, a, min(b, round(fim - desce)), x, desce])
    nova = re.sub(r'list:\[.*?\]\]', lambda _: 'list:' + json.dumps(lista, separators=(',', ':')), linha)
    arq.write_text('\n'.join(nova if f"'{lugar}':" in l else l for l in arq.read_text().split('\n')))


PES = {'new-york': None, 'egypt': None}


def pinta(lugar, de=None):
    img = le(f'roda-{lugar}', de)[..., :3]
    h, w = img.shape[:2]
    k, x, y = quadro(w, h)
    piso = np.clip((y - beira(x)) * k + .5, 0, 1)[..., None]
    base = cena(img, lugar) * (1 - piso) + img * piso
    guarda(base, f'roda-{lugar}', 88, max(len(subprocess.run(['git', '-C', str(RAIZ), 'show', f'{ANTES}:testes/slot-na-roleta/arte/cenas/roda-{lugar}.webp'], capture_output=True).stdout) * 1.1, 90e3))
    if lugar in ('paris', 'moscow', 'new-york'):
        prende(lugar)
    if lugar not in HORAS:
        return
    # As horas: a pintura de cada uma vai até o degrau; dali até o aro, a folha do chão dela.
    corte = round(896 * k)
    dia = recorta(img, lugar, k, x, y, min(CHAO[lugar][1], 896))
    for vez, hora in enumerate(HORAS[lugar], 1):
        folha = le(f'roda-{lugar}-{hora}')[..., :3]
        cheia = img.copy()
        cheia[:corte] = folha[:corte]
        pilar = alfa = None
        if PES.get(lugar):
            pilar, alfa = pes(lugar, k, h, w, vez)
            topo = round(PES[lugar][0] * k)
            pilar[:topo + 2], alfa[:topo + 2] = cheia[:topo + 2], np.clip((largura(lugar, y[:topo + 2]) - np.minimum(x, W - x)[:topo + 2]) * k + .5, 0, 1)
            alfa = np.minimum(alfa, dia)                                     # a folha antiga trazia na beira um fio do piso daquela hora
        else:                                                                # Londres: o pilar do dia na luz que a pintura da hora dá a ele logo acima
            faixa, lados = slice(round(760 * k), round(889 * k)), np.r_[2:round(50 * k), w - round(50 * k):w - 2]
            ganho = lin(folha[faixa][:, lados]).mean((0, 1)) / lin(img[faixa][:, lados]).mean((0, 1))
            pilar = cheia.copy()
            pilar[corte:] = srgb((lin(img[corte:]) * ganho).clip(0, 1))
        feita = np.dstack([cena(cheia, lugar, pilar, alfa), 1 - np.clip((y - beira(x) - 1.5) * k + .5, 0, 1)])
        feita = feita[round(TOPO * k):round(FIM * k)]
        feita[..., 3] *= np.clip((np.arange(len(feita)) + .5) / (3 * k), 0, 1)[:, None]
        guarda(cv2.resize(feita, (LARGA, round((FIM - TOPO) * LARGA / W)), interpolation=cv2.INTER_AREA), f'roda-chao-{lugar}-{hora}', 82, 90e3, alpha_quality=80)
    alcance, y0 = (lambda r: (r[2], r[1]))(aros.acende(base, np.zeros((h, w))))
    topo = round(LUZ_DO_ARO * k)
    a = np.clip((alcance[topo - y0:] - .04) / .96, 0, 1) * np.clip((y - beira(x)) * k + .5, 0, 1)[topo:]
    guarda(np.dstack([base[topo:], a]), f'roda-aros-{lugar}', 76, 90e3, alpha_quality=70)


if __name__ == '__main__':
    for lugar, arquivo in (('new-york', 'nova-york'), ('egypt', 'egito')):    # a medida dos pés está com as outras de cada cidade
        PES[lugar] = eval(re.search(r'"pes": (\[[^]]*\])', subprocess.run(['git', '-C', str(RAIZ), 'show', f'{ANTES}:testes/slot-na-roleta/arte/cenas/{arquivo}.mjs'], capture_output=True, text=True, check=True).stdout)[1])
        PES[lugar] += [0] * (5 - len(PES[lugar]))
    for pedido in sys.argv[1:] or CHAO:
        pinta(*pedido.split('='))
