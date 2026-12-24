from math import hypot

from kit import *

# Traçado da muralha em metros: vem de perto de quem olha, faz a curva e sobe até a torre.
PATH = [(-150, -40, -6), (-112, -46, 2), (-78, -40, 10), (-52, -22, 12), (-36, 2, 18), (-14, 14, 30), (12, 8, 44), (34, -4, 57), (52, -4, 62), (74, 8, 52), (96, 26, 44), (122, 40, 50), (150, 60, 66)]
LOOKOUT = (19, 1, 66)
TOWERS = ((8, 11.5, 25), (2, 9.5, 18), (11, 9, 17))


def curve(n=18):
    """Catmull-Rom pelo traçado."""
    p = [Vector(q) for q in PATH]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        out += [.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (k / n for k in range(n))]
    return out


def monument(path):
    """Muralha grande, com ameias e torres de telhado dourado, sobre colinas lisas."""
    reset()
    rnd = random.Random(8)
    stone, walk, hill, pine, gold, red, dark = (Mesh() for _ in range(7))
    line = curve()
    half, tall = 5.6, 11.
    def slab(m, a, b, w0, w1, z0, z1):
        d = b - a
        side = Vector((-d.y, d.x, 0)).normalized()
        q = lambda p, s, z: p + side * s + Vector((0, 0, z))
        m.add([q(a, w0, z0), q(b, w0, z0), q(b, w1, z0), q(a, w1, z0), q(a, w0, z1), q(b, w0, z1), q(b, w1, z1), q(a, w1, z1)],
              [(0, 1, 5, 4), (2, 3, 7, 6), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)])
    for a, b in zip(line, line[1:]):
        slab(stone, a, b, -half, half, -14, tall)
        slab(walk, a, b, -half + .9, half - .9, tall, tall + .3)
        for s in (-1, 1):
            slab(stone, a, b, *sorted((s * (half - .9), s * (half + .5))), tall - .8, tall + 1.6)
    run, step = 0., 5.2                                              # ameias a cada 5,2 m, medidas ao longo da curva
    for a, b in zip(line, line[1:]):
        d = b - a
        size = d.length
        t = (-run) % step
        while t < size:
            c0, c1 = a + d * (t / size), a + d * ((t + step * .56) / size)
            for s in (-1, 1):
                slab(stone, c0, c1, *sorted((s * (half - .8), s * (half + .6))), tall + 1.6, tall + 4.8)
            t += step
        run += size
    x, y, z = LOOKOUT                                                # mirante plano, onde o monge treina
    stone.box(x - 9.5, x + 9.5, y - 8.5, y + 8.5, z - 34, z - 1)
    walk.box(x - 10.4, x + 10.4, y - 9.4, y + 9.4, z - 1, z)
    for i, w, h in TOWERS:
        x, y, z = PATH[i]
        stone.box(x - w, x + w, y - w, y + w, z - 16, z + h, .92)
        walk.box(x - w * 1.02, x + w * 1.02, y - w * 1.02, y + w * 1.02, z + h, z + h + 1.6)
        for s in range(4):
            def at(u, v, _s=s):
                for _ in range(_s):
                    u, v = -v, u
                return x + u, y + v
            for k in range(-2, 3):
                px, py = at(k * w * .46, -w * .95)
                stone.box(px - w * .14, px + w * .14, py - w * .14, py + w * .14, z + h + 1.6, z + h + 5.4)
            for k in (-1, 0, 1):
                px, py = at(k * w * .56, -w * .945)
                dark.lathe([(w * .15, 0), (w * .15, h * .2), (w * .11, h * .29), (.01, h * .33)], px, py, 14, z=z + h * .5)
            for a, b in ((-.6, -.6), (0, -.6)):
                px, py = at(a * w, b * w)
                red.beam((px, py, z + h), (px, py, z + h + 11), .95, .95, 10)
        stone.box(x - w * .42, x + w * .42, y - w * .42, y + w * .42, z + h, z + h + 10)
        red.box(x - w * .72, x + w * .72, y - w * .72, y + w * .72, z + h + 9.4, z + h + 11)
        roof(gold, x, y, z + h + 11, w * 1.16, w * .2, 9.5, 4.2)
        gold.beam((x - w * .34, y, z + h + 20.6), (x + w * .34, y, z + h + 20.6), .8, .8, 8)
    n = 190                                                          # colinas: caem suaves a partir da muralha
    grid = [(-190 + 380 * i / n, -130 + 260 * j / n) for j in range(n + 1) for i in range(n + 1)]
    pts = []
    for x, y in grid:
        near = min(line, key=lambda p: (p.x - x) ** 2 + (p.y - y) ** 2)
        d = sqrt((near.x - x) ** 2 + (near.y - y) ** 2)
        g = min(1, d / 26)
        z = near.z + 1.5 - 1.25 * max(0, d - 6) ** .92 + g * (15 * noise.noise(Vector((x / 34, y / 34, 1))) + 6 * noise.noise(Vector((x / 14, y / 14, 5))))
        pts.append((x, y, z))
        if d > 11 and -120 < y < 40 and rnd.random() < .011 + .03 * max(0, noise.noise(Vector((x / 22, y / 22, 9)))):
            h = rnd.uniform(6.5, 11)
            for k in range(3):                                       # pinheiros em três saias
                pine.lathe([(h * (.3 - .075 * k), 0), (.02, h * .52)], x, y, 9, z=z + h * (.1 + .24 * k), smooth=False)
    hill.add(pts, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], True)
    stone.make('pedra', material('pedra', '#f0cf9c', .8, second='#d9ae78', brick=(4.4, 1.9), joint='#a9794f'))
    walk.make('topo', material('topo', '#ffe9c0', .8))
    hill.make('colina', material('colina', '#5fb544', .9, mottle=.8, second='#2f8f55', scale=.03))
    pine.make('pinheiro', material('pinheiro', '#1f7a4c', .85, mottle=.7, second='#3c9a45', scale=.06))
    gold.make('telha', material('telha', '#ffb21f', .35, .35))
    red.make('coluna', material('coluna', '#e02c1c', .4))
    dark.make('vao', material('vao', '#6b3a3a', .9))
    ambient('#a8dcff', '#ffe6bc', .62)
    light('SUN', (-240, -210, 230), (0, 0, 40), '#ffedc4', 3.1, .04)
    shoot(path, (1400, 900), (4, -470, 120), (6, 0, 40), lens=62, samples=32)


