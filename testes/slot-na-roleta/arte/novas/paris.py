U = lambda y: 1823 - y


def arco(path):
    """Arco do Triunfo em metros, de frente para o King: vão grande na frente, vão menor do lado, relevos, friso e ático com escudos."""
    reset()
    stone, trim, relief = (Mesh() for _ in range(3))
    L, D, H = 22.4, 11., 49.5                                            # meia largura, meia fundura e altura
    a, spring = 7.3, 21.5                                                # meio vão e nascença do arco grande
    b, low = 4.2, 14.5                                                   # vão lateral
    def face(m, half, r, z0, top, put, d0, d1, n=28):
        """Parede com um arco vazado: contorno em fatias, da parede até o vão."""
        arc = [(-r, 0.)] + [(-r * cos(pi * i / n), z0 + r * sin(pi * i / n)) for i in range(n + 1)] + [(r, 0.)]
        out = [(-half, 0.)] + [(-half + 2 * half * i / n, top) for i in range(n + 1)] + [(half, 0.)]
        for (p, q), (u, v) in zip(zip(arc, arc[1:]), zip(out, out[1:])):
            m.add([put(*p, d0), put(*q, d0), put(*v, d0), put(*u, d0)], [(0, 1, 2, 3)])
            m.add([put(*p, d0), put(*q, d0), put(*q, d1), put(*p, d1)], [(0, 1, 2, 3)])                      # intradorso
    front, side = (lambda u, z, d: (u, -D + d, z)), (lambda u, z, d: (d - L, u, z))
    face(stone, L, a, spring, 34, front, 0, 2 * D)
    face(stone, D, b, low, 34, side, 0, L - a)
    stone.box(.2 - L, -a, D - .6, D - .2, 0, 33.8); stone.box(a, L - .2, D - .6, D - .2, 0, 33.8)      # paredes de trás, um dedo para dentro das de frente
    stone.box(L - .6, L - .2, .2 - D, D - .2, 0, 33.8)
    for r, w, d in ((a + .55, .55, -.35), (a + 1.6, .28, -.25)):           # moldura do arco
        pts = [front(-r * cos(pi * i / 36), spring + r * sin(pi * i / 36), d) for i in range(37)]
        for p, q in zip(pts, pts[1:]):
            trim.beam(p, q, w, w, 8)
    pts = [side(-(b + .5) * cos(pi * i / 24), low + (b + .5) * sin(pi * i / 24), -.3) for i in range(25)]
    for p, q in zip(pts, pts[1:]):
        trim.beam(p, q, .45, .45, 8)
    trim.box(-1.1, 1.1, -D - 1, -D + .4, spring + a - .8, spring + a + 2.6)      # chave do arco
    def belt(m, z0, z1, out):
        m.box(-L - out, L + out, -D - out, D + out, z0, z1)
    belt(trim, 0, 1.6, .9); belt(trim, 34, 35.2, .9); belt(stone, 35.2, 37.6, .1); belt(trim, 37.6, 38.6, 1.3); belt(trim, 38.6, 39.6, 1.9)
    belt(stone, 39.6, 47.6, -.4); belt(trim, 47.6, 48.6, .5); belt(trim, 48.6, H, 1.)
    for s in (-1, 1):                                                    # impostas e relevos dos pilares
        trim.box(*sorted((s * a, s * (L + .3))), -D - .5, -D + .3, spring - .8, spring + .5)
        c = s * (a + L) / 2
        trim.box(c - 5.2, c + 5.2, -D - 1.2, -D, 5.2, 6.4)
        rnd = random.Random(5 + s)
        for x, z, h, q in ((-2.6, 6.4, 8.2, 1.35), (0, 6.6, 10.6, 1.6), (2.6, 6.4, 8.6, 1.35), (-1.3, 10.5, 7.4, 1.1), (1.4, 10.3, 7.8, 1.1)):
            relief.lathe([(q, 0), (q * .82, h * .45), (q, h * .68), (q * .5, h * .8)], c + x, -D - .5, 14, z=z)
            relief.ball((c + x, -D - .7, z + h * .93), q * .56, 14)
        relief.add([(c + x, -D - .4, z) for x, z in ((-4.4, 16.4), (-1.6, 17.6), (0, 16.8), (1.6, 17.6), (4.4, 16.4), (3.2, 19.6), (0, 18.4), (-3.2, 19.6))], [(0, 1, 7), (1, 2, 6, 7), (2, 3, 5, 6), (3, 4, 5)])
        trim.box(c - 5.4, c + 5.4, -D - .45, -D, 25.2, 32.2)             # quadro de cima
        relief.box(c - 4.6, c + 4.6, -D - .7, -D - .3, 26, 31.4)
        for k in range(5):
            relief.ball((c - 3.6 + k * 1.8, -D - .8, 28.6 + .7 * (k % 2)), .95, 12)
    for k in range(-9, 10):                                              # friso
        relief.ball((k * 2.45, -D - .15, 36.4), .82, 10)
        if abs(k) < 5:
            relief.ball((-L - .15, k * 2.3, 36.4), .82, 10)
    for k in range(-5, 6):                                               # escudos do ático
        x = k * 3.9
        trim.ball((x, -D + .1, 43.6), 1.35, 18)
        stone.box(x + 1.75, x + 2.15, -D - .1, -D + .5, 40, 47.6)
        if abs(k) < 3:
            trim.ball((.1 - L, k * 3.9, 43.6), 1.35, 18)
    look = dict(rough=.75, mottle=.45, scale=.18)
    stone.make('pedra', material('pedra', '#fbe6c4', second='#e8c296', **look))
    trim.make('moldura', material('moldura', '#fff2d8', .7))
    relief.make('relevo', material('relevo', '#f4d6a8', .75))
    ambient('#a99cf0', '#ffb8a0', .5)
    light('SUN', (420, -330, 260), (0, 0, 20), '#ffe4b8', 3.3, .03)
    light('SUN', (-300, -120, 90), (0, 0, 20), '#ff9fc0', .7, .05)
    light('POINT', (0, 0, 16), (0, 0, 0), '#ffae5a', 4200, 3)
    shoot(path, (760, 760), (-172, -306, 9), (0, 0, 24.6), lens=190, samples=32)


