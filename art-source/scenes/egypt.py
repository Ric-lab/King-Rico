from clay import *
from kit import *

U = lambda y: 1823 - y
SAND, WARM, LAPIS, GILT = '#f2c078', '#d99a58', '#2a4fc4', '#ffc638'


def sphinx(c, cx, cy, foot, s):
    """Esfinge restaurada, de frente: toucado listrado de ouro e lápis, patas estendidas para quem olha."""
    P = lambda x, y, z: (cx + x * s, cy + y * s, U(foot) + z * s)
    both = lambda f: [f(q) for q in (-1, 1)]
    c.tube([P(0, 40, 24), P(0, 12, 26)], [25 * s, 23 * s], SAND, 6 * s)                       # corpo
    both(lambda q: c.ball(P(q * 27, 26, 15), (11 * s, 20 * s, 17 * s), SAND, 5 * s))                                  # ancas
    both(lambda q: c.tube([P(q * 17.5, -4, 26), P(q * 18.5, -20, 13), P(q * 19, -44, 7.6), P(q * 19, -60, 7)], [9.5 * s, 9 * s, 8.2 * s, 8.2 * s], SAND, 4 * s))    # patas
    for k in (-1, 0, 1):
        both(lambda q: c.ball(P(q * 19 + k * 5.2, -67, 5.6), (3.4 * s, 5 * s, 4.6 * s), '#ffd79a', 1.4 * s))
        both(lambda q: c.ball(P(q * 19 + k * 5.2, -71.6, 4), 1.5 * s, GILT, .4 * s))
    c.ball(P(0, -8, 26), (18 * s, 11 * s, 22 * s), SAND, 5 * s)                                                     # peito
    for k in range(5):                                                                                               # colar em faixas
        r = 10 + k * 3.3
        c.tube([P(r * cos(a) * .92, -27.5 + abs(cos(a)) * 7 + k * .2, 42 + r * sin(a) * .95) for a in (radians(d) for d in range(188, 353, 18))], [1.75 * s] * 3, GILT if k % 2 == 0 else (LAPIS if k == 1 else '#16a59a'), .3 * s, n=4)
    # toucado (nemes): capuz, abas largas e duas faixas sobre o peito
    c.ball(P(0, -8, 64), (19.5 * s, 18 * s, 18 * s), GILT, 2 * s)
    both(lambda q: c.tube([P(q * 13, -9, 70), P(q * 23, -8, 58), P(q * 26, -7, 46), P(q * 21, -10, 37)], [9 * s, 10 * s, 8.4 * s, 5 * s], GILT, 4 * s, flat=.8))
    both(lambda q: c.tube([P(q * 13.5, -18, 48), P(q * 12.6, -26, 36), P(q * 11.6, -28.4, 24)], [5.4 * s, 5 * s, 4.4 * s], GILT, 2 * s, flat=.7))
    # rosto
    skin = '#f7c98c'
    c.ball(P(0, -17, 59), (12.6 * s, 11 * s, 15.6 * s), skin, 1.4 * s)
    c.ball(P(0, -22, 49.5), (8.4 * s, 7 * s, 6 * s), skin, 3 * s)
    c.cone(P(0, -27.6, 62), P(0, -30.6, 55.8), 1.7 * s, 2.6 * s, skin, 1.4 * s)
    both(lambda q: c.ball(P(q * 1.9, -29.2, 55), 1.7 * s, skin, .8 * s))
    both(lambda q: c.ball(P(q * 13.6, -13, 59), (2.6 * s, 3 * s, 5 * s), skin, 1 * s))
    both(lambda q: c.ball(P(q * 5.3, -26.2, 61.4), (4.1 * s, 2.3 * s, 2.9 * s), '#ffffff', .2 * s))
    both(lambda q: c.ball(P(q * 5.1, -28., 61.4), (2.2 * s, 1.3 * s, 2.6 * s), '#1b1430', .1 * s))
    both(lambda q: c.tube([P(q * 1.8, -27.6, 61.6), P(q * 5.3, -27.8, 64.2), P(q * 9.4, -24.8, 61.4), P(q * 13, -20.6, 60.6)], [.7 * s, .95 * s, .8 * s, .6 * s], '#1b1430', .1 * s, n=5))
    both(lambda q: c.tube([P(q * 2, -27.7, 66.4), P(q * 5.8, -27.2, 68.4), P(q * 10, -23.6, 66.4)], [.8 * s, 1.05 * s, .6 * s], '#1b1430', .1 * s, n=5))
    c.tube([P(-4.2, -26.8, 50.7), P(0, -28.9, 50.), P(4.2, -26.8, 50.7)], [.9 * s, 1.9 * s, .9 * s], '#d9784e', .6 * s, n=5)
    c.tube([P(0, -27, 44.6), P(0, -28.4, 38), P(0, -30.6, 31.6)], [2.7 * s, 3. * s, 3.7 * s], LAPIS, .4 * s, n=5)                       # barba postiça
    for z in (41.8, 38.4, 35):
        c.cone(P(-1.8, -28.4, z), P(1.8, -28.4, z), 2. * s, 2. * s, GILT, .2 * s)
    c.tube([P(-15.4, -15.5, 66), P(-10, -23.6, 71.6), P(0, -27.6, 73.2), P(10, -23.6, 71.6), P(15.4, -15.5, 66)], [2 * s, 2.2 * s, 2.3 * s, 2.2 * s, 2 * s], '#ffd860', .5 * s, n=6)
    c.tube([P(0, -27.6, 73), P(0, -31, 77), P(0, -29.4, 82)], [2 * s, 2.5 * s, 2.7 * s], '#16a59a', .6 * s, n=5)                       # serpente
    c.ball(P(0, -31.6, 83.4), 2.5 * s, GILT, .6 * s)