def sierras(path):
    """Serras em três distâncias, azuis longe e verdes perto."""
    U = lambda y: 1823 - y
    bump = lambda x, c, w: math.exp(-((x - c) / w) ** 2)
    def build(m):
        sierra(m['far'], -60, 923, 700, 160, U(330), lambda x: 150 + 105 * bump(x, 470, 85) + 80 * bump(x, 700, 90) + 60 * bump(x, 120, 110), 46, 3)
        sierra(m['mid'], -60, 923, 380, 170, U(380), lambda x: 130 + 90 * bump(x, 60, 100) + 95 * bump(x, 760, 80) + 50 * bump(x, 400, 90), 44, 8)
        sierra(m['near'], -60, 923, 80, 170, U(430), lambda x: 120 + 70 * bump(x, 150, 120) + 60 * bump(x, 860, 130), 34, 5)
    flat(path, build, dict(far=dict(color='#9cc4f4', rough=.95), mid=dict(color='#63b6c4', rough=.95), near=dict(color='#4fae7c', rough=.95, mottle=.5, second='#2f8f74', scale=.02)),
         ('#cfe4ff', '#ffe2c0', .68), [((-420, -260, 420), '#fff0d0', 2.1)], 24)


def sweep(points, radius, sides=28, pattern=None):
    """Tubo ao longo de pontos (x, y, z) do quadro. pattern(comprimento, ângulo, raio) dá o relevo da escama."""
    pts = [Vector(p) for p in points]
    verts, run, frames = [], 0., []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized()               # no plano da parede
        up = side.cross(d).normalized()                              # para quem olha
        if i:
            run += (p - pts[i - 1]).length
        r = radius(i / (len(pts) - 1))
        frames.append((p, d, side, up, r))
        for k in range(sides):
            a = tau * k / sides
            q = r + (pattern(run, a, r) if pattern else 0)
            verts.append(p + side * q * cos(a) + up * q * sin(a))
    faces = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k) for i in range(len(pts) - 1) for k in range(sides)]
    return verts, faces, frames


