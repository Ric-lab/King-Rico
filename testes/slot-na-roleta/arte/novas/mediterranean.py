U = lambda y: 1823 - y
SOL = [((-420, -440, 400), '#fff3d8', 2.7), ((420, -180, 200), '#ffd3a0', .8)]      # sol da esquerda, com um resto quente da direita
AR = ('#b4d6ff', '#ffe2bc', .58)
MARMORE = dict(color='#fff4e0', rough=.6, mottle=.3, second='#e9cfa6', scale=.07)


def coliseu(path):
    """Coliseu inteiro e de frente, visto por quem está em pé na praça (uma unidade é um pixel do quadro). Poucos arcos e largos, para se ler no celular:
    à esquerda a parede de fora com os quatro andares; à direita ela quebra em degraus e fica o anel de dentro, de dois andares."""
    reset()
    m = {k: Mesh() for k in ('pedra', 'claro', 'vao', 'quebra')}
    A, B, VAOS = 116, 100, 28
    P = lambda a, q, z: (A * q * cos(a), B * q * sin(a), z)
    passo = tau / VAOS
    def andar(k, lo, hi, z0, h, arco=True, grosso=.1):
        """Um andar do vão lo ao hi (em 28 avos de volta, a partir da direita), na elipse de tamanho k."""
        for i in range(lo, hi):
            pt = lambda u, q, z: P((i + u) * passo, q, z)
            q1, z1 = k - grosso, z0 + h
            if arco:
                us = [.21 + .58 * j / 12 for j in range(13)]
                topo = [z0 + h * (.45 + .27 * sqrt(max(0, 1 - (2 * j / 12 - 1) ** 2))) for j in range(13)]
                for a, c in ((0, .21), (.79, 1)):
                    m['pedra'].add([pt(a, k, z0), pt(c, k, z0), pt(c, k, z1), pt(a, k, z1)], [(0, 1, 2, 3)])
                for j in range(12):
                    m['pedra'].add([pt(us[j], k, topo[j]), pt(us[j + 1], k, topo[j + 1]), pt(us[j + 1], k, z1), pt(us[j], k, z1)], [(0, 1, 2, 3)])
                    m['pedra'].add([pt(us[j], k, topo[j]), pt(us[j], q1, topo[j]), pt(us[j + 1], q1, topo[j + 1]), pt(us[j + 1], k, topo[j + 1])], [(0, 1, 2, 3)])
                    a, c = (P((i + us[n]) * passo, k + .006, topo[n]) for n in (j, j + 1))      # a aduela clara em volta do arco
                    m['claro'].beam(a, c, 1.05, 1.05, 6)
                for u in (.21, .79):
                    m['pedra'].add([pt(u, k, z0), pt(u, q1, z0), pt(u, q1, topo[0]), pt(u, k, topo[0])], [(0, 1, 2, 3), (3, 2, 1, 0)])
                    m['claro'].beam(pt(u, k + .006, z0), pt(u, k + .006, topo[0]), 1.05, 1.05, 6)
                m['vao'].add([pt(0, q1, z0), pt(1, q1, z0), pt(1, q1, z1), pt(0, q1, z1)], [(0, 1, 2, 3)])
            else:                                                        # ático: parede cheia, com uma janela a cada dois vãos
                m['pedra'].add([pt(0, k, z0), pt(1, k, z0), pt(1, k, z1), pt(0, k, z1)], [(0, 1, 2, 3)])
                if i % 2:
                    m['vao'].add([pt(.34, k + .006, z0 + h * .32), pt(.66, k + .006, z0 + h * .32), pt(.66, k + .006, z0 + h * .64), pt(.34, k + .006, z0 + h * .64)], [(0, 1, 2, 3)])
            m['pedra'].add([pt(0, k, z1), pt(1, k, z1), pt(1, q1, z1), pt(0, q1, z1)], [(0, 1, 2, 3)])
            m['pedra'].add([pt(0, q1, z0), pt(1, q1, z0), pt(1, q1, z1), pt(0, q1, z1)], [(3, 2, 1, 0)])
            m['claro'].beam(pt(0, k + .008, z0), pt(0, k + .008, z0 + h * .88), 2., 1.8, 10)
            for z, s, e in ((z0 + h * .9, .02, 2.2), (z1 - 1.2, .034, 2.6)):      # a cornija que separa os andares
                m['claro'].add([pt(0, k, z - e), pt(1, k, z - e), pt(1, k + s, z), pt(0, k + s, z), pt(0, k + s, z + e * .6), pt(1, k + s, z + e * .6), pt(1, k, z + e * .6), pt(0, k, z + e * .6)], [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 6, 7)])
        for i in (lo, hi):                                               # a espessura da parede, onde ela acaba
            m['quebra'].add([P(i * passo, k, z0), P(i * passo, k - grosso, z0), P(i * passo, k - grosso, z0 + h), P(i * passo, k, z0 + h)], [(0, 1, 2, 3), (3, 2, 1, 0)])
    base = [P(tau * i / 96, 1.035 if 11 * passo <= tau * i / 96 <= 25 * passo + .05 else .9, z) for z in (0, 4) for i in range(96)]
    m['claro'].add(base, [(i, (i + 1) % 96, 96 + (i + 1) % 96, 96 + i) for i in range(96)] + [tuple(range(96, 192))])
    pisos = ((4, 43), (47, 41), (88, 39), (127, 35))
    for (z0, h), fim, arco in zip(pisos, (25, 24, 23, 22), (True, True, True, False)):
        andar(1., 11, fim, z0, h, arco)
        a = fim * passo                                                  # pedras soltas no corte, para a quebra não parecer uma régua
        for n in range(4):
            d = (.34, .22, .28, .12)[n]
            v = [P(a + passo * s, q, z0 + h * (n + e) / 4.4) for q in (.99, .91) for s, e in ((-.02, 0), (d, 0), (d, 1), (-.02, 1))]
            m['quebra'].add(v, [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (1, 5, 6, 2)])
    for z0, h in pisos[:2]:
        andar(.86, 0, VAOS, z0, h, True, .08)
    for i in range(VAOS * 3):                                            # o resto do terceiro andar de dentro, gasto pelo tempo: desce em degraus pequenos para a direita
        a = (i + .5) / 3 * passo
        h = (12, 14, 11, 9, 12, 8, 6, 9, 5)[i % 9] + 13 * max(0, cos(a - 1.42 * pi)) ** 6
        v = [P((i / 3 + s / 3) * passo, q, 88 + e) for q in (.855, .79) for s, e in ((0, 0), (1, 0), (1, h), (0, h))]
        m['quebra'].add(v, [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (1, 5, 6, 2), (0, 3, 7, 4)])
    m['pedra'].make('pedra', material('pedra', '#f7bd74', .85, mottle=.6, second='#e08f52', scale=.05))
    m['claro'].make('claro', material('claro', '#ffdf9f', .7))
    m['quebra'].make('quebra', material('quebra', '#e59a5c', .9, mottle=.5, second='#c9744a', scale=.12))
    m['vao'].make('vao', material('vao', '#6e2c3c', .9, glow='#b0402c', power=.1))
    ambient('#b8c8ff', '#ffd0a0', .62)
    light('SUN', (-300, -420, 330), (0, 0, 60), '#ffeccb', 2.7, .03)
    light('SUN', (420, -200, 120), (0, 0, 60), '#ffb070', .5, .1)
    shoot(path, (1160, 960), (0, -1100, 30), (0, 0, 30), lens=1100 * 36 / 290, rise=70 / 290, samples=32)


