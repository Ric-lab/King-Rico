U = lambda y: 1823 - y
SOL = [((-420, -440, 400), '#fff3d8', 2.7), ((420, -180, 200), '#ffd3a0', .8)]      # sol da esquerda, com um resto quente da direita
AR = ('#b4d6ff', '#ffe2bc', .58)
MARMORE = dict(color='#fff4e0', rough=.6, mottle=.3, second='#e9cfa6', scale=.07)


def oval(a, k=1.):
    """Ponto da elipse do anfiteatro; k encolhe para dentro."""
    return 94 * k * cos(a), 78 * k * sin(a)


def coliseu(path):
    """Coliseu em metros, com os andares mais altos que os de verdade para os arcos aparecerem de longe: a parede de fora quebra em degraus de um lado e ali fica só o anel de dentro."""
    reset()
    m = {k: Mesh() for k in ('wall', 'trim', 'dark', 'floor')}
    bays, Z = 40, 1.42
    def andar(k, lo, hi, z0, h, thick, arch=True, col=True):
        """Um andar: vãos de lo a hi, na elipse de tamanho k."""
        z0, h, b = z0 * Z, h * Z, tau / bays
        for i in range(lo, hi):
            pt = lambda u, q, z, a0=i * b: (*oval(a0 + u * b, q), z)
            q1 = k - thick
            if arch:
                us = [.23 + .54 * j / 10 for j in range(11)]
                top = [z0 + h * (.46 + .3 * sin(pi * j / 10) ** .8) for j in range(11)]
                for a, c in ((0, .23), (.77, 1)):
                    m['wall'].add([pt(a, k, z0), pt(c, k, z0), pt(c, k, z0 + h), pt(a, k, z0 + h)], [(0, 1, 2, 3)])
                for j in range(10):
                    m['wall'].add([pt(us[j], k, top[j]), pt(us[j + 1], k, top[j + 1]), pt(us[j + 1], k, z0 + h), pt(us[j], k, z0 + h)], [(0, 1, 2, 3)])
                    m['wall'].add([pt(us[j], k, top[j]), pt(us[j], q1, top[j]), pt(us[j + 1], q1, top[j + 1]), pt(us[j + 1], k, top[j + 1])], [(0, 1, 2, 3)])
                for u in (.23, .77):
                    m['wall'].add([pt(u, k, z0), pt(u, q1, z0), pt(u, q1, top[0]), pt(u, k, top[0])], [(0, 1, 2, 3), (3, 2, 1, 0)])
                m['dark'].add([pt(0, q1, z0), pt(1, q1, z0), pt(1, q1, z0 + h), pt(0, q1, z0 + h)], [(0, 1, 2, 3)])
            else:                                                        # ático: parede cheia com janelinha
                m['wall'].add([pt(0, k, z0), pt(1, k, z0), pt(1, k, z0 + h), pt(0, k, z0 + h)], [(0, 1, 2, 3)])
                m['dark'].add([pt(.38, k + .004, z0 + h * .36), pt(.62, k + .004, z0 + h * .36), pt(.62, k + .004, z0 + h * .66), pt(.38, k + .004, z0 + h * .66)], [(0, 1, 2, 3)])
            m['wall'].add([pt(0, k, z0 + h), pt(1, k, z0 + h), pt(1, k - thick, z0 + h), pt(0, k - thick, z0 + h)], [(0, 1, 2, 3)])
            m['wall'].add([pt(0, k - thick, z0), pt(1, k - thick, z0), pt(1, k - thick, z0 + h), pt(0, k - thick, z0 + h)], [(3, 2, 1, 0)])
            if col:
                m['trim'].beam(pt(0, k + .008, z0), pt(0, k + .008, z0 + h * .9), 1.7, 1.5, 10)
            for z, r in ((z0 + h * .93, .026), (z0 + h, .016)):
                m['trim'].add([pt(0, k, z - 1.4), pt(1, k, z - 1.4), pt(1, k + r, z), pt(0, k + r, z), pt(0, k + r, z + 1), pt(1, k + r, z + 1), pt(1, k - .01, z + 1), pt(0, k - .01, z + 1)], [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 6, 7)])
    lo, hi = 14, 33                                                      # em 40 avos de volta, a partir da direita
    for k, (z0, h) in enumerate(((0, 12.6), (12.6, 12.4), (25, 12.2))):
        cut = (3, 2, 1)[k]                                               # a quebra desce em degraus
        andar(1., lo - cut // 2, hi + cut, z0, h, .05)
    andar(1., lo, hi, 37.2, 11, .035, False)
    andar(.9, 0, bays, 0, 12.6, .05)
    andar(.9, 0, bays, 12.6, 12, .05)
    andar(.9, 4, bays - 1, 24.6, 5, .03, False, False)
    for j in range(12):                                                  # arquibancada descendo para a arena
        k0, k1, z, n = .85 - j * .035, .85 - (j + 1) * .035, (23 - j * 1.75) * Z, 96
        ring = lambda k, z: [(*oval(tau * i / n, k), z) for i in range(n)]
        m['floor'].add(ring(k0, z) + ring(k1, z) + ring(k1, z - 1.75 * Z), [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)])
    m['wall'].make('travertino', material('travertino', '#ffdca4', .8, mottle=.6, second='#e8a566', scale=.07))
    m['trim'].make('cornija', material('cornija', '#fff2d4', .7))
    m['dark'].make('vao', material('vao', '#8a3f2c', .9, glow='#ff7a1e', power=.08))
    m['floor'].make('degrau', material('degrau', '#e8b98a', .9, mottle=.5, second='#c98a5f', scale=.12))
    ambient('#b4d6ff', '#ffdcae', .58)
    light('SUN', (-250, -300, 230), (0, 0, 20), '#ffefcc', 2.9, .03)
    shoot(path, (1300, 800), (40, -620, 118), (0, 0, 33), lens=96, samples=32)


