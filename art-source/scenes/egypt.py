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


def frame(path):
    """Colunas de papiro em arenito dourado, com capitel de lótus azul e palmas no canto."""
    reset()
    f = Frame('stone', 'gold', 'blue', 'leaf', 'leaf2', 'rib')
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
    shaft = lambda a, h: 1 + .085 * abs(cos(a * 5)) ** .7                 # feixe de talos
    f.lathe('stone', 22, 0, [(27, 196), (28, 420), (30, 900), (31, 1240)], 80, True, shaft)
    f.lathe('stone', 22, 0, [(46, 108), (56, 112), (50, 128), (34, 168), (28, 200)], 40)
    petals('gold', 12, 204, 112, 28, 58, 1, 11)
    petals('blue', 12, 204, 122, 28, 52, 4, 9, .5)
    petals('gold', 24, 204, 164, 28, 35, 5, 4, .25)
    f.box('stone', -60, 72, 78, 112, -50, 42)
    f.box('gold', -60, 75, 74, 82, -50, 46)
    for y in (206, 500, 800, 1100):                                  # anéis: ouro, azul, ouro
        for k, c in enumerate(('gold', 'blue', 'gold')):
            f.lathe(c, 22, 0, [(33, y + k * 11), (36, y + k * 11 + 2), (36, y + k * 11 + 8), (33, y + k * 11 + 10)], 40)
    f.lathe('stone', 22, 0, [(34, 1236), (50, 1250), (54, 1272), (50, 1282)], 40)
    f.box('stone', -60, 82, 1280, 1342, -60, 56)
    f.box('gold', -60, 84, 1278, 1286, -60, 59)
    for i, (x, y, a, size, z, w) in enumerate(((-30, -20, .1, 300, 60, .07), (-30, -14, .24, 270, 66, .075), (-30, -8, .42, 220, 72, .08), (-30, -18, -.02, 340, 56, .065), (-30, 0, .64, 160, 78, .09))):
        broad_leaf(f, 'leaf' if i % 2 else 'leaf2', x, y, a, size, z, w, .55, .42)
    f.shoot(path, dict(stone=dict(color='#f6b85c', rough=.75, mottle=.45, second='#d98a3a', scale=.02), gold=GOLD, blue=dict(color='#17479c', rough=.4),
                       leaf=dict(color='#2fae5c', rough=.5), leaf2=dict(color='#128052', rough=.5), rib=dict(color='#8fd65a', rough=.5)),
            sky=('#8fd0e8', '#ffb066', .52), sun=('#ffe2a0', 1.6))