def templo(m, cx, cy, z0, s, giro):
    """O Partenon em metros (oito colunas na frente, dez do lado), virado de giro e posto em (cx, cy, z0) com s pontos por metro."""
    p = {n: Mesh() for n in ('marmore', 'friso', 'dentro', 'porta', 'ouro')}
    A, B, H = 15.4, 22., 11.4                                            # meia largura, meia profundidade, altura da coluna
    for k in range(3):
        g = 2.7 - k * .95
        p['marmore'].box(-A - g, A + g, -B - g, B + g, k * 1.05, (k + 1) * 1.05)
    z = 3.15
    lugar = [(-A + 1 + i * (2 * A - 2) / 7, y) for i in range(8) for y in (-B + 1, B - 1)] + [(x, -B + 1 + j * (2 * B - 2) / 9) for j in range(1, 9) for x in (-A + 1, A - 1)]
    for x, y in lugar:                                                   # colunas dóricas: fuste que afina, equino e ábaco
        p['marmore'].lathe([(1.28, 0), (1.25, 2), (1.0, H - 1.1), (1.02, H - 1.), (1.5, H - .45), (1.5, H - .4)], x, y, 20, z=z)
        p['marmore'].box(x - 1.6, x + 1.6, y - 1.6, y + 1.6, z + H - .42, z + H + .15)
    p['dentro'].box(-A + 1.2, A - 1.2, -B + 5.2, B - 5.2, z, z + H + .1)      # a cela, na sombra: é ela que faz as colunas saltarem
    p['porta'].box(-3.1, 3.1, -B + 4.9, -B + 5.4, z, z + 8.6)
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
            p['marmore'].prism(pts, y - 1. - .06 * (a[0] < -1), y + 1.)     # uma água um fio à frente da outra: no mesmo plano a emenda sai preta
    p['ouro'].ball((0, -B - .9, f + alto + 1.5), 1.15, 20)
    for (xa, za), (xb, zb) in (((-A - 1.5, f), (0, f + alto + .4)), ((0, f + alto + .4), (A + 1.5, f))):      # telhado de placas de mármore
        p['telha'] = p.get('telha') or Mesh()
        p['telha'].add([(xa, -B, za), (xb, -B, zb), (xb, B, zb), (xa, B, za)], [(0, 1, 2, 3)])
    q, w = cos(giro), sin(giro)
    for n, malha in p.items():
        k = len(m[n].v)
        m[n].add([(cx + s * (x * q - y * w), cy + s * (x * w + y * q), z0 + s * h) for x, y, h in malha.v], malha.f)
        m[n].smooth[-len(malha.f):] = malha.smooth


