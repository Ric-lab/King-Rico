from kit import *


def sphinx(x, y, z, s, turn):
    """Esfinge em metros, virada para -y antes do giro: corpo de arenito, nemes listrado de azul e ouro e colar colorido."""
    put = {n: Mesh() for n in ('corpo', 'rosto', 'ouro', 'azul', 'coral', 'branco', 'preto', 'base')}
    b = put['corpo']
    blob(b, (0, 6, 8.6), (6., 17, 6.2))
    blob(b, (0, -7, 9.5), (5.8, 6.4, 8.2))
    for q in (-1, 1):
        blob(b, (q * 5., 15.5, 7.6), (4.2, 8, 6.4))
        blob(b, (q * 7.6, 7.5, 3.5), (2.1, 6, 1.7))
        b.beam((q * 4.5, -4, 4.6), (q * 4.5, -24, 4.1), 2.7, 2.5, 14)
        blob(b, (q * 4.5, -25, 4.), (2.9, 3.6, 2.3))
        for k in (-1, 0, 1):
            put['preto'].beam((q * 4.5 + k * .95, -28.5, 3.2), (q * 4.5 + k * .95, -27.4, 5.4), .13, .13, 6)
    b.beam((8, 20, 5), (9.4, 8, 5.4), 1, .8, 10)
    head = put['rosto']
    blob(head, (0, -10.9, 20.4), (3.7, 3.7, 4.7), sides=28)
    blob(head, (0, -11.6, 17.4), (2.7, 2.9, 2.2))
    blob(head, (0, -14.7, 20.), (.62, .8, 1.3))
    blob(head, (0, -14.05, 17.9), (1.15, .6, .42))
    blob(b, (0, -9, 15.5), (3.2, 3.2, 4))
    for q in (-1, 1):
        blob(head, (q * 4.1, -10.1, 20.6), (.7, .9, 1.5))
        blob(put['branco'], (q * 1.5, -14.02, 21.3), (.86, .4, .5))
        blob(put['preto'], (q * 1.45, -14.25, 21.3), (.4, .28, .46))
        put['azul'].beam((q * .7, -14.35, 22.5), (q * 2.6, -13.5, 22.5), .26, .2, 8)
        put['preto'].beam((q * 2.2, -13.95, 21.3), (q * 3.1, -13.1, 21.2), .16, .1, 6)
    n, step = 44, .82
    for k in range(17):                                               # nemes: fatias alternadas, justas na testa e abertas no ombro
        z0 = 12.9 + k * step
        ring = lambda h, grow: [((w + grow) * cos(tau * i / n), -8.4 + (d + grow) * sin(tau * i / n), h) for w, d in [
            (5.3 * sqrt(max(.03, 1 - ((h - 21.6) / 5.3) ** 2)), 4.6 * sqrt(max(.03, 1 - ((h - 21.6) / 5.3) ** 2))) if h > 21.6 else (5.3 + (21.6 - h) * .36, 4.6 - (21.6 - h) * .2)] for i in range(n)]
        grow = .16 if k % 2 else 0
        a, c = ring(z0, grow), ring(z0 + step, grow)
        put['ouro' if k % 2 else 'azul'].add(a + c, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))])
    put['ouro'].lathe([(3.9, 0), (4.15, .1), (4.15, 1.1), (3.9, 1.2)], 0, -10.6, 32, z=23.4)
    put['ouro'].beam((0, -14.7, 24), (0, -15.3, 26.6), .5, .42, 10)
    put['coral'].ball((0, -15.5, 26.9), .75, 12)
    for k in range(6):
        put['ouro' if k % 2 else 'azul'].beam((0, -13.9 - k * .1, 15.7 - k * .75), (0, -14 - k * .1, 14.95 - k * .75), .85, .85, 12)
    for k, (r, nm) in enumerate(((5.4, 'ouro'), (6., 'azul'), (6.5, 'coral'), (7., 'ouro'))):   # colar em meia-lua no peito
        pts = [(r * cos(t), -7.6 - r * 1.05 * abs(sin(t)), 13.4 - k * 1.05 - 1.2 * abs(sin(t))) for t in (pi + pi * i / 24 for i in range(25))]
        for p, q in zip(pts, pts[1:]):
            put[nm].beam(p, q, .62, .62, 8)
    base = put['base']
    base.box(-10.5, 10.5, -31, 27, -2, 1.4)
    base.box(-11.5, 11.5, -32, 28, -3, -.6)
    looks = dict(corpo=dict(color='#f5bd62', rough=.8, mottle=.4, second='#d99544', scale=.12), rosto=dict(color='#f8c470', rough=.6), ouro=dict(color='#ffc01e', rough=.3, metal=.55, glow='#ffa010', power=.12), azul=dict(color='#1f58d8', rough=.4),
                 coral=dict(color='#ee4030', rough=.4), branco=dict(color='#ffffff', rough=.3), preto=dict(color='#2a1a30', rough=.4), base=dict(color='#eab05e', rough=.85, second='#d2914a', brick=(6, 2.2), joint='#a86a35'))
    for name, m in put.items():
        m.v = [(x + (p[0] * cos(turn) - p[1] * sin(turn)) * s, y + (p[0] * sin(turn) + p[1] * cos(turn)) * s, z + p[2] * s) for p in m.v]
        if name in ('corpo', 'rosto'):
            fused(m, name, material(name, **looks[name]), s * (.42 if name == 'corpo' else .16), 8 if name == 'corpo' else 5)
        else:
            m.make(name, material(name, **looks[name]))


