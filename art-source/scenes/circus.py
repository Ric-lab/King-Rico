from kit import *

U = lambda y: 1823 - y


def monument(path):
    """A lona de frente: gomos vermelhos e creme, saia de ouro, entrada roxa e coroa no topo."""
    def build(m):
        cx, cy, R, n = 590, 400, 134, 20
        turn = -pi / 2 - pi / n                                       # um gomo inteiro de frente
        stripes = (m['red'], m['cream'])
        gores(stripes, [(R, U(236)), (R, U(150))], n, cx, cy, 0, 5, 0, turn)
        top = [(R * 1.05, U(150)), (R * .84, U(134)), (R * .62, U(115)), (R * .42, U(93)), (R * .27, U(72)), (R * .2, U(60))]
        gores(stripes, top, n, cx, cy, 0, 6, .03, turn)
        gores(stripes, [(R * .17, U(62)), (R * .17, U(47))], n, cx, cy, 0, 4, 0, turn)
        gores(stripes, [(R * .22, U(48)), (R * .13, U(38)), (R * .05, U(25)), (1.5, U(16))], n, cx, cy, 0, 4, .04, turn)
        ring = lambda r, y, h, d=3: m['gold'].lathe([(r - 1, U(y + h)), (r + d, U(y + h * .8)), (r + d, U(y + h * .2)), (r - 1, U(y))], cx, cy, 80)
        ring(R * 1.05, 147, 6)
        ring(R * .2, 57, 5)
        ring(R * .22, 45, 4)
        for k in range(n):                                            # saia em ondas
            a, b = turn + tau * k / n, turn + tau * (k + 1) / n
            low, up = [], []
            for i in range(11):
                q, r = a + (b - a) * i / 10, R * 1.06
                low.append((cx + r * cos(q), cy + r * sin(q), U(156) - 11 * sin(pi * i / 10) ** .7))
                up.append((cx + r * cos(q), cy + r * sin(q), U(149)))
            m['gold' if k % 2 else 'blue'].add(low + up, [(i, i + 1, 12 + i, 11 + i) for i in range(10)])
            for (r0, z0), (r1, z1) in zip(top, top[1:]):              # cordão nas costuras
                m['gold'].beam((cx + r0 * cos(a), cy + r0 * sin(a), z0 + .5), (cx + r1 * cos(a), cy + r1 * sin(a), z1 + .5), .8, .8, 6)
        fy = cy - R - 2                                               # entrada
        door = lambda w, h: [(cx - w, U(236)), (cx + w, U(236))] + [(cx + w * cos(pi * i / 24), U(236) + h + w * sin(pi * i / 24)) for i in range(25)]
        m['gold'].prism(door(31, 30), fy - 2, fy + 8)
        m['dark'].prism(door(25.5, 30), fy - 4, fy)
        for s in (-1, 1):
            for k in range(6):
                m['purple'].beam((cx + s * (24 - k * 3.6), fy - 6, U(186) - k * .4), (cx + s * (24.5 - k * 1.1), fy - 6, U(236)), 2.7, 1.7, 9)
        z = U(16)                                                     # coroa
        m['gold'].lathe([(7, z - 3), (8, z - 2), (8, z + 2), (7, z + 3)], cx, cy, 30)
        for k in range(8):
            a = tau * k / 8 + .39
            m['gold'].beam((cx + 7 * cos(a), cy + 7 * sin(a), z), (cx + 9 * cos(a), cy + 9 * sin(a), z + 10), 2.6, .5, 8)
            m['gold'].ball((cx + 9 * cos(a), cy + 9 * sin(a), z + 11), 1.6, 10)
    flat(path, build, dict(red=dict(color='#e8202c', rough=.5), cream=dict(color='#fff2da', rough=.55), blue=dict(color='#2257d8', rough=.45), purple=dict(color='#8a35e0', rough=.45), dark=dict(color='#3a1068', rough=.9), gold=GOLD),
         ('#ffd9c0', '#ff9a78', .55), [((-420, -420, 380), '#fff0cc', 2.5)], 32)


