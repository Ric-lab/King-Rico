"""Das pinturas do gerador de imagem para o jogo: Gizé em cada hora do dia, o que passa na frente das nuvens e da caravana, a luz das pirâmides, a caravana no escuro e as medidas.

python gerada.py saída

As fontes estão em gerada/ (pinturas de 1152 x 1200, que cobrem de 0 a 899 do quadro) e os pedidos feitos ao gerador, em gerada/pedidos.json. Quem pinta é arte/parque/pinta.py.
As nuvens são as mesmas de Londres (roda-clouds.webp), e o dia corre no mesmo relógio (`cidade`, em vida.mjs). No Egito não chove (dono, 29/12): são quatro horas por cima do sol manso, e não cinco.
Depois, os círculos do piso: python ../luz/aros.py egypt=saída/roda-egypt.webp
"""
import importlib.util
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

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
ALTO = 880                                                                  # de que altura do quadro piso.webp e coluna.webp começam
PE = (0, round(ATE / KY, 2), 80, round(1330 - ATE / KY, 2))                   # o pé da coluna, abaixo do degrau, no quadro
PEDRA, PEDRA_DO_PE = (745, 775), (965, 1015)                                 # de que altura a que altura do quadro o mármore da coluna está liso, na pintura e no pé: é nele que se mede a luz de cada hora
# As horas que entram por cima do sol manso: a pintura e a cor lisa que cobre o piso do jogo, com quanto dela.
HORAS = {
    'noon': ('forte.webp', (255, 250, 232, .06)),
    'dusk': ('ocaso.webp', (70, 22, 88, .30)),
    'night': ('noite.webp', (10, 14, 52, .58)),
    'dawn': ('aurora.webp', (126, 112, 190, .18)),
}
SEM_ESFINGE = ('dusk',)                                                      # a hora em que o gerador não pintou a Esfinge
# Pedaços que servem de marca para pôr uma hora em cima da outra: as colunas, as duas pirâmides, a Esfinge, as tochas e as cristas das dunas.
MARCAS = ((0, 150, 110, 420), (0, 400, 100, 660), (0, 620, 100, 880), (0, 900, 110, 1190), (1042, 150, 1152, 420), (1052, 400, 1152, 660), (1052, 620, 1152, 880), (1042, 900, 1152, 1190),
          (120, 330, 330, 560), (240, 250, 460, 480), (560, 280, 760, 480), (690, 60, 890, 300), (780, 60, 930, 200), (860, 260, 1060, 460), (740, 260, 940, 460), (80, 500, 180, 660), (972, 500, 1072, 660),
          (0, 0, 200, 220), (180, 0, 320, 190), (970, 0, 1152, 210), (240, 540, 480, 700), (480, 540, 720, 660), (680, 480, 900, 620), (330, 740, 560, 860), (560, 760, 800, 860), (780, 680, 1040, 860))
# As duas pirâmides, ponto a ponto na pintura: é nelas que a luz da noite muda de cor. A Esfinge fica no dourado.
MONUMENTOS = (((860, 67), (1070, 512), (1000, 494), (930, 484), (870, 482), (800, 488), (720, 505), (650, 523), (571, 541)),
              ((382, 358), (404, 325), (492, 541), (450, 541), (412, 558), (366, 577), (330, 574), (296, 562), (252, 549), (345, 427)))
# A Esfinge e a base dela: o gerador muda a forma um pouco a cada hora, e ela fica sempre com a da cena de sol, na luz da hora.
ESFINGE = ((69, 546), (73, 536), (78, 528), (84, 522), (91, 517), (97, 515.5), (137, 515.5), (139, 511), (143, 506), (150, 501), (150, 499.5), (142, 493), (141.5, 491), (144, 483), (146, 470), (149, 455), (153, 444), (157, 435),
           (163, 428), (172, 423), (183, 419.5), (193, 417.8), (202, 418.5), (205, 415), (209, 413), (213, 414), (215.5, 417), (215, 421), (220, 427), (224, 435), (226, 446), (230, 459), (235, 470), (239, 482), (239, 491), (236, 497),
           (233, 501), (233, 511), (236, 518), (238, 527), (240, 537), (243, 547), (252, 552), (262, 557), (275, 558.5), (284, 560), (290, 564), (293, 570), (294, 577), (293, 579), (320, 579.5), (320, 586), (315, 590), (314.5, 605),
           (320, 607), (320.5, 617), (290, 619), (262, 621), (240, 624), (209, 628), (180, 620.5), (130, 617), (69, 616))