def dragon(f, x0=23, top=462, foot=1262):
    """Dragão chinês que sobe a torre em curvas, com a cabeça virada para dentro da tela."""
    n = 620
    def way(t):                                                      # t = 0 na cabeça, 1 na cauda
        reach = max(0, 1 - t / .06)                                  # o pescoço sai da torre
        return (x0 + 20 * min(1, .3 + t * 6) * sin(t * tau * 3.4 + pi) + 30 * reach ** 1.4, top + (foot - top) * t - 10 * reach, 17 + 14 * reach)
    girth = lambda t: 14.5 * min(1, .74 + t * 4) * (1 - .88 * max(0, (t - .72) / .28) ** 1.5)
    def scale(run, a, r):                                            # escamas em meia-lua, desencontradas
        u, v, best = run / 9.5, a / tau * 12, 0
        for k in (0, 1):
            row = math.floor(u) - k
            across, along = (v + (row % 2) * .5) % 1 - .5, u - row
            if hypot(across * 2.1, max(0, along - .45) * 1.15) < 1:
                best = max(best, .25 + along * .5)
        return 2.6 * best * r / 14
    verts, faces, frames = sweep([way(i / n) for i in range(n + 1)], girth, 30, scale)
    f.put('scale', verts, faces)
    def blade(name, a, b, bend, w, turns=8):                         # chama: larga na raiz, ponta fina
        a, b, bend = Vector(a), Vector(b), Vector(bend)
        path = [a.lerp(b, t) + bend * 2 * t * (1 - t) for t in (i / turns for i in range(turns + 1))]
        f.put(name, *sweep(path, lambda t: w * (1 - t) ** .8 + .25, 10)[:2])
    for i in range(16, n - 10, 10):                                  # crista nas costas
        p, d, side, up, r = frames[i]
        root = p - side * r * .8 + up * r * .35
        blade('mane', root, root - side * r * .95 + d * r * .9, (0, 0, 2), r * .34, 5)
    for i in range(8, n - 50, 8):                                    # placas da barriga
        a, b = (q[0] + q[2] * q[4] * .82 + q[3] * q[4] * .55 for q in (frames[i], frames[i + 6]))
        f.beam('gold', a, b, frames[i][4] * .3, frames[i + 6][4] * .24, 8)
    p, d, side, up, r = frames[-1]
    for q in (-.7, 0, .7):                                           # ponta da cauda em chama
        blade('mane', p, p + d * 34 + side * q * 26, side * q * 12, 4.5)
    for i, s in ((96, 1), (250, -1), (400, 1)):                      # patas agarradas na torre
        p, d, side, up, r = frames[i]
        knee = p + side * s * r * 1.5 + up * r * .5 + d * 4
        paw = knee + d * 22 - side * s * 6 + up * 2
        f.beam('scale', p + up * r * .5, knee, r * .55, r * .42, 14)
        f.ball('scale', *knee, r * .44, 14)
        f.beam('scale', knee, paw, r * .4, r * .3, 14)
        f.ball('scale', *paw, r * .4, 14)
        for q in (-1, 0, 1, 2):
            blade('gold', paw, paw + d * 13 + side * q * 6.5, side * q * 3, 2.7, 5)
    p = frames[0][0]                                                 # cabeça de perfil, a partir do fim do pescoço
    at = lambda x, y, z=0.: (p.x + 10 + x, p.y - 10 + y, p.z + 6 + z)
    f.ball('scale', *at(0, 0), 19, 26)
    f.ball('scale', *at(9, -4, 3), 16.5, 24)
    f.beam('scale', at(8, 0, 2), at(43, 5, 2), 14.5, 9.5, 24)        # focinho
    f.ball('scale', *at(43, 3, 3), 10.5, 22)
    f.ball('scale', *at(48, -3, 6), 6.2, 16)
    f.beam('gold', at(10, 9, 9), at(47, 12, 7), 3.6, 2.8, 12)        # lábio de cima
    f.beam('scale', at(0, 13, 0), at(34, 27, 0), 9.5, 6, 20)         # queixo
    f.ball('scale', *at(34, 26, 0), 6.6, 18)
    f.beam('gold', at(2, 15, 7), at(35, 24, 5), 2.8, 2.4, 12)
    f.beam('mouth', at(4, 9, 3), at(33, 18, 3), 7, 3.4, 16)
    f.beam('tongue', at(12, 14, 7), at(38, 17, 7), 3.6, 2, 12)
    for x, y, big in ((22, 14, 6), (30, 14.5, 5), (41, 14.5, 9)):
        f.beam('tooth', at(x, y - 3, 8), at(x + .5, y + big, 8), 2.3, .3, 8)
    for x, y in ((17, 18), (25, 22), (32, 23)):
        f.beam('tooth', at(x, y + 2, 7), at(x, y - 5, 7), 1.9, .3, 8)
    f.ball('dark', *at(51, -4, 11), 2., 10)
    f.ball('tooth', *at(16, -10, 16), 7.2, 18)                       # olho
    f.ball('dark', *at(18.5, -9.6, 21.6), 3.5, 14)
    f.ball('tooth', *at(19.8, -11.6, 24.6), 1.1, 8)
    blade('gold', at(27, -11, 14), at(-2, -23, 14), (2, -7, 0), 5)   # sobrancelha
    for lift, z in ((0, 6), (-5, -8)):                               # chifres
        blade('gold', at(-2, -14 + lift, z), at(-44, -50 + lift, z), (4, -12, 0), 5.4)
        blade('gold', at(-17, -31 + lift, z), at(-20, -54 + lift, z), (-5, 0, 0), 3.4, 6)
    for k, (x, y, dx, dy, w) in enumerate(((-6, -12, -34, -14, 7), (-10, -4, -42, -2, 8), (-12, 5, -42, 12, 8), (-9, 14, -32, 26, 7.5), (-2, 20, -16, 36, 6.5), (8, 25, -2, 30, 5), (17, 28, 4, 24, 4.4))):
        blade('mane' if k % 2 else 'gold', at(x, y, -2 - k % 2 * 3), at(x + dx, y + dy, -2), (-4, -9 if k < 4 else 3, 0), w)
    blade('gold', at(45, 6, 11), at(64, -44, 12), (30, -2, 0), 2.1, 14)      # bigodes
    blade('gold', at(42, 9, 11), at(62, 44, 12), (26, 2, 0), 2.1, 14)


