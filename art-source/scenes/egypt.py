from kit import *

U = lambda y: 1823 - y


def monument(path):
    """Duas pirâmides de frente, com fiadas de pedra e ponta de ouro: o sol nasce entre elas."""
    def build(m):
        def pyramid(cx, cy, foot, tall, half, turn, n):
            for k in range(n):
                a, b = half * (1 - k / n) + .9, half * (1 - (k + 1) / n) + .9
                z0, z1 = U(foot) + tall * k / n, U(foot) + tall * (k + 1) / n
                ring = lambda r, z: [(cx + r * sqrt(2) * cos(turn + tau * i / 4), cy + r * sqrt(2) * sin(turn + tau * i / 4), z) for i in range(4)]
                m['gold' if k >= n * .86 else 'stone'].add(ring(a, z0) + ring(b + .9, z1), [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4, 5, 6, 7)])
        pyramid(645, 700, 212, 188, 138, -.38, 27)
        pyramid(438, 1100, 212, 124, 100, -.38, 19)
    flat(path, build, dict(stone=dict(color='#ffc266', rough=.85, mottle=.3, second='#f2a24a', scale=.02), gold=dict(color='#ffd447', rough=.3, metal=.5, glow='#ffb01f', power=.5)),
         ('#8fc4e8', '#ff9a5a', .34), [((-500, -300, 260), '#ffe6a8', 3.4)], 32)


def oasis(path):
    """Duas tamareiras para o vão da esquerda."""
    def build(m):
        palm(m['trunk'], m['leaf'], 112, 300, U(372), 132, 4, .1, 13, 1.1)
        palm(m['trunk'], m['leaf'], 168, 320, U(366), 92, 7, -.08, 12, 1.1)
    flat(path, build, dict(trunk=dict(color='#a86632', rough=.8), leaf=dict(color='#2fa566', rough=.6, mottle=.5, second='#157a5c', scale=.05)), ('#a8e0e8', '#ffb070', .55), [((-500, -300, 300), '#ffe2a0', 2.6)], 24)


def margin(path):
    """Papiros e lótus na beira do Nilo, só do lado esquerdo: a composição espelha."""
    def build(m):
        rnd = random.Random(12)
        def papyrus(x, y, h, lean, s=1.):
            pts = [(x + lean * h * t ** 2, 60, U(y) + h * t) for t in (k / 8 for k in range(9))]
            for a, b in zip(pts, pts[1:]):
                m['stem'].beam(a, b, 1.7 * s, 1.5 * s, 8)
            cx, cy, cz = pts[-1]
            for k in range(26):                                       # cabeleira em leque
                a = pi * (.04 + .92 * k / 25)
                r = 21 * s * rnd.uniform(.85, 1.1)
                tip = (cx + r * cos(a), cy - rnd.uniform(-6, 9), cz + r * sin(a) * .8 + 1)
                m['fan' if k % 3 else 'fan2'].beam((cx, cy, cz), tip, .95 * s, .5 * s, 6)
                m['bud'].ball(tip, 1.25 * s, 8)
        def lotus(x, y, s):
            for k, (dx, dy) in enumerate(((-15, 3), (13, 5), (0, 9))):  # folhas deitadas na água
                pts = [(x + s * (dx + 13 * cos(tau * i / 24)), 40 - k, U(y + s * dy) + s * 4 * sin(tau * i / 24)) for i in range(24)]
                m['pad'].add(pts, [tuple(range(24))])
            for ring_, count, r, h in ((0, 7, 13, 11), (1, 5, 8, 16)):
                for k in range(count):
                    a = pi * (k + .5) / count
                    tip = (x + s * r * 1.15 * cos(a), 20 - ring_ * 6, U(y) + s * h * (.35 + .75 * sin(a)))
                    mid = (x + s * r * .75 * cos(a), 16 - ring_ * 6, U(y) + s * h * .38)
                    m['petal' if ring_ else 'petal2'].beam((x, 20 - ring_ * 6, U(y) + 1), mid, 1.2 * s, 3.7 * s, 10)
                    m['petal' if ring_ else 'petal2'].beam(mid, tip, 3.7 * s, .4 * s, 10)
            m['bud'].ball((x, 4, U(y) + 5 * s), 2.6 * s, 12)
        for y0 in (505, 770, 1035, 1290):
            for x, h, lean, q in ((60, 66, -.06, .8), (72, 104, .05, 1.05), (92, 78, .2, .92), (50, 92, .02, 1.), (112, 54, .3, .78)):
                papyrus(x, y0 + rnd.uniform(-4, 5), h, lean, q)
        for x, y, q in ((112, 470, .9), (84, 545, 1.15), (76, 655, 1.1), (92, 825, 1.1), (74, 925, 1.1), (88, 1095, 1.1), (76, 1190, 1.1)):
            lotus(x, y, q)
    flat(path, build, dict(stem=dict(color='#3f9e4c', rough=.55), fan=dict(color='#7fc64a', rough=.55), fan2=dict(color='#3fa455', rough=.55), bud=dict(color='#ffd23f', rough=.5), pad=dict(color='#2f9d5e', rough=.5, mottle=.4, second='#1b7d5c', scale=.05),
                           petal=dict(color='#ffc2dc', rough=.5), petal2=dict(color='#ff7fb2', rough=.5)), ('#c8f0f0', '#ffd09a', .6), [((-420, -420, 330), '#ffe6b0', 2.4)], 24)


