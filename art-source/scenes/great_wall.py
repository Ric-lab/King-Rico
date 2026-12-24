from kit import *
from fuji import lantern

PATH = [(-150, 40, 30), (-118, 16, 34), (-92, 6, 24), (-66, 14, 20), (-42, 2, 30), (-20, -10, 40), (4, -4, 50), (26, 8, 64), (46, 6, 82), (62, 2, 92), (84, 14, 84), (110, 34, 72), (150, 60, 78)]


def curve(n=16):
    """Catmull-Rom pelo traçado da muralha."""
    p = [Vector(q) for q in PATH]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        out += [.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (k / n for k in range(n))]
    return out


def monument(path):
    """Muralha subindo a serra até a torre de vigia."""
    reset()
    rnd = random.Random(8)
    stone, top, hill, tree, gold, roofs, dark = (Mesh() for _ in range(7))
    line = curve()
    for a, b in zip(line, line[1:]):
        d = b - a
        side = Vector((-d.y, d.x, 0)).normalized()
        q = lambda p, s, z: p + side * s + Vector((0, 0, z))
        for m, w, z0, z1 in ((stone, 3.6, -9, 6.2), (top, 4, 6.2, 6.9)):
            m.add([q(a, -w, z0), q(b, -w, z0), q(b, w, z0), q(a, w, z0), q(a, -w, z1), q(b, -w, z1), q(b, w, z1), q(a, w, z1)],
                  [(0, 1, 5, 4), (2, 3, 7, 6), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)])
        for s in (-3.7, 3.7):                                        # ameias
            c0, c1 = a + d * .12, a + d * .62
            for o0, o1 in ((-.45, .45),):
                stone.add([q(c0, s + o0, 6.5), q(c1, s + o0, 6.5), q(c1, s + o1, 6.5), q(c0, s + o1, 6.5), q(c0, s + o0, 9.3), q(c1, s + o0, 9.3), q(c1, s + o1, 9.3), q(c0, s + o1, 9.3)],
                          [(0, 1, 5, 4), (2, 3, 7, 6), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)])
    def watch(p, w, h, hat=True):
        x, y, z = p
        stone.box(x - w, x + w, y - w, y + w, z - 12, z + h, .93)
        top.box(x - w * 1.02, x + w * 1.02, y - w * 1.02, y + w * 1.02, z + h, z + h + 1.2)
        for s in range(4):
            for k in range(-3, 4):
                u, v = k * w / 3.4, -w * .98
                for _ in range(s):
                    u, v = -v, u
                stone.box(u + x - w * .1, u + x + w * .1, v + y - w * .1, v + y + w * .1, z + h + 1.2, z + h + 4.4)
            for k in (-1, 0, 1):
                u, v = k * w * .52, -w * .975
                for _ in range(s):
                    u, v = -v, u
                dark.lathe([(w * .13, 0), (w * .13, h * .24), (w * .09, h * .33), (.01, h * .37)], u + x, v + y, 12, z=z + h * .46)
        if hat:
            for sx in (-1, 0, 1):
                for sy in (-1, 1):
                    roofs.beam((x + sx * w * .5, y + sy * w * .5, z + h), (x + sx * w * .5, y + sy * w * .5, z + h + 8), .7, .7, 8)
            stone.box(x - w * .42, x + w * .42, y - w * .42, y + w * .42, z + h, z + h + 8)
            roof(gold, x, y, z + h + 7.6, w * .95, w * .12, 7.5, 3)
    watch(PATH[8], 11, 21)
    watch(PATH[1], 9, 17)
    watch(PATH[5], 7.5, 14, False)
    n = 150                                                          # serra: cai a partir da muralha
    grid = [(-190 + 380 * i / n, -110 + 240 * j / n) for j in range(n + 1) for i in range(n + 1)]
    pts = []
    for x, y in grid:
        near = min(line, key=lambda p: (p.x - x) ** 2 + (p.y - y) ** 2)
        d = sqrt((near.x - x) ** 2 + (near.y - y) ** 2)
        z = near.z + 1 - .62 * max(0, d - 3) ** 1.03 + (3.4 * sin(x * .21 + y * .1) + 2.6 * sin(y * .27 - x * .08) + 1.5 * sin(x * .6 + y * .5)) * min(1, d / 16)
        pts.append((x, y, z))
        if d > 7 and rnd.random() < .5 and -90 < y < 60:
            r = rnd.uniform(1.6, 3.3)
            tree.ball((x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1), z + r * .5), r, 8, 1.15)
    hill.add(pts, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], True)
    stone.make('pedra', material('pedra', '#e6bd84', .8, mottle=.55, second='#b98560', scale=.3))
    top.make('topo', material('topo', '#ffdfa8', .8))
    hill.make('serra', material('serra', '#4f9a3c', .9, mottle=.7, second='#2a6b45', scale=.06))
    tree.make('mata', material('mata', '#3f9b42', .85, mottle=1, second='#c7b53a', scale=.045))
    gold.make('telha', material('telha', '#f0a51f', .4, .2))
    roofs.make('coluna', material('coluna', '#d8321f', .4))
    dark.make('vao', material('vao', '#5a3040', .9))
    ambient('#9fd0ff', '#ffd9a0', .6)
    light('SUN', (-260, -180, 210), (0, 0, 40), '#ffe0a0', 3.4, .04)
    shoot(path, (1400, 760), (10, -520, 118), (8, 0, 52), lens=55, samples=32)


