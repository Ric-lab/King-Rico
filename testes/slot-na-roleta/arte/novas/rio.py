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


VERDES = dict(mata=dict(color='#3da04a', rough=.95), clara=dict(color='#66bd4c', rough=.95), funda=dict(color='#23794c', rough=.95), prata=dict(color='#a9d5a0', rough=.95),
              ipe=dict(color='#ffd23a', rough=.9), quaresma=dict(color='#b765e0', rough=.9))


def copa(m, rnd, x, y, z, r):
    """Uma árvore da mata vista de longe: a copa em tufos; uma em cada vinte é ipê-amarelo, quaresmeira ou embaúba prateada."""
    nome = rnd.choices(('mata', 'clara', 'funda', 'prata', 'ipe', 'quaresma'), (42, 30, 24, 3, 1.6, 1.6))[0]
    m[nome].ball((x, y, z), r, 10, .8)
    for _ in range(5):
        a, q = rnd.random() * tau, rnd.uniform(.35, .75)
        m[nome].ball((x + r * q * cos(a), y + r * q * sin(a) - r * .2, z + r * rnd.uniform(.1, .55)), r * rnd.uniform(.38, .6), 8, .85)


def corcovado(path):
    """O morro do Corcovado em pixels do quadro: o pico no meio (x = 431), paredão de granito de um lado e mata atlântica no resto."""
    rnd = random.Random(11)
    X, TOPO = 431.5, U(300)
    def alto(x, y):
        dx, dy = x - X, y * .9
        r = sqrt(dx * dx + dy * dy)
        cai = 104 * (1 - math.exp(-(r / 88) ** 2.1)) + .36 * max(0, r - 46) + .0004 * r * r
        ombro = 30 * math.exp(-((dx - 122) / 40) ** 2) + 22 * math.exp(-((dx + 128) / 52) ** 2)      # os dois ombros do morro
        return TOPO - cai + ombro + min(1, max(0, r - 30) / 40) * (13 * noise.noise(Vector((x / 47, y / 47, 3))) + 7 * noise.noise(Vector((x / 19, y / 19, 8))))
    def build(m):
        n, x0, x1, y0, y1 = 170, X - 330, X + 330, -620, 190
        grade = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n) for j in range(n + 1) for i in range(n + 1)]
        m['rocha'].add([(x, y, alto(x, y)) for x, y in grade], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], True)
        for k in range(4300):
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, 60)
            r = sqrt((x - X) ** 2 + (y * .9) ** 2)
            if r < 34 or 26 < x - X < 78 and r < 122 and y < 0 and rnd.random() < .93:      # embaixo do mirante e no paredão a pedra aparece
                continue
            copa(m, rnd, x, y, alto(x, y) + 2, rnd.uniform(5.5, 9.5) * (1 + .7 * min(1, max(0, -y) / 420)))
    reset()
    m = {n: Mesh() for n in ('rocha', *VERDES)}
    build(m)
    m['rocha'].make('rocha', material('rocha', '#c9a48c', .9, mottle=.75, second='#8f7a80', scale=.03, bump=.35))
    for n, look in VERDES.items():
        m[n].v and m[n].make(n, material(n, **look))
    ambient('#a9d4ff', '#bfe6a0', .5)
    for at, color, power in TARDE:
        light('SUN', at, (0, 0, 0), color, power, .05)
    shoot(path, (863, 1823), (431.5, -2900, 911.5 + 520), (431.5, 0, 911.5), ortho=863, samples=24)


