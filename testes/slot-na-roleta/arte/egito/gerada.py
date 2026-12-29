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
# Pedaços que servem de marca para pôr uma hora em cima da outra: as colunas, as duas pirâmides, a Esfinge, as tochas e as cristas das dunas.
MARCAS = ((0, 150, 110, 420), (0, 400, 100, 660), (0, 620, 100, 880), (0, 900, 110, 1190), (1042, 150, 1152, 420), (1052, 400, 1152, 660), (1052, 620, 1152, 880), (1042, 900, 1152, 1190),
          (120, 330, 330, 560), (240, 250, 460, 480), (560, 280, 760, 480), (690, 60, 890, 300), (780, 60, 930, 200), (860, 260, 1060, 460), (740, 260, 940, 460), (80, 500, 180, 660), (972, 500, 1072, 660),
          (0, 0, 200, 220), (180, 0, 320, 190), (970, 0, 1152, 210), (240, 540, 480, 700), (480, 540, 720, 660), (680, 480, 900, 620), (330, 740, 560, 860), (560, 760, 800, 860), (780, 680, 1040, 860))
# As duas pirâmides, ponto a ponto na pintura: é nelas que a luz da noite muda de cor. A Esfinge fica no dourado.
MONUMENTOS = (((860, 67), (1070, 512), (1000, 494), (930, 484), (870, 482), (800, 488), (720, 505), (650, 523), (571, 541)),
              ((382, 358), (404, 325), (492, 541), (450, 541), (412, 558), (366, 577), (330, 574), (296, 562), (252, 549), (345, 427)))
SHOW = (220, 48, 806, 404)                                                  # onde elas ficam, no quadro
LUZ_DO_SHOW = ((.22, .48, 1.0), (1.0, .30, .72))                             # azul e rosa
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
        f[:] = f * (1 - m) + (c * luz).clip(0, 1) * m
    return fim


def pes(cenas):
    """O pé das colunas, do degrau ao fim do pedestal, na luz de cada hora: a da esquerda e a da direita, hora por hora, lado a lado. O sol manso vem primeiro."""
    x, y0, y1 = round(PE[2] * KX), ATE, round((PE[1] + PE[3]) * KY)
    m = cv2.resize(corte('coluna.png'), None, fx=KX / 2, fy=KY / 2, interpolation=cv2.INTER_AREA)
    a0 = ATE - round(ALTO * KY)
    m = cv2.copyMakeBorder(m, 0, 60, 0, 60, cv2.BORDER_CONSTANT)[a0:a0 + y1 - y0, :x]
    folhas = []
    for nome, p in cenas.items():
        fim = chao(p, nome)[y0:y1]
        folhas += [np.dstack([fim[:, :x], m]), np.dstack([fim[:, -x:], m[:, ::-1]])]
    return Image.fromarray(olho(np.hstack(folhas)))


def folha_de(folhas, medida):
    """Folhas do mesmo tamanho lado a lado, com a cor separada da transparência."""
    menor = (round(medida[0] / P * KX), round(medida[1] / P * KY))
    f = np.hstack([cv2.resize(v.astype('f4'), menor, interpolation=cv2.INTER_AREA) for v in folhas])
    f[..., :3] = np.clip(f[..., :3] / np.maximum(f[..., 3:], 1e-4), 0, 1)
    return Image.fromarray(olho(f))


def show(noite):
    """À noite as pirâmides e a Esfinge são acesas do chão, como no espetáculo de som e luz de Gizé. A pintura já traz o holofote dourado; por cima passam o azul e o rosa, com a claridade da própria pintura."""
    x0, y0, x1, y1 = (round(v * P) for v in SHOW)
    z = noite[y0:y1, x0:x1]
    m = cv2.GaussianBlur(poligonos(MONUMENTOS), (0, 0), .8)[y0:y1, x0:x1]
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


def caravana_no_escuro():
    """Os mesmos bichos de noite: azul de luar, um fio claro em cima e o lado de baixo mais escuro. A lanterna do guia é do jogo."""
    a = np.asarray(Image.open(ARTE / 'cenas' / 'roda-caravan.webp').convert('RGBA'), 'f4') / 255
    cor, m = a[..., :3], a[..., 3]
    cinza = cor.mean(2, keepdims=True)
    novo = (cinza * .45 + cor * .55) * np.array([.34, .36, .62], 'f4') + np.array([.015, .02, .06], 'f4')
    acima = (m - np.roll(cv2.GaussianBlur(m, (0, 0), .8), 2, 0)).clip(0, 1)[..., None]
    novo = novo + acima * np.array([.30, .38, .62], 'f4') * .8
    return Image.fromarray(olho(np.dstack([novo.clip(0, 1), m])))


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
        p = no_lugar(abre(fonte), cena)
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
    grava(saida / 'roda-caravan-night.webp', caravana_no_escuro(), 60_000, (72, 66, 60), alpha_quality=80)
    fora = dict(nuvens=dict(json.loads((ARTE / 'cenas' / 'londres.mjs').read_text().split('LONDRES=')[1].rstrip(';\n'))['nuvens'], voo=VOO), frente=dict(folha=no_quadro(folha)[2:], pecas=FRENTE), **fora,
                crista=crista(), tacas=[[x0, y0, x1 - x0, y1 - y0] for x0, y0, x1, y1 in TACAS], fogo=FOGO, ponta=PONTA, estrelas=ESTRELAS,
                degrau=round(ATE / KY, 2), pes=[*PE[1:], len(cenas) * 2], piso={n: '#%02x%02x%02x%02x' % (*h[1][:3], round(h[1][3] * 255)) for n, h in HORAS.items()})
    (saida / 'egito.mjs').write_text('// Gerado por arte/egito/gerada.py: o que se mexe no Egito, em pontos do quadro (863 × 1823).\nexport const EGITO=' + json.dumps(fora) + ';\n')


if __name__ == '__main__':
    main(sys.argv[1])