def frame(path):
    """Pavilhão imperial: colunas vermelhas, viga pintada, beiral dourado e lanternas."""
    reset()
    f = Frame('red', 'dark', 'gold', 'paper', 'stone', 'jade', 'blue', 'tile')
    f.lathe('red', 24, 0, [(27, 150), (28, 700), (29, 1236)], 48)
    for y in (330, 640, 950):                                        # nuvens douradas em faixa
        f.lathe('gold', 24, 0, [(28, y - 26), (30.5, y - 23), (30.5, y - 19), (28.6, y - 17)], 48)
        f.lathe('jade', 24, 0, [(29.4, y - 17), (29.8, y + 17)], 48)
        f.lathe('gold', 24, 0, [(28.6, y + 17), (30.5, y + 19), (30.5, y + 23), (28, y + 26)], 48)
        for k in range(12):
            a = tau * k / 12
            f.beam('gold', (24 + 30 * cos(a), y - 9, 30 * sin(a)), (24 + 30 * cos(a + .26), y + 9, 30 * sin(a + .26)), 1.8)
    f.lathe('gold', 24, 0, [(29, 1230), (34, 1236), (35, 1250), (30, 1258)], 48)
    f.lathe('stone', 24, 0, [(33, 1256), (44, 1266), (46, 1284), (36, 1296)], 48)
    f.box('stone', -40, 78, 1294, 1342, -60, 50)
    f.box('blue', -40, 150, 176, 206, -24, 24)                       # viga pintada
    f.box('gold', -40, 152, 172, 177, -26, 26)
    f.box('gold', -40, 152, 205, 210, -26, 26)
    for x in range(-10, 150, 26):
        f.poly('jade', [(x, 191), (x + 10, 181), (x + 20, 191), (x + 10, 201)], 22, 27)
        f.poly('gold', [(x + 6, 191), (x + 10, 187), (x + 14, 191), (x + 10, 195)], 26, 29)
    for x in range(-6, 156, 24):                                     # mãos-francesas
        for k, w in enumerate((7, 11, 16)):
            f.box(('jade', 'blue', 'red')[k], x - w * .6, x + w * .6, 164 - k * 12, 174 - k * 12, -10, 14 + k * 12)
    for k in range(26):                                              # beiral: telhas em leque com a ponta erguida
        x = -14 + k * 8.4
        t = max(0, x) / 200
        y1 = 136 - 46 * t ** 2.6
        f.beam('tile', (x, y1, 62 + 10 * t), (x - 6, y1 - 118 + 34 * t, -30), 4.6, 4.2, 10)
        f.lathe('gold', x, 63 + 10 * t, [(.4, y1 - 5), (4.8, y1 - 3), (5.4, y1 + 1), (4.8, y1 + 5), (.4, y1 + 7)], 12)
    f.box('gold', -40, 0, 132, 140, 40, 60)
    lantern(f, 94, 262, 1.05)
    for x in (94, 769):
        light('POINT', (x, -110, 1823 - 300), (x, 0, 0), '#ff9a5c', 16000, 12)
    f.shoot(path, dict(red=dict(color='#d42a18', rough=.3), dark=dict(color='#3a1420', rough=.4), gold=GOLD, paper=dict(color='#ff3a22', rough=.5, glow='#ff3a10', power=.6),
                       stone=dict(color='#e9d2b0', rough=.85, mottle=.5, second='#bf9a7a', scale=.03), jade=dict(color='#12a47c', rough=.4), blue=dict(color='#1f58c8', rough=.45),
                       tile=dict(color='#f2a21c', rough=.3, metal=.25)), sky=('#a8c8ff', '#ffc98a', .55), sun=('#ffe6b8', 1.55))