def striped(v, tone, cx, cy, foot, s):
    """Pinta as listras de lápis no toucado de ouro."""
    gold, lap = np.array(srgb(GILT)[:3]), np.array(srgb(LAPIS)[:3])
    p = (v - (cx, cy, U(foot))) / s
    on = (np.abs(tone - gold).sum(1) < .02) & (p[:, 2] > 21) & (p[:, 2] < 83) & (p[:, 1] < 12)
    fan = np.where(np.abs(p[:, 0]) > 15, p[:, 2] * 1.0 + np.abs(p[:, 0]) * .5, p[:, 2] + np.abs(p[:, 0]) * .28)
    band = (fan / 4.7) % 1
    mix_ = np.clip((np.abs(band - .5) - .22) / .05, 0, 1) * on
    return tone * (1 - mix_[:, None]) + lap * mix_[:, None]


def monument(path):
    """Grande pirâmide de blocos com ponta de ouro, uma menor ao longe e a Esfinge na frente."""
    reset()
    m = {n: Mesh() for n in ('stone', 'far', 'gold', 'base')}
    rnd = random.Random(3)
    def pyramid(name, cx, cy, foot, tall, half, rows, tip):
        for k in range(rows):                                        # fiadas de pedra, cada bloco com a sua medida
            z0, z1 = U(foot) + tall * k / rows, U(foot) + tall * (k + 1) / rows
            r = half * (1 - k / rows) + .8
            if k >= rows * tip:
                m['gold'].box(cx - r, cx + r, cy - r, cy + r, z0, z1, max(0, (r - half / rows) / r))
                continue
            m[name].box(cx - r + 1.4, cx + r - 1.4, cy - r + 1.4, cy + r - 1.4, z0, z1)
            wide = tall / rows * 2.1
            n = max(1, round(2 * r / wide))
            cuts = [-r] + [-r + 2 * r * (i + (.5 if k % 2 else 0) + rnd.uniform(-.12, .12)) / n for i in range(1, n)] + [r]
            for a, b in zip(cuts, cuts[1:]):
                push = rnd.uniform(0, 1.1)
                m[name].box(cx + a + .35, cx + b - .35, cy - r - push, cy - r + 2, z0 + .35, z1 - .1)
    turn = 0
    pyramid('stone', 604, 700, 232, 212, 150, 30, .86)
    pyramid('far', 436, 1000, 232, 128, 96, 20, .85)
    m['base'].box(604 - 62, 604 + 62, 202, 420, U(330), U(216))
    m['base'].box(604 - 66, 604 + 66, 196, 420, U(224), U(216))
    m['gold'].box(604 - 66.6, 604 + 66.6, 195, 420, U(221.6), U(219))
    for n, look in dict(stone=dict(color='#ffb861', rough=.85, mottle=.55, second='#e8893e', scale=.05), far=dict(color='#f79a68', rough=.9, mottle=.4, second='#d9705c', scale=.05),
                        gold=dict(color='#ffd447', rough=.25, metal=.6, glow='#ffb01f', power=.55), base=dict(color='#ffcf8e', rough=.8, second='#eeb06a', brick=(16, 8), joint='#c98648')).items():
        m[n].make(n, material(n, **look))
    c = Clay()
    sphinx(c, 604, 330, 216, 1.5)
    v, f, tone = c.mesh(.8)
    painted('esfinge', v, f, striped(v, tone, 604, 330, 216, 1.5), rough=.5, coat=.1)
    ambient('#8f86f0', '#ff9a70', .5)
    light('SUN', (-520, -420, 300), (0, 0, 0), '#ffdca0', 3.1, .04)
    light('SUN', (420, -260, 200), (0, 0, 0), '#ff7fb4', .9, .06)
    shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=32)