def templo(m, cx, cy, z0, s, giro):
    """O Partenon em metros (oito colunas na frente, dez do lado), virado de giro e posto em (cx, cy, z0) com s pontos por metro."""
    p = {n: Mesh() for n in ('marmore', 'friso', 'dentro')}
    A, B, H = 15.4, 22., 11.4                                            # meia largura, meia profundidade, altura da coluna
    for k in range(3):
        g = 2.7 - k * .95
        p['marmore'].box(-A - g, A + g, -B - g, B + g, k * 1.05, (k + 1) * 1.05)
    z = 3.15
    lugar = [(-A + 1 + i * (2 * A - 2) / 7, y) for i in range(8) for y in (-B + 1, B - 1)] + [(x, -B + 1 + j * (2 * B - 2) / 9) for j in range(1, 9) for x in (-A + 1, A - 1)]
    for x, y in lugar:                                                   # colunas dóricas: fuste que afina, equino e ábaco
        p['marmore'].lathe([(1.28, 0), (1.25, 2), (1.0, H - 1.1), (1.02, H - 1.), (1.5, H - .45), (1.5, H - .4)], x, y, 20, z=z)
        p['marmore'].box(x - 1.6, x + 1.6, y - 1.6, y + 1.6, z + H - .42, z + H + .15)
    p['dentro'].box(-A + 4.6, A - 4.6, -B + 5.2, B - 5.2, z, z + H - .6)      # a cela, na sombra: é ela que faz as colunas saltarem
    t = z + H + .15
    p['marmore'].box(-A - .3, A + .3, -B - .3, B + .3, t, t + 1.5)
    p['friso'].box(-A - .1, A + .1, -B - .1, B + .1, t + 1.5, t + 3.1)
    for i in range(15):                                                  # tríglifos
        x = -A + .7 + i * (2 * A - 1.4) / 14
        for y in (-B - .1, B + .1):
            p['marmore'].box(x - .55, x + .55, y - .28, y + .28, t + 1.5, t + 3.1)
    for j in range(20):
        y = -B + .7 + j * (2 * B - 1.4) / 19
        for x in (-A - .1, A + .1):
            p['marmore'].box(x - .28, x + .28, y - .55, y + .55, t + 1.5, t + 3.1)
    p['marmore'].box(-A - 1.5, A + 1.5, -B - 1.5, B + 1.5, t + 3.1, t + 3.9)
    f, alto = t + 3.9, 5.                                                # frontão: fundo recuado e as duas águas da cornija
    for y0, y1 in ((-B - .5, -B + 1.2), (B - 1.2, B + .5)):
        p['friso'].prism([(-A - .4, f), (A + .4, f), (0, f + alto)], y0, y1)
    for y in (-B - .7, B + .7):
        for a, b in (((-A - 1.7, f + .1), (.2, f + alto + .75)), ((-.2, f + alto + .75), (A + 1.7, f + .1))):
            d = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized()
            n = Vector((-d.z, 0, d.x)) * .55
            pts = [(a[0] - n.x, a[1] - n.z), (b[0] - n.x, b[1] - n.z), (b[0] + n.x, b[1] + n.z), (a[0] + n.x, a[1] + n.z)]
            p['marmore'].prism(pts, y - 1., y + 1.)
    for (xa, za), (xb, zb) in (((-A - 1.5, f), (0, f + alto + .4)), ((0, f + alto + .4), (A + 1.5, f))):      # telhado de placas de mármore
        p['telha'] = p.get('telha') or Mesh()
        p['telha'].add([(xa, -B, za), (xb, -B, zb), (xb, B, zb), (xa, B, za)], [(0, 1, 2, 3)])
    q, w = cos(giro), sin(giro)
    for n, malha in p.items():
        k = len(m[n].v)
        m[n].add([(cx + s * (x * q - y * w), cy + s * (x * w + y * q), z0 + s * h) for x, y, h in malha.v], malha.f)
        m[n].smooth[-len(malha.f):] = malha.smooth


