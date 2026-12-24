from clay import *
from kit import *

# Traçado da muralha em metros: vem de perto de quem olha, faz a curva e sobe até a torre.
PATH = [(-150, -40, -6), (-112, -46, 2), (-78, -40, 10), (-52, -22, 12), (-36, 2, 18), (-14, 14, 30), (12, 8, 44), (34, -4, 57), (52, -4, 62), (74, 8, 52), (96, 26, 44), (122, 40, 50), (150, 60, 66)]
LOOKOUT = (19, 1, 66)
TOWERS = ((8, 11.5, 25), (2, 9.5, 18), (11, 9, 17))


def trace(n=18):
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
    line = trace()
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


def frame(path):
    """Torres de tijolo da própria muralha, com ameias. O estandarte do dragão entra na composição (banner.py)."""
    reset()
    f = Frame('brick', 'cap', 'gold')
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
    f.shoot(path, dict(brick=dict(color='#f7dcb0', rough=.85, second='#e2b683', brick=(54, 27), joint='#b98a5e'), cap=dict(color='#ffe2ae', rough=.7), gold=GOLD),
            sky=('#b8d8ff', '#ffd6a0', .58), sun=('#fff0cc', 1.5))


def pose(hip=0., lift=0., lean=0., head=0., sash=30., yell=0., arms=((0, 0), (0, 0)), legs=((0, 0), (0, 0))):
    """Pose do monge em graus: 0 aponta para baixo, 90 para a frente, 180 para cima. O primeiro membro é o de perto."""
    return dict(hip=hip, lift=lift, lean=lean, head=head, sash=sash, yell=yell, arm0=arms[0], arm1=arms[1], leg0=legs[0], leg1=legs[1])


GUARD = pose(0., 0., 4., 0., 24., 0., ((44., 128.), (70., 122.)), ((-50., -6.), (56., 4.)))
BREATH = pose(0., .12, 2., 0., 30., 0., ((40., 124.), (66., 118.)), ((-47., -7.), (53., 5.)))
COIL = pose(-.7, 0., -8., 2., -10., 0., ((-58., 62.), (80., 100.)), ((-40., 4.), (66., 22.)))
PUNCH = pose(1.1, 0., 16., -4., 74., 1., ((91., 90.), (-34., 74.)), ((-58., -40.), (66., 2.)))
CROSS = pose(.7, 0., 8., -2., 60., 1., ((-40., 70.), (96., 94.)), ((-50., -22.), (60., 6.)))
CRANE = pose(.1, 0., -3., 0., 20., 0., ((122., 172.), (-118., -168.)), ((-2., -4.), (96., -4.)))
CROUCH = pose(-.2, 0., 24., -10., 10., 0., ((-40., -12.), (-52., -20.)), ((62., -48.), (76., -34.)))
RISE = pose(.4, 2.2, 6., -4., -30., 0., ((60., 110.), (120., 150.)), ((-24., -62.), (70., 4.)))
FLY = pose(1.2, 3.1, -34., 26., -64., 1., ((-52., -24.), (52., 118.)), ((58., -40.), (101., 98.)))
FALL = pose(1.4, 1.6, -4., 4., -80., 0., ((70., 110.), (-70., -100.)), ((-20., -40.), (48., 10.)))
KUNG_FU = [GUARD, BREATH, COIL, mix(COIL, PUNCH, .5), PUNCH, mix(PUNCH, CROSS, .5), CROSS, mix(CROSS, CRANE, .35), mix(CRANE, CROSS, .28), CRANE,
           mix(CRANE, CROUCH, .5), CROUCH, RISE, mix(RISE, FLY, .55), FLY, mix(FLY, FALL, .5), FALL, CROUCH | dict(sash=-60.), mix(CROUCH, GUARD, .6)]


