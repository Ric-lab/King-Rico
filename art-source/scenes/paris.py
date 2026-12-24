from kit import *


def tower():
    """Torre Eiffel em metros: quatro pernas de treliça, três andares, arcos e antena."""
    outer = [(0, 62), (20, 51), (40, 41.5), (57, 34.5), (80, 26), (100, 20.8), (115, 18), (140, 13.6), (170, 10), (200, 7.6), (235, 5.7), (276, 4.2)]
    inner = [(0, 37), (20, 31), (40, 24), (57, 19), (80, 12.6), (100, 8.8), (115, 6.8), (140, 3.6), (170, .9), (185, 0), (276, 0)]
    def at(table, z):
        for (a, u), (b, v) in zip(table, table[1:]):
            if z <= b:
                return u + (v - u) * (z - a) / (b - a)
        return table[-1][1]
    iron, deck, lamp = Mesh(), Mesh(), Mesh()
    levels = [0, 9, 18, 27, 36, 45, 54, 62, 71, 80, 89, 98, 107, 115]
    z = 122
    while z < 276:
        levels.append(z)
        z += max(5, 9 * at(outer, z) / 14)
    levels.append(276)
    for z0, z1 in zip(levels, levels[1:]):
        o0, o1, i0, i1 = at(outer, z0), at(outer, z1), at(inner, z0), at(inner, z1)
        t = .55 + 1.05 * (1 - z0 / 276)
        for sx in (-1, 1):
            for sy in (-1, 1):
                q0 = [(sx * a, sy * b, z0) for a, b in ((o0, o0), (o0, i0), (i0, i0), (i0, o0))]
                q1 = [(sx * a, sy * b, z1) for a, b in ((o1, o1), (o1, i1), (i1, i1), (i1, o1))]
                for k in range(4):
                    n = (k + 1) % 4
                    iron.beam(q0[k], q1[k], t)
                    iron.beam(q0[k], q1[n], t * .5)
                    iron.beam(q0[n], q1[k], t * .5)
                    iron.beam(q1[k], q1[n], t * .55)
    for z, w, h in ((56, 38, 6), (114, 21.5, 5), (274, 7.4, 4)):       # andares com varanda
        deck.box(-w, w, -w, w, z, z + h * .45)
        deck.box(-w * .94, w * .94, -w * .94, w * .94, z + h * .45, z + h)
        for k in range(-9, 10):
            for s in (-1, 1):
                lamp.box(k * w / 10 - w * .03, k * w / 10 + w * .03, s * w * 1.005 - .2, s * w * 1.005 + .2, z + h * .1, z + h * .38)
    for s in (-1, 1):                                                   # arcos entre as pernas
        for turn in (0, 1):
            put = (lambda x, z: (x, s * at(outer, z) * .97, z)) if turn == 0 else (lambda x, z: (s * at(outer, z) * .97, x, z))
            for r, w in ((38.5, 1.3), (34.5, .9)):
                pts = [put(r * cos(pi * i / 28), 9 + r * 1.02 * sin(pi * i / 28)) for i in range(29)]
                for a, b in zip(pts, pts[1:]):
                    iron.beam(a, b, w)
            for i in range(1, 28):
                iron.beam(put(38.5 * cos(pi * i / 28), 9 + 39 * sin(pi * i / 28)), put(34.5 * cos(pi * (i + .5) / 28), 9 + 35 * sin(pi * (i + .5) / 28)), .5)
    deck.lathe([(6.4, 278), (6.4, 283), (5, 286), (3.2, 290), (2.4, 296), (1.5, 300), (1.1, 312), (.5, 330)], sides=16)
    for sx in (-1, 1):
        for sy in (-1, 1):
            deck.box(sx * 49.5 - 15, sx * 49.5 + 15, sy * 49.5 - 15, sy * 49.5 + 15, -8, 1)
    iron.make('ferro', material('ferro', '#a85f22', .38, .45, '#ff8a1e', .16))
    deck.make('andar', material('andar', '#a8602a', .42, .35, '#ff9a30', .08))
    lamp.make('luz', material('luz', '#fff0b8', glow='#ffd76a', power=2.4))


def monument(path):
    reset()
    tower()
    ambient('#c987d8', '#ff8a5c', .55)
    light('SUN', (-420, -200, 190), (0, 0, 120), '#ffd9a0', 4.4, .03)
    light('SUN', (300, 160, 120), (0, 0, 120), '#ff5f9d', 1.6, .05)
    shoot(path, (620, 1040), (-210, -900, 60), (0, 0, 161), lens=88, samples=32)


