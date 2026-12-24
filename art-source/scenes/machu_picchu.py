from kit import *

U = lambda y: 1823 - y


def peaks(path):
    """Huayna Picchu de frente, com o pico menor ao lado e as serras azuis ao longe."""
    def build(m):
        bump = lambda x, c, w: math.exp(-((x - c) / w) ** 2)
        sierra(m['far'], -60, 923, 1500, 160, U(330), lambda x: 120 + 90 * bump(x, 90, 110) + 60 * bump(x, 330, 90) + 105 * bump(x, 800, 90), 40, 6)
        def peak(cx, cy, tall, w, foot, seed, power):
            n, k = 150, 110
            v, z = [], []
            for j in range(k + 1):
                for i in range(n + 1):
                    x, y = (i / n * 2 - 1) * w * 3.1, (j / k * 2 - 1) * w * 2.4
                    d, a = sqrt(x * x + (y * .9) ** 2), math.atan2(y, x)
                    ridge = noise.noise(Vector((cos(a) * 2.6, sin(a) * 2.6, seed + d / 160))) * .34 + noise.noise(Vector((cos(a) * 7, sin(a) * 7, seed * 2 + d / 70))) * .16
                    h = tall / (1 + (d / (w * (1 + ridge))) ** power)
                    h += (9 * noise.noise(Vector((x / 26, y / 26, h / 40 + seed))) + 4 * noise.noise(Vector((x / 9, y / 9, h / 14 + seed)))) * min(1, h / 60)
                    v.append((cx + x, cy + y, U(foot) + h))
            for j in range(k):
                for i in range(n):
                    q = (j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)
                    a, b, c = (Vector(v[t]) for t in q[:3])
                    up = (b - a).cross(c - b).normalized().z
                    spot = noise.noise(Vector((a.x / 22, a.y / 22, a.z / 30 + seed)))
                    z.append((q, up + spot * .3))
            m['rock'].add(v, [q for q, up in z if up < .2], True)
            m['green'].add(v, [q for q, up in z if up >= .2], True)
        peak(632, 700, 322, 94, 338, 3, 2.9)
        peak(478, 820, 205, 58, 330, 9, 2.6)
        peak(826, 900, 215, 66, 338, 14, 2.4)
    flat(path, build, dict(far=dict(color='#8fb0ff', rough=.95, glow='#6f8cf0', power=.25), rock=dict(color='#b0a4d4', rough=.9, mottle=.6, second='#8a80bc', scale=.05), green=dict(color='#6ccc4c', rough=.9, mottle=.75, second='#2a9c58', scale=.03)),
         ('#bcd4ff', '#ffd8a0', .5), [((-420, -300, 300), '#ffe9b0', 3.2)], 32)