WALK = 16


def camel(path):
    """Caravana na crista da duna: um camelo com viajante e outro com a carga, em 16 passos (vira assets/scenes/life-caravan.webp)."""
    fur, dark, red, blue, white, skin = '#d99a56', '#8a5630', '#d8283a', '#2456c8', '#fff2dc', '#a5643a'
    def body(load):
        c = Clay()
        c.tube([(-15, 0, 32), (-5, 0, 34), (6, 0, 33.5), (14, 0, 32.5)], [7.4, 8.8, 9., 7.4], fur, 3)
        c.ball((-1, 0, 41), (9.5, 6, 9.5), fur, 5)
        c.tube([(13, 0, 34), (20, 0, 28), (27, 0, 33), (29.5, 0, 46)], [6.4, 4.8, 3.6, 2.9], fur, 2.5)
        c.tube([(29, 0, 47), (33, 0, 48.4), (39, 0, 45.6)], [3.3, 3.1, 2.1], fur, 1.2)
        c.tube([(26, 0, 33), (28.5, 0, 28)], [2.6, .8], dark, 1.5)
        for s in (-1, 1):
            c.cone((28.4, s * 2.2, 49.6), (26.6, s * 3.4, 52.4), 1.1, .5, fur, .5)
            c.ball((33.4, s * 2.7, 49.2), .8, '#2a1a24', .1)
        c.tube([(-21, 0, 34), (-24.6, 0, 27), (-24, 0, 20)], [1.3, .9, 1.7], dark, .6)
        c.tube([(-10, 0, 41), (-1, 0, 50.6), (8, 0, 41)], [3, 3.2, 3], red, 1.5, flat=2.3)
        for s in (-1, 1):                                            # manta com franja
            c.ball((-1, s * 7.6, 35.5), (9.6, 2., 8.4), red, 1)
            for k in range(7):
                c.ball((-8.4 + 2.5 * k, s * 9, 28.4 + .22 * (k - 3) ** 2), 1.15, '#ffc638', .2)
            c.ball((-1, s * 9.6, 36), (4.2, .9, 4.2), blue, .3)
        for q, r in ((.25, 5.6), (.75, 4.)):
            c.ball((14 + 10 * q, 0, 33 - 6 * q * (1 - q) * 4), (1.2, r, r), '#ffc638', .3)
        if load:                                                     # fardos
            for s in (-1, 1):
                c.ball((-1, s * 10, 42), (7.6, 4.4, 6.4), white, 1)
                c.cone((-1, s * 13.6, 47), (-1, s * 13.6, 37), .9, .9, red, .2)
            c.cone((-9, 0, 53.4), (7, 0, 53.4), 4.2, 4.2, blue, .6)
            c.cone((-9.6, 0, 53.4), (-8.6, 0, 53.4), 4.5, 4.5, '#ffc638', .2)
            c.cone((6.6, 0, 53.4), (7.6, 0, 53.4), 4.5, 4.5, '#ffc638', .2)
        else:                                                        # viajante de túnica e turbante
            c.tube([(-2, 0, 48), (-1.4, 0, 56), (-.6, 0, 62.4)], [6., 5., 3.6], white, 1.4)
            for s in (-1, 1):
                c.tube([(-2, s * 4, 50), (4, s * 7, 46.6), (4.6, s * 8, 39)], [3., 2.7, 1.8], white, 1.2)
                c.tube([(-.6, s * 3.4, 60), (3.4, s * 4.6, 55.4), (8.6, s * 2, 54)], [2.4, 2., 1.5], white, .8)
                c.ball((9.4, s * 1.8, 54), 1.4, skin, .2)
            c.tube([(-3.4, 0, 61.6), (-6.4, 0, 56), (-8.6, 0, 50)], [3., 3.2, 1.2], blue, 1)
            c.ball((.2, 0, 67), 3.7, skin, .5)
            c.tube([(-3.4, 0, 69), (.2, 0, 71), (3.6, 0, 69)], [2.4, 3.1, 2.3], blue, .8, flat=1.5)
        return c
    def leg(c, k, t):
        """Passo de andadura: as duas pernas do mesmo lado vão juntas."""
        front, near = k < 2, k % 2 == 0
        q = (t + (0 if near else .5) + (0 if front else .1)) % 1
        if q < .62:
            x, up = 10 - 20 * q / .62, 0.
        else:
            p = (q - .62) / .38
            x, up = -10 + 20 * p * p * (3 - 2 * p), 6.5 * sin(pi * p)
        hx, y = (11.5 if front else -13.5), (-4.4 if near else 4.4)
        hip, foot = np.array([hx, y, 29.]), np.array([hx + x, y, 1.6 + up])
        d = foot - hip
        bend = sqrt(max(0, 15.2 ** 2 - (np.linalg.norm(d) / 2) ** 2))
        n = np.array([-d[2], 0, d[0]]) / np.linalg.norm(d)
        knee = (hip + foot) / 2 + n * bend * (.55 if front else -.75)
        c.tube([hip, knee, foot], [5. if front else 5.8, 2.3, 1.7], fur, 1.4, n=8)
        c.ball(knee, 2.5, fur, .6)
        c.ball(foot + (1, 0, -.2), (3., 2.4, 1.6), dark, .6)
    def build(m, pose):
        load, t = pose
        c = body(load)
        for k in range(4):
            leg(c, k, t)
        v, f, tone = c.mesh(.62)
        v[:, 2] += .7 * sin(2 * tau * t)
        painted('camelo', v, f, tone, rough=.6, coat=.05)
    strip(path, build, [(load, k / WALK) for load in (0, 1) for k in range(WALK)], dict(x=dict(color='#ffffff')), (186, 192), 77.5, (4, -300, 37), (4, 0, 37), ('#ffd0b0', '#ffb070', .75), [((160, -260, 190), '#ffe2a8', 2.4)], 12)


