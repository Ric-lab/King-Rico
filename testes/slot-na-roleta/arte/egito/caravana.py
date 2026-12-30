"""A caravana do Egito: cada cavaleiro é uma pintura do gerador de imagem (gerada/cavaleiro-1 e -2.webp, em fundo verde), e o andar é feito em cima dela.

python caravana.py prova.png        # os quadros lado a lado, para conferir

A pintura vira corpo e quatro patas. O passo é o do dromedário: as duas patas do mesmo lado quase juntas, no chão em 62% do tempo, e o joelho só dobra com a pata no ar.
A pata plantada anda para trás em velocidade constante, a mesma com que o grupo atravessa a tela (`caravana`, em vida.mjs), e por isso o pé não escorrega na areia.
Dono, 30/12: "os caras no camelo tão ruim". Os de antes eram bonecos sem rosto, da cor da duna.
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import LinearNDInterpolator

AQUI = Path(__file__).parent / 'gerada'
QUADROS, LADO = 16, 102                         # quadros por passo e o lado de cada quadro na folha
CAIXA = (60, 35, 750, 725)                      # o pedaço da pintura que entra na folha
PISA = .62                                      # parte do passo em que a pata está no chão
PASSADA, ALTURA = 176, 26                       # quanto ela anda no chão e quanto sobe no ar, em pontos da pintura
MARGEM = 60
PESCOCO, RABO, SELA = (512, 372), (158, 335), 330
SOMBRA = ((222, 380), (262, 424), (264, 440), (258, 462), (214, 470), (208, 452), (222, 420))      # entre as coxas a pintura veio esverdeada
EMBAIXO = ((147, 424), (226, 424), (262, 430), (300, 451), (330, 460), (350, 464), (392, 464), (421, 463), (452, 450), (474, 440), (498, 443), (640, 520), (640, 768), (0, 768), (0, 512), (93, 512), (139, 472), (144, 450))
# As juntas de cada pata na pintura; `coxa`: de que altura a que altura ela deixa de seguir o corpo; `lado`: para onde o joelho dobra; `topo`: dali para cima a cor se repete, atrás da barriga.
PATAS = (
    dict(longe=1, fase=.50, quadril=(238, 390), joelho=(217, 566), boleto=(278, 668), meio=232, lado=-1, coxa=(400, 480), caixa=(150, 400, 360, 722), topo=452, luz=.80,
         area=((206, 440), (262, 440), (275, 470), (262, 560), (350, 690), (340, 720), (262, 720), (190, 600), (190, 520), (207, 476))),
    dict(longe=1, fase=.60, quadril=(486, 345), joelho=(521, 566), boleto=(562, 668), meio=482, lado=1, coxa=(400, 480), caixa=(420, 400, 640, 728), topo=456, luz=.84,
         area=((474, 446), (500, 446), (520, 470), (560, 560), (630, 700), (620, 728), (545, 728), (500, 610), (470, 520), (462, 494))),
    dict(longe=0, fase=.0, quadril=(182, 390), joelho=(116, 549), boleto=(83, 664), meio=178, lado=-1, coxa=(392, 486), caixa=(20, 380, 240, 724), topo=0, luz=1,
         area=((146, 380), (236, 380), (228, 420), (214, 470), (205, 477), (190, 520), (180, 600), (150, 724), (20, 724), (20, 640), (80, 545), (108, 508), (138, 472), (143, 450))),
    dict(longe=0, fase=.10, quadril=(455, 340), joelho=(427, 566), boleto=(414, 670), meio=436, lado=1, coxa=(396, 486), caixa=(380, 380, 500, 728), topo=0, luz=1,
         area=((424, 400), (474, 400), (474, 440), (461, 494), (462, 560), (500, 728), (390, 728), (395, 560), (417, 500), (422, 461))),
)


def liga(v, a, b):
    t = np.clip((np.asarray(v, 'f8') - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cima(baixo, folha):
    return folha + baixo * (1 - folha[..., 3:])


def forma(quina, borra=.8):
    m = Image.new('L', (1536, 1536))
    ImageDraw.Draw(m).polygon([(x * 2, y * 2) for x, y in quina], fill=255)
    return cv2.GaussianBlur(np.asarray(m.resize((768, 768), Image.LANCZOS), 'f4') / 255, (0, 0), borra)


def recorta(nome):
    """Tira o fundo verde. A transparência vem de quanto do verde sobra em cada ponto, em proporção, e por isso a sombra no chão também sai. O pelo perde o reflexo do fundo."""
    a = np.asarray(Image.open(AQUI / nome).convert('RGB'), 'f4') / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    maior = np.maximum(r, b)
    alfa = 1 - np.clip(((g - maior) / (g + .02) - .10) / .26, 0, 1)
    cor = a.copy()
    cor[..., 1] = np.minimum(g, np.where(r >= b, b + (r - b) * .60, maior * .97))
    solido = cv2.erode((alfa > .97).astype('u1'), np.ones((3, 3), 'u1')) > 0
    cheio = cv2.GaussianBlur(cor * solido[..., None], (0, 0), 2.5) / (cv2.GaussianBlur(solido.astype('f4'), (0, 0), 2.5)[..., None] + 1e-4)
    cor = np.where(solido[..., None], cor, cheio)
    f = np.dstack([cor * alfa[..., None], alfa]).astype('f4')
    m, y = forma(SOMBRA, 1.5)[..., None], np.mgrid[:768, :768][0][..., None]
    escuro = np.array([.40, .28, .17]) * (1 - .45 * liga(y, 395, 440)) + np.array([.10, .08, .05]) * liga(y, 440, 470)
    return (f * (1 - m) + np.dstack([escuro, np.ones((768, 768))]) * m).astype('f4')


def pe(f):
    """Onde está o pé, medido a partir do meio da passada: para trás no chão e de volta pelo ar. O terceiro número é o casco solto, com a ponta para baixo."""
    f = f % 1
    if f < PISA:
        return PASSADA * (.5 - f / PISA), 0., 0.
    u = (f - PISA) / (1 - PISA)
    return PASSADA * (-.5 + u * u * (3 - 2 * u)), ALTURA * np.sin(np.pi * u) ** 1.1, np.sin(np.pi * u) * (1 if u < .6 else (1 - u) / .4)


def gira(p, c, ang):
    p, k, s = np.asarray(p, 'f8') - c, np.cos(ang), np.sin(ang)
    return np.stack([p[..., 0] * k - p[..., 1] * s, p[..., 0] * s + p[..., 1] * k], -1) + c


def pata(folha, L, f, corpo):
    """Uma pata no momento f do passo: coxa, canela e casco giram nas juntas, e a pintura se dobra em arco, sem quebrar."""
    H, K, F = (np.array(L[k], 'f8') for k in ('quadril', 'joelho', 'boleto'))
    a, b = np.hypot(*(K - H)), np.hypot(*(F - K))
    dx, dy, solto = pe(f)
    H2 = H + corpo
    d = np.array([L['meio'] + dx, F[1] - dy]) - H2
    R = min(np.hypot(*d), (a + b) * .9985)
    base, k = np.arctan2(d[1], d[0]), np.arccos(np.clip((a * a + R * R - b * b) / (2 * a * R), -1, 1))
    K2 = H2 + a * np.array([np.cos(base - L['lado'] * k), np.sin(base - L['lado'] * k)])
    F2 = H2 + R * d / np.hypot(*d)
    ang = lambda p, q: np.arctan2(q[1] - p[1], q[0] - p[0])
    A1, A2 = ang(H2, K2) - ang(H, K), ang(K2, F2) - ang(K, F)
    x0, y0, x1, y1 = L['caixa']
    p = np.stack(np.meshgrid(np.arange(x0, x1 + 1, 7.), np.arange(y0, y1 + 1, 7.)), -1)
    eixo = ((p - F) * ((F - K) / b)).sum(-1)
    q = p + corpo
    for peso, novo in ((liga(p[..., 1], *L['coxa']), gira(p, H, A1) + H2 - H), (liga(eixo + b, -20, 20), gira(p, K, A2) + K2 - K), (liga(eixo, -9, 11), gira(p, F, A2 * .15 + solto * .75) + F2 - F)):
        q = q * (1 - peso[..., None]) + novo * peso[..., None]
    X0, Y0, X1, Y1 = (int(v) for v in (q[..., 0].min(), q[..., 1].min(), q[..., 0].max(), q[..., 1].max()))
    Y, X = np.mgrid[Y0:Y1 + 1:2, X0:X1 + 1:2]
    m = LinearNDInterpolator(q.reshape(-1, 2), p.reshape(-1, 2), fill_value=-99)(X, Y).astype('f4')
    m[..., 1] = np.where((m[..., 1] < L['topo']) & (m[..., 1] > -50), L['topo'], m[..., 1])
    v = cv2.remap(folha, m[..., 0], m[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    o = np.zeros((384, 384 + MARGEM, 4), 'f4')
    sy, sx = Y0 // 2, X0 // 2 + MARGEM // 2
    ya, xa, yb, xb = max(sy, 0), max(sx, 0), min(sy + v.shape[0], o.shape[0]), min(sx + v.shape[1], o.shape[1])
    o[ya:yb, xa:xb] = v[ya - sy:yb - sy, xa - sx:xb - sx]
    return o


def tronco(folha, t, corpo):
    """O corpo sobe e desce pouco, o cavaleiro balança com ele, o pescoço acena e o rabo vai e vem."""
    Y, X = np.mgrid[0:768:2, -MARGEM:768 + MARGEM:2].astype('f8')
    X, Y = X - corpo[0], Y - corpo[1]
    x, y = X, Y
    for c, ang, peso in ((PESCOCO, np.radians(2.6) * np.sin(4 * np.pi * t + .6), liga(X, PESCOCO[0] - 10, PESCOCO[0] + 110)),
                         (RABO, np.radians(6) * np.sin(2 * np.pi * t + 1), liga(-X, -RABO[0] - 4, -RABO[0] + 26) * liga(Y, RABO[1], RABO[1] + 60))):
        k, u, v = ang * peso, x - c[0], y - c[1]
        x, y = c[0] + u * np.cos(k) + v * np.sin(k), c[1] - u * np.sin(k) + v * np.cos(k)
    x = x - 5.5 * np.sin(4 * np.pi * t + 2.2) * liga(-Y, -SELA, -SELA + 240) * (1 - liga(X, PESCOCO[0] - 10, PESCOCO[0] + 60))
    return cv2.remap(folha, x.astype('f4'), y.astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def anda(f):
    corpo = f * (1 - forma(EMBAIXO)[..., None])
    patas = [(L, f * forma(L['area'])[..., None] * np.array([L['luz']] * 3 + [1], 'f4')) for L in PATAS]
    x0, y0, x1, y1 = (round(v / 2) for v in (CAIXA[0] + MARGEM, CAIXA[1], CAIXA[2] + MARGEM, CAIXA[3]))
    saida = []
    for q in range(QUADROS):
        t = q / QUADROS
        sobe = np.array([1.5 * np.sin(4 * np.pi * t), 4. * np.cos(4 * np.pi * t + .4)])
        o = np.zeros((384, 384 + MARGEM, 4), 'f4')
        for L, v in patas[:2]:
            o = cima(o, pata(v, L, t + L['fase'], sobe))
        o = cima(o, tronco(corpo, t, sobe))
        for L, v in patas[2:]:
            o = cima(o, pata(v, L, t + L['fase'], sobe))
        saida.append(cv2.resize(o[y0:y1, x0:x1], (LADO, LADO), interpolation=cv2.INTER_AREA))
    return np.hstack(saida)


def outro(f):
    """O terceiro bicho: a mesma pintura do primeiro, com o pelo mais claro, o colete vinho e a manta verde-azulada."""
    a = np.maximum(f[..., 3:], 1e-4)
    hsv = cv2.cvtColor((f[..., :3] / a).clip(0, 1), cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    y, x = np.mgrid[:768, :768]
    manta = forma(((196, 258), (250, 245), (300, 262), (420, 240), (470, 255), (455, 385), (190, 380))) > .5
    vermelho, azul = manta & ((h < 14) | (h > 330)) & (s > .45), (h > 205) & (h < 265) & (s > .3)
    novo = hsv.copy()
    novo[..., 0] = np.where(vermelho, 172, np.where(azul, 352, h))
    novo[..., 1] = np.where(azul, s * .85, s)
    pelo = ~vermelho & ~azul & (h > 14) & (h < 48) & (s > .18) & ~((y < 235) & (x < 470))
    novo[..., 1] = np.where(pelo, novo[..., 1] * .72, novo[..., 1])
    novo[..., 2] = np.where(pelo, (v * 1.28).clip(0, 1), np.where(azul, (v * 1.1).clip(0, 1), v))
    return np.dstack([cv2.cvtColor(novo.astype('f4'), cv2.COLOR_HSV2RGB) * a, f[..., 3]]).astype('f4')


def folhas():
    """A folha do dia e a da noite, um bicho por linha. À noite só a lua clareia: tudo desce para o azul, e o contorno de cima pega um fio de luz."""
    um, dois = recorta('cavaleiro-1.webp'), recorta('cavaleiro-2.webp')
    f = np.vstack([anda(v) for v in (um, dois, outro(um))])
    m = f[..., 3]
    cor = (f[..., :3] / np.maximum(m[..., None], 1e-4)).clip(0, 1)
    acima = (m - np.roll(cv2.GaussianBlur(m, (0, 0), 1.6), (3, -2), (0, 1))).clip(0, 1)[..., None]
    cinza = cor.mean(2, keepdims=True)
    noite = (cinza * .45 + cor * .55) * np.array([.30, .35, .56]) + np.array([.012, .018, .05]) + acima * np.array([.26, .34, .56]) * .5
    # a folha da noite passa um pouco do contorno: embaixo dela está a do dia, e a beira clara não pode sobrar
    maior = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), 'u1')), (0, 0), .5).clip(0, 1)
    cheia = cv2.GaussianBlur((noite * m[..., None]).astype('f4'), (0, 0), 1.2) / (cv2.GaussianBlur(m, (0, 0), 1.2)[..., None] + 1e-3)
    noite = noite * m[..., None] + cheia * (1 - m[..., None])
    # a sombra no chão, embaixo das patas e um pouco para a direita: o sol vem da esquerda
    y, x = np.mgrid[:m.shape[0], :m.shape[1]] % LADO
    chao = np.exp(-((x - LADO * .54) / (LADO * .27)) ** 2 - ((y - LADO * .972) / (LADO * .022)) ** 2)
    prontas = []
    for v, k, tom, quanto in ((cor, m, (.36, .20, .10), .46), (noite, maior, (.02, .03, .12), .50)):
        s = chao * quanto * (1 - k)
        junto = np.maximum(k + s, 1e-4)
        v = (v.clip(0, 1) * k[..., None] + np.array(tom) * s[..., None]) / junto[..., None]
        prontas.append(Image.fromarray((np.dstack([v, k + s]).clip(0, 1) * 255 + .5).astype('u1')))
    return prontas


if __name__ == '__main__':
    dia, noite = folhas()
    fundo = Image.new('RGB', (dia.width // 2, dia.height * 2), (214, 172, 112))
    for k, folha in enumerate((dia, noite)):
        parte = folha.crop((0, 0, dia.width // 2, dia.height))
        fundo.paste(parte, (0, k * dia.height), parte)
    fundo.save(sys.argv[1])
