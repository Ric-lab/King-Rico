from kit import *

STAR = lambda x, y, r, q=.45, turn=-pi / 2: [(x + r * (1 if k % 2 == 0 else q) * cos(turn + pi * k / 5), y + r * (1 if k % 2 == 0 else q) * sin(turn + pi * k / 5)) for k in range(10)]


def balloon(m, x, y, z, r, colors, seed=0):
    """Balão de passeio em gomos coloridos, com cesto."""
    prof = [(.02, 1.08), (.32, 1.04), (.62, .9), (.86, .66), (.99, .34), (1., .05), (.93, -.28), (.76, -.6), (.54, -.88), (.34, -1.1), (.25, -1.2)]
    gores([m[c] for c in colors], [(a * r, b * r) for a, b in prof], len(colors) * 3, x, y, z, steps=4, sag=-.035, turn=seed)
    m['gold'].lathe([(.27 * r, -1.22 * r), (.27 * r, -1.14 * r)], x, y, 20, z=z)
    m['basket'].box(x - .17 * r, x + .17 * r, y - .17 * r, y + .17 * r, z - 1.82 * r, z - 1.56 * r)
    for a in (-1, 1):
        for b in (-1, 1):
            m['basket'].beam((x + a * .15 * r, y + b * .15 * r, z - 1.58 * r), (x + a * .22 * r, y + b * .18 * r, z - 1.18 * r), .014 * r, .014 * r, 5)


def flag(m, name, x, y, z, h):
    m['gold'].beam((x, y, z), (x, y, z + h), h * .035, h * .03, 8)
    m['gold'].ball((x, y, z + h), h * .07, 10)
    for i in range(6):                                                # bandeirola ondulando
        a, b = i / 6, (i + 1) / 6
        w = lambda t: h * .42 * (1 - t)
        p = lambda t, s: (x + h * .85 * t, y + h * .08 * sin(t * 7), z + h * .74 + s * w(t) / 2 + h * .05 * sin(t * 5))
        m[name].add([p(a, -1), p(b, -1), p(b, 1), p(a, 1)], [(0, 1, 2, 3)])


def turret(m, x, y, z, r, h, wall, roof_):
    """Torre redonda de lona com telhado em cone e bandeira."""
    gores([m[c] for c in wall], [(r, 0), (r, h)], 12, x, y, z, 3)
    gores([m[c] for c in roof_], [(r * 1.22, h - r * .05), (r * .8, h + r * .62), (r * .42, h + r * 1.4), (r * .06, h + r * 2.5)], 12, x, y, z, 3, .05)
    m['gold'].lathe([(r * 1.2, h - r * .16), (r * 1.3, h - r * .1), (r * 1.3, h + r * .02), (r * 1.18, h + r * .06)], x, y, 36, z=z)
    flag(m, 'yellow', x, y, z + h + r * 2.4, r * 1.7)