def casinha(m, rnd, x, y, z, w, h, d, porta=True, cupula=False):
    """Casa caiada de ilha grega: cubo branco, porta e janelas azuis, e às vezes uma cúpula."""
    parede = rnd.choices(('cal', 'rosa', 'amarela'), (6, 2, 2))[0] if not cupula else 'cal'
    m[parede].box(x - w / 2, x + w / 2, y, y + d, z, z + h)
    m['cal'].box(x - w / 2 - 1, x + w / 2 + 1, y - 1, y + d + 1, z + h, z + h + 2.4)
    m['cal'].box(x - w / 2 + 1.4, x + w / 2 - 1.4, y + 1.2, y + d - 1, z + h + 1.2, z + h + 2.5)
    vaos = max(1, round(w / 15))
    for i in range(vaos):
        u = x - w / 2 + (i + .5) * w / vaos
        if porta and i == vaos // 2:
            m['azul'].box(u - 3.2, u + 3.2, y - .8, y + 1, z, z + 11)
            m['azul'].beam((u, y - .8, z + 11), (u, y + 1, z + 11), 3.2, 3.2, 18)
        else:
            m['azul'].box(u - 2.5, u + 2.5, y - .8, y + 1, z + h * .42, z + h * .42 + 7)
        if h > 26:
            m['azul'].box(u - 2.5, u + 2.5, y - .8, y + 1, z + h * .72, z + h * .72 + 6)
    if cupula:
        c, r = (x, y + d / 2), w * .36
        m['cal'].lathe([(r * 1.06, 0), (r * 1.06, 6), (r * 1.12, 6.4), (r * 1.12, 7.4)], *c, 32, z=z + h + 2.2)
        m['cupula'].lathe([(r * cos(pi / 2 * i / 10), r * .96 * sin(pi / 2 * i / 10)) for i in range(11)], *c, 32, z=z + h + 9.4)
        m['cal'].beam((*c, z + h + 9 + r * .9), (*c, z + h + 14 + r), 1., .8, 8)


