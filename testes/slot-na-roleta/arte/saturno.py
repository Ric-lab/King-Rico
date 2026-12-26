"""Saturno, o planeta que fica atrás do King na última parada: o globo achatado, com as faixas de nuvem, e os anéis na proporção de verdade entre si.

Raios medidos em km a partir do centro (tabelas de anéis do PDS, Nasa): anel C de 74.491 a 91.975, B até 117.570, Divisão de Cassini até 122.170 e A até 136.780.
Só a distância entre o globo e os anéis encolheu, para as pontas caberem entre as duas colunas.
"""
import numpy as np
from scipy.ndimage import gaussian_filter1d

rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
KM = dict(c=74491, b=91975, cassini=117570, a=122170, fim=136780)
ACHATA = .902                                                            # o raio nos polos é uns 10% menor que no equador
FAIXAS = [(-90, '#a85a30'), (-52, '#cf7f38'), (-40, '#f2b04e'), (-31, '#d9853a'), (-23, '#ffcf78'), (-15, '#f0a544'), (-7, '#ffdf94'), (5, '#ffe6a4'), (11, '#f9b95c'), (18, '#e48c3e'),
          (25, '#ffc66e'), (33, '#e8954e'), (41, '#f8b47c'), (50, '#d98a86'), (59, '#bd86bc'), (69, '#9280da'), (80, '#7b76dc'), (90, '#6a6ad2')]      # o norte azulado é de verdade: a sonda Cassini o fotografou assim


def cores(lat):
    chaves = [k for k, _ in FAIXAS]
    tons = np.array([rgb(c) for _, c in FAIXAS])
    fino = gaussian_filter1d(np.random.default_rng(8).normal(0, 1, 720), 3, mode='nearest')      # riscos finos de nuvem, sempre na direção das faixas
    lat = np.degrees(lat) + 1.1 * np.interp(np.degrees(lat), np.linspace(-90, 90, 720), fino)
    return np.stack([np.interp(lat, chaves, tons[:, i]) for i in range(3)], -1)


def anel(r, perto, longe):
    """Cor e alfa do anel na distância r (em raios do planeta). perto e longe: onde ele começa e acaba."""
    k = lambda km: perto + (km - KM['c']) / (KM['fim'] - KM['c']) * (longe - perto)
    c, b, v, a, f = (k(KM[n]) for n in ('c', 'b', 'cassini', 'a', 'fim'))
    t = ((r - perto) / (longe - perto)).clip(0, 1)
    grao = np.random.default_rng(21).normal(0, 1, 900)
    fio = lambda s: np.interp(t, np.linspace(0, 1, 900), (lambda g: g / g.std())(gaussian_filter1d(grao, s, mode='nearest')))
    liso = lambda x, borda: np.clip((r - x) / borda + .5, 0, 1)
    q = .006
    no_c, no_b, no_v, no_a = (liso(i, q) * (1 - liso(j, q)) for i, j in ((c, b), (b, v), (v, a), (a, f)))
    corte = 1 - .8 * np.exp(-((r - k(133590)) / .005) ** 2)              # a falha de Encke, um fio escuro no anel A
    cor = (rgb('#c07a48') * no_c[..., None] + rgb('#ffdc92') * no_b[..., None] + rgb('#8b4a7c') * no_v[..., None] + rgb('#f5b46c') * no_a[..., None]) / np.maximum(no_c + no_b + no_v + no_a, 1e-3)[..., None]
    cor = cor * (1 + (.085 * fio(7) + .05 * fio(2.4)) * (no_b + .7 * no_a + no_c))[..., None]
    return cor, (no_c * (.36 + .1 * fio(6)) + no_b * .97 + no_v * .12 + no_a * .86 * corte).clip(0, 1)


