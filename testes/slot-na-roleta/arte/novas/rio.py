import numpy as np
from clay import Clay, painted

U = lambda y: 1823 - y
TARDE = [((-420, -470, 380), '#fff0cf', 2.7), ((420, -160, 220), '#ffc98a', .9)]      # a luz vem da esquerda, com um resto de sol da direita


def cristo(path):
    """Cristo Redentor em metros, em pedra-sabão: braços abertos, mangas caídas, túnica em pregas, manto em diagonal, cabelo e barba; embaixo, o pedestal e o mirante."""
    reset()
    k = Clay()
    A, B, C = '#f4eee0', '#d9ceb8', '#fffaf0'                             # corpo, prega funda e aresta de luz
    k.cone((0, 0, .8), (0, 0, 10), 4.0, 3.5, B, 0, flat=.72)
    k.cone((0, 0, 9), (0, 0, 19.5), 3.45, 3.25, B, 1.6, flat=.72)
    k.ball((0, -.1, 21.2), (3.7, 2.45, 3.2), A, 1.8)
    for s in (-1, 1):
        k.cone((s * 2.4, 0, 23.1), (s * 12.7, 0, 22.8), 1.65, .95, A, 1.2)          # braço
        for i in range(22):                                              # manga: pano pendurado no braço, que encurta liso até a mão
            t = i / 21
            x, solta = 3.0 + 9.3 * t, 5.4 * (1 - t) ** 1.15 + 1.35
            k.cone((s * x, -.1, 23.1), (s * x, -.1, 23.1 - solta), 1.0 - .2 * t, .5, A, .5, B, flat=.8)
        for i in range(6):                                               # pregas da manga
            t = i / 5.6
            x, solta = 3.6 + 8.4 * t, 5.2 * (1 - t) ** 1.15 + 1.1
            k.tube([(s * x, -1.05 + .3 * t, 23.7), (s * (x + .2), -1.25 + .45 * t, 23.1 - solta * .5), (s * (x + .1), -.85 + .3 * t, 23.1 - solta)], (.2, .3, .16), C, .3)
        k.ball((s * 13.95, -.1, 22.75), (1.1, .42, .6), A, .35)          # mão aberta
        k.tube([(s * 13.4, -.35, 23.), (s * 13.95, -.5, 23.5)], (.25, .16), A, .2)
        for z in (22.95, 22.6):
            k.tube([(s * 14.5, -.1, z), (s * 15.3, -.15, z)], (.25, .16), A, .2)
    for i in range(13):                                                  # pregas da túnica, da cintura ao pé
        a = pi * (1.03 + .94 * i / 12)
        r = lambda q, h: ((q + .1 * sin(i * 2.1 + h)) * cos(a), q * .74 * sin(a), h)
        fat = .46 + .2 * (i % 3 == 0)
        k.tube([r(3.0, 18.6), r(3.25, 13), r(3.55, 7), r(4.0, .9)], (.24, .4, fat, fat * 1.2), A, .3, C if i % 2 else A)
    for i in range(6):                                                   # manto: desce do ombro esquerdo dele, cruza o corpo e cai até perto do pé
        q = i / 5
        k.tube([(3.3 - .9 * q, -1.45, 24.1 - .2 * q), (2.3 - 1.3 * q, -2.6 - .15 * q, 21.2 - 1. * q), (.6 - 1.5 * q, -3., 17.6 - 1.7 * q), (-1.6 - 1.1 * q, -2.75 + .2 * q, 13.4 - 1.6 * q), (-2.5 - .8 * q, -2.6 + .7 * q, 8.6 - 1.6 * q), (-2.7 - .9 * q, -2.6 + .8 * q, 4.4 - 1.2 * q)],
               (.28, .42, .5, .52, .5, .24), C if i % 2 else A, .3, A)
    k.cone((0, .1, 23.8), (0, -.1, 26.4), 1.5, 1.35, A, .8)              # pescoço, cabeça baixa, cabelo e barba
    k.ball((0, -.62, 28.1), (1.4, 1.5, 1.9), C, .35)
    k.ball((0, .3, 28.5), (1.75, 1.6, 1.85), B, .3)
    for s in (-1, 1):
        for i in range(3):
            k.tube([(s * .12, -1.1 + .5 * i, 30.2 - .1 * i), (s * (1.3 + .1 * i), -1. + .5 * i, 29.4), (s * (1.55 + .1 * i), -.72 + .5 * i, 27.7), (s * (1.45 + .12 * i), -.75 + .4 * i, 26.), (s * (1.75 + .1 * i), -.95 + .45 * i, 24.7)], (.26, .38, .42, .4, .26), B if i % 2 else A, .28, A)
        k.ball((s * .56, -2.02, 28.35), (.4, .3, .2), B, .16, cut=True)
        k.tube([(s * .22, -2.08, 28.72), (s * .62, -2.06, 28.84), (s * 1.02, -1.72, 28.68)], (.13, .15, .08), C, .1)
    k.tube([(0, -2.08, 28.75), (0, -2.36, 28.1), (0, -2.42, 27.85)], (.15, .2, .25), C, .14)
    k.ball((0, -1.62, 26.75), (.95, .72, 1.05), B, .3)
    k.tube([(-.62, -1.98, 27.35), (0, -2.24, 27.5), (.62, -1.98, 27.35)], (.16, .22, .16), B, .1)
    v, f, tone = k.mesh(float(os.environ.get('PASSO', .125)))
    painted('pedra', v + np.array([0, 0, 8.4]), f, tone, rough=.6, coat=.05)
    base, rail = Mesh(), Mesh()
    for w, a, b, t in ((5.4, 7.7, 8.7, 1), (4.7, 1.4, 7.9, .97), (5.6, .5, 1.5, 1)):
        base.box(-w, w, -w * .86, w * .86, a, b, t)
    base.lathe([(7.2, -3.4), (7.2, .1), (7.5, .1), (7.5, .5), (.1, .55)], 0, 0, 64)
    for i in range(40):                                                  # guarda-corpo do mirante
        a = tau * i / 40
        rail.beam((7.1 * cos(a), 7.1 * sin(a), .5), (7.1 * cos(a), 7.1 * sin(a), 1.7), .13, .13, 6)
        b = tau * (i + 1) / 40
        rail.beam((7.1 * cos(a), 7.1 * sin(a), 1.75), (7.1 * cos(b), 7.1 * sin(b), 1.75), .2, .2, 6)
    base.make('pedestal', material('pedestal', '#d8c0a2', .8, mottle=.4, second='#b3967c', scale=.4))
    rail.make('guarda', material('guarda', '#fff4dc', .6))
    ambient('#9fcaff', '#ffdcae', .42)
    light('SUN', (-330, -260, 230), (0, 0, 0), '#fff3dc', 2.5, .03)
    light('SUN', (300, 40, 130), (0, 0, 0), '#ffc27a', 1.4, .05)
    shoot(path, (1000, 1240), (-34, -400, 8), (0, 0, 18.4), ortho=33.5, samples=40)