def cipreste(m, x, y, z, h):
    m['cipreste'].lathe([(h * r, h * t) for r, t in ((.03, 0), (.1, .06), (.135, .22), (.125, .45), (.085, .7), (.04, .9), (.004, 1))], x, y, 18, lambda a, t: 1 + .12 * sin(5 * a + t * .3) + .06 * sin(9 * a - t * .5), z=z)


def oliveira(m, rnd, x, y, z, r):
    m['tronco'].beam((x, y, z), (x + r * .1, y, z + r * .8), r * .16, r * .1, 8)
    for _ in range(9):
        a, q = rnd.random() * tau, rnd.uniform(.2, .75)
        m[rnd.choice(('oliva', 'oliva2'))].ball((x + r * q * cos(a), y + r * .7 * q * sin(a), z + r * (1.1 + rnd.uniform(-.3, .4))), r * rnd.uniform(.4, .62), 12, .85)


def acropole(path):
    """O lado grego em pixels do quadro: o Partenon na rocha da Acrópole, o muro em volta e, embaixo, as casas brancas de cúpula azul que descem até o cais."""
    rnd = random.Random(5)
    X, z = 700, U(280)                                                   # o meio e a altura do platô
    borda = [(X - 132, 74), (X - 100, 34), (X - 30, 18), (X + 50, 16), (X + 118, 34), (X + 160, 80)]      # o muro acompanha a beira
    frente = lambda x: 34 if x < X - 100 or x > X + 118 else 18
    def rocha(x, y):                                                     # platô, paredão rachado e, no pé, a encosta das casas
        fora = sqrt(max(0, abs(x - X - 12) - 140) ** 2 + max(0, frente(x) - y) ** 2) + 7 * noise.noise(Vector((x / 22, y / 30, 1)))
        fora = max(0, fora)
        desce = 96 * (1 - math.exp(-(fora / 17) ** 1.5)) + .62 * fora + 44 * min(1, max(0, (fora - 40) / 24))      # embaixo dos terraços ela some
        h = z - desce + min(1, fora / 14) * (13 * noise.noise(Vector((x / 17, y / 60, 9))) + 6 * noise.noise(Vector((x / 7, y / 26, 3))))
        return h + 2.6 * sin(h / 4.4) * min(1, fora / 10)                # camadas da pedra
    def build(m):
        n, x0, x1, y0, y1 = 230, 484, 930, -200, 300
        g = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n) for j in range(n + 1) for i in range(n + 1)]
        m['rocha'].add([(x, y, rocha(x, y)) for x, y in g], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], True)
        pe = [(X - 136, 150)] + borda + [(X + 200, 150)]
        passo = [(xa + (xb - xa) * k / 26, ya + (yb - ya) * k / 26) for (xa, ya), (xb, yb) in zip(pe, pe[1:]) for k in range(26)]
        casca, altos = [], 44
        for j in range(altos + 1):
            v = 168 * j / altos                                          # quanto já desceu do pé do muro
            for x, y in passo:
                racha = 1 - abs(noise.noise(Vector((x / 15, v / 70, 4)))) * 2.4
                sai = 2 + .16 * v + 8 * noise.noise(Vector((x / 38, v / 46, 2))) + 5.5 * max(-.6, racha) + 2.4 * sin(v / 9 + 2 * noise.noise(Vector((x / 30, 0, 6))))
                casca.append((x, y - sai * min(1, v / 7), z - 20 - v))
        n = len(passo)
        m['rocha'].add(casca, [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(altos) for i in range(n - 1)], True)
        for (xa, ya), (xb, yb) in zip(borda, borda[1:]):
            m['muro'].add([(xa, ya, z - 24), (xb, yb, z - 24), (xb, yb, z + 9), (xa, ya, z + 9), (xa, ya + 9, z + 9), (xb, yb + 9, z + 9), (xb, yb + 9, z - 24), (xa, ya + 9, z - 24)], [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 6, 7)])
            m['marmore'].add([(xa, ya - 1.4, z + 9), (xb, yb - 1.4, z + 9), (xb, yb - 1.4, z + 12), (xa, ya - 1.4, z + 12), (xa, ya + 10, z + 12), (xb, yb + 10, z + 12)], [(0, 1, 2, 3), (3, 2, 5, 4)])
        templo(m, X + 2, 150, z + 1, 4.55, -.5)
        for y, za, casas in (                                            # casas em degraus, da mais alta para a do cais: x, largura, altura e se tem cúpula
                (-64, U(424), ((566, 38, 28, 0), (606, 34, 24, 0), (650, 44, 30, 1), (698, 38, 24, 0), (742, 42, 32, 0), (788, 40, 26, 0), (832, 40, 32, 0))),
                (-128, U(462), ((546, 44, 28, 0), (594, 46, 32, 0), (642, 38, 24, 0), (690, 44, 30, 0), (736, 36, 24, 0), (780, 46, 32, 1), (832, 42, 24, 0))),
                (-192, U(504), ((566, 44, 26, 0), (616, 44, 32, 0), (666, 46, 26, 0), (714, 38, 30, 0), (760, 44, 26, 0), (806, 42, 32, 0), (850, 40, 26, 0))),
                (-256, U(546), ((590, 44, 26, 0), (640, 44, 32, 0), (690, 46, 26, 0), (740, 44, 30, 0), (790, 44, 26, 0), (840, 46, 32, 0)))):
            m['muro'].box(480, 920, y + 2, y + 70, za - 70, za)          # o terraço em que elas pisam
            m['cal'].box(480, 920, y - .5, y + 6, za - 1.5, za + 2.6)
            for x, w, h, cup in casas:
                casinha(m, rnd, x, y + 14 + rnd.uniform(0, 6), za, w, h, 34, cupula=bool(cup))
            for x in range(520, 880, 34):
                if rnd.random() < .6:
                    m['flor'].ball((x + rnd.uniform(-8, 8), y + 5, za + 3), rnd.uniform(4, 6.5), 12, .8)
        m['muro'].box(480, 920, -262, -190, U(620), U(546) - .5)         # o cais
        m['marmore'].box(480, 920, -265, -190, U(549), U(546) + .2)
        for x, y, za, h in ((584, -52, 424, 52), (630, -50, 424, 40), (720, -50, 424, 46), (766, -48, 424, 56), (668, -116, 462, 42), (806, -114, 462, 50), (740, -180, 504, 44)):
            cipreste(m, x, y, U(za), h)
        for x, r in ((560, 11), (604, 13), (652, 10), (690, 12), (742, 11), (792, 13)):
            oliveira(m, rnd, x, -22, U(414), r)
    reset()
    looks = dict(rocha=dict(color='#f0d8b2', rough=.95, mottle=.4, second='#c9a07c', scale=.05, bump=.25), muro=dict(color='#f1d7ae', second='#dcb98c', brick=(15, 7), joint='#b78f68', rough=.85),
                 marmore=MARMORE, friso=dict(color='#f2d9ac', rough=.7), dentro=dict(color='#b98a68', rough=.9), telha=dict(color='#f6dcb6', rough=.8), cal=dict(color='#f8f4ec', rough=.75), rosa=dict(color='#ffc9b4', rough=.75), amarela=dict(color='#ffe2a0', rough=.75), azul=dict(color='#1f6fe0', rough=.4), cupula=dict(color='#2a7df0', rough=.3),
                 flor=dict(color='#ff4fa0', rough=.7), cipreste=dict(color='#2f8a4e', rough=.9, mottle=.6, second='#1c6a45', scale=.12), oliva=dict(color='#8fb56a', rough=.9), oliva2=dict(color='#6f9a5c', rough=.9), tronco=dict(color='#9a6a48', rough=.9))
    m = {n: Mesh() for n in looks}
    build(m)
    for n, look in looks.items():
        m[n].v and m[n].make(n, material(n, **look))
    ambient(*AR)
    for at, color, power in SOL:
        light('SUN', at, (0, 0, 0), color, power, .04)
    shoot(path, (863, 1823), (431.5, -2900, 911.5 + 470), (431.5, 0, 911.5), ortho=863, samples=24)


