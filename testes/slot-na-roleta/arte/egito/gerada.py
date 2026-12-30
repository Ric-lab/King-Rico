"""Das pinturas do gerador de imagem para o jogo: Gizé como ela é hoje, em cada hora do dia, o que passa na frente das nuvens e da caravana, a caravana e as medidas.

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
sys.path += [str(Path(__file__).parent), str(ARTE / 'parque'), str(ARTE.parent)]
from caravana import folhas                                          # noqa: E402
from jogo import TELA, grava, justa, no_quadro, olho, recorta       # noqa: E402
receita = importlib.util.spec_from_file_location('londres', ARTE / 'londres' / 'gerada.py')
londres = importlib.util.module_from_spec(receita)
receita.loader.exec_module(londres)
bordas, no_jogo, sobe, W, H, FUNDO, NUVENS = londres.bordas, londres.no_jogo, londres.sobe, londres.W, londres.H, londres.FUNDO, londres.NUVENS

AQUI = Path(__file__).parent / 'gerada'
P = 1152 / W                                                                # pontos da pintura por ponto do quadro
KX, KY = TELA[0] / W, TELA[1] / H
ATE = round(FUNDO * KY) - 5                                                 # a pintura vai até o degrau dourado; dali para baixo é o piso
INICIO = 645                                                                 # de que altura a paisagem começa a esticar até o terceiro aro, em scene-floor.js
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
# Pedaços que servem de marca para pôr uma hora em cima da outra: as colunas, as tochas, as duas pirâmides e a Esfinge. A areia muda a cada pintura e não serve.
MARCAS = ((0, 150, 110, 420), (0, 400, 100, 660), (0, 620, 100, 880), (0, 900, 110, 1190), (1042, 150, 1152, 420), (1052, 400, 1152, 660), (1052, 620, 1152, 880), (1042, 900, 1152, 1190),
          (100, 370, 280, 610), (110, 370, 260, 500), (250, 250, 470, 440), (400, 340, 590, 600), (250, 420, 420, 610), (500, 420, 700, 620), (600, 280, 800, 470), (700, 100, 900, 300), (790, 80, 990, 240), (900, 140, 1070, 340), (740, 280, 940, 460), (860, 400, 1050, 600), (80, 580, 180, 720), (972, 580, 1072, 720),
          (0, 0, 200, 220), (180, 0, 320, 190), (970, 0, 1152, 210))
# As quatro faces das pirâmides, com folga: cada uma recebe a luz dela, e quem dá o contorno certo é piramides.png.
FACES = (((893, 80), (900, 96), (965, 185), (1010.5, 261), (1059, 340), (1070, 640), (480, 640), (500, 600), (800, 180)), ((893, 80), (900, 96), (965, 185), (1010.5, 261), (1059, 340), (1070, 640), (1152, 640), (1152, 240)),
         ((361, 255), (361, 271), (285, 612), (280, 640), (80, 640), (90, 600)), ((361, 255), (361, 271), (285, 612), (280, 640), (504, 640), (504, 612), (570, 523)))
# A areia, do horizonte para baixo, de coluna a coluna: um chão plano.
AREAL = ((68, 604), (120, 606), (280, 613), (330, 620), (502, 618), (600, 614), (700, 618), (960, 618), (1086, 617), (1086, 1200), (68, 1200))
SOBRA = ((106, 470), (182, 470), (182, 582), (118, 582), (106, 560))                 # do lado esquerdo da Esfinge, entre a cabeça e a pata, só há céu: ali o gerador deixou um caroço de pedra
TACAS = ((45, 440, 133, 533), (737, 434, 825, 527))                         # as duas tochas, no quadro
FOGO = [[98, 455], [769.5, 437.5]]                                               # a boca de cada taça
ESTRELAS = [[262, 74, 4], [438, 36, 5], [522, 118, 4], [352, 142, 3.5], [736, 60, 4]]
CAMINHO = 486                                                                # a altura do quadro em que os camelos pisam: Gizé é um platô plano, e eles andam em linha reta, na frente da Esfinge
FRENTE = [[0, 0, 218, NUVENS], [530, 40, 198, NUVENS - 40], [728, 0, 135, NUVENS]]        # palmeira e coluna da esquerda, a pirâmide grande, palmeira e coluna da direita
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


def sem_sobra(p, esfinge):
    """No lugar do caroço, o céu da mesma altura, tirado do vão entre ele e a coluna."""
    m = cv2.GaussianBlur((poligonos([SOBRA]) > .5).astype('f4'), (0, 0), 1.2) * (np.arange(1152)[None] < 170) * (1 - esfinge)
    ceu = cv2.GaussianBlur(np.median(p[:, 96:105], 1)[:, None], (0, 0), sigmaX=.1, sigmaY=5)
    return p * (1 - m[..., None]) + ceu * m[..., None]


def mesmo_desenho(p, base, folga):
    """A Esfinge e as pirâmides da cena de sol na luz da hora: a claridade e a cor vêm da pintura da hora, borradas face por face; a pedra é sempre a mesma.
    O gerador põe nariz na Esfinge e troca as fiadas a cada hora. Assim nada muda de forma quando uma hora vira a outra."""
    moldura, esfinge, piramides, areal = corte('moldura.png'), corte('esfinge.png'), corte('piramides.png'), poligonos([AREAL])
    tudo = np.maximum(esfinge, piramides)
    # um anel fininho em volta: se o monumento da hora passava do contorno, ali volta o céu
    p = sem_sobra(p, esfinge)
    anel = ((cv2.dilate(tudo, np.ones((folga, folga), 'u1')) > .02) & (moldura < .02) & (areal < .02)).astype('u1') * 255
    limpo = cv2.inpaint((p * 255 + .5).astype('u1'), anel, 3, cv2.INPAINT_TELEA).astype('f4') / 255
    fora = (cv2.GaussianBlur((anel > 0).astype('f4'), (0, 0), .8) * (1 - areal) * (1 - moldura))[..., None]
    fim = p * (1 - fora) + limpo * fora
    hora, sol = np.log(p + .02), np.log(base + .02)
    justo = lambda m: ((cv2.GaussianBlur(m, (0, 0), .9) - .58) / .38).clip(0, 1)         # um ponto para dentro: na beira a pedra já tem céu de dia misturado, e de noite ele vira um fio claro
    for m, s in [(justo(piramides) * poligonos([q]), 14) for q in FACES] + [(justo(esfinge), 6)]:
        dentro = cv2.erode(m, np.ones((9, 9), 'u1'))
        borra = lambda v: cv2.GaussianBlur(v * dentro[..., None], (0, 0), s) / (cv2.GaussianBlur(dentro, (0, 0), s)[..., None] + 1e-5)
        novo = (np.exp(sol - borra(sol) + borra(hora)) - .02).clip(0, 1)
        fim = fim * (1 - m[..., None]) + novo * m[..., None]
    return fim


def pedra(p, topo, escala, ate, lado=1):
    """A cor do mármore de ponta a ponta da coluna: a sombra de um lado e o brilho do outro. Mudam com a hora, e o pé tem de seguir."""
    faixa = p[round((ate[0] - topo) * escala[1]):round((ate[1] - topo) * escala[1]), ::lado]
    perfil = np.median(faixa[:, :round(56 * escala[0])], 0)[None]
    perfil = cv2.resize(perfil, (56, 1), interpolation=cv2.INTER_AREA)[:, 3:47]         # sem a beira da tela e sem a quina, que pega a areia
    return cv2.GaussianBlur(perfil, (0, 0), sigmaX=4, sigmaY=.1, borderType=cv2.BORDER_REPLICATE)[0]


def orla(m, cheia, some):
    """Uma beirada em volta do pé da coluna: inteira até `cheia` pontos do contorno, sumindo até `some`."""
    longe = cv2.distanceTransform((m < .5).astype('u1'), cv2.DIST_L2, 5) / KX
    return 1 - sobe(longe, cheia, some)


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
        # Em volta do pé, areia: o cenário agora desce até o terceiro aro (scene-floor.js), e o recorte dele passa uns pontos ao lado da coluna. Antes sobrava ali um fio da cor do piso.
        y = np.arange(y0, y0 + alto) / KY
        faixa = np.median(p[:, ::lado][:, round(74 * P):round(100 * P)], 1)
        faixa = cv2.GaussianBlur(faixa[:, None], (0, 0), sigmaX=.1, sigmaY=6)[:, 0]
        grao = np.stack([np.interp(INICIO + (y - INICIO) * (FUNDO - INICIO) / (1415 - INICIO), np.arange(len(p)) / P, faixa[:, k]) for k in range(3)], 1)[:, None]
        em_volta = orla(m[..., 0], 14, 17)[..., None] * (y > ATE / KY)[:, None, None]
        f[:] = f * (1 - em_volta) + grao * em_volta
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
    m = np.maximum(m, orla(m, 1, 12))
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


def areia(p, base, quanto, cor, fundo, tom, prata=0, ceu=0):
    """O sol forte veio com a areia quase branca, e o amanhecer com ela lilás, parecendo neve. O chão, a Esfinge e as pirâmides recebem de volta parte da cena de sol (`quanto`, na cor `cor`);
    `fundo` escurece os meios-tons, para as ondinhas da areia não sumirem, e `tom` acerta a cor no fim. No pôr do sol a pedra veio roxa, e o dono não quer luz colorida nas pirâmides (30/12): ali ela volta ao ocre. De noite ela veio azul de água: `prata` puxa para o cinza do luar. `ceu` mistura o céu de sol no da hora: ao meio-dia ele veio azul de tinta. As colunas ficam como vieram."""
    chao = np.maximum.reduce([poligonos([AREAL]), corte('esfinge.png'), corte('piramides.png')]) * (1 - corte('moldura.png'))
    chao[:, :69] = chao[:, 1085:] = 0
    chao = cv2.GaussianBlur(chao, (0, 0), .8)
    alto = cv2.GaussianBlur((1 - chao) * (1 - corte('moldura.png')), (0, 0), .8)[..., None] * ceu
    p = p * (1 - alto) + base * alto
    q = (chao * quanto)[..., None]
    chao = chao[..., None]
    p = (p * (1 - q) + base * np.array(cor, 'f4') * q).clip(0, 1)
    p = p * (1 - prata * chao) + (p * np.array([.3, .5, .2], 'f4')).sum(2, keepdims=True) * np.array([.80, .96, 1.30], 'f4') * prata * chao
    return (p * (1 - chao) + (p * (1 - fundo) + p ** 1.35 * fundo) * np.array(tom, 'f4') * chao).clip(0, 1)


AREIA = {'night': (0, (1, 1, 1), 0, (1, 1, 1), .35), 'dusk': (.48, (.96, .65, .46), 0, (1.02, 1.03, .88)), 'noon': (.70, (1.06, 1.07, 1.12), .2, (1.04, 1.01, 1.05), 0, .45), 'dawn': (.24, (1.10, .94, .88), .12, (1.04, 1.0, .95))}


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
    m = np.maximum(corte('moldura.png'), corte('piramides.png'))[:300]
    frente = cv2.resize(m, (TELA[0], round(len(m) / P * KY)), interpolation=cv2.INTER_AREA)
    capa = lambda p, nome: grava(saida / nome, recorta(p, frente, folha), 45_000, (88, 84, 80, 76, 72), alpha_quality=90)
    capa(fim, 'roda-cover-egypt.webp')
    for nome, (fonte, _) in HORAS.items():
        print(nome)
        p = mesmo_desenho(no_lugar(abre(fonte), cena), cena, 13)
        if nome in AREIA:
            p = areia(p, cena, *AREIA[nome])
        cenas[nome] = p
        q = no_jogo(p, alto)[:ATE]
        grava(saida / f'roda-egypt-{nome}.webp', Image.fromarray(olho(q)), 100_000, (84, 82, 80, 76, 72, 68, 64))
        if nome == 'noon':
            capa(q, 'roda-cover-egypt-noon.webp')
    grava(saida / 'roda-column-hours.webp', pes(cenas), 60_000, (86, 84, 82, 78, 74), alpha_quality=80)
    grava(saida / 'roda-torch-hours.webp', tacas(cenas), 40_000, (88, 84, 80, 76), alpha_quality=88)
    for nome, folha_dela in zip(('roda-caravan.webp', 'roda-caravan-night.webp'), folhas()):
        grava(saida / nome, folha_dela, 97_000, (80, 76, 72, 68, 64, 60, 56), alpha_quality=50)
    fora = dict(nuvens=dict(json.loads((ARTE / 'cenas' / 'londres.mjs').read_text().split('LONDRES=')[1].rstrip(';\n'))['nuvens'], voo=VOO), frente=dict(folha=no_quadro(folha)[2:], pecas=FRENTE),
                caminho=CAMINHO, tacas=[[x0, y0, x1 - x0, y1 - y0] for x0, y0, x1, y1 in TACAS], fogo=FOGO, estrelas=ESTRELAS,
                degrau=round(ATE / KY, 2), pes=[*PE[1:], len(cenas) * 2, 1], piso={n: '#%02x%02x%02x%02x' % (*h[1][:3], round(h[1][3] * 255)) for n, h in HORAS.items()})
    (saida / 'egito.mjs').write_text('// Gerado por arte/egito/gerada.py: o que se mexe no Egito, em pontos do quadro (863 × 1823).\nexport const EGITO=' + json.dumps(fora) + ';\n')


if __name__ == '__main__':
    main(sys.argv[1])