def casa(m, x, y, z, w, h, parede='cal', cupula=False, porta=0):
    """Casa caiada de ilha grega, de frente: cubo branco, beiral, porta em arco e janelas azuis grandes, e às vezes a cúpula. porta: em que vão ela fica."""
    m[parede].box(x - w / 2, x + w / 2, y, y + 30, z, z + h)
    m['cal'].box(x - w / 2 - 1.6, x + w / 2 + 1.6, y - 1.6, y + 31, z + h, z + h + 3.4)
    n = max(1, round(w / 16))
    for i in range(n):
        u = x - w / 2 + (i + .5) * w / n
        if i == porta:
            m['cal'].box(u - 6, u + 6, y - 1, y + 1, z, z + 17)
            m['azul'].box(u - 4.2, u + 4.2, y - 1.8, y + 1, z, z + 12)
            m['azul'].prism([(u + 4.2 * cos(pi * k / 14), z + 12 + 4.2 * sin(pi * k / 14)) for k in range(15)], y - 1.8, y + 1)
        else:
            m['azul'].box(u - 3.4, u + 3.4, y - 1.4, y + 1, z + 9, z + 18)
        if h > 36:
            m['azul'].box(u - 3.4, u + 3.4, y - 1.4, y + 1, z + h - 14, z + h - 5)
    if cupula:
        r = w * .34
        m['cal'].lathe([(r * 1.06, 0), (r * 1.06, 7), (r * 1.14, 7.6), (r * 1.14, 9)], x, y + 15, 40, z=z + h + 3)
        m['cupula'].lathe([(r * cos(pi / 2 * i / 12), r * sin(pi / 2 * i / 12)) for i in range(13)], x, y + 15, 40, z=z + h + 11.8)
        m['ouro'].beam((x, y + 15, z + h + 11 + r), (x, y + 15, z + h + 18 + r), 1., .8, 8)


def cipreste(m, x, y, z, h):
    m['cipreste'].lathe([(h * r, h * t) for r, t in ((.03, 0), (.1, .06), (.135, .22), (.125, .45), (.085, .7), (.04, .9), (.004, 1))], x, y, 18, lambda a, t: 1 + .12 * sin(5 * a + t * .3) + .06 * sin(9 * a - t * .5), z=z)


