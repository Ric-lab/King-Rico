"""Das pinturas do gerador de imagem para o jogo: Paris em cada hora do dia, a praça e as fachadas até o terceiro aro, o que passa na frente das nuvens e as medidas.

python gerada.py saída

As fontes estão em gerada/ (pinturas de 1152 x 1200, que cobrem de 0 a 899 do quadro) e os pedidos feitos ao gerador, em gerada/pedidos.json. Quem pinta é arte/parque/pinta.py.
O gerador entortou a rua: `rua.py` a refez reta de coluna a coluna, e as outras horas foram pintadas em cima dessa.
Diferente de Londres e Nova York, aqui sai tudo pronto: aros.py e chao.py não passam por Paris. As nuvens são as de Londres e o dia corre no mesmo relógio (`cidade`, em vida.mjs).
"""
import importlib.util
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ARTE = Path(__file__).parents[1]
sys.path += [str(ARTE / 'parque'), str(ARTE / 'luz'), str(ARTE.parent)]
import aros                                                     # noqa: E402
import chao                                                     # noqa: E402
from aros import lin, rgb, srgb                                 # noqa: E402
from jogo import TELA, grava, justa, no_quadro, olho, recorta   # noqa: E402
receita = importlib.util.spec_from_file_location('londres', ARTE / 'londres' / 'gerada.py')
londres = importlib.util.module_from_spec(receita)
receita.loader.exec_module(londres)
bordas, no_jogo, sobe, W, H, FUNDO, NUVENS = londres.bordas, londres.no_jogo, londres.sobe, londres.W, londres.H, londres.FUNDO, londres.NUVENS

AQUI = Path(__file__).parent / 'gerada'
ACHATA = .86                                                                 # o gerador alongou a cena: assim o Arco volta à proporção do de verdade e a rua à altura que tinha, acima da roda
P, K = 1152 / W, TELA[0] / W                                                 # pontos da pintura e pontos do jogo por ponto do quadro
PY = P / ACHATA                                                              # e na vertical
ALTO, ATE = round(1200 / PY * TELA[1] / H), round(FUNDO * TELA[1] / H) - 5     # a pintura no jogo e até onde vai a folha de cada hora
FUGA, GUIA = 391 * ACHATA, 660.5 * ACHATA                                                                   # para onde correm as juntas da praça e onde ela começa, no quadro
CORTE, VOLTA = 948, 266                                                      # a fachada: até onde vai a pintada e de quanto em quanto ela se repete dali para baixo, na pintura
BEIRA = {'esq': ((0, 63.9), (692.6, 63.9), (693.4, 75.8), (705.6, 75.8), (706.4, 69.6), (709, 68.4), (713, 66), (720, 65), (801, 65), (833, 64.3), (948, 63.9)),        # onde ela acaba em cada altura
         'dir': ((0, 59), (692.8, 59), (693.8, 71.6), (705.6, 71.6), (706.6, 65), (709, 64), (715, 60.4), (806, 60.8), (833, 59.6), (850, 59.6), (853, 61), (858, 59.6), (948, 59.4))}
POSTES, FERRO = (100.9, 1053.), 4.4                                           # o meio dos postes e a meia largura do ferro
BOLAS = (746.5, 997)
# As horas que entram por cima do sol manso: a pintura e a cor lisa que cobre o piso do jogo, com quanto dela.
HORAS = {
    'noon': ('forte.webp', (255, 250, 232, .06)),
    'dusk': ('ocaso.webp', (70, 22, 88, .30)),
    'night': ('noite.webp', (10, 14, 52, .55)),
    'storm': ('chuva.webp', (10, 14, 52, .58)),
    'dawn': ('aurora.webp', (126, 112, 190, .18)),
}
RUA = [48.4, 462, 766, 105]                                                  # por onde os carros passam, de fachada a fachada
BANDEIRA = [172.5, 346, 44, 76.3]
FAROL = [round(893 / P, 1), round(91 / PY, 1)]                                # a ponta da Torre
APAGADAS = ((416, 598, 13, 22), (385, 643, 9, 24), (442, 670, 15, 22), (472, 670, 10, 22), (472, 632, 10, 20), (713, 651, 16, 27), (667, 542, 13, 15), (707, 542, 10, 15), (659, 657, 16, 22))   # janelas do fundo que a noite deixou no escuro
ACESA = (690, 650, 703, 679)                                                 # e a janela acesa que serve de modelo
abre = lambda nome: np.asarray(Image.open(AQUI / nome).convert('RGB'), 'f4') / 255