def pao(path):
    """Pão de Açúcar e Morro da Urca ao longe: granito liso, mata no pé e no alto da Urca, e as estações do bondinho."""
    rnd = random.Random(3)
    def dome(m, x, y, foot, top, w, h_, seed, lean=0., esmaga=.8):
        h, n, rings = top - foot, 72, 34
        pts = []
        for j in range(rings + 1):
            t = j / rings
            r = (1 - t ** h_) ** .5
            for i in range(n):
                a = tau * i / n
                q = r * (1 + .1 * noise.noise(Vector((cos(a) * 1.5, sin(a) * 1.5, t * 2 + seed))))
                pts.append((x + w * (q * cos(a) + lean * t * t), y + w * esmaga * q * sin(a), foot + h * t))
        m['rocha'].add(pts, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rings) for i in range(n)], True)
        return lambda a, t: (x + w * ((1 - t ** h_) ** .5 * cos(a) + lean * t * t), y + w * esmaga * (1 - t ** h_) ** .5 * sin(a), foot + h * t)
    def build(m):
        grande = dome(m, 205, 60, U(400), U(196), 62, 2.7, 1.7, -.1)
        urca = dome(m, 92, 0, U(400), U(288), 78, 2.3, 4.4)
        for lugar, quantas, ate, tam in ((grande, 560, .17, 5), (urca, 620, .3, 5.4)):
            for _ in range(quantas):                                     # a mata sobe do pé, rala para cima
                a, t = pi + rnd.random() * pi, min(.97, abs(rnd.gauss(0, ate * .55)))
                x, y, z = lugar(a, t)
                copa(m, rnd, x, y, z, tam * rnd.uniform(.7, 1.25))
        for lugar, quantas, de in ((urca, 150, .8), (grande, 34, .955)):   # e cobre o alto dos dois
            for _ in range(quantas):
                a, t = pi + rnd.random() * pi, rnd.uniform(de, .995)
                x, y, z = lugar(a, t)
                copa(m, rnd, x, y, z, 4.2 * rnd.uniform(.7, 1.2))
        m['casa'].box(195, 211, 40, 60, U(200), U(191))                  # estações do bondinho
        m['casa'].box(84, 104, -20, 0, U(292), U(281))
        m['teto'].box(193, 213, 38, 62, U(191), U(188.6))
        m['teto'].box(82, 106, -22, 2, U(281), U(278.4))
    flat(path, build, dict(rocha=dict(color='#cfb2a2', rough=.9, mottle=.75, second='#927f8c', scale=.045, bump=.35), casa=dict(color='#fff6e4', rough=.7), teto=dict(color='#e8543c', rough=.6), **VERDES),
         ('#a9d4ff', '#ffdcb0', .55), TARDE)


def arcos(path):
    """Arcos da Lapa em metros: dois andares de arcos caiados, com a mureta em cima por onde passa o bonde de Santa Teresa."""
    reset()
    m = {n: Mesh() for n in ('cal', 'friso', 'sombra')}
    PASSO, VAOS, H = 6.43, 13, 17.6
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
    shoot(path, (1500, 400), (larga / 2 + 120, -560, 9 + 30), (larga / 2, 0, 9), ortho=larga * 1.01, samples=32)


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


def arvoredo(path):
    """A mata que aparece atrás dos Arcos, de um lado ao outro."""
    rnd = random.Random(8)
    def build(m):
        for k in range(620):
            y = rnd.random()
            x = rnd.uniform(-30, 700)
            copa(m, rnd, x, 200 - 200 * y, U(424 + 50 * y + 7 * sin(x / 37) + 4 * sin(x / 13)), rnd.uniform(8, 12.5))
    flat(path, build, VERDES, ('#a9d4ff', '#cfe6a0', .5), TARDE)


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
    for name, x, y, a, size, z, w in (('leaf2', -20, -26, .08, 270, 40, .16), ('leaf', -14, -14, .26, 196, 60, .2), ('leaf2', -16, 26, .5, 150, 82, .24), ('leaf', -20, 6, -.2, 150, 88, .23),
                                      ('leaf2', -24, 70, .72, 122, 92, .26), ('leaf', -22, 104, 1.05, 132, 98, .26), ('leaf2', -26, 150, 1.28, 118, 86, .27)):
        broad_leaf(f, name, x, y, a, size, z, w, right=.52)
    for name, x, y, r, z, t in (('pink', 34, 52, 24, 118, .3), ('red', 78, 22, 19, 120, 1.), ('yellow', 14, 112, 19, 126, .7), ('pink', 122, 8, 14, 112, .1)):
        hibisco(f, name, x, y, r, z, t)
    f.shoot(path, dict(red=dict(color='#e3202e', rough=.3), yellow=dict(color='#ffcf1f', rough=.3), green=dict(color='#12a455', rough=.3), blue=dict(color='#1c5fe0', rough=.3), white=dict(color='#fffaf0', rough=.35), gold=GOLD,
                       leaf=dict(color='#3fc23a', rough=.45, mottle=.4, second='#1f9a45', scale=.02), leaf2=dict(color='#17914a', rough=.45, mottle=.4, second='#0c6f45', scale=.02), rib=dict(color='#a5e05a', rough=.5), pink=dict(color='#ff3f8e', rough=.45)),
            sky=('#cfe6ff', '#ffe0b8', .66), sun=('#fff2d2', 1.5))
