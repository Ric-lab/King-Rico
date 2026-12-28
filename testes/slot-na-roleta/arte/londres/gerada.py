"""Das pinturas do gerador de imagem para o jogo: Londres em cada hora do dia, o que passa na frente das nuvens, as nuvens soltas, as luzes e as medidas.

python gerada.py saída [prova-da-coluna.png]

As fontes estão em gerada/ (pinturas de 1280 x 960, que cobrem de 0 a 647 do quadro) e os pedidos feitos ao gerador, em gerada/pedidos.json. Quem pinta é arte/parque/pinta.py.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path += [str(Path(__file__).parents[1] / 'parque'), str(Path(__file__).parents[1])]
from jogo import TELA, grava, justa, no_quadro, olho, recorta       # noqa: E402

AQUI = Path(__file__).parent / 'gerada'
W, H, FUNDO = 863, 1823, 900                                               # o quadro do jogo e onde o piso começa
P = 1280 / W                                                                # pontos da pintura por ponto do quadro
RELOGIO = (1069.8, 320.6, 33.)                                              # meio e raio do mostrador, na pintura
RODA = (246., 371.5, 27.5)                                                  # o cubo da roda-gigante no quadro e o raio do aro: lá no fundo, no vão entre a torre de vidro e o King
TELHADO = 398.                                                              # os prédios baixos que ficam na frente do pé dela
RETRATO, GIRA, CLARAO = 1.30, 1.16, 1.5                                     # em raios: meia largura dos retratos de roda.py, até onde vão as cabines e até onde vai o clarão delas
CORES = ('#ff2a8d', '#ff7a2e', '#ffc21f', '#ff5a6e', '#d63dff', '#6a4dff', '#2f9dff', '#8a4bff')      # o neon do aro, na volta
FUGA = (641, 612)                                                           # para onde correm as juntas do calçamento da frente, na pintura
COLUNA = (0, 560, 302, 1380)                                                # o pedaço em que a coluna de baixo foi pintada
SOMBRA, LUZ = (.58, .645, .83), (.84, .79, .77)                              # quanto a pintura da coluna escurece embaixo da bandeira e no resto
# As horas que entram por cima da cena de sol (dono, 27/12: "sol, pôr do sol, noite, chuva, amanhece e sol em várias intensidades"): a pintura, o mostrador do Big Ben
# (claro, tinta, brilho), a cor lisa que cobre o piso do jogo e quanto dela, as pernas da roda-gigante com a névoa nelas, em cima e embaixo, e o limite de peso.
SOL, LUA = ((.95, .93, .87), (.13, .12, .20)), ((1., .95, .70), (.30, .15, .06), .42)
HORAS = {
    'noon': ('forte.webp', SOL, (255, 250, 232, .06), 'fixa-dia', (.42, .60)),
    'dusk': ('ocaso.webp', ((1., .86, .66), (.30, .12, .14), .20), (70, 22, 88, .34), 'fixa-noite', (.30, .50)),
    'night': ('noite.webp', LUA, (13, 20, 64, .45), 'fixa-noite', (.30, .50)),
    'storm': ('chuva.webp', LUA, (13, 20, 64, .45), 'fixa-noite', (.30, .50)),
    'dawn': ('aurora.webp', ((.95, .90, .90), (.16, .13, .24)), (126, 112, 190, .20), 'fixa-dia', (.42, .60)),
}
PREDIO = (98, 296, 226, 610)                                                 # o 30 St Mary Axe na pintura; o meio e a meia largura dele em cada altura, e o que fica na frente do pé
MEIO = ((307, 164), (400, 162.7), (610, 161.5))
MEIA = ((306, .5), (311, 6), (317, 10.5), (327, 16.2), (350, 26.5), (375, 34.5), (400, 40.5), (425, 45), (450, 48.8), (475, 51.2), (500, 52.6), (525, 52.6), (550, 51.2), (575, 48.8), (610, 44.5))
NA_FRENTE_DO_PREDIO = ((98, 601), (123, 601), (124, 579), (163.5, 579), (164.5, 588), (196, 588), (197, 606), (226, 606))
NUVENS = 215                                                                # até onde as nuvens descem no quadro
FRENTE = [[0, 0, 232, 104], [0, 94, 58, 121], [674, 4, 82, 211], [800, 92, 63, 123]]      # bandeirinhas, coluna da esquerda, Big Ben e coluna da direita
CADA_NUVEM = [(174, 14, 404, 134, 6, 6), (1020, 26, 1234, 142, 6, 6), (2, 142, 496, 350, 8, 46), (450, 150, 800, 350, 46, 30), (782, 141, 1276, 350, 40, 8)]
# Qual nuvem, altura, escala, quanto leva para atravessar a tela, em que ponto da travessia começa e quanto se vê dela. As de longe são menores e mais lentas.
VOO = [[3, 128, .42, 150000, .30, .6], [0, 104, .62, 132000, .78, .7], [2, 40, .62, 96000, .47, .9], [1, 18, .8, 84000, .12, .85], [4, 62, .56, 104000, .97, .85]]
abre = lambda nome: np.asarray(Image.open(AQUI / nome).convert('RGB'), 'f4') / 255
sobe = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)


# Pedaços da pintura que servem de marca para pôr uma hora em cima da outra: de uma coluna à outra, e a guia da calçada, embaixo.
MARCAS = ((0, 490, 76, 900), (0, 150, 80, 480), (100, 300, 216, 600), (200, 380, 304, 620), (420, 490, 530, 640), (1000, 230, 1125, 480), (1196, 150, 1280, 480), (1204, 490, 1280, 900), (300, 730, 1000, 870))


def bordas(p):
    g = cv2.GaussianBlur(p.mean(2) * 255, (0, 0), 1.2)
    m = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
    return m / (cv2.GaussianBlur(m, (0, 0), 25) + 4)


def no_lugar(p, base):
    """O gerador devolve a cena uns pontos mais aberta a cada vez. Aqui cada hora volta para cima da cena de sol, senão a cidade anda quando uma vira a outra."""
    a = bordas(base)
    for _ in range(2):
        b, onde = bordas(p), []
        for x0, y0, x1, y1 in MARCAS:
            janela = np.outer(np.hanning(y1 - y0), np.hanning(x1 - x0)).astype('f4')
            (dx, dy), certeza = cv2.phaseCorrelate(a[y0:y1, x0:x1], b[y0:y1, x0:x1], janela)
            onde.append(((x0 + x1) / 2, dx, dy, certeza))
        lados = sorted(o for o in onde[:-1] if o[3] > .15 and abs(o[1]) < 16)
        xs = sorted({o[0] for o in lados})
        media = lambda x, k: sum(o[k] * o[3] for o in lados if abs(o[0] - x) < 4) / sum(o[3] for o in lados if abs(o[0] - x) < 4)
        y, x = np.mgrid[:p.shape[0], :p.shape[1]].astype('f4')
        alto = float(np.mean([o[2] for o in lados]))
        dx, dy = np.interp(x[0], xs, [media(v, 1) for v in xs]).astype('f4'), np.interp(y[:, 0], (450, 800), (alto, onde[-1][2])).astype('f4')
        dx = nd.gaussian_filter1d(dx, 8)
        p = cv2.remap(p, x + dx, y + dy[:, None], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)
    return p


def limpa(p, firme=.13):
    """Tira o prédio que o gerador pôs onde fica a roda-gigante: ali o céu continua liso, de um lado ao outro."""
    y, x = np.mgrid[:p.shape[0], :p.shape[1]].astype('f4')
    e, d = p[:, 304:310].mean(1), p[:, 390:398].mean(1)
    e, d = (nd.gaussian_filter1d(v, 3, axis=0) for v in (e, d))
    t = sobe(x, 308, 392)[..., None]
    t = t * t * (3 - 2 * t)
    onde = sobe(x, 308, 314) * sobe(-x, -392, -386) * sobe(y, 372, 384) * sobe(-y, -TELHADO * P - .7, -TELHADO * P + .7)
    p = p * (1 - onde[..., None]) + (e[:, None] * (1 - t) + d[:, None] * t) * onde[..., None]
    # A fileira de prédios baixos, da torre até o prédio da direita, ganha corpo: é nela que o pé da roda-gigante se esconde.
    p[590:600, 378:400] = p[600:610, 378:400]                                # o telhado do meio vai um pouco mais para a direita, até embaixo do outro pé
    telhado = np.interp(x[0], (302, 397, 398, 408, 409, 428), (TELHADO * P, TELHADO * P, 599, 599, 614, 614))
    corpo = sobe(x, 302, 306) * sobe(-x, -428, -424) * sobe(y - telhado, -.7, .7) * sobe(-y, -645, -640)
    return p * (1 - corpo * np.interp(y, (590, 645), (firme, firme * .45)))[..., None]


def mostrador(p, claro, tinta, brilho=0.):
    """O relógio sem ponteiros: os do jogo andam por cima."""
    cx, cy, raio = RELOGIO
    f = 6
    y, x = (np.mgrid[:90 * f, :90 * f].astype('f4') + .5) / f - 45
    r, a = np.hypot(x, y), np.degrees(np.arctan2(x, -y)) % 30
    a = np.minimum(a, 30 - a)
    volta = np.round(np.degrees(np.arctan2(x, -y)) / 30) % 3
    lado = r * np.sin(np.radians(a))
    risco = lambda d, w: np.clip((w - np.abs(d)) * f + .5, 0, 1)
    traco = np.maximum(risco(r - raio + .6, .55), risco(r - raio * .71, .38))
    traco = np.maximum(traco, np.clip((np.where(volta == 0, 1.5, .8) - lado) * f + .5, 0, 1) * (r > raio * .73) * (r < raio * .93))
    disco = np.clip((raio - r) * f + .5, 0, 1)
    cor = np.array(claro, 'f4') * (1.03 - .10 * sobe(r, 0, raio) - .05 * (y / raio))[..., None]
    cor = cor * (1 - .82 * traco[..., None]) + np.array(tinta, 'f4') * .82 * traco[..., None]
    menor = lambda m: cv2.resize(m.astype('f4'), (90, 90), interpolation=cv2.INTER_AREA)
    disco, cor = menor(disco), menor(cor)
    m = np.float32([[1, 0, cx - 45], [0, 1, cy - 45]])
    alto = p.shape[:2][::-1]
    d, c = cv2.warpAffine(disco, m, alto)[..., None], cv2.warpAffine(cor, m, alto, borderMode=cv2.BORDER_REPLICATE)
    p = p * (1 - d) + c.clip(0, 1) * d
    if brilho:
        yy, xx = np.mgrid[:p.shape[0], :p.shape[1]].astype('f4')
        luz = brilho * np.exp(-(np.maximum(0, np.hypot(xx - cx, yy - cy) - raio * .8) / 34) ** 1.2)[..., None] * (1 - d)
        p = 1 - (1 - p) * (1 - luz * np.array([1., .78, .40], 'f4'))
    return p


def continua(p, alto, molhada=False):
    """O calçamento segue até o piso na perspectiva da própria pintura: as linhas correm para o mesmo ponto (FUGA) e as fileiras têm a mesma fundura.
    Molhado, ele fica num tom só, e os reflexos das janelas descem retos e somem logo."""
    h = p.shape[0]
    fora = np.zeros((alto, p.shape[1], 3), 'f4')
    fora[:h] = p
    y, x = np.mgrid[h - 14:alto, :p.shape[1]].astype('f4')
    base = nd.gaussian_filter1d(p[908:950].mean(0), 24, axis=0)
    raio = FUGA[0] + (x - FUGA[0]) * (930 - FUGA[1]) / (y - FUGA[1])
    cor = cv2.remap(base[None], raio, np.zeros_like(raio), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if molhada:
        chao = base[90:-90]
        calmo = chao[np.argsort(chao[:, 0] - chao[:, 2])[:260]].mean(0) * np.array([.98, .98, .94], 'f4')      # onde não cai reflexo nenhum: o azul da noite
        cor = calmo + np.maximum(base - calmo, 0)[None] * np.exp(-(np.maximum(y - h, 0) / 58) ** 1.3)[..., None]
    cor = cor * (1 - .10 * sobe(y, h, alto))[..., None]
    z, u = 1 / (y - FUGA[1]), (x - FUGA[0]) / (y - FUGA[1])
    fileira, linha = (.002933 - z) / .00053, u / .3513
    dz = np.abs(fileira - np.round(fileira)) * .00053 * (y - FUGA[1]) ** 2      # distância até a junta, em pontos da pintura
    du = np.abs(linha - np.round(linha)) * .3513 * (y - FUGA[1])
    junta = np.maximum(np.clip(1.5 - dz, 0, 1), np.clip(1.5 - du, 0, 1))[..., None]
    cor = cor * (1 - junta * .42)
    passa = sobe(y, h - 14, h - 2)[..., None]
    fora[h - 14:] = np.where(y[..., None] < h, fora[h - 14:] * (1 - passa) + cor * passa, cor)
    return fora


def no_jogo(p, alto):
    """Da pintura para o tamanho do jogo, devolvendo o fio que a redução tira."""
    g = cv2.resize(p, (TELA[0], alto), interpolation=cv2.INTER_AREA)
    return np.clip(g + (g - cv2.GaussianBlur(g, (0, 0), .9)) * .35, 0, 1)


def coluna(fim, prova=None, veste=None):
    """A parte de baixo das colunas, pintada à parte: a esquerda, e a direita no espelho. `veste` põe nela a luz da hora."""
    kx, ky = TELA[0] / W, TELA[1] / H
    x0, y0, x1, y1 = (round(v * k) for v, k in zip(COLUNA, (kx, ky, kx, ky)))
    if prova:                                                               # o retrato que vai para o gerador
        return Image.fromarray(olho(fim[y0:y1, x0:x1])).resize((448, 1216), Image.LANCZOS).save(prova)
    c = cv2.resize(abre('coluna.webp'), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    m = cv2.resize(np.asarray(Image.open(AQUI / 'coluna.png').convert('L'), 'f4') / 255, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)[..., None]
    # A mesma luz do pedaço de cima: logo abaixo da bandeira a pedra está na sombra, e clareia até o pé.
    desce = np.linspace(0, 1, y1 - y0, dtype='f4')[:, None, None]
    c = c * (np.array(SOMBRA, 'f4') * (1 - sobe(desce, .08, .42)) + np.array(LUZ, 'f4') * sobe(desce, .08, .42))
    if veste:
        c = veste(c, COLUNA[1] + desce * (COLUNA[3] - COLUNA[1]))
    y1 = min(y1, fim.shape[0])
    c, m = c[:y1 - y0], m[:y1 - y0]
    fim[y0:y1, x0:x1] = fim[y0:y1, x0:x1] * (1 - m) + c * m
    fim[y0:y1, TELA[0] - x1:TELA[0] - x0] = fim[y0:y1, TELA[0] - x1:TELA[0] - x0] * (1 - m[:, ::-1]) + c[:, ::-1] * m[:, ::-1]
    return fim


def rua_molhada(dia, p):
    """O asfalto molhado perde parte dos reflexos, para continuar rua e não virar rio (dono, 24/12)."""
    y, x = np.mgrid[:p.shape[0], :p.shape[1]].astype('f4')
    seco = cv2.GaussianBlur(dia, (0, 0), 1.2).mean(2, keepdims=True) * np.array([.42, .50, .78], 'f4') * .74
    rua = sobe(y, 742, 752) * sobe(-y, -858, -850) * sobe(x, 70, 74) * sobe(-x, -1210, -1206) * .72
    p = p * (1 - rua[..., None]) + seco * rua[..., None]
    faixa = sobe(dia.min(2), .60, .72) * (rua > .7) * sobe(y, 780, 786) * sobe(-y, -806, -800)
    return p * (1 - faixa[..., None]) + np.array([.60, .65, .80], 'f4') * faixa[..., None]


def hora(dia, nome, ate, alto):
    """A mesma cidade noutra hora. A pintura vai até o degrau, onde a cor lisa do piso começa: quando ela parava no meio da calçada, a emenda aparecia nas telas largas."""
    fonte, relogio, (*cor, quanto), pernas, nevoa = HORAS[nome]
    p, chove = mostrador(limpa(no_lugar(abre(fonte), dia)), *relogio), nome == 'storm'
    if chove:
        p = rua_molhada(dia, p)
    fim = no_jogo(continua(p, alto, chove), ate)
    pedra = (slice(908, 950), slice(10, 52))                                # a pedra da coluna, embaixo da bandeira, nas duas pinturas
    quanta = p[pedra].mean((0, 1)) / dia[pedra].mean((0, 1))

    def veste(c, y):                                                        # da luz da pintura, em cima, até a do piso, no degrau
        desce = sobe(y, 600, FUNDO - 10)
        return c * quanta * (1 - desce) + (c * (1 - quanto) + np.array(cor, 'f4') / 255 * quanto) * desce
    return parada(coluna(fim, veste=veste), pernas, nevoa)


def nuvens(saida):
    """As nuvens pintadas em fundo preto, soltas do fundo e com o pé desmanchado. Devolve o tamanho da folha e onde está cada uma."""
    a = abre('nuvens.webp')
    luz = a.max(2)
    alfa = np.clip((luz - .10) / .55, 0, 1)
    alfa = alfa * alfa * (3 - 2 * alfa)
    sorte = np.random.default_rng(7)
    fiapo = sum(cv2.GaussianBlur(sorte.standard_normal(alfa.shape).astype('f4'), (0, 0), s) * s * f for s, f in ((3, .7), (7, 1.), (15, 1.1), (30, .8)))
    fiapo = np.clip(.5 + fiapo / (4.2 * fiapo.std()), 0, 1)
    fundo_ = np.clip(cv2.distanceTransform((alfa > .5).astype('u1'), cv2.DIST_L2, 5) / 46, 0, 1)      # 0 na beira, 1 no miolo
    alfa = cv2.GaussianBlur(alfa * sobe(fundo_ + fiapo * .95, .50, 1.05), (0, 0), 1.6)
    cor = np.clip(a / np.maximum(luz, .35)[..., None] * (.80 + .20 * luz[..., None]), 0, 1)
    cor = cv2.GaussianBlur(cor, (0, 0), 1.5) * np.array([1., .985, .965], 'f4')
    pecas, linhas = [], []
    for x0, y0, x1, y1, e, d in CADA_NUVEM:
        r = np.dstack([cor, alfa])[y0:y1, x0:x1].copy()
        h, w = r.shape[:2]
        v, u = np.mgrid[:h, :w].astype('f4')
        r[..., 3] *= sobe(-v, -h * .98, -h * .50) * sobe(u, 0, e) * sobe(-u, -w, -w + d)
        linhas.append(r)
    # uma do lado da outra, em meia medida da pintura
    k, larga, alta = .62, 0, 0
    menores = [cv2.resize(r * np.dstack([r[..., 3:]] * 3 + [np.ones_like(r[..., 3:])]), None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for r in linhas]
    larga, alta = sum(m.shape[1] + 2 for m in menores), max(m.shape[0] for m in menores)
    folha, u = np.zeros((alta, larga, 4), 'f4'), 0
    for m in menores:
        folha[:m.shape[0], u:u + m.shape[1]] = m
        pecas.append([u, 0, m.shape[1], m.shape[0]])
        u += m.shape[1] + 2
    folha[..., :3] /= np.maximum(folha[..., 3:], 1e-4)
    grava(saida / 'roda-clouds.webp', Image.fromarray(olho(folha)), 30_000, (84, 80, 76, 70), alpha_quality=85)
    return [larga, alta], pecas


def retrato(nome, meia):
    """Um retrato de roda.py em volta do cubo, até `meia` raios, com a cor já multiplicada pela transparência."""
    a = np.asarray(Image.open(AQUI / f'{nome}.webp').convert('RGBA'), 'f4') / 255
    a[..., :3] *= a[..., 3:]
    n = a.shape[0]
    sobra = round(n * (meia / RETRATO - 1) / 2)
    return np.pad(a, ((sobra, sobra), (sobra, sobra), (0, 0))) if sobra > 0 else a[-sobra:n + sobra, -sobra:n + sobra]


def parada(fim, nome, longe):
    """As pernas da roda-gigante entram na própria pintura, atrás dos prédios baixos, com a névoa da distância mais forte embaixo."""
    kx, ky = TELA[0] / W, TELA[1] / H
    x, y, raio = RODA
    x0, y0, x1, y1 = round((x - RETRATO * raio) * kx), round((y - RETRATO * raio) * ky), round((x + RETRATO * raio) * kx), round((y + RETRATO * raio) * ky)
    a = cv2.resize(retrato(nome, RETRATO), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    a *= sobe(-np.arange(y0, y1) - .5, -TELHADO * ky - .5, -TELHADO * ky + .5)[:, None, None]
    atras = fim[y0:y1, x0:x1]
    nevoa = np.interp(np.linspace(-RETRATO, RETRATO, y1 - y0), (0, RETRATO), longe)[:, None, None]
    fim[y0:y1, x0:x1] = atras * (1 - a[..., 3:]) + (a[..., :3] * (1 - nevoa) + atras * a[..., 3:] * nevoa)
    return fim


def solta(a, lado, longe=0.):
    """Do retrato para o arquivo do jogo: reduz, devolve o fio e separa a cor da transparência. A névoa da distância é o próprio céu da hora aparecendo através da peça."""
    a = cv2.resize(a, (lado, lado), interpolation=cv2.INTER_AREA)
    a = np.clip(a + (a - cv2.GaussianBlur(a, (0, 0), .8)) * .3, 0, 1)
    a[..., :3] = np.clip(a[..., :3] / np.maximum(a[..., 3:], 1e-4), 0, 1)
    a[..., 3] *= 1 - longe
    return Image.fromarray(olho(a))


def acesa(lado=160):
    """A roda acesa: cabines de âmbar com um clarão curto em volta. O neon do aro corre por cima, noutra peça. A luz é de coisa distante (dono, 27/12: "diminuir um pouco o brilho")."""
    a = retrato('gira-noite', CLARAO)
    n = a.shape[0]
    y, x = (np.mgrid[:n, :n].astype('f4') + .5) / n * 2 * CLARAO - CLARAO
    r = np.hypot(x, y)
    vidro = np.maximum(sobe(r, 1.025, 1.035), sobe(-r, -.085, -.08)) * a[..., 3]      # as cabines e o cubo: só eles dão luz
    miolo = cv2.GaussianBlur(sobe(vidro, .5, 1), (0, 0), n / 3 * .017) ** 3
    ouro = np.dstack([np.interp(miolo, (0, .25, .7, 1), v) for v in ((.74, .84, .90, .94), (.36, .52, .68, .78), (.10, .18, .38, .54))]).astype('f4')
    luz = ouro * vidro[..., None]
    a[..., :3] = a[..., :3] * (1 - vidro[..., None] / np.maximum(a[..., 3:], 1e-4)) + luz
    halo = sum(cv2.GaussianBlur(luz, (0, 0), n / 3 * s) * f for s, f in ((.030, .30), (.085, .28)))
    veu = halo.max(2, keepdims=True).clip(0, 1)
    return solta(np.dstack([a[..., :3] + halo * (1 - a[..., 3:]), a[..., 3:] + veu * (1 - a[..., 3:])]), lado)


def neon(lado=160, f=4):
    """O aro aceso (dono, 25/12): um tubo de luz contínuo, com as cores passando de uma para a outra e quatro clarões que correm com ele."""
    n = lado * f
    y, x = (np.mgrid[:n, :n].astype('f4') + .5) / n * 2 * CLARAO - CLARAO
    volta, d = (np.arctan2(x, -y) / (2 * np.pi)) % 1, np.abs(np.hypot(x, y) - 1)
    paleta = np.array([[int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] for c in CORES + CORES[:1]])
    cor = np.dstack([np.interp(volta * len(CORES), np.arange(len(paleta)), paleta[:, k]) for k in range(3)]).astype('f4')
    passa = ((volta * 4) % 1) ** 5 * np.clip((1 - (volta * 4) % 1) * 40, 0, 1)
    fim, alfa = np.zeros_like(cor), np.zeros((n, n, 1), 'f4')
    for c, a in ((cor, .10 * np.exp(-(d / .17) ** 2)), (cor, .28 * np.exp(-(d / .068) ** 2)), (cor * .84, .92 * sobe(-d, -.034, -.022)), (cor + (1 - cor) * .30, .70 * sobe(-d, -.017, -.004)),
                 (np.ones_like(cor), np.exp(-(d / .030) ** 2) * passa * .42)):
        a = a[..., None].astype('f4')
        fim, alfa = c * a + fim * (1 - a), a + alfa * (1 - a)
    return solta(np.dstack([fim, alfa]), lado)


def predio(noite, k=3):
    """As luzes do 30 St Mary Axe (dono, 27/12): os andares acesos por trás dos losangos, em faixas que sobem em caracol, como no prédio de verdade, onde seis poços escuros separam as faixas.
    Três folhas lado a lado: a luz é a mesma, repartida por altura, e no jogo cada uma respira um pouco depois da outra, então a claridade sobe devagar pelo prédio."""
    x0, y0, x1, y1 = PREDIO
    y, x = (np.mgrid[:(y1 - y0) * k, :(x1 - x0) * k].astype('f4') + .5) / k
    y, x = y + y0, x + x0
    meio, meia = np.interp(y, *zip(*MEIO)), np.interp(y, *zip(*MEIA))
    s = (x - meio) / meia
    volta = np.arcsin(s.clip(-1, 1))
    faixa = np.cos(2 * np.pi * ((volta + .0105 * y - 5.09) / (np.pi / 3) - .5))       # 1 no meio da faixa clara, -1 no poço escuro
    # os andares e as janelas de cada um, umas mais fortes que as outras
    sorte = np.random.default_rng(30)
    andar, janela = np.floor((y - 328) / 5.2).astype(int), np.floor((volta + np.pi / 2) / np.radians(7.5)).astype(int)
    forca = sorte.uniform(.45, 1, (70, 30)) * (sorte.random((70, 30)) > .10)
    luz = forca[andar.clip(0, 69), janela.clip(0, 29)] * sobe(np.abs(((y - 328) / 5.2) % 1 - .5) * -1, -.40, -.26)
    luz = luz * sobe(faixa, -.30, .35) * np.cos(volta) ** .55 * sobe(y, 329, 331)
    # a cúpula vira lanterna, e o anel embaixo dela acende
    luz = np.maximum(luz, sobe(-y, -326, -324) * (.05 + .60 * sobe(y, 309, 327) ** 1.6) * np.cos(volta) ** .8)
    luz = np.maximum(luz, np.exp(-((y - 327.4) / 1.1) ** 2) * .95)
    # os losangos da pintura ficam na frente da luz
    g = cv2.GaussianBlur(noite.mean(2), (0, 0), .7)
    trama = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    trama = cv2.resize(sobe(trama, .012, .055)[y0:y1, x0:x1], x.shape[::-1], interpolation=cv2.INTER_CUBIC).clip(0, 1)
    telhado = np.interp(x, *zip(*NA_FRENTE_DO_PREDIO))
    dentro = sobe(-np.abs(s), -.985, -.95) * sobe(-y, -telhado - .4, -telhado + .4)
    luz = cv2.GaussianBlur(luz * (1 - .75 * trama), (0, 0), .5 * k) * dentro
    perto = cv2.GaussianBlur(luz, (0, 0), 2.2 * k) * dentro
    longe = cv2.GaussianBlur(luz, (0, 0), 7 * k) * sobe(-y, -telhado - .4, -telhado + .4)
    ouro = np.dstack([np.interp(luz, (0, .35, .75, 1), v) for v in ((1., 1., 1., 1.), (.62, .77, .89, .95), (.22, .40, .60, .78))])
    alfa = 1 - (1 - luz * .95) * (1 - perto * .34) * (1 - longe * .22)
    cor = np.where((luz > .02)[..., None], ouro, np.array([1., .62, .24], 'f4'))
    folhas = []
    for j in range(3):
        parte = 1 - (1 - alfa) ** ((1 + np.cos(2 * np.pi * (y / 190 - j / 3))) / 3)      # as três, uma por cima da outra, dão a luz inteira em toda altura
        folhas.append(np.dstack([cor * parte[..., None], parte]))
    alto, largo = round((y1 - y0) / P * TELA[1] / H), round((x1 - x0) / P * TELA[0] / W)
    folhas = [cv2.resize(f.astype('f4'), (largo, alto), interpolation=cv2.INTER_AREA) for f in folhas]
    folha = np.hstack(folhas)
    folha[..., :3] = np.clip(folha[..., :3] / np.maximum(folha[..., 3:], 1e-4), 0, 1)
    return Image.fromarray(olho(folha))


def main(saida, prova=None):
    saida = Path(saida)
    dia = mostrador(limpa(abre('cena.webp')), (.95, .93, .87), (.13, .12, .20))
    kx, ky = TELA[0] / W, TELA[1] / H
    piso = cv2.resize(abre('piso.webp'), (TELA[0], TELA[1] - round(640 * ky)), interpolation=cv2.INTER_CUBIC)
    fim = np.zeros((TELA[1], TELA[0], 3), 'f4')
    fim[round(640 * ky):] = piso = piso.clip(0, 1)
    ate = round(FUNDO * ky) - 5
    alto = round(ate / ky * P)
    cima = no_jogo(continua(dia, alto), ate)
    fim[:ate] = cima
    if prova:
        # A pedra laranja de antes, puxada para o mel da pintura, só para o gerador saber onde fica cada peça da coluna.
        for y0, y1, largo in ((641, 1262, 56.5), (1262, 1323, 66.5)):
            y0, y1, largo, novo = round(y0 * ky), round(y1 * ky), round(largo * kx), round(largo * kx * .92)      # o fuste acompanha a largura do que foi pintado em cima
            velha = (piso[y0 - round(640 * ky):y1 - round(640 * ky), :largo] * np.array([.86, .86, .90], 'f4')) ** 1.12
            velha = cv2.resize(velha, (novo, y1 - y0), interpolation=cv2.INTER_AREA)
            fim[y0:y1, :novo], fim[y0:y1, -novo:] = velha, velha[:, ::-1]
        return coluna(fim, prova)
    fim, cena = parada(coluna(fim), 'fixa-dia', (.42, .60)), abre('cena.webp')
    grava(saida / 'roda-london.webp', Image.fromarray(olho(fim)), 190_000, (88, 86, 84, 82, 80, 76))
    # O que passa na frente das nuvens: uma folha só, da largura do quadro, e no jogo só entram os pedaços que elas atravessam. Uma para o sol manso, outra para o sol forte.
    folha = justa((0, 0, W, NUVENS))
    frente = np.asarray(Image.open(AQUI / 'frente.png').convert('L'), 'f4') / 255
    frente = cv2.resize(frente, (TELA[0], round(frente.shape[0] / P * ky)), interpolation=cv2.INTER_AREA)
    capa = lambda p, nome: grava(saida / nome, recorta(p, frente, folha), 40_000, (88, 84, 80, 76), alpha_quality=90)
    capa(fim, 'roda-cover-london.webp')
    for nome in HORAS:
        p = hora(cena, nome, ate, alto)
        grava(saida / f'roda-london-{nome}.webp', Image.fromarray(olho(p)), 100_000, (84, 82, 80, 76, 72, 68))
        if nome == 'noon':
            capa(p, 'roda-cover-london-noon.webp')
    pecas = nuvens(saida)
    grava(saida / 'roda-eye.webp', solta(retrato('gira-dia', GIRA), 128, .44), 60_000, (90, 86, 82), alpha_quality=92)
    grava(saida / 'roda-eye-lit.webp', acesa(), 60_000, (88, 84, 80), alpha_quality=90)
    grava(saida / 'roda-neon.webp', neon(), 40_000, (86, 82, 78), alpha_quality=88)
    grava(saida / 'roda-gherkin.webp', predio(no_lugar(abre('noite.webp'), cena)), 40_000, (88, 84, 80), alpha_quality=92)
    x, y, r = RELOGIO
    fora = dict(nuvens=dict(folha=pecas[0], pecas=pecas[1], voo=VOO), frente=dict(folha=no_quadro(folha)[2:], pecas=FRENTE), roda=[*RODA[:2], *(round(2 * RODA[2] * m, 2) for m in (GIRA, CLARAO)), TELHADO],
                predio=[round(v / P, 2) for v in (PREDIO[0], PREDIO[1], PREDIO[2] - PREDIO[0], PREDIO[3] - PREDIO[1])],
                relogio=[round(v / P, 2) for v in (x, y, r)], degrau=round(ate / ky, 2), piso={n: '#%02x%02x%02x%02x' % (*h[2][:3], round(h[2][3] * 255)) for n, h in HORAS.items()})
    (saida / 'londres.mjs').write_text('// Gerado por arte/londres/gerada.py: o que se mexe em Londres, em pontos do quadro (863 × 1823).\nexport const LONDRES=' + json.dumps(fora) + ';\n')


if __name__ == '__main__':
    main(*sys.argv[1:3])