def frame(path):
    """Torres de tijolo da própria muralha, com ameias e um dragão subindo em cada uma."""
    reset()
    f = Frame('brick', 'cap', 'gold', 'dark', 'scale', 'mane', 'mouth', 'tongue', 'tooth')
    f.box('brick', -60, 50, 100, 1262, -70, 0)
    f.box('brick', -60, 58, 1180, 1330, -70, 16)
    f.box('cap', -60, 61, 1172, 1184, -70, 20)
    f.box('brick', -60, 66, 1290, 1342, -70, 26)
    for k, x in enumerate((60, 68, 76)):                              # mísulas do parapeito
        f.box('cap', -60, x, 118 - k * 13, 132 - k * 13, -70, 8 + k * 9)
    f.box('brick', -60, 80, 44, 92, -70, 30)
    f.box('cap', -60, 84, 40, 48, -70, 34)
    for x0 in (-44, 0, 44):                                           # ameias
        f.box('brick', x0, x0 + 30, 6, 41, -20, 30)
        f.box('cap', x0 - 3, x0 + 33, 0, 8, -23, 33)
    dragon(f)
    f.shoot(path, dict(brick=dict(color='#f7dcb0', rough=.85, second='#e2b683', brick=(54, 27), joint='#b98a5e'), cap=dict(color='#ffe2ae', rough=.7), gold=GOLD,
                       scale=dict(color='#e8261c', rough=.38, mottle=.4, second='#b4121e', scale=.03), mane=dict(color='#ff8a1c', rough=.5), mouth=dict(color='#7a0e1e', rough=.6),
                       tongue=dict(color='#ff6a78', rough=.45), tooth=dict(color='#fff6e4', rough=.35), dark=dict(color='#2a1622', rough=.3)),
            sky=('#b8d8ff', '#ffd6a0', .58), sun=('#fff0cc', 1.5))


