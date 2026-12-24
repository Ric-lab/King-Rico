from kit import *


def monument(path):
    """Big Ben com o relógio aceso, e o Parlamento ao lado, em metros."""
    reset()
    stone, rib, gold, slate, face, hand, glass = (Mesh() for _ in range(7))
    w = 6.6
    stone.box(-w, w, -w, w, 0, 58)
    for s in range(4):
        def at(u, v, _s=s):
            for _ in range(_s):
                u, v = -v, u
            return u, v
        def bar(m, u0, u1, z0, z1, d0, d1):
            (ax, ay), (bx, by) = at(u0, -w - d1), at(u1, -w - d0)
            m.box(min(ax, bx), max(ax, bx), min(ay, by), max(ay, by), z0, z1)
        for k in range(9):
            u = -w + 2 * w * k / 8
            bar(rib, u - (.75 if k in (0, 8) else .28), u + (.75 if k in (0, 8) else .28), 0, 57, 0, .75 if k in (0, 8) else .42)
        for z in range(6, 58, 7):
            bar(rib, -w, w, z, z + .8, 0, .6)
            for k in range(8):
                u = -w + 2 * w * (k + .5) / 8
                bar(glass, u - .42, u + .42, z + 1.8, z + 5.6, 0, .12)
        bar(stone, -w - 1, w + 1, 57, 75, 0, 1)                          # caixa do relógio
        bar(gold, -w - 1.5, w + 1.5, 56.4, 57.6, 0, 1.7)
        bar(gold, -w - 1.5, w + 1.5, 74.4, 75.6, 0, 1.7)
        bar(gold, -w - .4, w + .4, 58.6, 73.4, 1, 1.25)
        cz = 66
        ring = lambda r: [at(r * cos(tau * i / 48), 0) + (r * sin(tau * i / 48),) for i in range(48)]
        n = Vector(at(0, -1) + (0,))
        def disc(m, r, d):
            c = n * (w + d)
            m.add([(c.x + p[0], c.y + p[1], cz + p[2]) for p in ring(r)], [tuple(range(48))])
        disc(gold, 6.9, 1.35)
        disc(face, 6.1, 1.45)
        def spoke(m, a, r0, r1, t, d):
            pa, pb = at(r0 * sin(a), -w - d), at(r1 * sin(a), -w - d)
            m.beam((*pa, cz + r0 * cos(a)), (*pb, cz + r1 * cos(a)), t, t * .7)
        for k in range(12):
            spoke(hand, tau * k / 12, 4.7, 5.8, .26, 1.5)
        for i in range(48):
            a, b = tau * i / 48, tau * (i + 1) / 48
            pa, pb = at(4.4 * sin(a), -w - 1.5), at(4.4 * sin(b), -w - 1.5)
            hand.beam((*pa, cz + 4.4 * cos(a)), (*pb, cz + 4.4 * cos(b)), .13)
        if s:                                                            # os da frente andam por código (place-life.mjs)
            spoke(hand, tau * (10 + 9 / 60) / 12, -.8, 3.4, .5, 1.6)
            spoke(hand, tau * 9 / 60, -1, 5.2, .38, 1.7)
        for k in range(7):                                               # sineira
            u = -w + 2 * w * k / 6
            bar(rib, u - .5, u + .5, 75.6, 84, -.3, .7)
        for k in range(6):
            u = -w + 2 * w * (k + .5) / 6
            bar(glass, u - .7, u + .7, 76.4, 83, -.4, -.1)
        for u in (-w, w):
            x, y = at(u, -w)
            stone.beam((x, y, 57), (x, y, 88), 1.05, .95, 8)
            gold.lathe([(1.2, 0), (.6, 2.2), (.1, 6)], x, y, 8, z=88)
        for k in (-1, 0, 1):                                              # lucarnas douradas
            u, v = at(k * 3.3, -w * .8)
            gold.box(u - .8, u + .8, v - .8, v + .8, 87, 90)
            gold.lathe([(1.1, 0), (.05, 2.6)], u, v, 4, smooth=False, z=90)
    stone.box(-w + .4, w - .4, -w + .4, w - .4, 75, 84)
    gold.box(-w - 1.1, w + 1.1, -w - 1.1, w + 1.1, 84, 85.4)
    slate.box(-w - .2, w + .2, -w - .2, w + .2, 85.4, 97, .5)
    gold.box(-w * .56, w * .56, -w * .56, w * .56, 97, 98)
    for s in range(4):
        for k in range(4):
            u, v = -2.8 + k * 1.87, -3.1
            for _ in range(s):
                u, v = -v, u
            gold.beam((u, v, 98), (u, v, 101.6), .3, .3, 6)
    glass.box(-2.4, 2.4, -2.4, 2.4, 98, 101.6)
    gold.box(-w * .56, w * .56, -w * .56, w * .56, 101.6, 102.6)
    slate.box(-w * .52, w * .52, -w * .52, w * .52, 102.6, 116, .06)
    gold.lathe([(.5, 115), (.9, 116.4), (.3, 117.4), (.7, 118.6), (.12, 123)], sides=12)
    # Parlamento
    stone.box(-130, -w, 4, 18, 0, 30)
    slate.add([(-130, 3, 30), (-w, 3, 30), (-w, 19, 30), (-130, 19, 30), (-130, 11, 37), (-w, 11, 37)], [(0, 1, 5, 4), (2, 3, 4, 5)])
    for i in range(31):
        x = -8.5 - i * 4
        rib.box(x - .5, x + .5, 2.6, 4, 0, 33)
        gold.lathe([(.8, 0), (.05, 4)], x, 3.3, 6, z=33)
        for z in (4, 13, 21):
            glass.box(x - 3, x - 1, 3.8, 4, z, z + 6)
    for x, h in ((-44, 46), (-84, 58), (-118, 50)):
        stone.box(x - 5, x + 5, 5, 15, 0, h)
        for a in (-5, 5):
            for b in (5, 15):
                rib.beam((x + a, b, 0), (x + a, b, h + 3), 1.1, 1, 8)
                gold.lathe([(1.3, 0), (.05, 7)], x + a, b, 8, z=h + 3)
        slate.box(x - 4.4, x + 4.4, 5.6, 14.4, h, h + 11, .08)
    stone.make('pedra', material('pedra', '#f0bf74', .7, mottle=.5, second='#d0914c', scale=.12))
    rib.make('nervura', material('nervura', '#ffd998', .65))
    gold.make('ouro', material('ouro', '#ffb92e', .25, .8, '#ff9a1a', .16))
    slate.make('ardosia', material('ardosia', '#4a5f8e', .45, mottle=.5, second='#36486f', scale=.2))
    face.make('mostrador', material('mostrador', '#fff3cf', .5, glow='#ffe7a8', power=.75))
    hand.make('ponteiro', material('ponteiro', '#22305c', .5))
    glass.make('vidro', material('vidro', '#8a5a34', .3, glow='#ffa53a', power=.25))
    ambient('#9cc4ff', '#ffc890', .6)
    light('SUN', (-190, -260, 170), (0, 0, 60), '#ffe2ac', 2.9, .04)
    shoot(path, (1000, 1000), (-74, -430, 30), (-50, 0, 62), lens=112, samples=40)