def city(path, on=True):
    """Paris em volta: prédios de pedra clara com sacada, mansarda azul, chaminés e janelas acesas."""
    rnd = random.Random(12)
    def predio(m, x, w, top, y, far=False):
        wall, cap = ('far', 'farcap') if far else ('wall', 'slate')
        h = w * .34 if far else w * .3
        m[wall].box(x - w / 2, x + w / 2, y, y + 40, 1100, U(top))
        for v in range(int(top) + 26, 700, 34):
            m[wall if far else 'trim'].box(x - w / 2 - 1, x + w / 2 + 1, y - 2.4, y, U(v + 2.4), U(v))
        m['farcap' if far else 'trim'].box(x - w / 2 - 2, x + w / 2 + 2, y - 3, y + 40, U(top), U(top - 4))
        m[cap].box(x - w / 2 + 1, x + w / 2 - 1, y + 1, y + 40, U(top - 4), U(top - 4 - h), .82)
        n = max(2, round(w / 17))
        for i in range(n):
            cx = x + (i + .5 - n / 2) * w / n
            for v in range(int(top) + 6, 640, 17 if far else 34):
                kind = 'lit' if rnd.random() < .62 and (on or far) else 'dark'         # as de longe ficam como estão; as de perto acendem no jogo
                q = 2.1 if far else 3.6
                m[kind].box(cx - q, cx + q, y - .8, y, U(v + (9 if far else 19)), U(v))
            if not far:                                                  # lucarna e chaminé
                m['trim'].box(cx - 4.4, cx + 4.4, y - 2, y + 6, U(top - 5), U(top - 5 - h * .62))
                lit = rnd.random() < .5
                m['lit' if lit and on else 'dark'].box(cx - 2.8, cx + 2.8, y - 3, y - 2, U(top - 6), U(top - 4 - h * .5))
        for q in (-.32, .3):
            m[wall].box(x + q * w - 3, x + q * w + 3, y + 12, y + 20, U(top - h), U(top - h - 11))
            m['pot'].box(x + q * w - 1.6, x + q * w + 1.6, y + 14, y + 18, U(top - h - 11), U(top - h - 16))
    def build(m):
        x = 40
        while x < 860:
            w = rnd.uniform(50, 74)
            predio(m, x + w / 2, w, rnd.uniform(334, 366), 120, True)
            x += w + 1
        for x, w, top in ((76, 66, 378), (143, 62, 396), (206, 60, 372), (268, 58, 392), (330, 62, 380), (520, 64, 400), (586, 60, 420), (762, 62, 424), (826, 64, 404)):
            predio(m, x, w, top, 40)
    flat(path, build, dict(
        far=dict(color='#e79a9a', rough=.85), farcap=dict(color='#9a6cc0', rough=.8), wall=dict(color='#f6cf9e', rough=.8, mottle=.4, second='#e2a47e', scale=.03), trim=dict(color='#ffe4ba', rough=.7),
        slate=dict(color='#6a63b4', rough=.5, mottle=.4, second='#4a4590', scale=.06), pot=dict(color='#c8583c', rough=.7), lit=dict(color='#ffd98a', glow='#ffb840', power=1.1), dark=dict(color='#6f5aa6', rough=.3)),
        ('#c9a0ea', '#ff9f88', .62), [((-420, -420, 300), '#ffe0b4', 2.1)], 24)


def city_off(path):
    city(path, False)