GUARD = dict(hip=0., lean=4., head=0., arm0=(38., 118.), arm1=(62., 128.), leg0=(-42., -8.), leg1=(52., 6.))
PUNCH = dict(hip=.5, lean=12., head=0., arm0=(88., 90.), arm1=(-18., 78.), leg0=(-52., -26.), leg1=(62., 4.))
CROSS = dict(hip=.2, lean=6., head=0., arm0=(-20., 74.), arm1=(92., 94.), leg0=(-46., -14.), leg1=(56., 6.))
CRANE = dict(hip=.2, lean=-4., head=0., arm0=(128., 166.), arm1=(-122., -160.), leg0=(-3., -3.), leg1=(92., 8.))
KICK = dict(hip=-.1, lean=-30., head=12., arm0=(-44., -20.), arm1=(40., 112.), leg0=(-4., -8.), leg1=(116., 112.))
KUNG_FU = [GUARD] + [mix(GUARD, PUNCH, t) for t in (.35, .75)] + [PUNCH] + [mix(PUNCH, CROSS, t) for t in (.3, .7)] + [CROSS] + [mix(CROSS, CRANE, t) for t in (.25, .5, .75)] + [CRANE] \
    + [mix(CRANE, KICK, t) for t in (.35, .75)] + [KICK] + [mix(KICK, CRANE, t) for t in (.3, .65)] + [mix(CRANE, GUARD, t) for t in (.25, .5, .75)]


def monk(path):
    """Monge treinando kung fu na muralha, um PNG por pose (vira assets/scenes/life-monk.webp)."""
    def build(m, pose):
        P, c, neck = figure(m, pose, 1., 0, 0, True, -1)
        m['trim'].beam(P((.55, .4), -.75), P((1.15, -1.0 + .25 * sin(pose['lean'])), -.9), .2, .3, 8)     # ponta da faixa
    strip(path, build, KUNG_FU, dict(skin=dict(color='#f2b98a', rough=.55), top=dict(color='#ff8a1c', rough=.6), trim=dict(color='#a8182a', rough=.5), leg=dict(color='#ffa02e', rough=.65), wrap=dict(color='#fff0d8', rough=.7),
                                     shoe=dict(color='#4a2a3a', rough=.5), dark=dict(color='#2a1622', rough=.4), hair=dict(color='#2a1622')),
          (220, 200), 13.2, (0, -60, 5.2), (0, 0, 5.2), ('#cfe2ff', '#ffd8a8', .62), [((-30, -50, 60), '#fff0cc', 2.7)], 16)