PONTAS = (((860, 68), (823, 128), (892, 132)), ((404, 326), (386, 359), (419, 361)))
SHOW = (182, 48, 806, 436)                                                  # onde elas ficam, no quadro
LUZ_DO_SHOW = ((.22, .48, 1.0), (.10, .92, .62))                             # azul e esmeralda; rosa não: o dono não gostou dele no suspense (29/12)
TACAS = ((45, 440, 133, 533), (737, 434, 825, 527))                         # as duas tochas, no quadro
FOGO = [[98, 455], [769.5, 437.5]]                                               # a boca de cada taça
PONTA = [644, 51]
ESTRELAS = [[262, 74, 4], [438, 36, 5], [522, 118, 4], [352, 142, 3.5], [736, 60, 4]]
# A crista da segunda duna, ponto a ponto na pintura: é por ela que a caravana anda, na frente da base da Esfinge.
CRISTA = ((0, 641), (64, 641), (205, 638), (270, 626), (320, 611), (360, 606), (395, 613), (430, 630), (475, 645), (520, 650), (560, 654), (620, 657), (660, 658), (700, 657), (750, 650), (800, 640), (850, 628), (900, 616), (950, 604), (1000, 592), (1050, 582),
          (1095, 577), (1200, 570))
FRENTE = [[0, 0, 218, NUVENS], [526, 48, 204, NUVENS - 48], [728, 0, 135, NUVENS]]        # palmeira e coluna da esquerda, a pirâmide grande, palmeira e coluna da direita
VOO = [[3, 128, .42, 150000, .30, .6], [0, 104, .62, 132000, .78, .7], [2, 40, .62, 96000, .47, .9], [1, 18, .8, 84000, .12, .85], [4, 62, .56, 104000, .97, .85]]
abre = lambda nome: np.asarray(Image.open(AQUI / nome).convert('RGB'), 'f4') / 255
corte = lambda nome: np.asarray(Image.open(AQUI / nome).convert('L'), 'f4') / 255