def acropole(path):
    """O lado grego em pixels do quadro, todo de frente: o Partenon no alto do muro, a escadaria que sobe do cais até ele e as casas brancas de cúpula azul no pé da rocha."""
    X, ALTO, PE = 702, U(322), U(452)                                    # o meio da escadaria, o piso do templo e o cais
    def rocha(m, x0, x1):
        n, k = 90, 60
        v = []
        for j in range(k + 1):
            f = j / k                                                    # 0 no pé do muro, 1 no cais
            for i in range(n + 1):
                x = x0 + (x1 - x0) * i / n
                if x0 < X:
                    x -= 30 * f * (1 - i / n)                            # a ponta de fora abre para baixo
                dobra = 1 - abs(noise.noise(Vector((x / 26, f * 1.4, 4)))) * 2.2
                v.append((x, 62 - 26 * f - 13 * noise.noise(Vector((x / 34, f * 2.6, 2))) - 9 * max(-.5, dobra) - 3 * sin(f * 21 + 2 * noise.noise(Vector((x / 30, 0, 6)))), ALTO - 26 - (ALTO - 26 - PE) * f))
        m['rocha'].add(v, [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(k) for i in range(n)], True)
    def build(m):
        m['marmore'].box(560, 863, -92, -60, PE - 2, PE + 2.4)            # a calçada em que casas e escadaria pisam
        templo(m, X, 220, ALTO, 5.75, 0)
        for a, b in ((574, X - 26), (X + 26, 860)):                      # o muro de arrimo, aberto no meio para a escadaria
            m['muro'].box(a, b, 52, 330, ALTO - 34, ALTO - 3)
            m['marmore'].box(a - 2, b, 48, 330, ALTO - 4, ALTO + .4)
            rocha(m, a, b)
        n = 17
        for k in range(n):                                               # degraus: mais largos embaixo, com a beira clara
            z0, z1, y = PE + (ALTO - PE) * k / n, PE + (ALTO - PE) * (k + 1) / n, -60 + 118 * k / n
            w = 40 - 15 * k / (n - 1)
            m['degrau'].box(X - w, X + w, y, 90, z0, z1 - 1.9)
            m['marmore'].box(X - w - .8, X + w + .8, y - 1.6, 90, z1 - 2, z1)
            for s in (-1, 1):                                            # a mureta que acompanha os degraus
                m['muro2'].box(X + s * (w + 4) - 4, X + s * (w + 4) + 4, y - 2, 92, z0, z1 + 5)
        for s in (-1, 1):
            x = X + s * 46
            m['marmore'].box(x - 7, x + 7, -72, -58, PE, PE + 20)
            m['marmore'].box(x - 8.6, x + 8.6, -74, -56, PE + 20, PE + 23.5)
            for a, r in ((0, 6.4), (2.1, 5.4), (4.2, 5.8)):
                m['flor'].ball((x + 4.5 * cos(a), -65 + 3 * sin(a), PE + 29 + 2.6 * sin(a + 1)), r, 14, .85)
        for x, y, w, h, cor, cup, porta in ((640, -30, 40, 64, 'amarela', 0, 9), (766, -30, 38, 70, 'cal', 1, 9), (806, -34, 40, 56, 'rosa', 0, 9),      # as de trás
                                            (591, -70, 40, 34, 'rosa', 0, 1), (631, -76, 40, 30, 'cal', 1, 0), (783, -76, 58, 30, 'cal', 0, 1), (838, -70, 44, 38, 'amarela', 0, 0)):
            casa(m, x, y, PE, w, h, cor, bool(cup), porta)
        for x, y, h in ((664, -20, 92), (742, -20, 98), (612, -24, 74), (571, -20, 66)):
            cipreste(m, x, y, PE, h)
        for x, z, r in ((611, 4, 6), (653, 4, 6), (752, 4, 6.5), (813, 4, 6)):
            for a in range(4):
                m['flor'].ball((x + r * .7 * cos(a * 1.7), -84 + 3 * sin(a), PE + z + r * .45 * sin(a * 2.3)), r * .72, 12, .85)
    flat(path, build, dict(rocha=dict(color='#eeb070', rough=.95, mottle=.6, second='#c97a4e', scale=.05, bump=.2), muro=dict(color='#ffd596', second='#eeb873', brick=(20, 9.5), joint='#b9774a', rough=.85),
                           muro2=dict(color='#f3c283', rough=.85), degrau=dict(color='#e9c9a4', rough=.8), marmore=MARMORE, friso=dict(color='#ffe3b4', rough=.7), dentro=dict(color='#a8708a', rough=.9), porta=dict(color='#6a3558', rough=.9), telha=dict(color='#f6dcb6', rough=.8),
                           cal=dict(color='#fffdf8', rough=.75), rosa=dict(color='#ffc4ac', rough=.75), amarela=dict(color='#ffdc8e', rough=.75), azul=dict(color='#1f66d8', rough=.5), cupula=dict(color='#1c64e0', rough=.3), ouro=dict(color='#ffc43a', rough=.4),
                           flor=dict(color='#ff4fa0', rough=.7), cipreste=dict(color='#2f8a4e', rough=.9, mottle=.6, second='#1c6a45', scale=.12)), AR, SOL, samples=32)