MAR = 338                                                                # a linha da água na baía


def janela(path, x0, y0, x1, y1, **k):
    """Fotografa só um pedaço do quadro, três vezes maior que o lugar dele."""
    x, y = (x0 + x1) / 2, U((y0 + y1) / 2)
    shoot(path, ((x1 - x0) * 3, (y1 - y0) * 3), (x, -3000, y), (x, 0, y), ortho=x1 - x0, **{'samples': 40, **k})


def rochedo(nome, x, y, pe, topo, perfil, tons, verde, semente, mato=.13, fundo=.8, relevo=1.):
    """Morro de granito liso em pixels do quadro. perfil: (altura de 0 a 1, quanto abre para a esquerda, quanto abre para a direita), do pé ao alto.
    A pedra tem poucas manchas escorridas; o verde é só pintura rala no pé e no alto, sem árvore nenhuma."""
    from scipy.interpolate import PchipInterpolator
    q = np.array(perfil, float)
    s = np.r_[0, np.cumsum(np.hypot(np.diff(q[:, 0]) * (pe - topo), np.diff(q[:, 1:].mean(1))))]
    n, m = 240, 120
    t, esq, dir_ = PchipInterpolator(s, q)(np.linspace(0, s[-1], m)).T
    a = np.linspace(0, tau, n, endpoint=False)
    t, a = t[:, None] + 0 * a, a + 0 * t[:, None]
    abre = np.where(np.cos(a) > 0, dir_[:, None], esq[:, None])
    N = np.vectorize(lambda u, v, w: noise.noise(Vector((u, v, w))), otypes=[float])
    c, z, k = np.cos(a), np.sin(a), semente
    gomo = 1 + relevo * (.06 * N(c * 1.2 + k, z * 1.2, t * 1.9 + k) - .05 * np.abs(N(c * 2.3 + k, z * 2.3, t * 1.7 + 4)) + .015)
    v = np.stack([x + abre * c * gomo, y + (esq + dir_)[:, None] / 2 * fundo * z * gomo, U(pe) + (pe - topo) * t], -1)
    onde = np.clip(.5 + 1.9 * N(c * 1.9 + k, z * 1.9, t * 2.3 + 7), 0, 1)       # a mancha escorre só em alguns trechos do paredão
    veio = np.clip(.1 + 2. * N(c * 5.2 + k + .5 * t, z * 5.2, t * 1.1 + 9), 0, 1) * onde
    claro, escuro, folha, folha2 = (np.array(srgb(h)[:3]) for h in (*tons, *verde))
    g = np.clip(.95 * veio + .5 * N(c * 2.4, z * 2.4 + k, t * 3.4) + .08, 0, 1)[..., None]
    pedra = claro * (1 - g) + escuro * g
    borda = mato * (1 + 1.3 * N(c * 2.2 + k, z * 2.2, t * 1.5 + 2) + .35 * N(c * 7, z * 7, t * 6 + k))
    raso = np.gradient(v[..., 2], axis=0) / np.maximum(np.hypot(np.gradient(v[..., 0], axis=0), np.gradient(v[..., 1], axis=0)), 1e-6)      # quase deitado: o alto do morro
    alto = np.clip((.5 - np.abs(raso)) * 5, 0, 1) * (t > .8)
    g = np.clip(np.maximum(np.clip((borda - t) * 26, 0, 1), alto), 0, 1)[..., None]
    h = np.clip(.5 + 1.2 * N(c * 4, z * 4 + k, t * 4), 0, 1)[..., None]
    tom = pedra * (1 - g) + (folha * h + folha2 * (1 - h)) * g
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
    painted(nome, v.reshape(-1, 3), np.array(f), tom.reshape(-1, 3), rough=.92, coat=0.)


