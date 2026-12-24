from kit import *

U = lambda y: 1823 - y
BRIGHT = dict(color='#ffc93c', rough=.26, metal=.55, glow='#ffab1e', power=.2)          # ouro sob luz de picadeiro


def monument(path):
    """Boca de cena de frente: arco de ouro com lâmpadas, veludo recolhido e a coroa do King no alto."""
    def build(m):
        cx, spring = 614, 142
        def arc(r, n=48):
            return [(cx + r * cos(pi * i / n), U(spring) + r * sin(pi * i / n)) for i in range(n + 1)]
        def band(name, r0, r1, y0, y1, foot=330):
            a, b = ([(cx + r, U(foot))] + arc(r) + [(cx - r, U(foot))] for r in (r0, r1))
            n = len(a)
            v = [(x, y, z) for y in (y1, y0) for line in (a, b) for x, z in line]
            q = lambda s, t, i: s * 2 * n + t * n + i
            faces = []
            for i in range(n - 1):
                faces += [(q(1, 0, i), q(1, 1, i), q(1, 1, i + 1), q(1, 0, i + 1)), (q(0, 1, i), q(0, 1, i + 1), q(1, 1, i + 1), q(1, 1, i)), (q(0, 0, i + 1), q(0, 0, i), q(1, 0, i), q(1, 0, i + 1))]
            m[name].add(v, faces)
        def bead(name, r, y, w, foot=330):
            pts = [(cx + r, y, U(foot))] + [(x, y, z) for x, z in arc(r)] + [(cx - r, y, U(foot))]
            for a, b in zip(pts, pts[1:]):
                m[name].beam(a, b, w, w, 10)
        band('red', 79, 100, 380, 420)
        band('gold', 98, 106, 372, 420)
        band('gold', 74, 81, 372, 420)
        bead('gold', 106, 374, 2.6)
        bead('gold', 75, 372, 2.2)
        for k in range(17):                                           # lâmpadas do arco
            a = pi * k / 16
            m['bulb'].ball((cx + 89.5 * cos(a), 374, U(spring) + 89.5 * sin(a)), 4.1, 16)
        for s in (-1, 1):
            for y in range(168, 330, 20):
                m['bulb'].ball((cx + s * 89.5, 374, U(y)), 4.1, 16)
        m['glow'].add([(x, 470, z) for x, z in [(cx - 80, U(330)), (cx + 80, U(330))] + arc(80)], [tuple(range(51))])
        for s in (-1, 1):                                             # veludo recolhido dos dois lados
            n, k = 44, 44
            rows = []
            for j in range(k + 1):
                y = 60 + 270 * j / k
                edge = sqrt(max(0, 79 ** 2 - max(0, spring - y) ** 2))
                t = (y - 60) / 270
                pull = 4 + 58 * sin(pi / 2 * min(1, max(0, y - 66) / 150)) ** 1.5 - (10 * max(0, (y - 216) / 114) if y > 216 else 0)
                inner = min(edge, pull)
                for i in range(n + 1):
                    q = i / n
                    x = edge + (inner - edge) * q
                    rows.append((cx + s * x, 440 - 6 * abs(sin(q * 15 + t * 1.4)) - 8 * q, U(y)))
            m['velvet'].add(rows, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)], True)
            hem = [rows[j * (n + 1) + n] for j in range(k + 1)]
            for a, b in zip(hem, hem[1:]):
                m['gold'].beam((a[0], a[1] - 2, a[2]), (b[0], b[1] - 2, b[2]), 1.9, 1.9, 8)
            m['gold'].beam((cx + s * 80, 424, U(212)), (cx + s * 56, 420, U(219)), 3, 3, 10)
        for k in range(5):                                            # bambolina em ondas com franja
            c = cx - 60 + 30 * k
            top = lambda x: U(spring) + sqrt(max(0, 78 ** 2 - (x - cx) ** 2))
            line = []
            for i in range(17):
                x = c - 16 + 32 * i / 16
                line.append((x, U(96) - 11 * sin(pi * i / 16) + (0 if abs(k - 2) < 2 else -10)))
            v = [(x, 418 - 3 * sin(pi * i / 16), z) for i, (x, z) in enumerate(line)] + [(x, 422, max(z + 1, top(x))) for x, z in line]
            m['velvet'].add(v, [(i, i + 1, 18 + i, 17 + i) for i in range(16)], True)
            for (x0, z0), (x1, z1) in zip(line, line[1:]):
                m['gold'].beam((x0, 412, z0), (x1, 412, z1), 1.8, 1.8, 8)
                m['gold'].beam((x0, 412, z0), (x0, 412, z0 - 6), .8, .5, 6)
        z = U(33)                                                     # coroa sobre o arco
        m['gold'].lathe([(23, 0), (25, 2), (25, 7), (23, 9)], cx, 372, 40, z=z)
        m['velvet'].lathe([(21, 8), (19, 17), (12, 23), (.5, 25)], cx, 372, 32, z=z)
        for k in range(10):
            a = tau * k / 10 + pi / 2
            x, y = cx + 23 * cos(a), 372 + 23 * sin(a)
            m['gold'].beam((x, y, z + 6), (cx + 26 * cos(a), 372 + 26 * sin(a), z + 24), 5, 1, 10)
            m['bulb'].ball((cx + 26 * cos(a), 372 + 26 * sin(a), z + 26), 2.6, 12)
        for x in (-12, 0, 12):
            m['gem' if x else 'gem2'].ball((cx + x, 372 - sqrt(25 ** 2 - x * x), z + 4.6), 2.6 if x else 3.4, 14)
    flat(path, build, dict(gold=BRIGHT, red=dict(color='#c8102e', rough=.4), velvet=dict(color='#e01c38', rough=.6, mottle=.25, second='#b80f2a', scale=.04), bulb=dict(color='#5a3c10', rough=.4, glow='#fff0b0', power=1.),
                           glow=dict(color='#3a1c08', rough=1., glow='#ffc860', power=.95), gem=dict(color='#2f7af0', rough=.2), gem2=dict(color='#19b46a', rough=.2)),
         ('#e0b8ff', '#ff9a78', .55), [((-300, -520, 380), '#ffecc8', 2.4)], 32)