def land(path):
    """Parque do circo de dia: lona real com torres, roda-gigante, balões e barracas no gramado."""
    reset()
    rnd = random.Random(3)
    names = ('red', 'cream', 'purple', 'gold', 'bulb', 'yellow', 'blue', 'green', 'pink', 'lawn', 'path_', 'tree', 'hill', 'steel', 'basket', 'dark')
    m = {n: Mesh() for n in names}
    view = Land((0, -400, 24), 760, 128)
    d = 330
    cx, cy = view.x(592, d), view.y(d)
    R = 60
    turn = -pi / 2 - pi / 24                                         # um gomo inteiro de frente
    wall, stripes = [(R, 0), (R, 17)], (m['red'], m['cream'])
    gores(stripes, wall, 24, cx, cy, 0, 4, 0, turn)
    top = [(R * 1.07, 17), (R * .86, 21.5), (R * .62, 27.5), (R * .4, 35), (R * .24, 43), (R * .15, 49)]
    gores(stripes, top, 24, cx, cy, 0, 5, .035, turn)
    gores((m['purple'], m['yellow']), [(R * .15, 48), (R * .15, 53.5)], 12, cx, cy, 0, 4, 0, turn)
    gores(stripes, [(R * .2, 53), (R * .13, 56.5), (R * .06, 61), (R * .015, 67)], 12, cx, cy, 0, 4, .05, turn)
    m['gold'].lathe([(R * .19, 52.6), (R * .21, 53), (R * .21, 53.7), (R * .18, 54)], cx, cy, 40)
    m['gold'].lathe([(R * .145, 47.6), (R * .17, 48.2), (R * .17, 49.2), (R * .145, 49.8)], cx, cy, 40)
    # coroa do King no topo da lona
    k0 = 67
    m['gold'].lathe([(3.6, 0), (3.9, .5), (3.9, 1.8), (3.6, 2.2)], cx, cy, 30, z=k0 - 1)
    for k in range(8):
        a = tau * k / 8 + .2
        x, y = cx + 3.7 * cos(a), cy + 3.7 * sin(a)
        m['gold'].beam((x, y, k0 + 1), (cx + 4.5 * cos(a), cy + 4.5 * sin(a), k0 + 6), 1.35, .25, 8)
        m['pink' if k % 2 else 'gold'].ball((cx + 4.6 * cos(a), cy + 4.6 * sin(a), k0 + 6.4), .85, 10)
    # saia dourada em ondas, cordões de luz nas costuras e na beirada
    for k in range(48):
        a, b = turn + tau * k / 48, turn + tau * (k + 1) / 48
        r = R * 1.075
        pts = []
        for i in range(9):
            t = i / 8
            q = a + (b - a) * t
            pts.append((cx + r * cos(q), cy + r * sin(q), 17 - 1.2 - 3.6 * sin(pi * t) ** .7))
        up = [(cx + r * cos(a + (b - a) * i / 8), cy + r * sin(a + (b - a) * i / 8), 17.4) for i in range(9)]
        m['gold' if k % 2 else 'purple'].add(pts + up, [(i, i + 1, 10 + i, 9 + i) for i in range(8)])
    m['gold'].lathe([(R * 1.07, 16.8), (R * 1.095, 17), (R * 1.095, 18), (R * 1.06, 18.3)], cx, cy, 72)
    for k in range(72):
        a = tau * k / 72
        m['bulb'].ball((cx + R * 1.11 * cos(a), cy + R * 1.11 * sin(a), 17.6), .72, 8)
    for g in range(24):
        a = turn + tau * g / 24
        for (r0, z0), (r1, z1) in zip(top, top[1:]):
            m['gold'].beam((cx + r0 * cos(a), cy + r0 * sin(a), z0 + .2), (cx + r1 * cos(a), cy + r1 * sin(a), z1 + .2), .34, .34, 5)
        for i in range(1, 12):
            t = i / 12
            r = R * (1.07 - .92 * t)
            z = next(z0 + (z1 - z0) * (r0 - r) / (r0 - r1) for (r0, z0), (r1, z1) in zip(top, top[1:]) if r1 <= r + 1e-6)
            m['bulb'].ball((cx + r * cos(a), cy + r * sin(a), z + .8), .6, 7)
    # entrada: arco dourado com cortina roxa e estrela
    fy = cy - R - 1.5
    arch = lambda w, h: [(cx - w, 0), (cx + w, 0)] + [(cx + w * cos(pi * i / 24), h + w * sin(pi * i / 24)) for i in range(25)]
    m['gold'].prism(arch(13.4, 11), fy - 1.2, fy + 4)
    m['red'].prism(arch(12, 11), fy - 1.9, fy)
    m['gold'].prism(arch(9.6, 9.6), fy - 2.5, fy)
    m['dark'].prism(arch(8.6, 9.6), fy - 3, fy)
    for s in (-1, 1):
        for k in range(6):
            x = cx + s * (8.3 - k * 1.15)
            m['purple'].beam((x, fy - 3.4, 16 - k * .2), (cx + s * (8.4 - k * .3), fy - 3.4, 0), .95, .62, 9)
    for i in range(17):
        a = pi * i / 16
        m['bulb'].ball((cx + 12.7 * cos(a), fy - 2.2, 11 + 12.7 * sin(a)), .62, 8)
    for s, a in ((-1, 2.55), (1, .59)):                              # torres dos lados
        turret(m, cx + R * 1.02 * cos(-a), cy + R * 1.02 * sin(-a), 0, 9.5, 24, ('purple', 'cream'), ('blue', 'yellow'))
    turret(m, cx - 25, cy - R * .98, 0, 6.6, 17.5, ('blue', 'cream'), ('red', 'yellow'))
    turret(m, cx + 25, cy - R * .98, 0, 6.6, 17.5, ('blue', 'cream'), ('red', 'yellow'))
    # roda-gigante
    wd = 88
    wx, wy = view.x(122, wd), view.y(wd)
    base, wr = 0, 7.6
    wz = view.z(258, wd)
    for off in (-.9, .9):
        for r, q in ((wr, .16), (wr * .82, .09), (wr * .3, .09)):
            ring = [(wx + r * cos(tau * i / 48), wy + off, wz + r * sin(tau * i / 48)) for i in range(49)]
            for p, q_ in zip(ring, ring[1:]):
                m['red' if r == wr else 'cream'].beam(p, q_, q, q, 7)
        for k in range(16):
            a = tau * k / 16
            m['cream'].beam((wx, wy + off, wz), (wx + wr * cos(a), wy + off, wz + wr * sin(a)), .075, .075, 6)
            m['bulb'].ball((wx + wr * .82 * cos(a), wy + off * 1.1, wz + wr * .82 * sin(a)), .15, 7)
        for s in (-1, 1):
            m['blue'].beam((wx, wy + off * 1.5, wz), (wx + s * 4.6, wy + off * 2, base), .26, .34, 9)
    m['gold'].beam((wx, wy - 1.9, wz), (wx, wy + 1.9, wz), .8, .8, 20)
    m['gold'].prism([(x, 2 * wz - z) for x, z in STAR(wx, wz, 1.75)][::-1], wy - 2.3, wy - 1.8)
    for k in range(12):
        a = tau * (k + .5) / 12
        gx, gz = wx + wr * cos(a), wz + wr * sin(a)
        c = ('yellow', 'pink', 'blue', 'green', 'purple', 'red')[k % 6]
        m[c].lathe([(.1, -1.6), (.66, -1.5), (.86, -1.15), (.88, -.82)], gx, wy, 16, z=gz)
        m[c].lathe([(1.05, -.18), (.7, .12), (.1, .34)], gx, wy, 16, z=gz)
        for q in (-1, 1):
            m['gold'].beam((gx + q * .72, wy, gz - .9), (gx + q * .72, wy, gz - .1), .06, .06, 6)
    # barracas, caminho e árvores
    def stall(px, depth, s, colors):
        x, y = view.x(px, depth), view.y(depth)
        m['cream'].box(x - 1.7 * s, x + 1.7 * s, y - 1.2 * s, y + 1.2 * s, 0, 1.3 * s)
        for a in (-1, 1):
            m['gold'].beam((x + a * 1.6 * s, y - 1.2 * s, 0), (x + a * 1.6 * s, y - 1.2 * s, 3.1 * s), .09 * s, .09 * s, 8)
        gores([m[c] for c in colors], [(2.5 * s, 2.9 * s), (1.3 * s, 3.8 * s), (.1 * s, 5.2 * s)], 14, x, y, 0, 3, .04)
        flag(m, colors[0], x, y, 5.1 * s, 1.5 * s)
    stall(806, 82, 1.5, ('purple', 'yellow'))
    stall(214, 118, 1.7, ('blue', 'cream'))
    stall(742, 150, 1.8, ('pink', 'cream'))
    m['lawn'].box(-900, 900, -399, 900, -1, 0)
    ground_at = lambda px, py: (view.x(px, view.deep(py)), view.y(view.deep(py)))
    lane = [(592 + (560 - 592) * t + 0 * t, 186 + 284 * t ** 1.6, 13 + 120 * t ** 1.5) for t in (i / 20 for i in range(21))]
    for (x0, y0, w0), (x1, y1, w1) in zip(lane, lane[1:]):
        m['path_'].add([(*ground_at(x0 - w0, y0), .06), (*ground_at(x1 - w1, y1), .06), (*ground_at(x1 + w1, y1), .06), (*ground_at(x0 + w0, y0), .06)], [(0, 1, 2, 3)])
    for px, depth, r in [(rnd.uniform(-60, 440), rnd.uniform(380, 620), rnd.uniform(9, 16)) for _ in range(34)] + [(rnd.uniform(735, 930), rnd.uniform(360, 620), rnd.uniform(9, 16)) for _ in range(16)] \
            + [(26, 120, 4.2), (60, 150, 5), (196, 165, 5.2), (836, 130, 4.4), (16, 78, 2.6), (846, 74, 2.4)]:
        x, y = view.x(px, depth), view.y(depth)
        for _ in range(6):
            m['tree'].ball((x + rnd.uniform(-.8, .8) * r, y + rnd.uniform(-.6, .6) * r, r * rnd.uniform(.7, 1.45)), r * rnd.uniform(.5, .75), 12)
        m['basket'].beam((x, y, 0), (x, y, r), r * .13, r * .1, 8)
    for px, h, w in ((40, 60, 260), (300, 84, 300), (520, 60, 260), (830, 76, 300)):
        x, y = view.x(px, 1500), view.y(1500)
        m['hill'].lathe([(w * 1.6, -20), (w * 1.2, h * .5), (w * .7, h * .92), (w * .25, h * 1.14), (.1, h * 1.18)], x, y, 48)
    for px, py, depth, rp, cols, s in ((318, 34, 260, 25, ('red', 'yellow', 'blue'), .2), (424, 52, 420, 16, ('purple', 'cream', 'pink'), .9), (786, 36, 240, 25, ('green', 'yellow', 'pink'), .5), (92, 34, 330, 19, ('blue', 'cream', 'red'), .4)):
        balloon(m, view.x(px, depth), view.y(depth), view.z(py, depth), rp * depth / view.focal, cols, s)
    looks = dict(red=dict(color='#f0202c', rough=.5), cream=dict(color='#fff6e0', rough=.55), purple=dict(color='#8a2be8', rough=.45), gold=dict(color='#ffc326', rough=.25, metal=.65, glow='#ffa51f', power=.18), bulb=dict(color='#fff6cf', glow='#ffe690', power=1.6),
                 yellow=dict(color='#ffc91c', rough=.5), blue=dict(color='#1f86f2', rough=.45), green=dict(color='#27c25a', rough=.5), pink=dict(color='#ff4a9c', rough=.5), lawn=dict(color='#74cf3c', rough=.95, mottle=.6, second='#4cb23f', scale=.05),
                 path_=dict(color='#ffdf9e', rough=.95), tree=dict(color='#43b944', rough=.9, mottle=.7, second='#1f8a4a', scale=.15), hill=dict(color='#5fbf86', rough=1., mottle=.5, second='#54aeb0', scale=.004), steel=dict(color='#dfe6f2'),
                 basket=dict(color='#a5683a', rough=.8), dark=dict(color='#3c1064', rough=.9))
    for name, look in looks.items():
        if m[name].v:
            mat = material(name, **look)
            mat.cycles.emission_sampling = 'NONE'                    # o brilho é só aparência: quem ilumina é o sol
            m[name].make(name, mat)
    ambient('#a6d8ff', '#ffeccc', .66)
    light('SUN', (-280, -330, 260), (0, 0, 20), '#fff2d4', 3., .03)
    view.shoot(path, 32)