def pinta(w, h, centro, r, longe, torto=12, abre=15, sol=(-.52, .34, .78), s=2):
    """O planeta e os anéis num quadro w × h: cor e alfa (já com o anel de trás, o globo e o anel da frente, cada um com a sombra do outro).
    torto: quanto o conjunto deita (graus); abre: quanto se vê o anel de cima; longe: até onde o anel vai, em raios do planeta."""
    perto = 1.17
    v, u = (np.mgrid[:h * s, :w * s] + .5) / s
    a, b = np.radians(torto), np.radians(abre)
    x, y = (u - centro[0]) / r, (centro[1] - v) / r
    x, y = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)      # x ao longo dos anéis, y para o polo
    luz = np.array(sol) / np.linalg.norm(sol)
    luz = np.array([luz[0] * np.cos(a) - luz[1] * np.sin(a), luz[0] * np.sin(a) + luz[1] * np.cos(a), luz[2]])
    # Eixos do planeta: X para a direita, P para o polo norte, F para a frente. O olho vê o polo inclinado b graus para cá.
    gira = lambda px, py, pz: (px, py * np.cos(b) + pz * np.sin(b), -py * np.sin(b) + pz * np.cos(b))
    L, V = np.array(gira(*luz)), np.array(gira(0, 0, 1))
    O = gira(x, y, np.zeros_like(x))
    # O globo é um elipsoide de raios 1, ACHATA, 1
    k = np.array([1, 1 / ACHATA, 1])
    A, B, C = sum((V[i] * k[i]) ** 2 for i in range(3)), sum(O[i] * V[i] * k[i] ** 2 for i in range(3)), sum((O[i] * k[i]) ** 2 for i in range(3)) - 1
    delta = B * B - A * C
    t = (-B + np.sqrt(delta.clip(0))) / A
    P = [O[i] + V[i] * t for i in range(3)]
    N = [P[i] * k[i] ** 2 for i in range(3)]
    n = np.sqrt(sum(c * c for c in N))
    claro = sum(N[i] / n * L[i] for i in range(3))
    frente = sum(N[i] / n * V[i] for i in range(3))
    globo = cores(np.arcsin((P[1] / ACHATA).clip(-1, 1)))
    # sombra dos anéis no globo: do ponto, na direção do Sol, onde cruza o plano dos anéis
    q = -P[1] / L[1]
    tapa = np.where(q > 0, anel(np.hypot(P[0] + L[0] * q, P[2] + L[2] * q), perto, longe)[1], 0)
    dia = np.clip((claro + .16) / .82, 0, 1) ** .8 * (1 - .34 * tapa)
    globo = globo * (.46 + .56 * dia)[..., None] * (1 - (1 - dia)[..., None] * (1 - rgb('#ffb0b8')) * .8) + rgb('#c0207a') * (.1 * (1 - dia))[..., None]      # a sombra puxa para o rosa: cinza deixaria o ouro sujo
    globo = globo + rgb('#ff8ad8') * (.38 * np.clip(1 - frente, 0, 1) ** 3 * (x > -.2) * np.clip(x + .2, 0, 1))[..., None]      # a nebulosa rosa bate na beira de cá
    globo = globo + rgb('#fff6da') * (.34 * np.clip(1 - frente, 0, 1) ** 3.2 * np.clip(claro + .1, 0, 1))[..., None]
    no_globo = np.clip(delta * r * s * .5 + .5, 0, 1)
    # Os anéis: onde o olhar cruza o plano do equador
    q = -O[1] / V[1]
    ax, af = O[0] + V[0] * q, O[2] + V[2] * q
    d = np.hypot(ax, af)
    cor, forca = anel(d, perto, longe)
    # sombra do globo nos anéis: daquele ponto até o Sol passa por dentro do planeta?
    B2, C2 = ax * L[0] + af * L[2], ax ** 2 + af ** 2 - 1
    A2 = L[0] ** 2 + (L[1] / ACHATA) ** 2 + L[2] ** 2
    escuro = np.clip((B2 * B2 - A2 * C2) * 26 + .5, 0, 1) * (B2 < 0)
    cor = cor * (1 - .84 * escuro)[..., None] * (.94 + .08 * np.clip(-ax / longe, -1, 1))[..., None] + rgb('#6a24c0') * (.44 * escuro)[..., None]
    atras = forca * (af < 0)
    adiante = forca * (af >= 0)
    soma, tinta = np.zeros_like(x), np.zeros((*x.shape, 3))
    for c, f in ((cor, atras), (globo, no_globo), (cor, adiante)):
        tinta = c * f[..., None] + tinta * (1 - f)[..., None]
        soma = f + soma * (1 - f)
    menor = lambda m: m.reshape(h, s, w, s, -1).mean((1, 3))
    soma, tinta = menor(soma)[..., 0], menor(tinta)
    return (tinta / np.maximum(soma, 1e-4)[..., None]).clip(0, 1), soma