def citadel(path):
    """Terraços em curva com muros de pedra e as casas incas de empena."""
    def build(m):
        def terraces(cx, half, top, steps, high, grow, y0, curve):
            for k in range(steps):                                    # muro de pedra e faixa de grama inclinada
                w = half + grow * k
                z = U(top + high * (k + 1))
                n, front = 40, y0 - 34 * k
                arc = lambda t, d: (cx + w * t, front + curve * t * t - d)
                wall, grass = [], []
                for i in range(n + 1):
                    t = i / n * 2 - 1
                    dip = 7 * max(0, abs(t) - .55) ** 1.5 * 10
                    x, y = arc(t, 0)
                    wall += [(x, y, z - dip - 40), (x, y, z - dip + high * .55)]
                    grass += [(x, y - 1.5, z - dip + high * .5), (x * 1. + (cx - x) * .02, y + 34, z - dip + high * 1.02)]
                quads = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
                m['wall'].add(wall, quads)
                m['grass' if k % 2 else 'grass2'].add(grass, quads, True)
        terraces(560, 178, 150, 11, 15, 12, 600, 40)
        terraces(70, 150, 246, 12, 17, 14, 560, 50)
        def house(x, y, w, h, roof_, z=300):
            base = U(y)
            gable = [(x - w, base), (x + w, base), (x + w * .94, base + h), (x, base + h * 1.75), (x - w * .94, base + h)]
            m['stone'].prism(gable, z - 10, z)
            m['dark'].prism([(x - w * .24, base), (x + w * .24, base), (x + w * .18, base + h * .72), (x - w * .18, base + h * .72)], z - 11, z - 9)
            for s in (-1, 1):
                m['dark'].prism([(x + s * w * .6 - 1.9, base + h * .5), (x + s * w * .6 + 1.9, base + h * .5), (x + s * w * .6 + 1.5, base + h * .86), (x + s * w * .6 - 1.5, base + h * .86)], z - 11, z - 9)
            if roof_:
                for s in (-1, 1):                                     # telhado de palha: duas águas grossas
                    a, b = (x, base + h * 1.95), (x + s * w * 1.24, base + h * .84)
                    m['thatch'].prism([a, b, (b[0] - s * 2, b[1] - 4), (a[0], a[1] - 7)][::-s], z - 17, z + 30)
        for x, y, w, h, r, z in ((574, 166, 15, 15, 1, 330), (612, 165, 17, 17, 0, 326), (652, 167, 16, 16, 1, 322), (692, 173, 15, 15, 0, 318), (592, 196, 16, 16, 0, 290), (633, 198, 18, 17, 1, 286), (677, 201, 16, 16, 0, 282), (714, 206, 15, 15, 1, 278),
                                 (618, 228, 16, 15, 0, 240), (660, 231, 17, 16, 1, 236), (702, 235, 16, 15, 0, 232), (96, 262, 16, 15, 1, 400), (138, 268, 16, 15, 0, 396)):
            house(x, y, w, h, r, z)
        for x0, y0, n in ((168, 288, 26),):                           # escadaria
            for k in range(n):
                m['step'].box(x0 + k * 1.1 - 6, x0 + k * 1.1 + 6, 380 - k * 18, 400 - k * 18, U(y0 + 6 + k * 6.4), U(y0 + k * 6.4))
    flat(path, build, dict(wall=dict(color='#e6cfa4', rough=.85, second='#c4a478', brick=(15, 5.2), joint='#94764f'), stone=dict(color='#fbe6bd', rough=.8, second='#dcc090', brick=(9, 4.4), joint='#b08f60'), dark=dict(color='#5a3a44', rough=.9),
                           grass=dict(color='#7fd04e', rough=.85, mottle=.4, second='#4fb04a', scale=.03), grass2=dict(color='#66c04a', rough=.85, mottle=.4, second='#3fa04c', scale=.03), thatch=dict(color='#f0b64e', rough=.85, mottle=.5, second='#c98a34', scale=.12), step=dict(color='#fff0cc', rough=.8)),
         ('#c4dcff', '#ffe0b0', .52), [((-420, -420, 400), '#ffecc0', 2.6)], 32)


REST = dict(neck=0., jaw=0., turn=0., ear=0., tail=0.)
LLAMA = [REST, dict(REST, jaw=.6, tail=.4), dict(REST, jaw=1., tail=.8, neck=1.), dict(REST, jaw=.4, tail=.4, neck=2.), dict(REST, turn=.25, neck=2.), dict(REST, turn=.55, neck=1.), dict(REST, turn=.85), dict(REST, turn=1.),
         dict(REST, turn=1., ear=1.), dict(REST, turn=1., jaw=.8), dict(REST, neck=10., jaw=.2, tail=1.), dict(REST, neck=22., tail=.6)]