def no_lugar(p, base, voltas=5):
    """O gerador devolve a cena uns pontos fora do lugar a cada vez. Aqui cada hora volta para cima da cena de sol, senão as pirâmides andam quando uma vira a outra.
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
            if certeza > .12 and max(abs(dx), abs(dy)) < (30, 16, 8, 6, 4)[volta]:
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
        mapa = pega(mapa, np.dstack([x, y]) + campo)
    return cv2.remap(p, mapa[..., 0], mapa[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)


def tom_da_hora(p, base):
    """Quanto a hora muda cada claridade da cena de sol, medido na areia e na pirâmide pequena: a sombra vai para uma cor e o lado do sol, para outra."""
    onde = cv2.erode(poligonos([MONUMENTOS[1], ((120, 660), (1030, 660), (1030, 860), (120, 860))]), np.ones((9, 9), 'u1')) > .9
    onde &= corte('taca.png') < .02
    claro = cv2.GaussianBlur(base, (0, 0), 2).mean(2)[onde]
    razao = (cv2.GaussianBlur(p, (0, 0), 2)[onde] + .01) / (cv2.GaussianBlur(base, (0, 0), 2)[onde] + .01)
    passos = np.quantile(claro, np.linspace(.04, .96, 9))
    ganho = np.array([np.median(razao[np.abs(claro - q) < .04], 0) for q in passos])
    return lambda v: np.dstack([np.interp(v, passos, ganho[:, k]) for k in range(3)]).astype('f4')


def mesma_esfinge(p, base, sumiu=False, folga=9):
    """A Esfinge da cena de sol na luz da hora: a claridade e a cor vêm da pintura da hora, borradas; o desenho é sempre o mesmo. Assim ela não muda de forma quando uma hora vira a outra."""
    m = poligonos([ESFINGE]) * (1 - corte('taca.png'))
    dentro = cv2.erode(m, np.ones((9, 9), 'u1'))
    borra = lambda v, s=6: cv2.GaussianBlur(v * dentro[..., None], (0, 0), s) / (cv2.GaussianBlur(dentro, (0, 0), s)[..., None] + 1e-5)
    hora, sol = np.log(p + .02), np.log(base + .02)
    novo = (np.exp(sol - borra(sol) + borra(hora)) - .02).clip(0, 1)
    if sumiu:                                                               # o gerador trocou a Esfinge por um monte de pedras: a luz vem da areia e da pirâmide
        novo = base * tom_da_hora(p, base)(borra(base, 3).mean(2)) * 1.18
        beira = (m - cv2.warpAffine(cv2.GaussianBlur(m, (0, 0), 1.6), np.float32([[1, 0, -2.2], [0, 1, .8]]), m.shape[::-1])).clip(0, 1)[..., None]
        novo = novo + beira * np.array([1.0, .50, .20], 'f4') * .55 * sobe(borra(base, 8).mean(2), .3, .6)[..., None]
        novo = novo.clip(0, 1)
        ouro = poligonos(PONTAS)[..., None]                                 # as pontas de ouro vieram cinza
        p = p * (1 - ouro) + (base * tom_da_hora(p, base)(cv2.GaussianBlur(base, (0, 0), 3).mean(2)) * np.array([1.25, 1.0, .72], 'f4')).clip(0, 1) * ouro
    # um anel fininho em volta: se a Esfinge da hora passava do contorno, ali volta o céu
    anel = ((cv2.dilate(m, np.ones((folga, folga), 'u1')) > .02) & (corte('taca.png') < .02)).astype('u1') * 255
    anel[:, :70] = anel[:538, :90] = 0                                      # a coluna e a flor dela não entram
    limpo = cv2.inpaint((p * 255 + .5).astype('u1'), anel, 3, cv2.INPAINT_TELEA).astype('f4') / 255
    fora = cv2.GaussianBlur((anel > 0).astype('f4'), (0, 0), .8)[..., None]
    p = p * (1 - fora) + limpo * fora
    return p * (1 - m[..., None]) + novo * m[..., None]


def pedra(p, topo, escala, ate, lado=1):
    """A cor do mármore de ponta a ponta da coluna: a sombra de um lado e o brilho do outro. Mudam com a hora, e o pé tem de seguir."""
    faixa = p[round((ate[0] - topo) * escala[1]):round((ate[1] - topo) * escala[1]), ::lado]
    perfil = np.median(faixa[:, :round(56 * escala[0])], 0)[None]
    perfil = cv2.resize(perfil, (56, 1), interpolation=cv2.INTER_AREA)[:, 3:47]         # sem a beira da tela e sem a quina, que pega a areia
    return cv2.GaussianBlur(perfil, (0, 0), sigmaX=4, sigmaY=.1, borderType=cv2.BORDER_REPLICATE)[0]


def chao(p, nome=None):
    """O piso do jogo, com o pé das colunas no acabamento da pintura e na luz da hora."""
    y0 = round(ALTO * KY)
    fim = np.zeros((TELA[1], TELA[0], 3), 'f4')
    fim[y0:] = cv2.resize(abre('piso.webp'), (TELA[0], TELA[1] - y0), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    *cor, quanto = HORAS[nome][1] if nome else (0, 0, 0, 0)
    fim = fim * (1 - quanto) + np.array(cor, 'f4') / 255 * quanto
    c, m = abre('coluna.webp'), corte('coluna.png')
    largo, alto = round(c.shape[1] / 2 * KX), round(c.shape[0] / 2 * KY)
    c, m = cv2.resize(c, (largo, alto), interpolation=cv2.INTER_AREA), cv2.resize(m, (largo, alto), interpolation=cv2.INTER_AREA)[..., None]
    marmore, x = pedra(c, ALTO, (KX, KY), PEDRA_DO_PE), np.arange(largo) / KX
    for lado in (1, -1):
        luz = pedra(p, 0, (P, P), PEDRA, lado) / marmore
        luz = np.stack([np.interp(x, np.arange(3, 47), luz[:, k]) for k in range(3)], 1)[None]
        f = fim[y0:y0 + alto, ::lado][:, :largo]
        # ouro, flor e folha guardam mais da cor delas: neles entra a claridade da hora e só parte da cor, como na pintura
        viva = ((c.max(2) - c.min(2)) / (c.max(2) + .02))[..., None]
        viva = sobe(viva, .25, .7) * .62
        cinza = (luz * np.array([.35, .5, .15], 'f4')).sum(2, keepdims=True)
        f[:] = f * (1 - m) + (c * (luz * (1 - viva) + cinza * viva)).clip(0, 1) * m
    return fim


def pes(cenas):
    """O pé das colunas, do degrau ao fim do pedestal, na luz de cada hora: a da direita e a da esquerda, hora por hora, lado a lado. O sol manso vem primeiro.
    A direita vem antes para as duas beiras da tela, da mesma cor, ficarem encostadas na folha."""
    x, y0, y1 = round(PE[2] * KX), ATE, round((PE[1] + PE[3]) * KY)
    m = cv2.resize(corte('coluna.png'), None, fx=KX / 2, fy=KY / 2, interpolation=cv2.INTER_AREA)
    a0 = ATE - round(ALTO * KY)
    m = cv2.copyMakeBorder(m, 0, 60, 0, 60, cv2.BORDER_CONSTANT)
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), 'u1')), (0, 0), .8)[a0:a0 + y1 - y0, :x]        # um pouco além do contorno: embaixo está o pé com sol, e a beira dele não pode sobrar
    folhas = []
    for nome, p in cenas.items():
        fim = chao(p, nome)[y0:y1]
        folhas += [np.dstack([fim[:, -x:], m[:, ::-1]]), np.dstack([fim[:, :x], m])]
    return Image.fromarray(olho(np.hstack(folhas)))


def folha_de(folhas, medida):
    """Folhas do mesmo tamanho lado a lado, com a cor separada da transparência."""
    menor = (round(medida[0] / P * KX), round(medida[1] / P * KY))
    f = np.hstack([cv2.resize(v.astype('f4'), menor, interpolation=cv2.INTER_AREA) for v in folhas])
    f[..., :3] = np.clip(f[..., :3] / np.maximum(f[..., 3:], 1e-4), 0, 1)
    return Image.fromarray(olho(f))


def areia(p, base, quanto, cor, fundo, tom):
    """O sol forte veio com a areia quase branca, e o amanhecer com ela lilás, parecendo neve. O chão, a Esfinge e as pirâmides recebem de volta parte da cena de sol (`quanto`, na cor `cor`);
    `fundo` escurece os meios-tons, para as dunas não sumirem, e `tom` acerta a cor no fim. O céu e as colunas ficam como vieram."""
    quente = cv2.GaussianBlur(p, (0, 0), 1)
    dunas = ((68, 560), (250, 552), (296, 562), (366, 577), (412, 558), (450, 541), *MONUMENTOS[0][:1:-1], (1070, 512), (1086, 512), (1086, 1200), (68, 1200))
    monumentos = cv2.dilate(poligonos((*MONUMENTOS, ESFINGE)), np.ones((3, 3), 'u1'))
    chao = np.maximum(poligonos([dunas]), monumentos) * (1 - sobe(quente[..., 1] - quente.mean(2), .05, .12))
    chao[:, :69] = chao[:, 1085:] = 0
    chao = cv2.GaussianBlur(chao, (0, 0), .8)
    q = (chao * (quanto + .33 * poligonos(PONTAS)))[..., None]
    chao = chao[..., None]
    p = (p * (1 - q) + base * np.array(cor, 'f4') * q).clip(0, 1)
    return (p * (1 - chao) + (p * (1 - fundo) + p ** 1.35 * fundo) * np.array(tom, 'f4') * chao).clip(0, 1)


AREIA = {'noon': (.42, (1, 1, 1), .5, (1.03, 1.0, .91)), 'dawn': (.24, (1.10, .94, .88), .12, (1.04, 1.0, .95))}


def acende(noite):
    """A pirâmide grande veio mais apagada que a pequena, e o King tapa justamente a parte clara dela. O holofote do chão ganha força, mais embaixo do que em cima, e puxa para o ouro."""
    m = cv2.GaussianBlur(poligonos(MONUMENTOS[:1]), (0, 0), .8)[..., None]
    y = np.arange(len(noite), dtype='f4')[:, None, None]
    q = noite * (1.35 + 1.25 * sobe(y, 60, 480) ** 1.3) * np.array([1.12, 1.17, .68], 'f4')
    q = np.where(q > .72, .72 + .28 * np.tanh((q - .72) / .28), q)
    return noite * (1 - m) + q * m


def show(noite):
    """À noite as pirâmides e a Esfinge são acesas do chão, como no espetáculo de som e luz de Gizé. A pintura já traz o holofote dourado; por cima passam o azul e o esmeralda, com a claridade da própria pintura."""
    x0, y0, x1, y1 = (round(v * P) for v in SHOW)
    z = noite[y0:y1, x0:x1]
    m = cv2.GaussianBlur(poligonos(MONUMENTOS) * (1 - poligonos([ESFINGE])), (0, 0), .8)[y0:y1, x0:x1]
    lum = cv2.GaussianBlur(z.max(2), (0, 0), .5)
    fio = (lum / (cv2.GaussianBlur(lum, (0, 0), 6) + .02)).clip(.7, 1.35)[..., None]      # as fiadas de pedra continuam aparecendo
    folhas = []
    for cor in LUZ_DO_SHOW:
        a = m * sobe(lum, .12, .50) * .74
        tom = np.array(cor, 'f4') * (.30 + .85 * lum[..., None]) * fio + .10 * lum[..., None] ** 5
        folhas.append(np.dstack([tom.clip(0, 1) * a[..., None], a]))
    return folha_de(folhas, (x1 - x0, y1 - y0)), [round(v / P, 2) for v in (x0, y0, x1 - x0, y1 - y0)]


def poligonos(partes):
    z = 4
    m = Image.new('L', (1152 * z, 1200 * z))
    d = ImageDraw.Draw(m)
    for quina in partes:
        d.polygon([(a * z, b * z) for a, b in quina], fill=255)
    return np.asarray(m.resize((1152, 1200), Image.LANCZOS), 'f4') / 255


def tacas(cenas):
    """A taça e o braço das tochas em cada hora, recortados da própria pintura: a caravana passa por trás. A da esquerda em cima, a da direita embaixo; o sol manso vem primeiro."""
    recorte = corte('taca.png')
    fila = []
    for x0, y0, x1, y1 in TACAS:
        a, b = round(x0 * P), round(y0 * P)
        c, d = a + round((x1 - x0) * P), b + round((y1 - y0) * P)
        fila.append([np.dstack([p[b:d, a:c] * recorte[b:d, a:c, None], recorte[b:d, a:c]]) for p in cenas.values()])
    linhas = [np.asarray(folha_de(folhas, (folhas[0].shape[1], folhas[0].shape[0]))) for folhas in fila]
    return Image.fromarray(np.vstack(linhas))


def caravana():
    """Os bichos de sempre com volume: menos laranja, claros em cima, do lado do sol, e escuros na barriga e nas patas. Volta a folha do dia e a da noite, azul de luar. A lanterna do guia é do jogo."""
    a = np.asarray(Image.open(AQUI / 'caravana.webp').convert('RGBA'), 'f4') / 255
    cor, m = a[..., :3], a[..., 3]
    longe = lambda dx, dy, s: np.roll(cv2.GaussianBlur(m, (0, 0), s), (dy, dx), (0, 1))
    acima, abaixo = (m - longe(-2, 3, 1.6)).clip(0, 1)[..., None], (m - longe(2, -4, 2.2)).clip(0, 1)[..., None]
    pata = sobe(np.arange(len(m), dtype='f4') / len(m), .55, .98)[:, None, None]
    cinza = cor.mean(2, keepdims=True)
    dia = (cinza * .12 + cor * .88) * np.array([.98, .92, .80], 'f4') * (1 - .45 * abaixo) * (1 - .22 * pata) + acima * np.array([1.0, .82, .50], 'f4') * .42
    noite = (cinza * .45 + cor * .55) * np.array([.34, .36, .62], 'f4') * (1 - .35 * abaixo) + np.array([.015, .02, .06], 'f4') + acima * np.array([.30, .38, .62], 'f4') * .7
    # a folha da noite passa um pouco do contorno: embaixo dela está a do dia, e a beira laranja não pode sobrar
    maior = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), 'u1')), (0, 0), .5).clip(0, 1)
    cheia = cv2.GaussianBlur(noite * m[..., None], (0, 0), 1.2) / (cv2.GaussianBlur(m, (0, 0), 1.2)[..., None] + 1e-3)
    noite = noite * m[..., None] + cheia * (1 - m[..., None])
    return [Image.fromarray(olho(np.dstack([v.clip(0, 1), k]))) for v, k in ((dia, m), (noite, maior))]


def crista():
    x = np.arange(0, 1200.)
    y = cv2.GaussianBlur(np.interp(x, *np.array(CRISTA, 'f8').T)[None], (0, 0), sigmaX=14, sigmaY=.1, borderType=cv2.BORDER_REPLICATE)[0]
    return [[k, round(float(np.interp(k * P, x, y)) / P, 1)] for k in range(0, 871, 30)]


def main(saida):
    saida = Path(saida)
    cena = abre('cena.webp')
    cenas = {None: cena}
    fim = chao(cena)
    alto = round(1200 / P * KY)
    fim[:ATE] = no_jogo(cena, alto)[:ATE]
    grava(saida / 'roda-egypt.webp', Image.fromarray(olho(fim)), 200_000, (88, 86, 84, 82, 80, 76))
    # O que passa na frente das nuvens: uma folha só, da largura do quadro, e no jogo só entram os pedaços que elas atravessam. Uma para o sol manso, outra para o sol forte.
    folha = justa((0, 0, W, NUVENS))
    m = corte('frente.png')
    frente = cv2.resize(m, (TELA[0], round(len(m) / P * KY)), interpolation=cv2.INTER_AREA)
    capa = lambda p, nome: grava(saida / nome, recorta(p, frente, folha), 45_000, (88, 84, 80, 76, 72), alpha_quality=90)
    capa(fim, 'roda-cover-egypt.webp')
    fora = {}
    for nome, (fonte, _) in HORAS.items():
        print(nome)
        p = mesma_esfinge(no_lugar(abre(fonte), cena), cena, nome in SEM_ESFINGE, 25 if nome == 'dawn' else 9)
        if nome in AREIA:
            p = areia(p, cena, *AREIA[nome])
        if nome == 'night':
            p = acende(p)
        cenas[nome] = p
        q = no_jogo(p, alto)[:ATE]
        grava(saida / f'roda-egypt-{nome}.webp', Image.fromarray(olho(q)), 100_000, (84, 82, 80, 76, 72, 68, 64))
        if nome == 'noon':
            capa(q, 'roda-cover-egypt-noon.webp')
        if nome == 'night':
            luzes, fora['show'] = show(p)
            grava(saida / 'roda-lights-egypt.webp', luzes, 60_000, (84, 80, 76, 72), alpha_quality=86)
    grava(saida / 'roda-column-hours.webp', pes(cenas), 60_000, (86, 84, 82, 78, 74), alpha_quality=80)
    grava(saida / 'roda-torch-hours.webp', tacas(cenas), 40_000, (88, 84, 80, 76), alpha_quality=88)
    for nome, folha_dela in zip(('roda-caravan.webp', 'roda-caravan-night.webp'), caravana()):
        grava(saida / nome, folha_dela, 60_000, (80, 72, 66, 60), alpha_quality=84)
    fora = dict(nuvens=dict(json.loads((ARTE / 'cenas' / 'londres.mjs').read_text().split('LONDRES=')[1].rstrip(';\n'))['nuvens'], voo=VOO), frente=dict(folha=no_quadro(folha)[2:], pecas=FRENTE), **fora,
                crista=crista(), tacas=[[x0, y0, x1 - x0, y1 - y0] for x0, y0, x1, y1 in TACAS], fogo=FOGO, ponta=PONTA, estrelas=ESTRELAS,
                degrau=round(ATE / KY, 2), pes=[*PE[1:], len(cenas) * 2, 1], piso={n: '#%02x%02x%02x%02x' % (*h[1][:3], round(h[1][3] * 255)) for n, h in HORAS.items()})
    (saida / 'egito.mjs').write_text('// Gerado por arte/egito/gerada.py: o que se mexe no Egito, em pontos do quadro (863 × 1823).\nexport const EGITO=' + json.dumps(fora) + ';\n')


if __name__ == '__main__':
    main(sys.argv[1])