def cupula(esq, dir_, cheio=2.4):
    """Perfil de morro redondo; cheio maior deixa o alto mais chato e os lados mais em pé."""
    return [(t, esq * (1 - t ** cheio) ** .62, dir_ * (1 - t ** cheio) ** .62) for t in (0, .12, .25, .4, .55, .68, .8, .89, .95, .985, 1)]


def ceu_aberto(chao='#ffdcb0', forca=.55):
    ambient('#a9d4ff', chao, forca)
    for at, color, power in TARDE:
        light('SUN', at, (0, 0, 0), color, power, .05)


def corcovado(path):
    """O Corcovado lá longe, entre morros redondos: um lado cai a pique, o outro desce comprido."""
    reset()
    pedra, verde = ('#d3bcb0', '#a8949a'), ('#7cbf7c', '#57a578')
    rochedo('corcovado', 648, 60, MAR + 3, 246, [(0, 62, 170), (.15, 58.5, 146), (.3, 53.5, 119), (.45, 47, 92), (.6, 39, 67), (.72, 31.5, 48), (.82, 24, 33), (.9, 17, 21), (.955, 11.5, 13), (.985, 7, 7.5), (1, 0, 0)], pedra, verde, 5.3, .42, .6)
    for k, (x, y, topo, esq, dir_, mato) in enumerate(((556, 10, 303, 74, 66, 1.4), (764, 20, 292, 74, 92, .8), (850, 70, 268, 76, 90, .6), (480, 60, 311, 62, 60, 1.6))):
        rochedo(f'morro{k}', x, y, MAR + 3, topo, cupula(esq, dir_, 2.1), pedra, verde, 2.1 + 3.7 * k, mato, .6)
    ceu_aberto('#cfe6d0')
    janela(path, 440, 236, 864, 344)


def pao(path):
    """Pão de Açúcar e Morro da Urca: o monólito alto, com a face da esquerda quase em pé, o alto redondo e o ombro que desce para o mar; ao lado, o morro baixo e largo. Uma estação do bondinho em cada um."""
    reset()
    granito, mata = ('#e2d5cc', '#857e8e'), ('#6dbb52', '#3f9a4c')
    rochedo('acucar', 228, 40, MAR + 4, 211, [(0, 47, 70), (.08, 45.5, 64), (.2, 44.5, 58), (.35, 43, 52.5), (.5, 41, 47.5), (.63, 38, 42), (.75, 33.5, 35.5), (.845, 27.5, 28.5), (.915, 21, 21.5), (.962, 14.5, 14.5), (.99, 7.5, 7.5), (1, 0, 0)],
            granito, mata, 1.7, .1)
    rochedo('urca', 84, -30, MAR + 4, 277, cupula(98, 80, 2.3), granito, mata, 6.4, .26)
    rochedo('sela', 166, 10, MAR + 4, 319, cupula(44, 38, 2.), granito, mata, 3.3, 3.)      # a mata rala que liga os dois
    m = {n: Mesh() for n in ('casa', 'teto', 'vao')}
    for x0, x1, chao, y0, y1, boca in ((214, 243, 213.5, 28, 50, 1), (66, 97, 279.5, -44, -18, 0)):      # estações: laje, teto largo e a boca por onde o bondinho entra
        m['casa'].box(x0, x1, y0, y1, U(chao + 2), U(chao - 12))
        m['teto'].box(x0 - 3, x1 + 3, y0 - 3, y1 + 3, U(chao - 12), U(chao - 15))
        u0, u1 = (x0 - .4, x0 + 13) if boca else (x1 - 13, x1 + .4)
        m['vao'].box(u0, u1, y0 - .5, y1 - 6, U(chao - .5), U(chao - 10.5))
        for i in range(3):
            u = (x0 + 16.4 + i * 4.8) if boca else (x1 - 16.6 - i * 5)
            m['vao'].box(u - 1.5, u + 1.5, y0 - .5, y0 + 2, U(chao - 4), U(chao - 9))
    for n, look in dict(casa=dict(color='#fffaf0', rough=.7), teto=dict(color='#f0503a', rough=.6), vao=dict(color='#3f5f96', rough=.7)).items():
        m[n].make(n, material(n, **look))
    ceu_aberto()
    janela(path, 0, 190, 340, 350)