def frame(path):
    """Colunas de letreiro de circo: painel roxo com lâmpadas grandes e estrelas, toldo listrado e balões de festa."""
    reset()
    f = Frame('red', 'cream', 'purple', 'gold', 'bulb', 'yellow', 'blue', 'green', 'pink', 'string')
    f.box('red', -60, 50, 150, 1262, -60, 0)
    f.box('gold', 45, 54, 150, 1262, -60, 12)
    f.box('gold', -60, 0, 150, 1262, -60, 12)
    f.box('purple', 4, 42, 196, 1240, -10, 3)
    pitch = 143
    for k, y in enumerate(range(236, 1240, pitch)):
        f.poly('gold', STAR(23, y, 24), 0, 13)
        f.poly('yellow', STAR(23, y, 17), 0, 17)
        for i in range(1, 4):
            yy = y + pitch * i / 4
            if yy < 1236:
                f.lathe('gold', 23, 4, [(.1, yy - 12.5), (12.5, yy - 5), (12.5, yy + 5), (.1, yy + 12.5)], 24)
                for s in (0, 1):
                    f.bulb.ball((23 if s == 0 else f.W - 23, -14, f.H - yy), 9.6, 18)
    # toldo listrado no topo
    n = 9
    for k in range(n):
        x0, x1 = -40 + k * 14.4, -40 + (k + 1) * 14.4
        name = 'red' if k % 2 else 'cream'
        for s in (0, 1):
            q = lambda x: x if s == 0 else f.W - x
            pts = [(q(x0), -4, f.H - 96), (q(x1), -4, f.H - 96), (q(x1), -52, f.H - 150), (q(x0), -52, f.H - 150)]
            f.m[name].add(pts, [(0, 1, 2, 3) if s else (3, 2, 1, 0)])
            arc = [(q(x0 + (x1 - x0) * i / 10), -52, f.H - 150 - 4 - 15 * sin(pi * i / 10) ** .8) for i in range(11)]
            f.m[name].add([pts[3], *arc, pts[2]], [tuple(range(13)) if s == 0 else tuple(reversed(range(13)))])
    f.box('gold', -60, 92, 88, 98, -60, 10)
    f.beam('gold', (-50, 151, 53), (91, 151, 53), 3.2, 3.2, 10)
    # base em tambor
    f.lathe('blue', 20, 0, [(52, 1262), (52, 1336)], 48)
    for y in (1258, 1332):
        f.lathe('gold', 20, 0, [(50, y), (57, y + 2), (57, y + 10), (50, y + 12)], 48)
    for k in range(-2, 3):
        a = -pi / 2 + k * .62
        for s in (0, 1):
            bx = 20 if s == 0 else f.W - 20
            q = 1 if s == 0 else -1
            c = Vector((bx + q * 53.5 * cos(a), 53.5 * sin(a), f.H - 1301))
            side = Vector((-q * sin(a), cos(a), 0))
            pts = [c + side * (px * 1.) + Vector((0, 0, -py)) for px, py in STAR(0, 0, 17)]
            f.m['yellow'].add(pts, [tuple(range(10)), tuple(reversed(range(10)))])
    # balões de festa presos nos postes e bandeirinhas só na esquerda, onde não tapam a lona
    for x, y, r, z, c in ((14, 40, 34, 60, 'red'), (62, 22, 30, 74, 'yellow'), (40, 74, 28, 92, 'blue'), (96, 52, 24, 84, 'pink'), (104, 10, 24, 66, 'green'), (8, 0, 28, 80, 'purple')):
        for s in (0, 1):
            bx = x if s == 0 else f.W - x
            f.m[c].lathe([(max(.01, r * sin(pi * i / 16) * (1 - .1 * (i < 5) * (1 - i / 5))), -r * 1.16 * cos(pi * i / 16)) for i in range(17)], bx, -z, 26, z=f.H - y)
            f.m[c].lathe([(r * .13, -r * 1.27), (r * .03, -r * 1.12)], bx, -z, 10, z=f.H - y)
        f.beam('string', (x, y + r * 1.2, z), (26, 150, 56), .9, .9, 5)
    f.sides = (0,)
    span = [(118 + 330 * t, 8 + 150 * t * (1 - t) - 14 * t) for t in (i / 44 for i in range(45))]
    for p, q in zip(span, span[1:]):
        f.beam('gold', (*p, 30), (*q, 30), 1.5, 1.5, 6)
    for k in range(11):
        (x, y), (x1, y1) = span[k * 4], span[k * 4 + 3]
        f.poly(('red', 'yellow', 'blue', 'pink', 'green')[k % 5], [(x, y), (x1, y1), ((x + x1) / 2 + 1, (y + y1) / 2 + 29)], 28, 31)
    look = dict(rough=.32)
    f.shoot(path, dict(red=dict(color='#ee1f2d', **look), cream=dict(color='#fff6e2', rough=.5), purple=dict(color='#7a24d8', **look), gold=GOLD, bulb=dict(color='#ffe07a', rough=.18, glow='#ffc53a', power=.42), yellow=dict(color='#ffc91c', **look),
                       blue=dict(color='#1f7cf0', **look), green=dict(color='#25bf58', **look), pink=dict(color='#ff4a9c', **look), string=dict(color='#fff6e2')),
            sky=('#d6e6ff', '#ffe2c0', .68), sun=('#fff2d8', 1.45))