EYE = (134, 268, 80)                                                     # centro e raio da London Eye no quadro
SKY = ('#cfe0ff', '#ffe0b8', .7), [((-400, -420, 330), '#fff0d0', 1.9)]


def eye(path):
    """As pernas da London Eye, no céu da esquerda: a composição as deixa claras, ao longe. A roda gira por código."""
    def build(m):
        cx, cz = EYE[0], 1823 - EYE[1]
        for s in (-1, 1):
            m['white'].beam((cx, 184, cz), (cx + s * 46, 160, 1823 - 440), 2.1, 2.6, 12)
        m['white'].beam((cx, 180, cz), (cx, 200, cz), 6, 6, 24)
    flat(path, build, dict(white=dict(color='#f4f6ff', rough=.45)), *SKY, 24)


def wheel(path):
    """A roda da London Eye, com cabines redondas: girando, continua igual (vira assets/scenes/life-eye.webp)."""
    def build(m):
        cx, cz, R, y = EYE[0], 1823 - EYE[1], EYE[2], 200
        at = lambda r, a, d=0: (cx + r * cos(a), y + d, cz + r * sin(a))
        for r, d, w in ((R, -6, 1.1), (R, 6, 1.1), (R - 7, 0, .9)):
            for i in range(96):
                m['white'].beam(at(r, tau * i / 96, d), at(r, tau * (i + 1) / 96, d), w, w, 6)
        for i in range(64):
            a, b = tau * i / 64, tau * (i + 1) / 64
            m['white'].beam(at(R - 7, a), at(R, (a + b) / 2, -6), .55, .55, 5)
            m['white'].beam(at(R - 7, b), at(R, (a + b) / 2, -6), .55, .55, 5)
        for i in range(32):
            m['white'].beam(at(3, tau * i / 32), at(R - 7, tau * i / 32), .4, .4, 5)
        for i in range(28):
            m['glass'].ball(at(R + 6, tau * i / 28, -9), 3.9, 18)
        m['white'].beam((cx, y - 14, cz), (cx, y + 14, cz), 4.4, 4.4, 20)
    x, y, r = EYE
    moving(path, build, dict(white=dict(color='#f4f6ff', rough=.45), glass=dict(color='#8fb8f0', rough=.2, glow='#a8ccff', power=.25)), (x - 92, y - 92, x + 92, y + 92), *SKY)