def llama(path):
    """Lhama enfeitada no terraço, um PNG por pose (vira assets/scenes/life-llama.webp)."""
    def build(m, p):
        ball, beam = lambda n, c, r, s=20: m[n].ball(c, r, s), lambda n, a, b, r, r2=None, s=16: m[n].beam(a, b, r, r2, s)
        rnd = random.Random(5)
        for x, y in ((-1.35, .62), (1.55, .62), (-1.7, -.62), (1.9, -.62)):   # pernas
            beam('wool' if y < 0 else 'shade', (x, y, 3.3), (x + .05, y, 1.9), .66, .46)
            beam('wool' if y < 0 else 'shade', (x + .05, y, 1.9), (x, y, .45), .38, .34)
            beam('hoof', (x - .08, y, .5), (x - .14, y, 0), .4, .46)
        for c, r in (((-1.5, 0, 4.1), 1.36), ((-.5, 0, 4.2), 1.42), ((.6, 0, 4.2), 1.44), ((1.6, 0, 4.1), 1.38), ((2.2, 0, 4.3), 1.05)):
            ball('wool', c, r, 28)
        for k in range(150):                                          # tufos de lã
            t, a = rnd.random(), rnd.uniform(-2.2, 1.1)
            c = Vector((-2.1 + 4.6 * t, -1.3 * cos(a), 4.15 + 1.25 * sin(a)))
            ball('wool', c, rnd.uniform(.24, .4), 10)
        wag = .5 * p['tail']
        for q, r in ((0, .5), (.45, .52), (.9, .4)):
            ball('wool', (3.0 + q * .7, 0, 4.9 + q * .3 + wag * q), r, 14)
        # manta andina
        for k, name in enumerate(('red', 'yellow', 'teal', 'pink', 'red')):
            x0 = -1.05 + k * .52
            pts = [(x, -1.62 * cos(a), 4.22 + 1.6 * sin(a)) for a in (t * pi / 14 - .42 for t in range(15)) for x in (x0, x0 + .52)]
            m[name].add(pts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(14)], True)
            for q in (.13, .39):
                beam('yellow' if k % 2 == 0 else 'red', (x0 + q, -1.48, 3.62), (x0 + q, -1.5, 3.2), .1, .07, 8)
        # pescoço e cabeça
        n = radians(p['neck'])
        root = Vector((-2.0, 0, 4.7))
        way = Vector((-sin(.2 + n), 0, cos(.2 + n)))
        for k in range(12):
            t = k / 11
            ball('wool', root + way * 3.3 * t, 1.02 - .34 * t, 20)
            for _ in range(5):
                a = rnd.uniform(-1.3, 1.3)
                ball('wool', root + way * 3.3 * t + Vector((sin(a), -cos(a), 0)) * (.82 - .3 * t), .26, 10)
        for q, name in ((.34, 'red'), (.42, 'yellow'), (.5, 'teal')):  # colar
            c = root + way * 3.3 * q
            for k in range(18):
                a = tau * k / 18
                ball(name, c + Vector((cos(a), sin(a), -cos(a) * .2)) * (1.12 - .34 * q), .17, 10)
        ball('pink', root + way * 3.3 * .28 + Vector((-.5, -.75, -.1)), .36, 16)
        head = root + way * 3.55
        ang = radians(78) * p['turn']
        f = Vector((-cos(ang), -sin(ang), 0))                         # para onde olha
        r = Vector((-f.y, f.x, 0))                                    # lado
        up = Vector((0, 0, 1))
        ball('wool', head, .82, 26)
        ball('wool', head + up * .5 - f * .1, .62, 20)
        beam('face', head + f * .3 - up * .06, head + f * 1.32 - up * .3, .62, .42, 24)
        ball('face', head + f * 1.32 - up * .28, .44, 20)
        jaw = up * -.2 * p['jaw'] + r * .12 * p['jaw']
        beam('face', head + f * .5 - up * .42 + jaw * .5, head + f * 1.25 - up * .58 + jaw, .36, .27, 18)
        ball('face', head + f * 1.25 - up * .58 + jaw, .28, 14)
        for s in (-1, 1):
            ball('hoof', head + f * 1.66 - up * .2 + r * s * .17, .08, 10)
            e = head + f * .55 + up * .17 + r * s * .56
            ball('hoof', e, .18, 14)
            ball('shine', e + f * .06 + up * .07 + r * s * .1 - Vector((0, .1, 0)), .06, 8)
            flick = p['ear'] * (.9 if s < 0 else .2)
            a = head + up * .85 + r * s * .34 - f * .12
            b = a + up * (1.0 - .45 * flick) + r * s * (.16 + .7 * flick)
            beam('wool', a, (a + b) / 2, .2, .27, 12)
            beam('wool', (a + b) / 2, b, .27, .06, 12)
            ball('pink' if s > 0 else 'red', b, .24, 12)
        ball('red', head + up * 1.05 + f * .2, .26, 12)
        ball('yellow', head + up * .98 + f * .42 + r * .2, .2, 12)
    strip(path, build, LLAMA, dict(wool=dict(color='#fff2dc', rough=.9), shade=dict(color='#ead2b4', rough=.9), face=dict(color='#f0cfa4', rough=.7), hoof=dict(color='#3a2430', rough=.4), shine=dict(color='#ffffff', rough=.2, glow='#ffffff', power=.8), red=dict(color='#e8283c', rough=.6),
                                   yellow=dict(color='#ffc82e', rough=.6), teal=dict(color='#17b0a8', rough=.6), pink=dict(color='#ff5fa0', rough=.6)),
          (220, 220), 11.4, (-.1, -60, 5.1), (-.1, 0, 5.1), ('#d8e6ff', '#ffd8a8', .62), [((-30, -50, 60), '#fff0cc', 2.5)], 14)