def gallery(path):
    """Camarotes em volta do picadeiro: plateia na penumbra, parapeito de ouro e panos vermelhos."""
    def build(m):
        rnd = random.Random(21)
        for y0 in (398, 700, 1002):
            for row, (dy, back, look) in enumerate(((-32, 60, 'far'), (-10, 30, 'near'))):   # plateia
                x = -30 + row * 14
                while x < 900:
                    r = rnd.uniform(9.5, 12)
                    y = y0 + dy + rnd.uniform(-4, 4)
                    m[look].ball((x, back, U(y)), r, 18)
                    m[look].ball((x, back + 2, U(y + 25)), r * 1.55, 18)
                    kind = rnd.random()
                    if kind < .16:                                    # cartola
                        m[look].box(x - 7, x + 7, back - 6, back + 6, U(y - 5), U(y - 25))
                        m[look].box(x - 12, x + 12, back - 9, back + 9, U(y - 5), U(y - 9))
                    elif kind < .34:                                  # coque
                        m[look].ball((x, back, U(y - 13)), r * .5, 12)
                    x += rnd.uniform(27, 35)
            m['red'].box(-40, 903, 6, 20, U(y0 + 66), U(y0 + 8))
            for h, y, d in ((9, y0, 12), (5, y0 + 12, 7), (8, y0 + 60, 10), (4, y0 + 71, 5)):
                m['gold'].box(-40, 903, -d, 20, U(y + h), U(y))
            for k in range(13):                                       # panos em meia-lua com franja
                c = -36 + 72 * k
                rows, n = [], 18
                for j in range(9):
                    for i in range(n + 1):
                        q = i / n * 2 - 1
                        deep = 44 * sqrt(max(0, 1 - q * q)) * j / 8
                        rows.append((c + 36 * q, -2 - 5 * sin(pi * j / 8 * 3.5) ** 2 * (1 - q * q) - 3 * (1 - q * q), U(y0 + 15 + deep)))
                m['cloth'].add(rows, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(8) for i in range(n)], True)
                hem = rows[-(n + 1):]
                for a, b in zip(hem, hem[1:]):
                    m['gold'].beam((a[0], -9, a[2]), (b[0], -9, b[2]), 2, 2, 8)
                m['gold'].ball((c + 36, -9, U(y0 + 18)), 5.5, 16)
                m['bulb'].ball((c, -14, U(y0 + 4)), 4.2, 14)
                m['bulb'].ball((c + 36, -14, U(y0 + 4)), 4.2, 14)
    flat(path, build, dict(gold=BRIGHT, red=dict(color='#8a0f3a', rough=.6), cloth=dict(color='#e0203a', rough=.55, mottle=.2, second='#b8142e', scale=.03), bulb=dict(color='#5a3c10', rough=.4, glow='#fff0b0', power=1.),
                           far=dict(color='#a24aa8', rough=.9), near=dict(color='#6a2a90', rough=.9)),
         ('#d0a0ff', '#ff9a7a', .6), [((-300, -520, 420), '#ffe2b8', 2.1)], 20)


SWING = [dict(hip=0., lean=0., head=0., arm0=(180., 180.), arm1=(180., 180.), leg0=(a, b), leg1=(c, d)) for a, b, c, d in
         ((-34., -62., -22., -50.), (-24., -40., -14., -34.), (-10., -18., -4., -14.), (6., 0., 12., 4.), (24., 16., 32., 22.), (44., 30., 52., 38.), (62., 48., 70., 56.))]