def frame(path):
    """Pilares góticos de pedra clara com estandartes e bandeirinhas."""
    reset()
    f = Frame('stone', 'rib', 'gold', 'dark', 'navy', 'white', 'red', 'cord')
    f.box('stone', -40, 50, 200, 1330, -60, 0)
    for x in (2, 26, 50):
        f.lathe('rib', x, 0, [(5.2, 214), (5.2, 1270)], 16)
    f.box('rib', -40, 58, 196, 214, -60, 12)
    f.box('rib', -40, 54, 214, 222, -60, 8)
    for x in (2, 26, 50):                                                # pináculos
        f.box('stone', x - 8, x + 8, 150, 198, -12, 6)
        f.lathe('gold', x, 0, [(.4, 96), (3.2, 104), (1.4, 112), (9, 152)], 8, False)
    for y0 in (232, 800, 1030):                                          # janelas de lanceta
        for x in (14, 38):
            f.poly('dark', [(x - 7.5, y0 + 190), (x - 7.5, y0 + 26), (x - 5, y0 + 12), (x, y0), (x + 5, y0 + 12), (x + 7.5, y0 + 26), (x + 7.5, y0 + 190)], -2, 2.2)
            f.beam('rib', (x, y0 + 4, 3), (x, y0 + 190, 3), 1)
            for k in range(1, 5):
                f.beam('rib', (x - 7, y0 + k * 38, 3), (x + 7, y0 + k * 38, 3), .9)
    for y in (470, 786, 1016, 1256):
        f.box('rib', -40, 57, y, y + 12, -60, 11)
    f.box('stone', -40, 66, 1268, 1342, -60, 26)
    f.box('rib', -40, 70, 1264, 1276, -60, 30)
    # estandarte com a cruz britânica
    f.beam('gold', (-20, 492, 26), (58, 492, 26), 3, 3, 10)
    f.lathe('gold', 58, 26, [(.2, 486), (5, 489), (5, 495), (.2, 498)], 12)
    f.poly('navy', [(-14, 772), (-14, 494), (54, 494), (54, 772), (20, 750)], 18, 22)
    mid = 624
    for s in (-1, 1):
        f.poly('white', [(-14, mid - s * 128 - 12), (54, mid + s * 128 - 12), (54, mid + s * 128 + 12), (-14, mid - s * 128 + 12)], 22, 23)
        f.poly('red', [(-14, mid - s * 128 - 4), (54, mid + s * 128 - 4), (54, mid + s * 128 + 4), (-14, mid - s * 128 + 4)], 23, 23.8)
    f.poly('white', [(8, 757), (8, 495), (32, 495), (32, 757), (20, 750)], 23.8, 24.6)
    f.box('white', -14, 54, mid - 14, mid + 14, 24, 24.8)
    f.box('red', 13, 27, 495, 752, 25, 26)
    f.box('red', -14, 54, mid - 8, mid + 8, 26.2, 27)
    # bandeirinhas
    f.sides = (0,)                                                       # só na esquerda: à direita fica a ponta do Big Ben
    pts = [(-10 + 250 * t, 62 - 78 * t + 52 * sin(pi * t) * .8) for t in (k / 24 for k in range(25))]
    for a, b in zip(pts, pts[1:]):
        f.beam('cord', (*a, 74), (*b, 74), 1.3)
    for k in range(8):
        (x0, y0), (x1, y1) = pts[k * 3], pts[k * 3 + 2]
        f.poly(('red', 'white', 'navy')[k % 3], [(x0, y0), (x1, y1), ((x0 + x1) / 2 + 2, (y0 + y1) / 2 + 34)], 71, 73)
    f.shoot(path, dict(stone=dict(color='#eec184', rough=.75, mottle=.5, second='#cf9660', scale=.02), rib=dict(color='#ffe0a8', rough=.6), gold=GOLD, dark=dict(color='#3f5aa8', rough=.2, glow='#2f4a9c', power=.2),
                       navy=dict(color='#1c35a8', rough=.55), white=dict(color='#fff6ea', rough=.6), red=dict(color='#e01f38', rough=.5), cord=dict(color='#ffe9c0', rough=.6)),
            sky=('#a9ccff', '#ffce9a', .58), sun=('#ffe6b8', 1.45))