HUB = (150, 238)                                                     # eixo das pás do moinho no quadro
DUSK = ('#d8a0e0', '#ff9a78', .7), [((-420, -420, 300), '#ffe2b8', 2.)]


def mill(path):
    """O moinho vermelho de Montmartre, longe, no céu da esquerda. As pás giram por código."""
    U = lambda y: 1823 - y
    def build(m):
        x = HUB[0]
        m['red'].lathe([(34, U(400)), (30, U(330)), (25, U(268)), (24.4, U(262))], x, 40, 40)
        for y, r in ((262, 25), (300, 28.4), (338, 31)):
            m['cream'].lathe([(r - 1, U(y + 2.6)), (r + 2.6, U(y + 2)), (r + 2.6, U(y - 1)), (r - 1, U(y - 2))], x, 40, 40)
        m['roof'].lathe([(28, U(262)), (27.4, U(258)), (23, U(245)), (15, U(231)), (7, U(222)), (.4, U(218))], x, 40, 40)
        m['gold'].lathe([(1.6, U(220)), (3, U(216)), (1.2, U(212)), (.2, U(204))], x, 40, 14)
        for k in range(18):                                          # lâmpadas no beiral
            a = tau * k / 18
            m['lamp'].ball((x + 28.6 * cos(a), 40 + 28.6 * sin(a), U(262)), 1.7, 10)
        for q in (-.62, .62):                                        # janelinhas acesas
            c, s = sin(q), -cos(q)
            m['lamp'].lathe([(4.2, U(292)), (4.2, U(280)), (3, U(275.6)), (.1, U(274))], x + 24.6 * c, 40 + 24.6 * s, 16)
    flat(path, build, dict(red=dict(color='#e0263c', rough=.6), roof=dict(color='#a8183c', rough=.5), cream=dict(color='#ffe6c0', rough=.6), gold=GOLD, lamp=dict(color='#ffe08a', glow='#ffc050', power=1.1)), *DUSK, 24)


def sails(path):
    """As quatro pás do moinho, com treliça e lâmpadas (vira assets/scenes/life-mill.webp)."""
    x0, z0 = HUB[0], 1823 - HUB[1]
    def build(m):
        for k in range(4):
            a = tau * k / 4 + .5
            u, v = (cos(a), sin(a)), (-sin(a), cos(a))
            at = lambda r, w, y=0.: (x0 + u[0] * r + v[0] * w, y, z0 + u[1] * r + v[1] * w)
            m['wood'].beam(at(0, 0), at(51, 0), 1.9, 1.3, 10)
            for w in (3.6, 13.4):
                m['wood'].beam(at(12, w), at(51, w), .9, .9, 8)
            for i in range(8):
                m['wood'].beam(at(12 + 39 * i / 7, 0), at(12 + 39 * i / 7, 13.4), .85, .85, 8)
            m['cloth'].add([at(12, 3.6, 1.2), at(51, 3.6, 1.2), at(51, 13.4, 1.2), at(12, 13.4, 1.2)], [(0, 1, 2, 3)])
            for i in range(6):
                m['lamp'].ball(at(13 + 7.4 * i, 0, -2), 1.75, 12)
        m['gold'].ball((x0, -3, z0), 5.4, 24)
        m['lamp'].ball((x0, -8, z0), 2., 14)
    x, y = HUB
    moving(path, build, dict(wood=dict(color='#c81e38', rough=.5), cloth=dict(color='#ffd9c0', rough=.8), gold=GOLD, lamp=dict(color='#fff0b0', glow='#ffd060', power=1.3)), (x - 56, y - 56, x + 56, y + 56), *DUSK)