def trapeze(path):
    """Trapezista na barra, um PNG por posição das pernas (vira assets/scenes/life-trapeze.webp)."""
    def build(m, pose):
        P, c, neck = figure(m, pose, 1., 0, 0, False, 1)
        m['hair'].ball(P((c[0] - .12, c[1] + .2), .12), 1.2, 20)
        m['skin'].ball(P((c[0] + .3, c[1] - .12), -.2), .98, 20)
        for q in (.5, .92):
            m['dark'].ball(P((c[0] + q, c[1] - .02), -1.0 + q * .28), .15, 10)
        m['hair'].ball(P((c[0] - .95, c[1] + 1.05)), .52, 14)          # coque
        m['gold'].beam((-2.3, 0, 2.35), (2.3, 0, 2.35), .26, .26, 12)
        for x in (-2.1, 2.1):
            m['gold'].ball((x, 0, 2.35), .42, 12)
            m['rope'].beam((x, 0, 2.35), (x * .86, 0, 22), .13, .13, 8)
    strip(path, build, SWING, dict(skin=dict(color='#f6c096', rough=.55), top=dict(color='#12c4d6', rough=.4), trim=dict(color='#ffc92e', rough=.4), leg=dict(color='#fff6ea', rough=.5), wrap=dict(color='#fff6ea', rough=.5),
                                   shoe=dict(color='#e01c38', rough=.45), dark=dict(color='#2a1622', rough=.4), hair=dict(color='#6a2a1c', rough=.5), gold=BRIGHT, rope=dict(color='#ffe6b0', rough=.6)),
          (200, 200), 13, (0, -60, -2.8), (0, 0, -2.8), ('#d8c8ff', '#ffc0a0', .7), [((-20, -50, 50), '#fff0d0', 2.5)], 16)


def frame(path):
    """Mastros de latão torcido sobre veludo, com babado de franja nos cantos de cima."""
    reset()
    f = Frame('velvet', 'gold', 'brass', 'bulb', 'deep')
    fold = lambda x: 7 * abs(sin(x * .13 + .5)) ** .8
    rows = [(-30 + 82 * i / 40, 40 + 1290 * j / 50, -20 + fold(-30 + 82 * i / 40 + 2 * sin(j * .4))) for j in range(51) for i in range(41)]
    f.put('velvet', rows, [(j * 41 + i, j * 41 + i + 1, (j + 1) * 41 + i + 1, (j + 1) * 41 + i) for j in range(50) for i in range(40)])
    for y in range(40, 1330, 12):
        f.ball('gold', 53, y, -8, 4, 10)
    for s in (0, 1):                                                  # mastro torcido
        cx, n, k = 30 if s == 0 else f.W - 30, 40, 420
        q = 1 if s == 0 else -1
        v = []
        for j in range(k + 1):
            y = 190 + 1060 * j / k
            for i in range(n):
                a = tau * i / n
                r = 14.5 * (1 + .17 * cos(3 * (a * q + y * .031)))
                v.append((cx + r * cos(a), -16 + r * sin(a), f.H - y))
        f.m['brass'].add(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)], True)
    for y in (396, 698, 1000):                                        # anéis na altura dos camarotes
        f.lathe('gold', 30, 16, [(16, y - 12), (22, y - 8), (18, y), (25, y + 8), (25, y + 22), (18, y + 30), (22, y + 38), (16, y + 42)], 40)
        f.ball('bulb', 30, y + 15, 42, 7, 20)
    f.lathe('gold', 30, 16, [(18, 1236), (26, 1244), (26, 1256), (20, 1262), (32, 1284)], 40)
    f.box('deep', -40, 70, 1284, 1342, -60, 50)
    f.box('gold', -40, 73, 1280, 1289, -60, 53)
    f.lathe('gold', 30, 16, [(24, 150), (28, 156), (18, 166), (24, 176), (18, 190), (15, 200)], 40)
    for s in (0, 1):                                                  # babado: na direita não tapa a boca de cena
        X = lambda x: x if s == 0 else f.W - x
        wide, deep = (230, 140) if s == 0 else (120, 118)
        n, k = 90, 18
        swag, hem = [], []
        for j in range(k + 1):
            t = j / k
            for i in range(n + 1):
                q = i / n
                x = -30 + (wide + 30) * q
                y = -14 + (deep + 14) * (1 - q ** 1.5) * t * (1 - .1 * sin(pi * q))
                swag.append((X(x), -44 - 9 * abs(sin(t * 8.5 + q * 1.4)) - 8 * (1 - q), f.H - y))
                if j == k:
                    hem.append((X(x), -58, f.H - y))
        f.m['velvet'].add(swag, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)], True)
        for a, b in zip(hem, hem[1:]):
            f.m['gold'].beam(a, b, 3, 3, 8)
        for a in hem[::3]:
            f.m['gold'].beam(a, (a[0], a[1], a[2] - 14), 1.7, 1.1, 6)
    f.shoot(path, dict(velvet=dict(color='#c4122e', rough=.6, mottle=.25, second='#980c28', scale=.03), gold=BRIGHT, brass=dict(color='#ffd24a', rough=.3, metal=.25, glow='#ffb428', power=.22), bulb=dict(color='#5a3c10', rough=.4, glow='#fff0b0', power=1.),
                       deep=dict(color='#7a0c2c', rough=.5)), sky=('#d8a8ff', '#ff9a7a', .55), sun=('#ffe6c0', 1.8))