def wheel(path):
    """Roda-gigante sem os pés, de frente: gira por código (assets/scenes/circus-wheel.webp)."""
    reset()
    m = {n: Mesh() for n in ('gold', 'cream', 'red', 'c0', 'c1', 'c2', 'c3')}
    for r, w, name in ((82, 2.3, 'gold'), (72, 1.2, 'cream'), (30, 1.4, 'gold')):
        pts = [(r * cos(tau * i / 72), 0, r * sin(tau * i / 72)) for i in range(73)]
        for a, b in zip(pts, pts[1:]):
            m[name].beam(a, b, w, w, 8)
    for k in range(12):
        a = tau * k / 12
        c, s = cos(a), sin(a)
        m['cream'].beam((8 * c, 0, 8 * s), (81 * c, 0, 81 * s), 1.5, 1.2, 8)
        m['gold'].ball((72 * c, -2, 72 * s), 2.5, 12)
        m[f'c{k % 4}'].ball((83 * c, -6, 83 * s), 9.5, 24)
        m['gold'].lathe([(9.7, -1), (10.2, 0), (9.7, 1)], 83 * c, -6, 24, z=83 * s)
    m['gold'].ball((0, -4, 0), 12, 30)
    m['red'].ball((0, -13, 0), 6.5, 24)
    for name, look in dict(gold=GOLD, cream=dict(color='#fff0d4', rough=.5), red=dict(color='#e8202c', rough=.35), c0=dict(color='#e8202c', rough=.35), c1=dict(color='#ffc22e', rough=.35), c2=dict(color='#2f7af0', rough=.35), c3=dict(color='#ff6a9c', rough=.35)).items():
        m[name].make(name, material(name, **look))
    ambient('#ffe6d4', '#ffc49a', .72)
    light('SUN', (0, -500, 260), (0, 0, 0), '#fff0cc', 1.9, .06)
    shoot(path, (400, 400), (0, -900, 0), (0, 0, 0), ortho=200, samples=32)


def frame(path):
    """Cortinas de veludo com franja de ouro: uma cor só dos dois lados e um babado nos cantos de cima."""
    reset()
    f = Frame('velvet', 'gold')
    fold = lambda x: 9 * abs(sin(x * .115 + .5)) ** .8 + 3 * sin(x * .06)
    for s in (0, 1):
        X = lambda x: x if s == 0 else f.W - x
        rows = []
        for j in range(61):
            y = 60 + 1272 * j / 60
            for i in range(49):
                x = -30 + 80 * i / 48
                x += 2.5 * sin(y * .006 + i * .25) * (i / 48)
                rows.append((X(x), -fold(x + 2.2 * sin(y * .008)), f.H - y))
        f.m['velvet'].add(rows, [(j * 49 + i, j * 49 + i + 1, (j + 1) * 49 + i + 1, (j + 1) * 49 + i) for j in range(60) for i in range(48)], True)
        edge = [(X(50 + 2.5 * sin(y * .006 + 12)), -14, f.H - y) for y in range(70, 1330, 14)]
        for a, b in zip(edge, edge[1:]):
            f.m['gold'].beam(a, b, 3.4, 3.4, 8)
        for a in edge[::2]:
            f.m['gold'].ball(a, 4.6, 10)
        wide, deep = (250, 150) if s == 0 else (118, 128)              # babado: na direita não tapa a lona
        n, k = 90, 18
        swag, hem = [], []
        for j in range(k + 1):
            t = j / k
            for i in range(n + 1):
                q = i / n
                x = -30 + (wide + 30) * q
                y = -14 + (deep + 14) * (1 - q ** 1.5) * t * (1 - .1 * sin(pi * q))
                swag.append((X(x), -34 - 9 * abs(sin(t * 8.5 + q * 1.4)) - 8 * (1 - q), f.H - y))
                if j == k:
                    hem.append((X(x), -46, f.H - y))
        f.m['velvet'].add(swag, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)], True)
        for a, b in zip(hem, hem[1:]):
            f.m['gold'].beam(a, b, 3, 3, 8)
        for a in hem[::3]:                                              # franja
            f.m['gold'].beam(a, (a[0], a[1], a[2] - 15), 1.7, 1.1, 6)
    for y in (430, 900):                                                # laço de corda
        f.box('gold', -40, 53, y, y + 7, -20, 21)
        f.box('gold', -40, 53, y + 11, y + 15, -20, 20)
    f.box('gold', -40, 60, 1318, 1330, -60, 24)
    f.shoot(path, dict(velvet=dict(color='#c4162c', rough=.6, mottle=.25, second='#a00f26', scale=.03), gold=GOLD), sky=('#ffb09a', '#ff7a5a', .5), sun=('#ffe6c0', 1.9))