def land(path):
    """Pirâmides e Esfinge no alto; à esquerda, o oásis com obelisco."""
    reset()
    view = Land((0, -400, 14), 760, 150)
    rnd = random.Random(6)
    stone, cap, dune, trunk, frond, water, reed, gold, blue, block, rock = (Mesh() for _ in range(11))
    def height(x, y):
        d = y + 400
        flat_ = min(1, max(0, (d - 150) / 200))
        near = 1.1 * noise.noise(Vector((x / 26, y / 30, 1))) + .5 * noise.noise(Vector((x / 9, y / 16, 4)))
        away = flat_ * 9 * max(0, noise.noise(Vector((x / 210, y / 150, 7))) + .1) * (1 - .8 * math.exp(-((x - view.x(520, 400)) / 90) ** 2 - ((d - 400) / 160) ** 2))
        pool = math.exp(-((x - view.x(136, 60)) / 6.5) ** 2 - ((d - 60) / 11) ** 2) * 2.4
        return near + away - pool - .3
    ground(dune, view, 26, 6000, height)
    water.box(view.x(-60, 60), view.x(330, 60), view.y(40), view.y(84), -3, -1.05)
    def pyramid(px, top, depth, half, turn, seed):
        x, y = view.x(px, depth), view.y(depth)
        h = view.z(top, depth)
        c = [(x + half * sqrt(2) * cos(turn + pi / 2 * k), y + half * sqrt(2) * sin(turn + pi / 2 * k)) for k in range(4)]
        k = .86
        mid = [(x + (a - x) * (1 - k), y + (b - y) * (1 - k), h * k) for a, b in c]
        stone.add([(a, b, -14) for a, b in c] + mid, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
        grow = [(x + (a - x) * 1.03, y + (b - y) * 1.03, z - h * .004) for a, b, z in mid]
        cap.add(grow + [(x, y, h)], [(i, (i + 1) % 4, 4) for i in range(4)])
    pyramid(662, 10, 900, 118, .98, 1)
    pyramid(440, 66, 1250, 104, .9, 2)
    pyramid(824, 78, 1400, 90, .8, 3)
    d = view.deep(178, 0)
    sphinx(view.x(524, d), view.y(d), 0, 2.32 * d / 380, -.62)
    # obelisco, palmeiras e juncos em volta da água
    ox, od = 172, 92
    x, y = view.x(ox, od), view.y(od)
    block.box(x - 1.5, x + 1.5, y - 1.5, y + 1.5, -1, 1.1)
    block.box(x - .95, x + .95, y - .95, y + .95, 1, 8.8, .66)
    gold.box(x - .66, x + .66, y - .66, y + .66, 8.8, 10.3, .02)
    for k in range(5):
        (blue if k % 2 == 0 else gold).box(x - .42 + k * .02, x + .42 - k * .02, y - 1.02 + k * .055, y - .5, 1.9 + k * 1.35, 2.75 + k * 1.35)
    for px, depth, h, s in ((82, 74, 9.6, 3), (124, 98, 9., 8), (232, 84, 8.4, 5), (58, 104, 11, 12), (792, 80, 7.5, 6), (838, 62, 7.2, 9), (745, 120, 8, 14)):
        px_x, py_y = view.x(px, depth), view.y(depth)
        palm(trunk, frond, px_x, py_y, height(px_x, py_y) - .3, h, s, wide=1.1)
        for _ in range(5):
            reed.ball((px_x + rnd.uniform(-1.6, 1.6), py_y + rnd.uniform(-1.4, 1), height(px_x, py_y) + .3), rnd.uniform(.5, 1.1), 10, .8)
    for _ in range(60):
        a = rnd.random() * tau
        gx, gy = view.x(136, 60) + 6.2 * cos(a) * rnd.uniform(.9, 1.15), view.y(60) + 10.5 * sin(a) * rnd.uniform(.9, 1.1)
        for _ in range(3):
            reed.beam((gx, gy, -1.4), (gx + rnd.uniform(-.6, .6), gy, rnd.uniform(.2, 1.5)), .12, .02, 5)
    for name, m, mat in (('piramide', stone, dict(color='#f7c566', rough=.85, second='#e2a245', brick=(17, 6.6), joint='#a8682e')), ('ponta', cap, dict(color='#ffd23f', rough=.25, metal=.6, glow='#ffb020', power=.35)),
                         ('areia', dune, dict(color='#ffcf78', rough=.95, mottle=.5, second='#f0a94e', scale=.02)), ('tronco', trunk, dict(color='#a86c3c', rough=.9)), ('palma', frond, dict(color='#3db43f', rough=.65, mottle=.6, second='#16854a', scale=.3)),
                         ('agua', water, dict(color='#12b4cf', rough=.08, metal=.2, glow='#0fb0d0', power=.12)), ('junco', reed, dict(color='#4fb03a', rough=.8)), ('ouro', gold, dict(color='#ffc52a', rough=.25, metal=.6, glow='#ffa818', power=.2)),
                         ('lapis', blue, dict(color='#1f58d8', rough=.4)), ('granito', block, dict(color='#f0935a', rough=.6, mottle=.4, second='#d8714a', scale=.6))):
        m.make(name, material(name, **mat))
    ambient('#8fd2ff', '#ffdca8', .58)
    light('SUN', (-330, -260, 230), (0, 0, 20), '#ffeabc', 3.3, .03)
    view.shoot(path, 32)


def frame(path):
    """Colunas de templo pintadas, com capitel de lótus e cartuchos azuis com ankh e escaravelho em ouro."""
    reset()
    f = Frame('stone', 'gold', 'blue', 'teal', 'red', 'green', 'leaf', 'leaf2', 'rib')
    f.lathe('stone', 22, 0, [(27, 196), (29, 420), (31, 900), (32, 1240)], 40)
    def petals(name, count, y0, y1, r0, r1, z, w, phase=0.):
        for k in range(count):
            a = tau * (k + phase) / count
            c, s = cos(a), sin(a)
            if s > .35:
                continue
            for side in (0, 1):
                bx = 22 if side == 0 else f.W - 22
                q = 1 if side == 0 else -1
                rows = []
                for i in range(9):
                    t = i / 8
                    r, h = r0 + (r1 - r0) * t ** 1.8 + z, f.H - (y0 + (y1 - y0) * t)
                    half = w * sin(pi * min(1, .3 + t * .7)) ** .8
                    rows += [(bx + q * (r * c + half * k_ * s), r * s - half * k_ * c, h) for k_ in (-1, 0, 1)]
                f.m[name].add(rows, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(8) for j in range(2)], True)
    f.lathe('stone', 22, 0, [(46, 108), (56, 112), (50, 128), (34, 168), (28, 200)], 40)
    petals('blue', 12, 204, 112, 28, 58, 1, 11)
    petals('green', 12, 204, 130, 28, 48, 4, 10, .5)
    petals('red', 24, 204, 160, 28, 36, 5, 5, .25)
    f.box('stone', -60, 72, 78, 112, -50, 42)
    f.box('gold', -60, 75, 74, 82, -50, 46)
    for k in range(6):
        f.box('blue' if k % 2 else 'red', -8 + k * 13, 3 + k * 13, 88, 106, 0, 44)
    def rings(y, colors):
        for k, c in enumerate(colors):
            f.lathe(c, 22, 0, [(31, y + k * 7), (33.5, y + k * 7 + 1.5), (33.5, y + k * 7 + 5.5), (31, y + k * 7 + 7)], 40)
    def cartouche(y, kind):
        cx, w, h, r = 23, 19, 92, 13
        def pill(name, grow, z):
            pts = []
            for qx, qy, a0 in ((1, -1, -pi / 2), (1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi)):
                pts += [(cx + qx * (w - r) + (r + grow) * cos(a0 + pi / 2 * i / 6), y + h / 2 + qy * (h / 2 - r) + (r + grow) * sin(a0 + pi / 2 * i / 6)) for i in range(7)]
            f.poly(name, pts, 10, z)
        pill('gold', 4, 35)
        pill('blue' if kind else 'teal', 0, 37)
        c = y + h / 2
        if kind:                                                     # ankh
            loop = [(cx + 8.4 * sin(t) * (1 - .22 * cos(t)), c - 16 - 13 * cos(t)) for t in (tau * i / 20 for i in range(21))]
            for (ax, ay), (bx, by) in zip(loop, loop[1:]):
                f.beam('gold', (ax, ay, 39), (bx, by, 39), 2.9, 2.9, 8)
            f.beam('gold', (cx, c - 4, 39), (cx, c + 33, 39), 3., 4.2, 8)
            for q in (-1, 1):
                f.beam('gold', (cx, c + 2, 39), (cx + q * 13.5, c + 2, 39), 2.6, 4., 8)
        else:                                                        # escaravelho com o sol
            disc = lambda name, x, yy, rx, ry, z: f.poly(name, [(x + rx * cos(tau * i / 22), yy + ry * sin(tau * i / 22)) for i in range(22)], 30, z)
            disc('red', cx, c - 26, 9, 9, 41)
            for q in (-1, 1):
                for k in range(3):
                    f.beam('gold', (cx + q * 8, c - 4 + k * 10, 39), (cx + q * 16, c - 12 + k * 15, 39), 1.7, 1.4, 6)
            disc('gold', cx, c + 9, 12, 17, 43)
            disc('gold', cx, c - 9, 8.5, 6, 44)
            f.beam('red', (cx, c - 2, 43.5), (cx, c + 24, 43.5), 1.1, 1.1, 6)
    for k, y in enumerate(range(246, 1200, 143)):
        cartouche(y, k % 2 == 0)
        rings(y + 105, ('red', 'gold', 'teal'))
    f.lathe('stone', 22, 0, [(34, 1236), (50, 1250), (54, 1272), (50, 1282)], 40)
    f.box('stone', -60, 82, 1280, 1342, -60, 56)
    f.box('gold', -60, 84, 1278, 1286, -60, 59)
    for k in range(7):
        f.box('blue' if k % 2 else 'red', -8 + k * 13, 3 + k * 13, 1294, 1314, 0, 58)
    for i, (x, y, a, size, z, w) in enumerate(((-30, -20, .1, 300, 60, .07), (-30, -14, .24, 270, 66, .075), (-30, -8, .42, 220, 72, .08), (-30, -18, -.02, 340, 56, .065), (-30, 0, .64, 160, 78, .09))):
        broad_leaf(f, 'leaf' if i % 2 else 'leaf2', x, y, a, size, z, w, .55, .42)
    f.shoot(path, dict(stone=dict(color='#ffd287', rough=.75, mottle=.35, second='#eeb060', scale=.02), gold=GOLD, blue=dict(color='#1c4fd6', rough=.35), teal=dict(color='#0fa6a8', rough=.35), red=dict(color='#e23a28', rough=.35), green=dict(color='#1fae5e', rough=.4),
                       leaf=dict(color='#48c23c', rough=.5), leaf2=dict(color='#17914a', rough=.5), rib=dict(color='#a5e05a', rough=.5)),
            sky=('#cfe2ff', '#ffd9a0', .62), sun=('#fff0c8', 1.5))