def no_lugar(p, base, voltas=5):
    """O gerador devolve a cena uns pontos fora do lugar a cada vez. Aqui cada hora volta para cima da cena de sol, senão a cidade anda quando uma vira a outra.
    As marcas são ladrilhos da própria pintura; vale o que casa com certeza, e o resto vai com os vizinhos."""
    a = bordas(base)
    h, w = p.shape[:2]
    y, x = np.mgrid[:h, :w].astype('f4')
    mapa, pega = np.dstack([x, y]), lambda m, onde: cv2.remap(m, onde[..., 0], onde[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    for volta in range(voltas):
        lado, b, onde = (224, 224, 160, 112, 112)[volta], bordas(pega(p, mapa)), []
        for y0 in range(0, h - lado + 1, lado // 2):
            for x0 in range(0, w - lado + 1, lado // 2):
                j = np.outer(np.hanning(lado), np.hanning(lado)).astype('f4')
                pa, pb = a[y0:y0 + lado, x0:x0 + lado], b[y0:y0 + lado, x0:x0 + lado]
                if pa.std() < .25:
                    continue
                (dx, dy), certeza = cv2.phaseCorrelate(pa, pb, j)
                if certeza > .16 and max(abs(dx), abs(dy)) < (26, 14, 8, 5, 4)[volta]:
                    onde.append((x0 + lado / 2, y0 + lado / 2, dx, dy, certeza))
        onde = np.array(onde)
        print('  marcas', len(onde), 'desvio', np.abs(onde[:, 2:4]).mean(0).round(2), 'maior', np.abs(onde[:, 2:4]).max(0).round(2), flush=True)
        m, peso = np.c_[onde[:, :2], np.ones(len(onde))], onde[:, 4:] ** .5
        ajuste = np.linalg.lstsq(m * peso, onde[:, 2:4] * peso, rcond=None)[0]
        sobra = onde[:, 2:4] - m @ ajuste
        campo, soma = np.zeros((h, w, 2), 'f4'), np.full((h, w), 2e-3, 'f4')
        for (cx, cy, *_, certeza), s in zip(onde, sobra):
            g = np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * (lado * .42) ** 2)) * certeza
            campo += g[..., None] * s.astype('f4')
            soma += g
        mapa = pega(mapa, np.dstack([x, y]) + campo / soma[..., None] + np.dstack([x, y, np.ones_like(x)]) @ ajuste.astype('f4'))
    return cv2.remap(p, mapa[..., 0], mapa[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)


def sem_refletor(p, meio=(577, 640), raio=(74, 88)):
    """Onde o sol nascia, o gerador deixou de noite um refletor solto na fachada. A luz dele sai; as janelas acesas em volta ficam."""
    h, w = p.shape[:2]
    y, x = np.mgrid[:h, :w].astype('f4')
    m = np.clip(2.2 * (1 - np.hypot((x - meio[0]) / raio[0], (y - meio[1]) / raio[1])), 0, 1)
    cinza, c = p.mean(2), lin(p).mean(2)
    calma = cv2.medianBlur(olho(cinza), 41).astype('f4') / 255                # a claridade espalhada, sem as janelas
    janela = nd.gaussian_filter(sobe(cinza - calma, .12, .24), 1.) * (np.hypot((x - 578) / 30, (y - 606) / 32) > 1)
    parede = np.median(p[560:690, 612:655].reshape(-1, 3), 0)                 # a fachada vizinha, no escuro
    traco = (c + .002) / (lin(cv2.GaussianBlur(calma, (0, 0), 6)) + .002)       # os caixilhos e as cornijas continuam
    q = srgb((lin(parede) * np.clip(traco, .3, 1.25)[..., None]).clip(0, 1))
    m = (m * (1 - janela))[..., None]
    return (p * (1 - m) + q * m).astype('f4')


def faixa(p, sol):
    """A faixa branca da rua some em algumas horas. Ela volta no mesmo lugar em todas, na luz que a calçada recebe."""
    z, (h, w) = 4, p.shape[:2]
    risco = np.zeros((12 * z, w * z), 'f4')
    for a in range(82, 1086, 115):
        risco[int(2.6 * z):int(9 * z), int(a * z):int(min(a + 69, w) * z)] = 1
    risco = cv2.resize(risco, (w, 12), interpolation=cv2.INTER_AREA)[..., None]
    for cx in POSTES:
        risco[:, round(cx) - 5:round(cx) + 6] = 0
    q, luz = p.copy(), lin(np.median(p[900:940, 420:560].reshape(-1, 3), 0)) / lin(np.median(sol[900:940, 420:560].reshape(-1, 3), 0))
    acima, abaixo = p[815:818].mean(0), p[838:841].mean(0)
    t = np.linspace(0, 1, 14)[:, None, None]
    limpo = acima * (1 - t) + abaixo * t                                      # a faixa que o gerador pintou sai antes
    pe = np.ones((14, w, 1), 'f4')
    for cx in POSTES:
        pe[:, round(cx) - 6:round(cx) + 7] = 0
    pe[:, :66], pe[:, 1089:] = 0, 0
    q[821:835] = p[821:835] * (1 - pe) + limpo * pe
    luz = .35 * luz + .65 * luz.mean() * np.array([1., .98, 1.02])                # tinta branca não fica azul: perto dela há poste aceso
    branco = srgb((lin(np.array([.93, .93, .95])) * luz).clip(0, 1))
    q[822:834] = q[822:834] * (1 - risco) + branco * risco
    return q.astype('f4')


def lados():
    """A frente da cena, na altura do quadro inteiro e no tamanho do jogo: de que ponto da pintura sai cada ponto da fachada e do poste, e o recorte dos dois."""
    h, w = TELA[1], TELA[0]
    y, x = np.mgrid[:h, :w].astype('f4')
    y, x = (y + .5) / K * PY, (x + .5) / K * P
    v = np.where(y > CORTE, CORTE - VOLTA + (y - CORTE) % VOLTA, y)
    esq = np.interp(v, *zip(*BEIRA['esq'])) - x
    dir_ = np.interp(v, *zip(*BEIRA['dir'])) - (1152 - x)
    fachada = np.clip(np.maximum(esq, dir_) / P * K + .5, 0, 1)
    # o ferro do poste engrossa um pouco perto de quem olha e some atrás do piso
    gordo = np.interp(y, (1180, 1900), (1, 1.7))
    poste, u = np.zeros((h, w), 'f4'), x.copy()
    for cx in POSTES:
        perto = np.abs(x - cx) < 16
        u = np.where(perto, cx + (x - cx) / gordo, u)
        poste = np.maximum(poste, np.clip((FERRO * gordo - np.abs(x - cx)) / P * K + .5, 0, 1))
        for bola in BOLAS:
            poste = np.maximum(poste, np.clip((1 - np.hypot((x - cx) / 11.2, (y - bola) / 9.4)) * 9 / P * K * .8 + .5, 0, 1) * (np.hypot(x - cx, y - bola) < 20))
    vp = np.where(y > 1040, 1040 + (y - 1040) % 60, y)                         # abaixo da última bola o ferro é liso
    return (x, v, fachada), (u, vp, poste)


def frente(p, camada):
    u, v, alfa = camada
    return cv2.remap(p, (u - .5).astype('f4'), (v - .5).astype('f4'), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1), alfa[..., None].astype('f4')


def praca(limpa, k, x, y):
    """A praça da guia até o piso. Da pintura vêm a cor e a luz de cada hora; as juntas são desenhadas, retas e iguais em todas, porque esticar as pintadas deixava as de perto grossas e tortas."""
    guia, longe = GUIA, GUIA - .5 - FUGA
    b = ALTO
    liso = limpa.copy()
    q = limpa[round(guia * k) + 2:b - 7]
    q = np.dstack([cv2.medianBlur(olho(q[..., c]), 41) for c in range(3)]).astype('f4') / 255
    q = cv2.GaussianBlur(cv2.copyMakeBorder(q, 40, 40, 40, 40, cv2.BORDER_REPLICATE), (0, 0), 9)[40:-40, 40:-40]
    liso[round(guia * k) + 2:b - 7], liso[b - 7:] = q, q[-1]
    cor = chao.praca(liso, k, x, y, guia, ALTO / k - 10, FUGA)
    d = (y - FUGA).clip(1)                                                    # quanto abaixo do horizonte: perto de quem olha tudo cresce por igual
    fila = .1394 / longe
    u, v = (x - W / 2) / d * (longe / 87.6), (1 / (longe + .5) - 1 / d) / fila         # a coluna e a fileira de cada laje
    lu, lv = np.abs(u - np.round(u)) * d * 87.6 / longe, np.abs(v - np.round(v)) * fila * d * d
    grossa = .62 * d / longe
    risco = np.maximum(np.clip((grossa - lu) * k + .5, 0, 1), np.clip((grossa * .62 - lv) * k + .5, 0, 1) * (v > .5))
    luz = np.maximum(np.clip((grossa * 1.1 - np.abs((u - np.round(u)) * d * 87.6 / longe - grossa * 2)) * k + .5, 0, 1), np.clip((grossa * .7 - np.abs((v - np.round(v)) * fila * d * d - grossa * 1.3)) * k + .5, 0, 1) * (v > .5))
    sorte = np.random.default_rng(7)
    tom = sorte.normal(0, 1, (40, 60))[np.floor(v).astype(int).clip(0, 39), (np.floor(u).astype(int) + 30).clip(0, 59)]
    veio = np.zeros_like(x)                                                   # a pedra: manchas baixas que acompanham a perspectiva
    for forma, forca in ((3, .5), (9, .32), (26, .18)):
        m = nd.gaussian_filter(sorte.normal(0, 1, (512, 512)).astype('f4'), 2.2, mode='wrap')
        veio += forca * cv2.remap(m / m.std(), ((u * forma * 2.4) % 511).astype('f4'), ((v * forma * 3.2) % 511).astype('f4'), cv2.INTER_LINEAR)
    c = lin(cor) * (1 + .022 * tom + .020 * veio)[..., None]
    c = c * (1 - .50 * risco[..., None]) * (1 + .10 * (luz * (1 - risco))[..., None])
    m = (y > guia)[..., None]
    return np.where(m, srgb(c.clip(0, 1)), limpa).astype('f4')


def cheia(p, camadas):
    """A cena de uma hora na altura do quadro inteiro, sem o piso: a pintura, a praça continuando na perspectiva dela e as fachadas e os postes até atrás do aro."""
    h, w = TELA[1], TELA[0]
    k, x, y = chao.quadro(w, h)
    img = np.zeros((h, w, 3), 'f4')
    img[:ALTO] = no_jogo(p, ALTO)
    # a praça sem fachada nem poste: a cor de dentro vai até a beira
    limpa, a, meio = img.copy(), round(90 * k), 612 * ACHATA
    fatia = slice(round(600 * ACHATA * k), ALTO)
    for lado in (slice(0, a), slice(w - a, w)):
        q = limpa[fatia, a:a * 2] if lado.start == 0 else limpa[fatia, w - a * 2:w - a]
        limpa[fatia, lado] = q[:, ::-1]
    limpa[ALTO - 6:] = limpa[ALTO - 7]
    fundo = praca(limpa, k, x, y)
    fundo[:round(meio * k)] = img[:round(meio * k)]
    passa = (y > meio)[..., None]
    for camada in camadas:
        cor, alfa = frente(p, camada)
        alfa = alfa * passa
        fundo = fundo * (1 - alfa) + cor * alfa
    # a luz do terceiro aro no chão e nos pés que estão atrás dele, como em chao.py
    v = 1000 / (y - 760).clip(20)
    d = (np.hypot((x - W / 2) / W * v, (v - 1.2425) * 2.87) - chao.ARO - chao.MEIA).clip(0)
    luz, g = lin(rgb(aros.LUZ)), ((.55 / (1 + (d / .03) ** 2) + .22 * np.exp(-d / .12)) * (y > 1150))[..., None]
    tudo = srgb((lin(fundo) * (1 + 1.1 * g) + .3 * luz * g ** 1.5).clip(0, 1)).astype('f4')
    tudo[:round(meio * k)] = img[:round(meio * k)]
    return tudo


def piso():
    """O piso cor de vinho de sempre, com os aros acesos, no tamanho do jogo."""
    velho = np.asarray(Image.open(AQUI / 'piso.webp').convert('RGB').resize(TELA, Image.LANCZOS), 'f8') / 255
    coluna = aros.mascara('paris', *TELA) * 0
    fim, y0, alcance = aros.acende(velho, coluna, **aros.JEITO['paris'])
    return fim.astype('f4'), y0, alcance


def uma(nome, sol):
    """Uma hora no lugar da cena de sol, com a faixa da rua. A chuva foi pintada em cima da noite já consertada, então as duas também casam."""
    q = no_lugar(abre(HORAS[nome][0]), sol)
    return faixa(sem_refletor(q) if nome == 'night' else q, sol)


def alinhadas(sol):
    from concurrent.futures import ProcessPoolExecutor
    cv2.setNumThreads(1)
    with ProcessPoolExecutor(3) as juntas:                                    # cada hora leva uns 20 s
        return dict(zip(HORAS, juntas.map(uma, HORAS, [sol] * len(HORAS))))


def corta_nuvem(forte):
    """O que fica na frente das nuvens: a torre, as folhas e as fachadas. No sol forte o céu é azul puro, então o recorte sai da cor dele."""
    n = round(NUVENS * PY) + 4
    q = forte[:n]
    ceu = np.minimum(q[..., 2] - q[..., 0], q[..., 1] - q[..., 0] + .12)
    ceu = sobe(ceu, .10, .26) * sobe(q[..., 2], .45, .62)
    m = 1 - ceu
    m[:, 300:840] = 0                                                         # ali só há céu, e uma nuvem pintada não é frente
    x = np.arange(q.shape[1])[None]
    so = (x < 300) | (x > 984) | ((x > 846) & (x < 940))
    return (cv2.GaussianBlur((m * so).astype('f4'), (0, 0), .5)).clip(0, 1)


def bandeira(saida):
    """A bandeira de sempre, no tamanho em que aparece, e a mesma de noite, na luz dourada que sobe do vão do Arco."""
    f = np.asarray(Image.open(AQUI / 'bandeira.webp').convert('RGBA'), 'f4') / 255
    f = np.dstack([f[..., :3] * f[..., 3:], f[..., 3]])
    f = np.concatenate([cv2.resize(q, (60, 104), interpolation=cv2.INTER_AREA) for q in np.split(f, 24, 1)], 1)
    f[..., :3] /= np.maximum(f[..., 3:], 1e-4)
    y = np.linspace(0, 1, 104)[:, None, None]
    noite = srgb((lin(f[..., :3].clip(0, 1)) * np.array([1.0, .84, .62]) * (.78 + .42 * y)).clip(0, 1))
    for nome, cor in (('roda-france', f[..., :3]), ('roda-france-lit', noite)):
        grava(saida / f'{nome}.webp', Image.fromarray(olho(np.dstack([cor, f[..., 3]]))), 45_000, (90, 86, 82, 78), alpha_quality=90)


def faiscas(noite, quantas=44, levas=4):
    """Pontos da treliça da Torre que cintilam, em levas: os mais claros da pintura da noite, longe uns dos outros."""
    luz = cv2.GaussianBlur(noite.mean(2), (0, 0), 1.)
    ys, xs = np.nonzero(luz[100:712, 750:1018] > .52)                            # até antes do poste e do chão aceso
    sorte, fica = np.random.default_rng(5), []
    for i in sorte.permutation(len(xs)):
        p = (xs[i] + 750, ys[i] + 100)
        if all((p[0] - a) ** 2 + (p[1] - b) ** 2 > 17 ** 2 for a, b in fica):
            fica.append(p)
        if len(fica) == quantas:
            break
    return [[round(a / P, 1), round(b / PY, 1), i % levas] for i, (a, b) in enumerate(fica)]


def main(saida):
    saida = Path(saida)
    sol, camadas = abre('cena.webp'), lados()
    k, x, y = chao.quadro(*TELA)
    chaoA = np.clip((y - chao.beira(x)) * k + .5, 0, 1)[..., None]
    base, y0, alcance = piso()
    fim = cheia(sol, camadas) * (1 - chaoA) + base * chaoA
    grava(saida / 'roda-paris.webp', Image.fromarray(olho(fim)), 200_000, (88, 86, 84, 82, 80, 76))
    cenas = [fim]
    horas = alinhadas(sol)
    folha = justa((0, 0, W, NUVENS))
    corte = corta_nuvem(horas['noon'])
    corte = cv2.resize(corte, (TELA[0], round(len(corte) / PY * K)), interpolation=cv2.INTER_AREA)
    pecas = [[0, 0, 214, NUVENS], [634, 10, 70, NUVENS - 10], [738, 0, 125, NUVENS]]
    capa = lambda p, nome: grava(saida / nome, recorta(p, corte, folha), 60_000, (88, 84, 80, 76), alpha_quality=90)
    capa(fim, 'roda-cover-paris.webp')
    for nome, p in horas.items():
        q = cheia(p, camadas)
        cenas.append(q)
        grava(saida / f'roda-paris-{nome}.webp', Image.fromarray(olho(q[:ATE])), 110_000, (84, 82, 80, 76, 72, 68, 64))
        if nome == 'noon':
            capa(q, 'roda-cover-paris-noon.webp')
        a = 1 - np.clip((y - chao.beira(x) - 1.5) * k + .5, 0, 1)
        f = np.dstack([q, a])[round(chao.TOPO * k):round(chao.FIM * k)]
        f[..., 3] *= np.clip((np.arange(len(f)) + .5) / (3 * k), 0, 1)[:, None]
        f = cv2.resize(f, (chao.LARGA, chao.FIM - chao.TOPO), interpolation=cv2.INTER_AREA)
        grava(saida / f'roda-chao-paris-{nome}.webp', Image.fromarray(olho(f)), 60_000, (82, 78, 74, 70), alpha_quality=80)
    topo = round(chao.LUZ_DO_ARO * k)
    a = np.clip((alcance[topo - y0:] - .04) / .96, 0, 1) * chaoA[topo:, :, 0]
    grava(saida / 'roda-aros-paris.webp', Image.fromarray(olho(np.dstack([fim[topo:], a]))), 90_000, (76, 72, 68), alpha_quality=70)
    bandeira(saida)
    # os postes, que passam na frente dos carros: um desenho por hora, lado a lado, e um poste em cada fileira
    caixas = [justa((cx / P - 9, RUA[1], cx / P + 9, RUA[1] + RUA[3])) for cx in POSTES]
    larga = min(c[2] - c[0] for c in caixas)
    caixas = [(a, b, a + larga, d) for a, b, _, d in caixas]
    ferro = camadas[1][2]
    grava(saida / 'roda-lamp-hours.webp', Image.fromarray(np.concatenate([np.concatenate([np.asarray(recorta(c, ferro, px)) for c in cenas], 1) for px in caixas])), 30_000, (90, 86, 80), alpha_quality=95)
    x0, y0_, x1, y1 = ACESA
    Image.fromarray(olho(horas['night'][y0_:y1, x0:x1])).resize((26, 50), Image.LANCZOS).save(saida / 'roda-lights-paris.webp', quality=88, method=6)
    carros = json.loads((AQUI / 'carros.json').read_text())
    nuvens = json.loads((ARTE / 'cenas' / 'londres.mjs').read_text().split('LONDRES=')[1].rstrip(';\n'))['nuvens']
    pecas_ = dict(bandeira=BANDEIRA, rua=RUA, carros=carros, postes=[no_quadro(px) for px in caixas], farol=FAROL, faiscas=faiscas(horas['night']), janelas=[[round(v / (PY if k % 2 else P), 1) for k, v in enumerate(j)] for j in APAGADAS])
    pecas_['postes'] = [[a, b, round(c - a, 3), round(d - b, 3)] for a, b, c, d in pecas_['postes']]
    fora = dict(nuvens=nuvens, frente=dict(folha=no_quadro(folha)[2:], pecas=pecas), degrau=round(ATE / TELA[1] * H, 2), piso={n: '#%02x%02x%02x%02x' % (*h[1][:3], round(h[1][3] * 255)) for n, h in HORAS.items()}, **pecas_)
    (saida / 'paris.mjs').write_text('// Gerado por arte/paris/gerada.py: o que se mexe em Paris, em pontos do quadro (863 × 1823).\nexport const PARIS=' + json.dumps(fora) + ';\n')


if __name__ == '__main__':
    main(sys.argv[1])