def pinheiros(path):
    """Pinheiros-mansos de Roma, de copa em guarda-chuva, dos dois lados do Coliseu."""
    rnd = random.Random(4)
    def build(m):
        for x, top, r, pe in ((84, 286, 52, 456), (276, 334, 28, 446)):
            z = U(top)
            m['bark'].beam((x + r * .16, 0, U(pe)), (x, 0, z - r * .3), r * .11, r * .08, 10)
            for a in range(5):
                q = tau * a / 5 + .4
                m['bark'].beam((x, 0, z - r * .5), (x + r * .6 * cos(q), r * .5 * sin(q), z - r * .1), r * .05, r * .035, 6)
            for k in range(70):
                q, d = rnd.random() * tau, sqrt(rnd.random())
                m['leaf' if k % 3 else 'fresh'].ball((x + r * d * cos(q), r * .8 * d * sin(q), z + r * .42 * (1 - d * d) + rnd.uniform(-.04, .04) * r), r * rnd.uniform(.2, .32), 12, .66)
    flat(path, build, dict(bark=dict(color='#a5643f', rough=.8), leaf=dict(color='#2f9150', rough=.8), fresh=dict(color='#62bb4a', rough=.8)), AR, SOL)


def veleiro(path):
    """Barco a vela branco e azul das ilhas."""
    g = lambda y: 1823 - y
    def build(m):
        def vela(name, pts, y=0, barriga=5):
            (ax, ay), (bx, by), (cx, cy) = pts
            n = 10
            v = [(ax + (bx - ax) * i / n + (cx - bx) * i / n * j / n, y - barriga * sin(pi * i / n) * (1 - j / n * .5), g(ay + (by - ay) * i / n + (cy - by) * i / n * j / n)) for i in range(n + 1) for j in range(n + 1)]
            m[name].add(v, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)], True)
        rows = []
        for q, (h, w) in enumerate(((66, 1.), (70, .97), (72, .96), (79, .84), (84, .6))):      # casco
            rows.append([(39 + 36 * w * cos(a) * (1.1 if cos(a) > 0 else .92), 11 * w * sin(a), g(h - (5 * max(0, cos(a)) ** 3 if q < 2 else 0))) for a in (tau * i / 40 for i in range(40))])
        for k, nome in ((0, 'faixa'), (1, 'casco'), (2, 'casco'), (3, 'casco')):
            m[nome].add(rows[k] + rows[k + 1], [(i, (i + 1) % 40, 40 + (i + 1) % 40, 40 + i) for i in range(40)], True)
        m['faixa'].add(rows[0], [tuple(range(40))])
        for a, b in zip(rows[0], rows[0][1:] + rows[0][:1]):
            m['faixa'].beam(a, b, 1.5, 1.5, 6)
        m['mastro'].beam((37, 0, g(66)), (37, 0, g(4)), 1.5, 1., 10)
        m['mastro'].beam((37, 0, g(58)), (8, -2, g(57)), 1.1, .9, 8)
        vela('vela', ((36, 7), (8, 55), (35.4, 55)))
        vela('vela', ((39, 13), (70, 60), (40, 58)), 0, 4)
    moving(path, build, dict(casco=dict(color='#ffffff', rough=.35), faixa=dict(color='#1f6fe0', rough=.4), mastro=dict(color='#b9713c', rough=.6), vela=dict(color='#fffaf0', rough=.7)), (-2, -2, 82, 88), AR, SOL, scale=2.6)