def frame(path):
    """Colunas de alabastro canelado com anéis de ouro e turquesa, uma trepadeira florida subindo em espiral, archotes e folhas de tamareira.

    Sem hieróglifo, ankh, olho ou outro símbolo egípcio: pedido do dono."""
    reset()
    f = Frame('stone', 'gold', 'lapis', 'teal', 'bronze', 'coal', 'leaf', 'fresh', 'rib', 'date', 'bloom', 'blush', 'vine')
    cx, z0 = 2, 0
    flute = lambda a, h: 1 - .05 * abs(cos(a * 9)) ** 1.6                                     # caneluras fundas, de quina macia
    f.lathe('stone', cx, z0, [(42, 330), (43, 372), (44.5, 900), (46, 1236)], 216, True, flute)
    bell = [(74, 208), (72, 222), (62, 246), (52, 274), (45.5, 302), (43, 332)]
    f.lathe('stone', cx, z0, bell, 96)                                                        # capitel em sino, com duas voltas de folhas de ouro
    for row, (top, foot, n, w, nm) in enumerate(((218, 331, 14, .215, 'gold'), (266, 331, 14, .19, 'teal'))):
        for k in range(n):
            a = tau * (k + .5 * row) / n
            if cos(a) < -.3:
                continue
            rows = []
            for i in range(17):
                t = i / 16
                y = foot - (foot - top) * t
                r = np.interp(y, [q for _, q in bell], [q for q, _ in bell]) + 1.4 + 1.8 * row + 5 * t ** 5
                half = w * min(1, .5 + .75 * t) * sqrt(max(0, 1 - max(0, (t - .7) / .3) ** 2)) + .002        # folha larga, de ponta redonda
                rows += [(cx + (r + 4 * (1 - abs(s))) * sin(a + half * s), y, z0 + (r + 4 * (1 - abs(s))) * cos(a + half * s)) for s in (-1, -.5, 0, .5, 1)]
            f.put(nm, rows, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(16) for j in range(4)])
    f.lathe('gold', cx, z0, [(72, 200), (77, 203), (77, 209), (72, 212)], 64)
    f.box('stone', -40, 60, 176, 202, -50, 52)                                                # ábaco e arquitrave lisos, com frisos de ouro e pedras redondas
    f.box('stone', -40, 68, 122, 170, -60, 56)
    f.box('gold', -40, 71, 168, 175, -60, 60)
    f.box('gold', -40, 71, 122, 127, -60, 60)
    for k, x in enumerate(range(0, 66, 16)):
        f.ball('gold', x, 148, 53, 8.4)
        f.ball('lapis' if k % 2 else 'teal', x, 148, 57.5, 6.4)
    for k in range(6):
        t = k / 5
        f.box('stone', -40, 68 + 14 * t ** 2, 118 - 5 * k, 123 - 5 * k, -60, 56 + 14 * t ** 2)
    f.box('gold', -40, 85, 86, 93, -60, 73)
    def band(y, r):                                                                           # anel: ouro, turquesa com contas de ouro, ouro
        for d in (0, 24):
            f.lathe('gold', cx, z0, [(r - 3, y + d), (r + 2.4, y + d + 1.5), (r + 3.4, y + d + 4), (r + 2.4, y + d + 6.5), (r - 3, y + d + 8)], 72)
        f.lathe('teal', cx, z0, [(r - 3, y + 7), (r + .6, y + 8), (r + .6, y + 24), (r - 3, y + 25)], 72)
        for k in range(-4, 5):
            f.ball('gold', cx + (r + 1.2) * sin(k * .36), y + 16, z0 + (r + 1.2) * cos(k * .36), 4.2, 14)
    for y in (330, 548, 766, 984, 1202):
        band(y, 45 + (y - 330) * .0035)
    f.lathe('stone', cx, z0, [(48, 1234), (58, 1240), (61, 1254), (58, 1266), (52, 1272)], 72)
    f.box('stone', -40, 68, 1272, 1340, -50, 60)
    f.box('gold', -40, 70.5, 1286, 1292, -50, 62.5)
    rnd, green, pink = random.Random(5), [], []                                               # trepadeira: ramo em espiral, folhas e cachos de flor
    path_ = [(cx + (48.5 + 1.5 * sin(9 * q)) * sin(q), 1236 - 886 * t, z0 + 48.5 * cos(q)) for t, q in ((i / 420, 1.2 + tau * 4.05 * i / 420) for i in range(421))]
    for p, q in zip(path_, path_[1:]):
        f.beam('vine', p, q, 2.3, 2.3, 8)
    for i in range(3, 418, 4):
        x, y, z = path_[i]
        if z < -14:
            continue
        full = .75 + .45 * sin(i * .11) ** 2                                                  # cheia em uns trechos, rala em outros
        green.append((x + rnd.uniform(-4, 4), y + rnd.uniform(-8, 8), rnd.uniform(7, 9.5) * full, z + 1))
        if rnd.random() < .8:
            pink.append((x + rnd.uniform(-6, 6), y + rnd.uniform(-11, 11), rnd.uniform(6.5, 9.5) * full, z + 6))
    f.foliage(green, [('leaf', 3), ('fresh', 4)], 'leaf', leaf=6.8, each=190, seed=6)
    f.foliage(pink, [('bloom', 4), ('blush', 4)], 'bloom', leaf=5., each=250, seed=7, petal=True)
    x, z = 84, -30                                                                            # archote: taça redonda de latão em haste fina, atrás da coluna para não sujá-la de sombra
    f.lathe('bronze', x, z, [(3.2, 452), (3.4, 900), (3.8, 1290), (7, 1304), (17, 1318), (21, 1326), (21, 1340)])
    f.lathe('bronze', x, z, [(23, 413), (25, 416), (25.5, 424), (23, 434), (17, 443), (9, 449), (5, 453), (3, 460)], 48)
    f.lathe('coal', x, z, [(.1, 412), (14, 412.6), (22.6, 415)], 32)
    for y, r in ((410, 24.6), (426, 25.2), (450, 5.), (640, 3.4), (860, 3.4), (1080, 3.4)):
        f.lathe('gold', x, z, [(r, y), (r + 2.4, y + 1.6), (r + 2.4, y + 4.6), (r, y + 6.2)], 48)
    for s in (0, 1):
        light('POINT', (x if s == 0 else 863 - x, -102, 1823 - 380), (x, 0, 0), '#ff9a3c', 46000, 14)
    rnd = random.Random(12)
    def frond(x, y, a, size, droop, z, right=1.):
        """Folha de tamareira: folíolos finos dos dois lados da nervura, em arco."""
        n = 30
        for s in (0, 1):
            k = 1 if s == 0 else right
            pts = [Vector((x + cos(a) * size * k * t, y + sin(a) * size * k * t + droop * size * k * t * t, z + 14 * sin(pi * t))) for t in (i / n for i in range(n + 1))]
            flip = lambda p: (p.x if s == 0 else f.W - p.x, -p.z, f.H - p.y)
            for i, (p, q) in enumerate(zip(pts, pts[1:])):
                t = i / n
                f.m['rib'].beam(flip(p), flip(q), 1.9 * (1 - t) + .5, None, 6)
                if t < .08:
                    continue
                d = (q - p).normalized()
                w = Vector((-d.y, d.x, 0))
                for e in (-1, 1):
                    for j in (0, .5):
                        o = p + (q - p) * j
                        long = size * k * .27 * sin(pi * min(1, t * .8 + .2)) ** .8 * rnd.uniform(.88, 1.1)
                        tip = o + d * long * .62 + w * e * long * .74 + Vector((0, long * .24, -4))
                        mid = o + (tip - o) * .45 + Vector((0, -1.2, 3))
                        side = Vector((-(tip - o).y, (tip - o).x, 0)).normalized() * 1.7
                        f.m['leaf' if rnd.random() < .6 else 'fresh'].add([flip(v) for v in (o, mid + side, tip, mid - side)], [(0, 1, 2, 3)])
    for q in ((-14, 10, .02, 200, .22, 110, .62), (-16, 26, .34, 170, .3, 116, .7), (-10, -6, -.2, 190, .5, 100, .7), (-16, 40, .72, 128, .3, 122, .85), (-20, 0, .16, 240, .12, 92, .5)):
        frond(*q)
    for k in range(26):
        a, t = rnd.uniform(-.2, 1.), rnd.random()
        f.ball('date', 6 + 34 * t + rnd.uniform(-7, 7), 40 + 40 * t + rnd.uniform(-8, 10), 128 + rnd.uniform(-4, 6), rnd.uniform(4., 5.4), 14)
    f.shoot(path, dict(stone=dict(color='#fff0d4', rough=.5, mottle=.35, second='#f3cf9c', scale=.03), gold=GOLD, lapis=dict(color='#2348c0', rough=.35),
                       teal=dict(color='#16b3a6', rough=.3), bloom=dict(color='#f0308c', rough=.6), blush=dict(color='#ff86bc', rough=.6), vine=dict(color='#5e7a34', rough=.7), bronze=dict(color='#d08a2e', rough=.28, metal=.75, glow='#ff8a1a', power=.05), coal=dict(color='#ff8a1a', rough=.6, glow='#ff7a10', power=1.),
                       leaf=dict(color='#2f9a52', rough=.45), fresh=dict(color='#62b848', rough=.45), rib=dict(color='#8fae4a', rough=.5), date=dict(color='#d9601c', rough=.3)),
            sky=('#c9c2ff', '#ffd9b0', .72), sun=('#ffe9c8', 1.7))