def cidade(path):
    """Os prédios claros da orla, bem ao longe, no pé do Corcovado."""
    reset()
    rnd = random.Random(12)
    looks = dict(creme=dict(color='#fff0cf', rough=.8), rosa=dict(color='#ffc9ae', rough=.8), branco=dict(color='#ffffff', rough=.8), azul=dict(color='#bfe0f2', rough=.8), janela=dict(color='#7fa6cc', rough=.6))
    m, x = {n: Mesh() for n in looks}, 452
    while x < 880:
        w, h = rnd.uniform(9, 17), rnd.choice((12, 15, 18, 22, 26, 30)) * rnd.uniform(.9, 1.1)
        y = rnd.uniform(-20, 6)
        m[rnd.choice(('creme', 'rosa', 'branco', 'azul'))].box(x, x + w, y, y + 14, U(MAR + 2), U(MAR - h))
        for i in range(int(h // 4.4)):
            z = U(MAR - h + 3.4 + i * 4.4)
            m['janela'].box(x + 1.6, x + w - 1.6, y - .5, y + 1, z - .9, z + .9)
        x += w + rnd.uniform(-.5, 1.6)
    for n, look in looks.items():
        m[n].make(n, material(n, **look))
    ceu_aberto()
    janela(path, 440, 300, 864, 344)


def maracana(path):
    """O Maracanã em metros, visto um pouco de cima: colunas que abrem no alto, parede azul, a cobertura branca em anel e, dentro, a arquibancada amarela e azul em volta do gramado."""
    reset()
    A, B, N = 158, 139, 52
    m = {n: Mesh() for n in ('branco', 'azul', 'teto', 'nervura', 'amarelo', 'cadeira', 'claro', 'grama', 'grama2', 'linha', 'vao', 'ouro', 'pista')}
    P = lambda a, r, z: (A * r * cos(a), B * r * sin(a), z)
    def anel(nome, perfil, n=208, liso=True, onda=None):
        """Superfície que dá a volta no estádio: perfil é (raio de 0 a 1, altura)."""
        pts = [P(tau * i / n, r, z + (onda(tau * i / n, r) if onda else 0)) for r, z in perfil for i in range(n)]
        m[nome].add(pts, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(perfil) - 1) for i in range(n)], liso)
    anel('azul', [(.95, 0), (.95, 46)])
    for z0, z1, r in ((0, 3, 1.035), (15.5, 18.5, 1.), (30, 33, 1.005)):                       # as três lajes que contornam a parede
        anel('branco', [(.94, z0), (r, z0), (r, z1), (.94, z1)], liso=False)
    for k in range(N):                                                   # colunas: finas embaixo, abrem para fora no alto e seguram a cobertura
        a = tau * (k + .5) / N
        lado = Vector((-A * sin(a), B * cos(a), 0)).normalized() * 2.7
        perfil = [(.94, 0), (1.03, 0), (1.012, 30), (1.06, 47), (.94, 47)]
        f, t = ([Vector(P(a, r, z)) + lado * s for r, z in perfil] for s in (-1, 1))
        n = len(perfil)
        m['branco'].add(f + t, [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    dobra = lambda a, r: 2.6 * abs(sin(a * N / 2)) * min(1, max(0, (1.09 - r) * 6)) * min(1, max(0, (r - .58) * 8))
    anel('teto', [(1.03, 46), (1.09, 46.5), (1.09, 49.5), (1.03, 53), (.95, 57), (.86, 60), (.77, 61), (.68, 60), (.6, 57.5), (.6, 55)], 416, onda=dobra)
    anel('teto', [(.6, 55), (1.03, 46)], onda=None)
    for k in range(N):                                                   # nervuras da cobertura
        a = tau * k / N
        arco = [(1.09, 49.8), (1.03, 53.3), (.95, 57.3), (.86, 60.3), (.77, 61.3), (.68, 60.3), (.6, 57.8)]
        for (r0, z0), (r1, z1) in zip(arco, arco[1:]):
            m['nervura'].beam(P(a, r0, z0), P(a, r1, z1), .75, .75, 6)
    for nome, r, z, gros in (('azul', 1.092, 48, 1.7), ('azul', .6, 56, 1.9)):
        for i in range(156):
            m[nome].beam(P(tau * i / 156, r, z), P(tau * (i + 1) / 156, r, z), gros, gros, 8)
    anel('amarelo', [(.95, 47), (.8, 40)])                               # arquibancada em três lances, rasa para o gramado aparecer
    anel('claro', [(.8, 40), (.795, 37)])
    anel('cadeira', [(.795, 37), (.67, 31)])
    anel('claro', [(.67, 31), (.665, 28.5)])
    anel('amarelo', [(.665, 28.5), (.6, 26)])
    anel('pista', [(.6, 26), (.001, 26)])
    for k in range(26):                                                  # corredores
        a = tau * (k + .5) / 26
        for (r0, z0), (r1, z1) in (((.94, 47), (.803, 40.6)), ((.79, 37.2), (.675, 31.6))):
            m['claro'].beam(P(a, r0, z0), P(a, r1, z1), .9, .9, 6)
    for i in range(10):                                                  # gramado em faixas, com as linhas do campo
        m['grama' if i % 2 else 'grama2'].box(-70 + i * 14, -56 + i * 14, -58, 58, 24, 26.6)
    linha = lambda *pts: [m['linha'].beam((*p, 27), (*q, 27), .8, .8, 6) for p, q in zip(pts, pts[1:])]
    linha((-64, -52), (64, -52), (64, 52), (-64, 52), (-64, -52))
    linha((0, -52), (0, 52))
    linha(*[(15 * cos(tau * i / 32), 15 * sin(tau * i / 32)) for i in range(33)])
    for s in (-1, 1):
        linha((s * 64, -28), (s * 45, -28), (s * 45, 28), (s * 64, 28))
    y = -B * 1.035                                                       # a entrada, com o arco azul e a escada
    m['branco'].box(-21, 21, y - 9, y + 12, 0, 25)
    m['ouro'].box(-22.5, 22.5, y - 10.5, y + 12, 25, 27.6)
    for s in (-1, 0, 1):
        c = s * 12.5
        m['vao'].prism([(c - 4.6, 0), (c + 4.6, 0)] + [(c + 4.6 * cos(pi * i / 14), 14 + 4.6 * sin(pi * i / 14)) for i in range(15)], y - 9.6, y - 4)
    m['branco'].box(-26, 26, y - 16, y, 0, 1.6)
    for n, look in dict(branco=dict(color='#fffaf0', rough=.6), azul=dict(color='#3f86d8', rough=.5), teto=dict(color='#ffffff', rough=.5), nervura=dict(color='#b9cfe8', rough=.5), amarelo=dict(color='#ffcb2e', rough=.7),
                        cadeira=dict(color='#2a68d4', rough=.7), claro=dict(color='#fff6e4', rough=.7), grama=dict(color='#43bd4d', rough=.9), grama2=dict(color='#66d15a', rough=.9), linha=dict(color='#ffffff', rough=.7),
                        vao=dict(color='#234f9c', rough=.6), ouro=dict(color='#ffc63a', rough=.4), pista=dict(color='#d8c4a6', rough=.9)).items():
        m[n].make(n, material(n, **look))
    ambient('#cfe4ff', '#ffe6c8', .62)
    for at, color, power in TARDE:
        light('SUN', at, (0, 0, 0), color, power, .04)
    e = radians(23)
    shoot(path, (1080, 680), (0, -900 * cos(e), 26 + 900 * sin(e)), (0, 0, 26), ortho=360, samples=40)


def casario(path):
    """Sobrados coloridos da Lapa, no fim dos Arcos: o bonde chega na altura do segundo andar do primeiro deles."""
    reset()
    pe, m = 449, {n: Mesh() for n in ('amarelo', 'azul', 'rosa', 'branco', 'telha', 'folha')}
    for cor, x0, x1, topo, andares in (('amarelo', 499, 535, 316, 4), ('rosa', 566, 602, 330, 3), ('azul', 534, 567, 344, 3)):
        m[cor].box(x0, x1, .4 * (cor == 'azul'), 30, U(pe), U(topo))
        m['branco'].box(x0 - 1.4, x1 + 1.4, -2, 31, U(topo + 4), U(topo))
        m['telha'].box(x0 - 3, x1 + 3, -4, 34, U(topo), U(topo - 3))
        m['telha'].box(x0 - 2, x1 + 2, -3, 33, U(topo - 3), U(topo - 12), .5)
        m['branco'].box(x0 - .8, x1 + .8, -1.4, 3, U(pe), U(pe - 5))
        for s in (x0 + .9, x1 - .9):
            m['branco'].box(s - 1.3, s + 1.3, -1, 3, U(pe), U(topo))
        alto = (pe - topo - 8) / andares
        for i in range(andares):
            z = U(pe - 4) + i * alto
            if i:
                m['branco'].box(x0, x1, -1.2, 3, z - 1.6, z)
            for u in (.3, .7):
                c, w, h = x0 + (x1 - x0) * u, 3.7, alto * (.66 if i else .74)
                arco = lambda w, h, z0: [(c - w, z0), (c + w, z0)] + [(c + w * cos(pi * k / 10), z0 + h - w + w * sin(pi * k / 10)) for k in range(11)]
                z0 = z + (2.6 if i else 0)
                m['branco'].prism(arco(w + 1.4, h + 1.4, z0 - (1.2 if i else 0)), -1.6, 3)
                m['folha'].prism(arco(w, h, z0), -2.2, 3)
    for n, look in dict(amarelo=dict(color='#ffc93a', rough=.7), azul=dict(color='#5aa9ee', rough=.7), rosa=dict(color='#ff8f86', rough=.7), branco=dict(color='#fffaf0', rough=.7), telha=dict(color='#d9683c', rough=.8), folha=dict(color='#2f7f86', rough=.6)).items():
        m[n].make(n, material(n, **look))
    ambient('#cfe4ff', '#ffe0c0', .6)
    for at, color, power in TARDE:
        light('SUN', at, (0, 0, 0), color, power, .05)
    janela(path, 490, 296, 612, 456)


def arcos(path):
    """Arcos da Lapa em metros: dois andares de arcos caiados, com a mureta em cima por onde passa o bonde de Santa Teresa."""
    reset()
    m = {n: Mesh() for n in ('cal', 'friso', 'sombra')}
    PASSO, VAOS, H = 6.43, 15, 17.6
    meio, vao = PASSO / 2, 2.05                                          # meio vão do arco
    def andar(z0, alto, nasce, fundo):
        """Uma fileira de arcos vazados: frente, costas e intradorso."""
        for k in range(VAOS):
            c = k * PASSO + meio
            arco = [(-vao, 0.)] + [(-vao * cos(pi * i / 16), nasce + vao * sin(pi * i / 16)) for i in range(17)] + [(vao, 0.)]
            fora = [(-meio, 0.)] + [(-meio + PASSO * i / 16, alto) for i in range(17)] + [(meio, 0.)]
            for (p, q), (u, v) in zip(zip(arco, arco[1:]), zip(fora, fora[1:])):
                P = lambda e, y: (c + e[0], y, z0 + e[1])
                m['cal'].add([P(p, -fundo), P(q, -fundo), P(v, -fundo), P(u, -fundo)], [(0, 1, 2, 3)])
                m['cal'].add([P(p, fundo), P(q, fundo), P(v, fundo), P(u, fundo)], [(3, 2, 1, 0)])
                m['cal'].add([P(p, -fundo), P(q, -fundo), P(q, fundo), P(p, fundo)], [(0, 1, 2, 3)])
            for i in range(16):                                          # moldura fina em volta do arco
                a, b = pi * i / 16, pi * (i + 1) / 16
                m['friso'].beam((c - (vao + .16) * cos(a), -fundo - .06, z0 + nasce + (vao + .16) * sin(a)), (c - (vao + .16) * cos(b), -fundo - .06, z0 + nasce + (vao + .16) * sin(b)), .17, .17, 6)
    andar(0, 8.7, 4.9, 1.75)
    andar(8.7, 7.4, 4.1, 1.5)
    larga = VAOS * PASSO
    for z0, z1, out, nome in ((8.3, 8.95, 2.02, 'friso'), (16., 16.6, 1.86, 'friso'), (16.6, H, 1.55, 'cal'), (H, H + .28, 1.72, 'friso'), (0, .7, 1.95, 'friso')):
        if z0:
            m[nome].box(0, larga, -out, out, z0, z1)
        else:
            for k in range(VAOS + 1):
                m[nome].box(k * PASSO - (meio - vao) - .12, k * PASSO + (meio - vao) + .12, -out, out, z0, z1)
    m['cal'].make('cal', material('cal', '#ffffff', .75, mottle=.25, second='#e9e2da', scale=.35))
    m['friso'].make('friso', material('friso', '#ffffff', .7))
    ambient('#cfe4ff', '#fff0e0', .62)
    for at, color, power in TARDE:
        light('SUN', at, (0, 0, 0), '#fff8ec', power * .92, .03)
    shoot(path, (1730, 400), (larga / 2 + 120, -560, 9 + 30), (larga / 2, 0, 9), ortho=larga * 1.01, samples=32)


def bonde(path):
    """O bondinho amarelo de Santa Teresa, de lado: teto claro, bancos abertos e faixa azul."""
    reset()
    m = {n: Mesh() for n in ('amarelo', 'azul', 'teto', 'banco', 'escuro', 'luz', 'gente')}
    m['amarelo'].box(-4.4, 4.4, -1.2, 1.2, .55, 1.75)
    m['azul'].box(-4.42, 4.42, -1.23, 1.23, .95, 1.2)
    m['azul'].box(-4.5, 4.5, -1.26, 1.26, .42, .58)
    m['teto'].box(-4.9, 4.9, -1.4, 1.4, 3.42, 3.62, .98)
    m['teto'].box(-3.6, 3.6, -.8, .8, 3.62, 3.95, .9)
    m['amarelo'].box(-4.9, 4.9, -1.42, 1.42, 3.24, 3.44)
    for i in range(7):
        x = -4.25 + i * 8.5 / 6
        m['amarelo'].box(x - .11, x + .11, -1.18, -.98, 1.7, 3.3)
        m['amarelo'].box(x - .11, x + .11, .98, 1.18, 1.7, 3.3)
        if i < 6:
            m['banco'].box(x + .35, x + .55, -1., 1., 1.7, 2.35)
            if i in (1, 2, 4):
                m['gente'].ball((x + .85, -.45, 2.62), .3, 14)
                m[('azul', 'escuro', 'teto')[i % 3]].ball((x + .85, -.45, 2.02), .42, 14, 1.15)
    for x in (-4.45, 4.45):
        m['luz'].ball((x, -.2, 1.45), .26, 14)
        m['amarelo'].box(x - .08, x + .08, -1.15, 1.15, 1.7, 2.1)
    for x in (-2.7, -1.5, 1.5, 2.7):
        m['escuro'].beam((x, -1.02, .42), (x, -.82, .42), .42, .42, 18)
    m['escuro'].box(-3.4, 3.4, -.9, .9, .3, .5)
    for n, look in dict(amarelo=dict(color='#ffc61a', rough=.35), azul=dict(color='#1f62d6', rough=.35), teto=dict(color='#fff6e0', rough=.5), banco=dict(color='#a8653a', rough=.7), escuro=dict(color='#4b3f5e', rough=.6),
                        luz=dict(color='#fff2b8', glow='#ffd970', power=1.2), gente=dict(color='#b5764c', rough=.7)).items():
        m[n].make(n, material(n, **look))
    ambient('#b9d8ff', '#ffdcb0', .65)
    for at, color, power in TARDE:
        light('SUN', at, (0, 0, 0), color, power, .03)
    shoot(path, (440, 200), (14, -90, 9), (0, 0, 2.05), ortho=10.6, samples=32)


def bondinho(path):
    """Cabine do bondinho do Pão de Açúcar: bolha de vidro com quadro claro e faixa vermelha, pendurada por um braço."""
    reset()
    k = Clay()
    k.cone((-1.5, 0, 0), (1.5, 0, 0), 1.25, 1.25, '#5fb8ee', 0, flat=.8)
    k.cone((-1.3, 0, .1), (1.3, 0, .1), 1.2, 1.2, '#7fd0f8', .3, flat=.8)
    v, f, tone = k.mesh(.07)
    painted('vidro', v, f, tone, rough=.12, coat=.6)
    m = {n: Mesh() for n in ('claro', 'vermelho', 'escuro')}
    volta = lambda q, d=0.: (1.5 * (1 if cos(q) > 0 else -1) * min(1, abs(cos(q)) * 3) + (1.28 + d) * cos(q), (1.28 + d) * sin(q))
    for y in (-.95, .95):
        for i in range(40):
            a, b = volta(tau * i / 40), volta(tau * (i + 1) / 40)
            m['claro'].beam((a[0], y * .82, a[1]), (b[0], y * .82, b[1]), .13, .13, 8)
    for x in (-1.45, -.05, 1.35):
        m['claro'].beam((x, -1.08, -1.1), (x, -1.08, 1.12), .1, .1, 8)
    m['vermelho'].box(-2.55, 2.55, -1.1, 1.1, -.86, -.4)
    m['claro'].box(-2.2, 2.2, -.8, .8, 1.16, 1.42)
    m['escuro'].beam((0, 0, 1.35), (0, 0, 3.2), .13, .13, 8)
    m['escuro'].beam((-1.1, 0, 3.25), (1.1, 0, 3.25), .2, .2, 10)
    for n, look in dict(claro=dict(color='#fffaf0', rough=.4), vermelho=dict(color='#ff4a30', rough=.35), escuro=dict(color='#4d4a68', rough=.5)).items():
        m[n].make(n, material(n, **look))
    ambient('#c9e4ff', '#ffdcb0', .7)
    for at, color, power in TARDE:
        light('SUN', at, (0, 0, 0), color, power, .03)
    shoot(path, (300, 260), (6, -60, 3), (0, 0, .95), ortho=6.2, samples=32)


def hibisco(f, name, x, y, r, z, turn=0.):
    for k in range(5):
        a = turn + tau * k / 5
        f.poly(name, [(x + r * q * cos(a + d), y + r * q * sin(a + d)) for q, d in ((.12, -.5), (.72, -.52), (1., -.3), (1.06, 0), (1., .3), (.72, .52), (.12, .5))], z, z + 4 + k)
    f.beam('yellow', (x, y, z + 6), (x + r * .5, y - r * .42, z + 26), r * .08, r * .13, 8)


def azulejo(f, kind, y, x0=1, size=50):
    """Azulejo da Escadaria Selarón: quadrado colorido com desenho em relevo baixo."""
    cx, cy, h = x0 + size / 2, y + size / 2, size / 2
    chao, tinta, miolo = (('yellow', 'green', 'blue'), ('blue', 'white', 'yellow'), ('white', 'blue', 'red'), ('green', 'yellow', 'red'))[kind]
    f.box(chao, x0 + 1.5, x0 + size - 1.5, y + 1.5, y + size - 1.5, -20, 4)
    disco = lambda name, x, y, r, z: f.poly(name, [(x + r * cos(tau * i / 24), y + r * sin(tau * i / 24)) for i in range(24)], 0, z)
    if kind == 0:                                                        # losango verde, amarelo e azul
        f.poly(tinta, [(cx, cy - h * .82), (cx + h * .82, cy), (cx, cy + h * .82), (cx - h * .82, cy)], 0, 6)
        disco(miolo, cx, cy, h * .36, 8)
    elif kind in (1, 3):                                                 # flor de oito pétalas
        for k in range(8):
            a = tau * k / 8
            f.poly(tinta, [(cx + h * q * cos(a + d), cy + h * q * sin(a + d)) for q, d in ((.1, -.3), (.55, -.3), (.8, 0), (.55, .3), (.1, .3))], 0, 6)
        disco(miolo, cx, cy, h * .24, 8)
    else:                                                                # quatro leques nos cantos
        for sx, sy, a0 in ((-1, -1, 0), (1, -1, pi / 2), (1, 1, pi), (-1, 1, 3 * pi / 2)):
            o = (cx + sx * h * .9, cy + sy * h * .9)
            f.poly(tinta, [o] + [(o[0] + h * .72 * cos(a0 + pi / 2 * i / 10), o[1] + h * .72 * sin(a0 + pi / 2 * i / 10)) for i in range(11)], 0, 6)
        disco(miolo, cx, cy, h * .3, 8)


def frame(path):
    """Colunas de azulejo da Escadaria Selarón, com folhas da Mata Atlântica e hibiscos nos cantos."""
    reset()
    f = Frame('red', 'yellow', 'green', 'blue', 'white', 'gold', 'leaf', 'leaf2', 'rib', 'pink')
    f.box('white', -60, 52, 150, 1262, -40, -4)
    f.box('red', -60, 62, 152, 178, -50, 12)                             # capitel
    f.box('gold', -60, 68, 142, 153, -54, 20)
    f.box('gold', -60, 60, 176, 181, -50, 10)
    y, k = 181, 0
    while y < 1240:
        if k % 2:
            for x0 in (1, 26.5):                                         # faixa vermelha de azulejos lisos
                f.box('red', x0 + 1, x0 + 24, y + 1.5, y + 26, -20, 4)
            f.box('red', -40, -1, y + 1.5, y + 26, -20, 4)
            y += 28
        else:
            azulejo(f, k // 2 % 4, y)
            f.box('red', -40, -1, y + 1.5, y + 48.5, -20, 4)
            y += 51
        k += 1
    f.box('gold', 51, 57, 150, 1262, -40, 9)
    f.box('red', -60, 66, 1258, 1342, -60, 14)
    f.box('gold', -60, 70, 1252, 1262, -60, 20)
    f.box('gold', -60, 70, 1322, 1330, -60, 20)
    for name, x, y, a, size, z, w in (('leaf2', -20, -26, .1, 196, 40, .19), ('leaf', -14, -14, .3, 152, 60, .22), ('leaf2', -18, 22, .56, 118, 82, .26), ('leaf', -20, 4, -.2, 118, 88, .25), ('leaf', -24, 58, .86, 84, 92, .28)):
        broad_leaf(f, name, x, y, a, size, z, w, right=.52)
    for name, x, y, r, z, t in (('pink', 32, 44, 22, 118, .3), ('red', 72, 18, 17, 120, 1.), ('yellow', 13, 92, 17, 126, .7), ('pink', 108, 6, 12, 112, .1)):
        hibisco(f, name, x, y, r, z, t)
    f.shoot(path, dict(red=dict(color='#e3202e', rough=.3), yellow=dict(color='#ffcf1f', rough=.3), green=dict(color='#12a455', rough=.3), blue=dict(color='#1c5fe0', rough=.3), white=dict(color='#fffaf0', rough=.35), gold=GOLD,
                       leaf=dict(color='#3fc23a', rough=.45, mottle=.4, second='#1f9a45', scale=.02), leaf2=dict(color='#17914a', rough=.45, mottle=.4, second='#0c6f45', scale=.02), rib=dict(color='#a5e05a', rough=.5), pink=dict(color='#ff3f8e', rough=.45)),
            sky=('#cfe6ff', '#ffe0b8', .66), sun=('#fff2d2', 1.5))