def monk(path):
    """Monge Shaolin treinando kung fu na muralha, um PNG por pose (vira assets/scenes/life-monk.webp)."""
    robe, pants, sash, skin, wrap, shoe, dark = '#ff8412', '#ffd042', '#d3142c', '#f7bf90', '#fffaf0', '#4a2c4a', '#22131c'
    face = -1
    way = lambda a: (face * sin(radians(a)), -cos(radians(a)))
    step = lambda p, a, d: (p[0] + way(a)[0] * d, p[1] + way(a)[1] * d)
    def build(scene, q):
        c = Clay()
        up = 180 - q['lean']
        hip, neck = (0., 0.), step((0., 0.), up, 2.5)
        legs = []
        for k in (0, 1):
            knee = step(hip, q[f'leg{k}'][0], 2.15)
            legs.append((knee, step(knee, q[f'leg{k}'][1], 2.25)))
        dx, dz = q['hip'] * face, q['lift'] - min(min(p[1] for p in leg) for leg in legs) + .5
        P = lambda p, y=0.: (p[0] + dx, y, p[1] + dz)
        for k, y in ((1, .72), (0, -.72)):                            # calça larga, polaina e sapatilha
            knee, foot = legs[k]
            turn = q[f'leg{k}'][1]
            c.tube([P((0, .1), y * .7), P(step(hip, q[f'leg{k}'][0], 1.1), y), P(knee, y), P(step(knee, turn, .75), y)], [.92, .9, .76, .74], pants, .4, n=5)
            c.cone(P(step(knee, turn, .85), y), P(foot, y), .56, .46, wrap, .08)
            for h in (1.12, 1.46, 1.8):
                c.ball(P(step(knee, turn, h), y), (.6, .6, .1), '#e8c79a', .05, turn=np.array([[cos(radians(turn)), 0, face * sin(radians(turn))], [0, 1, 0], [-face * sin(radians(turn)), 0, cos(radians(turn))]]))
            toe = step(foot, turn + 80, .95)
            c.cone(P(foot, y), P(toe, y), .54, .42, shoe, .2)
        c.tube([P(step(hip, up, -.5)), P(step(hip, up, .5)), P(step(hip, up, 1.6)), P(step(hip, up, 2.1))], [1.18, 1.02, 1.2, 1.02], robe, .4, n=6)
        c.cone(P(step(hip, up, .32)), P(step(hip, up, .8)), 1.17, 1.13, sash, .06)
        knot = step(step(hip, up, .55), up + 90, .95)
        c.ball(P(knot, -.55), .42, sash, .15)
        for j, (lag, size) in enumerate(((0, 3.1), (-24, 2.5))):      # pontas da faixa ao vento
            a = -q['sash'] + lag
            m1, m2 = step(knot, a * .5, size * .5), step(step(knot, a * .5, size * .5), a, size * .6)
            c.tube([P(knot, -.6 - j * .1), P(m1, -.8 - j * .1), P(m2, -.7 - j * .1)], [.26, .34, .3], sash, .1, flat=.5, n=5)
        a0, a1 = step(neck, up, -.5), step(hip, up, .8)               # gola cruzada
        c.tube([P((a0[0] - face * .4, a0[1] + .3), -.75), P(step(hip, up, 1.7), -1.2), P((a1[0] + face * .5, a1[1]), -1.12)], [.17, .19, .17], '#c9182c', .05, n=5)
        c.cone(P(step(neck, up, -.4)), P(step(neck, up, .5)), .55, .5, skin, .2)
        o = step(neck, 180 - q['head'], 1.62)
        c.ball(P(o), (1.5, 1.42, 1.5), skin, .15)
        for k in range(13):                                           # colar de contas
            t = tau * k / 13
            c.ball(P((neck[0] + 1.02 * cos(t) + face * .1, neck[1] - .18 - .32 * max(0, -sin(t)) + .1), 1.02 * sin(t)), .24, '#8a3a18', .02)
        look = Vector((face * .74, -.68, 0)).normalized()             # rosto em três quartos
        side = Vector((-look.y, look.x, 0))
        def F(u, v, r=1.):
            w = (look * sqrt(max(0, 1 - u * u - v * v)) + side * u + Vector((0, 0, v))) * 1.47 * r
            return (o[0] + dx + w.x, w.y, o[1] + dz + w.z)
        c.ball(F(0, -.1, 1.05), .24, '#f0ab78', .12)
        for u in (-1, 1):
            c.ball(F(u * .36, .06, .97), (.24, .24, .34), dark, .02)
            c.ball(F(u * .36 - .05, .16, 1.11), .09, '#ffffff', .01)
            c.tube([F(u * .14, .3 - .05 * q['yell'], 1.02), F(u * .36, .42, 1.02), F(u * .58, .36, 1.02)], [.1, .13, .06], dark, .02, n=4)
            c.ball(F(u * .56, -.2, .95), .26, '#ff9a78', .1)
            c.ball(P((o[0] + side.x * u * 1.42, o[1] - .05), side.y * u * 1.42), .36, skin, .1)
            for v in (.68, .8):
                c.ball(F(u * .12, v, 1.0), .085, '#c98a5a', .02)
        if q['yell'] > .5:
            c.ball(F(0, -.42, .95), (.3, .3, .26), '#7a1220', .03)
        else:
            c.tube([F(-.18, -.38, 1.), F(0, -.45, 1.), F(.2, -.36, 1.)], [.05, .07, .05], '#8a3020', .01, n=4)
        for k, y in ((1, 1.12), (0, -1.12)):                          # manga larga e punho fechado
            a, b = q[f'arm{k}']
            sh = step(neck, up, -.62)
            el = step(sh, a, 1.6)
            hand = step(el, b, 1.95)
            c.tube([P(sh, y * .85), P(step(sh, a, .85), y), P(el, y), P(step(el, b, .85), y)], [.72, .62, .58, .66], robe, .3, n=5)
            c.cone(P(step(el, b, .86), y), P(step(el, b, 1.0), y), .68, .67, sash, .03)
            c.cone(P(el, y), P(hand, y), .4, .36, skin, .1)
            c.ball(P(hand, y), .6, skin, .1)
            c.cone(P(step(hand, b + 60, .34), y - .3), P(step(hand, b, .4), y - .36), .2, .18, '#f0ab78', .06)
        painted('monge', *c.mesh(.085), rough=.42, coat=.2)
    strip(path, build, KUNG_FU, {}, (264, 240), 15.4, (0, -60, 6.1), (0, 0, 6.1), ('#cfe2ff', '#ffd8a8', .62), [((-30, -50, 60), '#fff0cc', 2.5)], 16)
