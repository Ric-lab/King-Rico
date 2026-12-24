from kit import *

# Traçado da muralha em metros: vem de perto de quem olha, faz a curva e sobe até a torre.
PATH = [(-150, -40, -6), (-112, -46, 2), (-78, -40, 10), (-52, -22, 12), (-36, 2, 18), (-14, 14, 30), (12, 8, 44), (34, -4, 57), (52, -4, 62), (74, 8, 52), (96, 26, 44), (122, 40, 50), (150, 60, 66)]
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


def lantern(f, x, y, s=1., z=44, cord=60):
    """Lanterna de papel com franja."""
    f.beam('dark', (x, y - cord * s, z), (x, y, z), 1.1)
    f.lathe('gold', x, z, [(9 * s, y), (10.5 * s, y + 3), (10.5 * s, y + 7 * s)], 24)
    f.lathe('paper', x, z, [(q * s, y + (6 + 48 * k / 16) * s) for k, q in ((k, 21.5 * sin(pi * (.17 + .66 * k / 16)) + (.7 if k % 2 else 0)) for k in range(17))], 32)
    f.lathe('gold', x, z, [(10.5 * s, y + 53 * s), (10.5 * s, y + 57 * s), (7 * s, y + 60 * s)], 24)
    f.beam('gold', (x, y + 59 * s, z), (x, y + 86 * s, z), 2.4 * s, 3.8 * s, 10)


def frame(path):
    """Torres de tijolo da própria muralha, com ameias e fileiras de lanternas."""
    reset()
    f = Frame('brick', 'cap', 'gold', 'paper', 'dark')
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


    lantern(f, 118, 262, 1.02, 60, 128)
    f.beam('dark', (70, 116, 50), (118, 132, 60), 3.2, 2.6, 10)
    f.beam('gold', (26, 214, 30), (26, 236, 30), 7, 7, 16)
    for k, y in enumerate(range(300, 1130, 143)):                     # fileira de lanternas pela torre
        lantern(f, 26, y, 1.08, 36, 58)
    for x in (118, 745):
        light('POINT', (x, -150, 1823 - 296), (x, 0, 0), '#ff9a5c', 14000, 12)
    f.shoot(path, dict(brick=dict(color='#f7dcb0', rough=.85, second='#e2b683', brick=(54, 27), joint='#b98a5e'), cap=dict(color='#ffe2ae', rough=.7), gold=GOLD,
                       paper=dict(color='#ff2f1c', rough=.45, glow='#ff3a08', power=.8), dark=dict(color='#6a2a22', rough=.5)),
            sky=('#b8d8ff', '#ffd6a0', .58), sun=('#fff0cc', 1.5))