def frame(path):
    """Muros incas de pedra encaixada, com nichos em trapézio acesos e o sol de ouro dentro."""
    reset()
    f = Frame('stone', 'stone2', 'joint', 'gold', 'lit', 'red', 'yellow', 'teal', 'pink', 'core', 'leaf', 'leaf2', 'bloom', 'bloom2')
    rnd = random.Random(17)
    f.box('joint', -60, 48, 168, 1330, -60, -3)
    def block(x0, x1, y0, y1, name):
        n, z = 8, []
        for j in range(n + 1):
            for i in range(n + 1):
                u, v = i / n * 2 - 1, j / n * 2 - 1
                z.append((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, -4 + 11 * ((1 - abs(u) ** 5) * (1 - abs(v) ** 5)) ** .5))
        f.put(name, z, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)])
    niches = [(y, y + 104) for y in (330, 560, 790, 1020)]
    y = 172
    while y < 1290:
        h = rnd.uniform(34, 46)
        for a, b in niches:                                           # a fiada acaba na borda do nicho
            if y < a - 14 < y + h + 14:
                h = a - 14 - y
            elif a - 14 <= y < b + 14:
                h = b + 14 - y
        inside = any(a - 15 <= y < b + 13 for a, b in niches)
        if inside:
            pass
        else:
            cut = rnd.uniform(4, 26)
            for x0, x1 in ((-60, cut), (cut, 51)):
                block(x0 + 1.2, x1 - 1.2, y + 1.2, y + h - 1.2, rnd.choice(('stone', 'stone2')))
        y += h
    for a, b in niches:
        block(-60, 6, a - 13, b + 13, 'stone2')
        f.poly('lit', [(12, a), (40, a), (44, b), (8, b)], -4, -2)
        for p, q in (((9, a - 5), (3, b + 5)), ((43, a - 5), (49, b + 5))):   # batente em trapézio
            f.beam('stone', (*p, 2), (*q, 2), 6, 6, 14)
        f.box('stone', -4, 53, a - 14, a - 2, -20, 11)
        f.box('stone2', -4, 55, b + 1, b + 12, -20, 14)
        cy = a + 50                                                   # Inti, o sol de ouro
        f.lathe('gold', 26, 6, [(.1, cy)], 8)
        for s in (0, 1):
            c = Vector((26 if s == 0 else f.W - 26, -8, f.H - cy))
            f.m['gold'].beam(c, c + Vector((0, -5, 0)), 13, 11.5, 32)
            for k in range(12):
                q = tau * k / 12
                d = Vector((cos(q), 0, sin(q)))
                f.m['gold'].beam(c + d * 13, c + d * (23 if k % 2 else 18.5), 3.1, .5, 8)
        for k, name in enumerate(('red', 'yellow', 'teal', 'yellow', 'pink')):   # pano andino no peitoril
            f.box(name, 5 + k * 8.6, 5 + (k + 1) * 8.6, b + 1, b + 36 - abs(k - 2) * 5, -20, 16)
            f.beam('gold', (9.3 + k * 8.6, b + 36 - abs(k - 2) * 5, 15), (9.3 + k * 8.6, b + 45 - abs(k - 2) * 5, 15), 1.7, 1, 8)
    f.box('stone', -60, 58, 156, 174, -60, 14)
    f.box('stone2', -60, 60, 1286, 1300, -60, 18)
    f.box('stone', -60, 66, 1300, 1342, -60, 26)
    f.foliage(CORNER, [('leaf', 6), ('leaf2', 4), ('bloom', 3), ('bloom2', 1)], 'core', leaf=8.6, each=125)
    f.shoot(path, dict(stone=dict(color='#ecd4a8', rough=.8, mottle=.45, second='#cba878', scale=.03), stone2=dict(color='#ddc096', rough=.8, mottle=.45, second='#b89468', scale=.03), joint=dict(color='#8a6a50', rough=.9), gold=dict(color='#ffcf3a', rough=.28, metal=.5, glow='#ffb01e', power=.3), lit=dict(color='#8a3420', rough=.8, glow='#b8401c', power=.35),
                       red=dict(color='#e02c3c', rough=.65), yellow=dict(color='#ffc42e', rough=.65), teal=dict(color='#18a8a4', rough=.65), pink=dict(color='#f0508c', rough=.65), core=dict(color='#1b7a48', rough=.9), leaf=dict(color='#3fae4c', rough=.6), leaf2=dict(color='#1f8a4e', rough=.6),
                       bloom=dict(color='#ff3f6a', rough=.5), bloom2=dict(color='#ff8ab4', rough=.5)), sky=('#bcd0ff', '#ffc890', .56), sun=('#ffe9bc', 1.55))