def frame(path):
    """Colunas de templo em calcário claro, pintadas: faixas de lápis e turquesa com folhas de lótus."""
    reset()
    f = Frame('stone', 'gold', 'blue', 'aqua', 'red', 'leaf', 'leaf2', 'rib')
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
                for i in range(11):
                    t = i / 10
                    r, h = r0 + (r1 - r0) * t ** 1.8 + z, f.H - (y0 + (y1 - y0) * t)
                    half = w * sin(pi * min(1, .3 + t * .7)) ** .8
                    rows += [(bx + q * (r * c + half * k_ * s), r * s - half * k_ * c, h) for k_ in (-1, 0, 1)]
                f.m[name].add(rows, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(10) for j in range(2)], True)
    f.lathe('stone', 22, 0, [(30, 190), (31, 1250)], 64)
    f.lathe('stone', 22, 0, [(47, 108), (58, 112), (52, 128), (36, 166), (30, 198)], 48)      # capitel em campânula
    petals('gold', 12, 206, 111, 31, 57, 1, 12)
    petals('blue', 12, 204, 118, 31, 54, 3.5, 9)
    petals('aqua', 12, 206, 132, 31, 47, 4.5, 8, .5)
    petals('gold', 24, 206, 170, 31, 37, 6, 4, .25)
    f.box('stone', -60, 74, 74, 112, -50, 44)
    f.box('gold', -60, 77, 70, 78, -50, 48)
    f.box('blue', -60, 76, 84, 98, -50, 46)
    for x in range(-34, 76, 12):
        f.box('gold', x, x + 4, 84, 98, -50, 47)
    def ring(name, y, h, r=34.5):
        f.lathe(name, 22, 0, [(r - 2, y), (r, y + 1.2), (r, y + h - 1.2), (r - 2, y + h)], 48)
    for y in (206, 408, 610, 812, 1014):                             # faixas pintadas com folhas para cima e para baixo
        if y > 206:
            petals('gold', 12, y + 2, y - 84, 31, 31, 1.2, 10)
            petals('blue', 12, y + 2, y - 76, 31, 31, 2.4, 7.4)
            petals('aqua', 12, y + 2, y - 46, 31, 31, 3, 6.6, .5)
        at = y
        for name, h in (('gold', 5), ('aqua', 11), ('gold', 4), ('red', 9), ('gold', 4), ('blue', 11), ('gold', 5)):
            ring(name, at, h, 36 if name == 'gold' else 34.5)
            at += h
        petals('gold', 16, at - 2, at + 40, 31, 31, 1.2, 7.6)
        petals('aqua', 16, at - 2, at + 34, 31, 31, 2.4, 5.4)
    petals('gold', 12, 1244, 1160, 31, 31, 1.2, 10)
    petals('blue', 12, 1244, 1168, 31, 31, 2.4, 7.4)
    petals('aqua', 12, 1244, 1198, 31, 31, 3, 6.6, .5)
    f.lathe('gold', 22, 0, [(34, 1236), (38, 1240), (38, 1248), (34, 1252)], 48)
    f.lathe('stone', 22, 0, [(36, 1250), (52, 1262), (54, 1276), (50, 1284)], 48)
    f.box('stone', -60, 80, 1282, 1342, -60, 56)
    f.box('gold', -60, 82, 1280, 1287, -60, 59)
    f.box('blue', -60, 81, 1294, 1308, -60, 57)
    for i, (x, y, a, size, z, w) in enumerate(((-30, -20, .1, 300, 60, .07), (-30, -14, .24, 270, 66, .075), (-30, -8, .42, 220, 72, .08), (-30, -18, -.02, 340, 56, .065), (-30, 0, .64, 160, 78, .09))):
        broad_leaf(f, 'leaf' if i % 2 else 'leaf2', x, y, a, size, z, w, .55, .42)
    f.shoot(path, dict(stone=dict(color='#fff0cf', rough=.7, mottle=.35, second='#f0d09a', scale=.02), gold=GOLD, blue=dict(color='#1f4fc4', rough=.4), aqua=dict(color='#1fb8b0', rough=.4), red=dict(color='#e04a34', rough=.45),
                       leaf=dict(color='#2fae5c', rough=.5), leaf2=dict(color='#128052', rough=.5), rib=dict(color='#8fd65a', rough=.5)),
            sky=('#a8d8f0', '#ffc88a', .55), sun=('#ffe8b8', 1.5))