def pinheiros(path):
    """Pinheiro-manso de Roma, de copa em guarda-chuva, atrás do lado quebrado do Coliseu."""
    rnd = random.Random(4)
    def build(m):
        for x, top, r, pe in ((262, 300, 37, 446),):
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
    canelura = lambda a, h: 1 - .085 * abs(sin(9 * a)) ** 2
    f.lathe('white', 24, 0, [(24.5, 206), (26, 600), (27, 1228)], 120, True, canelura)
    for y in (330, 640, 950):                                            # anel azul entre dois filetes de ouro
        f.lathe('blue', 24, 0, [(25.6, y), (27.8, y + 1), (27.8, y + 25), (25.6, y + 26)], 48)
        for d in (0, 24):
            f.lathe('gold', 24, 0, [(27, y + d - 3), (30, y + d - 2), (30, y + d + 2), (27, y + d + 3)], 48)
    f.lathe('gold', 24, 0, [(25, 200), (29, 203), (29, 211), (25, 214)], 48)
    f.lathe('white', 24, 0, [(34, 176), (31, 190), (25, 204)], 48)       # equino, almofada e volutas
    f.box('white', -30, 62, 162, 184, -26, 26)
    for x, lado in ((-10, -1), (58, 1)):
        f.poly('white', [(x + 21 * cos(tau * i / 32), 184 + 21 * sin(tau * i / 32)) for i in range(32)], -20, 27.5)      # à frente da almofada: duas faces no mesmo plano saem pretas
        volta = [(x - lado * (16.4 - 13 * u) * cos(.5 + 3.6 * pi * u), 184 - (16.4 - 13 * u) * sin(.5 + 3.6 * pi * u), 28.4) for u in (i / 60 for i in range(61))]
        for k, (a, b) in enumerate(zip(volta, volta[1:])):               # fio de ouro em caracol, que afina para dentro
            f.beam('ouro', a, b, 1.9 - k * .012, 1.9 - k * .012, 8)
        f.ball('ouro', x, 184, 26, 4.4)
    f.box('white', -40, 72, 146, 162, -40, 40)
    f.box('gold', -40, 75, 141, 148, -43, 43)
    f.lathe('white', 24, 0, [(28, 1222), (38, 1232), (38, 1240), (32, 1248), (42, 1260), (42, 1272)], 48)
    f.lathe('gold', 24, 0, [(31, 1244), (34, 1246), (34, 1250), (31, 1252)], 48)
    f.box('stone', -40, 74, 1272, 1342, -60, 50)
    f.box('white', -40, 78, 1268, 1280, -60, 54)
    f.foliage(CORNER, [('leaf', 5), ('fresh', 4)], 'core', leaf=8.5, each=70)
    f.foliage(CORNER, [('pink', 5), ('rose', 4)], 'core', leaf=9.5, each=74, seed=9, petal=True)
    f.shoot(path, dict(white=dict(color='#ffffff', rough=.5, mottle=.2, second='#e6e4f4', scale=.03), gold=GOLD, ouro=dict(color='#eda52e', rough=.5), blue=dict(color='#1f66d8', rough=.35), leaf=dict(color='#2a9150', rough=.5), fresh=dict(color='#6cbf4a', rough=.5),
                       pink=dict(color='#ff3f9a', rough=.55), rose=dict(color='#ff74c0', rough=.55), core=dict(color='#1c5a40', rough=.9), stone=dict(color='#dfe2f4', rough=.8, mottle=.3, second='#c3c8e6', scale=.03)),
            sky=('#c4d2ff', '#f3e6ff', .62), sun=('#fffaf0', 1.45))