def frame(path):
    """Colunas jônicas de mármore com caneluras, anéis azuis e primavera (buganvília) florida nos cantos."""
    reset()
    f = Frame('white', 'gold', 'ouro', 'blue', 'leaf', 'fresh', 'pink', 'rose', 'core', 'stone')
    canelura = lambda a, h: 1 - .055 * abs(sin(10 * a)) ** 2.4
    f.lathe('white', 24, 0, [(24.5, 206), (26, 600), (27, 1228)], 120, True, canelura)
    for y in (330, 640, 950):                                            # anel azul entre dois filetes de ouro
        f.lathe('blue', 24, 0, [(25.6, y), (27.8, y + 1), (27.8, y + 25), (25.6, y + 26)], 48)
        for d in (0, 24):
            f.lathe('gold', 24, 0, [(27, y + d - 3), (30, y + d - 2), (30, y + d + 2), (27, y + d + 3)], 48)
    f.lathe('gold', 24, 0, [(25, 200), (29, 203), (29, 211), (25, 214)], 48)
    f.lathe('white', 24, 0, [(34, 176), (31, 190), (25, 204)], 48)       # equino, almofada e volutas
    f.box('white', -30, 62, 162, 184, -26, 26)
    for x, lado in ((-10, -1), (58, 1)):
        f.poly('white', [(x + 21 * cos(tau * i / 32), 184 + 21 * sin(tau * i / 32)) for i in range(32)], -20, 26)
        volta = [(x + lado * -(17.5 - 14 * t) * cos(.5 + 4.6 * pi * t), 184 - (17.5 - 14 * t) * sin(.5 + 4.6 * pi * t)) for t in (i / 44 for i in range(45))]
        for (xa, ya), (xb, yb), k in zip(volta, volta[1:], range(44)):      # fita chata em caracol, que afina para dentro
            g = 2.2 - k * .022
            na, nb = (((xa - x) / math.hypot(xa - x, ya - 184), (ya - 184) / math.hypot(xa - x, ya - 184)), ((xb - x) / math.hypot(xb - x, yb - 184), (yb - 184) / math.hypot(xb - x, yb - 184)))
            fita = [(xa + na[0] * g, ya + na[1] * g), (xb + nb[0] * g, yb + nb[1] * g), (xb - nb[0] * g, yb - nb[1] * g), (xa - na[0] * g, ya - na[1] * g)]
            f.poly('ouro', fita if lado < 0 else fita[::-1], 24, 29)
        f.ball('ouro', x, 184, 26, 4.4)
    f.box('white', -40, 72, 146, 162, -40, 40)
    f.box('gold', -40, 75, 141, 148, -43, 43)
    f.lathe('white', 24, 0, [(28, 1222), (38, 1232), (38, 1240), (32, 1248), (42, 1260), (42, 1272)], 48)
    f.lathe('gold', 24, 0, [(31, 1244), (34, 1246), (34, 1250), (31, 1252)], 48)
    f.box('stone', -40, 74, 1272, 1342, -60, 50)
    f.box('white', -40, 78, 1268, 1280, -60, 54)
    f.foliage(CORNER, [('leaf', 5), ('fresh', 4)], 'core', leaf=8.5, each=70)
    f.foliage(CORNER, [('pink', 5), ('rose', 4)], 'core', leaf=9.5, each=74, seed=9, petal=True)
    f.shoot(path, dict(white=dict(color='#fdf4e6', rough=.5, mottle=.3, second='#e6d2b8', scale=.03), gold=GOLD, ouro=dict(color='#eda52e', rough=.5), blue=dict(color='#1f66d8', rough=.35), leaf=dict(color='#2a9150', rough=.5), fresh=dict(color='#6cbf4a', rough=.5),
                       pink=dict(color='#ff3f9a', rough=.55), rose=dict(color='#ff74c0', rough=.55), core=dict(color='#1c5a40', rough=.9), stone=dict(color='#f0d9b4', rough=.8, mottle=.4, second='#d9b88c', scale=.03)),
            sky=('#b9d9ff', '#ffdcb0', .6), sun=('#fff0d2', 1.5))