def frame(path, on=True):
    """Fachadas de pedra clara com sacadas, lanterna acesa e castanheira em flor; on acende todas as janelas."""
    reset()
    f = Frame('wall', 'trim', 'iron', 'glass', 'slate', 'gold', 'lamp', 'leaf', 'fresh', 'bloom', 'core')
    f.box('wall', -40, 50, 330, 1330, -60, 0)
    f.box('slate', -40, 42, 196, 318, -60, -8, .9)
    f.box('trim', -40, 62, 316, 332, -60, 13)
    f.box('trim', -40, 56, 332, 344, -60, 6)
    for y in (520, 716, 912, 1108):
        f.box('trim', -40, 58, y, y + 11, -60, 9)
        f.box('trim', -40, 53, y + 11, y + 19, -60, 4)
    f.box('trim', -40, 62, 1262, 1284, -60, 14)
    f.box('trim', -40, 68, 1284, 1340, -60, 20)
    for y in (356, 540, 736, 932, 1128):                          # janelas altas acesas e sacadas de ferro
        a, b = 6, 34
        f.box('trim', a - 6, b + 6, y, y + 128, -4, 5)
        f.box('glass', a, b, y + 8, y + 126, 3, 6)
        f.box('iron', (a + b) / 2 - 1, (a + b) / 2 + 1, y + 8, y + 126, 6, 8)
        for k in (.3, .62):
            f.box('iron', a, b, y + 8 + 118 * k, y + 10 + 118 * k, 6, 8)
        f.box('trim', a - 9, b + 9, y - 7, y + 1, -4, 11)
        for r in (92, 128):
            f.box('iron', -20, 47, y + r, y + r + 4, 12, 17)
        for k in range(-2, 9):
            f.beam('iron', (k * 6 - 1, y + 95, 15), (k * 6 - 1, y + 129, 15), 1.1)
            f.beam('iron', (k * 6 - 1, y + 111, 15), (k * 6 + 2, y + 105, 15), .8)
            f.beam('iron', (k * 6 - 1, y + 111, 15), (k * 6 - 4, y + 117, 15), .8)
    f.box('trim', -2, 40, 204, 306, -30, 4)                       # mansarda
    f.box('glass', 8, 30, 220, 300, 0, 7)
    f.box('iron', 18, 20, 220, 300, 5, 9)
    x, z, top = 79, 34, 268                                        # poste e lanterna
    f.lathe('iron', x, z, [(3.4, top + 100), (3.4, 900), (6, 906), (4.6, 914), (5, 1150), (9, 1164), (7, 1180), (12, 1200), (13, 1290), (17, 1300), (17, 1340)])
    for y in (top + 116, 560, 740, 905):
        f.lathe('gold', x, z, [(4, y), (7.6, y + 3), (7.6, y + 8), (4, y + 11)])
    f.lathe('gold', x, z, [(8, top + 92), (13, top + 98), (12, top + 103), (4, top + 110)])
    f.lathe('lamp', x, z, [(15.5, top + 28), (15.5, top + 32), (9, top + 92)], 6, False)
    for k in range(6):
        a = tau * k / 6
        f.beam('iron', (x + 16 * cos(a), top + 28, z + 16 * sin(a)), (x + 9.6 * cos(a), top + 92, z + 9.6 * sin(a)), 1.2)
    f.lathe('iron', x, z, [(.6, top), (3, top + 10), (9, top + 18), (18, top + 25), (18, top + 29)], 6, False)
    f.lathe('gold', x, z, [(.3, top - 12), (3.6, top - 7), (3.6, top - 3), (.8, top + 2)])
    f.foliage(CORNER, [('leaf', 5), ('fresh', 3), ('bloom', 3)], 'core', leaf=7.5)
    for x in (79, 784):
        light('POINT', (x, -80, 1823 - top - 60), (x, 0, 0), '#ffb95c', 26000, 12)
    f.shoot(path, dict(
        wall=dict(color='#f3cda0', rough=.8, mottle=.5, second='#d99a78', scale=.02), trim=dict(color='#ffd9a8', rough=.6), iron=dict(color='#2b2350', rough=.35, metal=.4),
        glass=dict(color='#ffd66a', rough=.2, glow='#ffb038', power=.95) if on else dict(color='#54408c', rough=.15, glow='#5f4ab0', power=.12), slate=dict(color='#5b56a4', rough=.5, mottle=.6, second='#39357a', scale=.05), gold=GOLD,
        lamp=dict(color='#ffe6a0', glow='#ffc65a', power=1.1), core=dict(color='#14523c', rough=.9), leaf=dict(color='#2a9a58', rough=.55), fresh=dict(color='#86cf4c', rough=.55),
        bloom=dict(color='#ffb0d2', rough=.6)), sky=('#a58be8', '#ff8f78', .55), sun=('#ffdca8', 1.6))


def frame_off(path):
    frame(path, False)
