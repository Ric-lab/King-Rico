from kit import *


def christ(m, x, y, z, s, turn=0.):
    """Cristo Redentor em metros: túnica em pregas, manto, braços abertos e cabeça baixa. z é o pé da estátua."""
    put = Mesh()
    fold = lambda a, h: 1 + .05 * sin(a * 11 + h * .1) * max(0, 1 - h / 20) + .03 * sin(a * 5 + 1)
    prof = [(4.1, 0), (4.0, 2), (3.55, 7), (3.2, 12), (3.15, 16), (3.5, 19.5), (3.75, 22), (3.3, 23.8), (1.9, 25), (1.35, 25.8), (1.3, 27)]
    verts, n = [], 60
    for r, h in prof:
        for i in range(n):
            a = tau * i / n
            q = r * fold(a, h)
            verts.append((q * cos(a), q * sin(a) * .74, h))
    put.add(verts, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range((len(prof) - 1) * n, len(prof) * n))], True)
    for side in (-1, 1):                                              # braços: manga larga no ombro, que afina até a mão
        rings, k = [], 22
        for t, top, bottom, deep in ((0, 23.6, 15.5, 2.7), (.2, 23.5, 17.2, 2.3), (.45, 23.2, 18.7, 1.85), (.7, 23.0, 19.5, 1.5), (.93, 22.8, 19.9, 1.35), (.95, 22.5, 21.1, .8), (1.08, 22.35, 21.25, .75), (1.2, 22.2, 21.4, .6), (1.24, 22, 21.6, .3)):
            c, h = (top + bottom) / 2, (top - bottom) / 2
            rings.append([(side * (1.2 + 13 * t), deep * cos(tau * i / k), c + h * sin(tau * i / k)) for i in range(k)])
        faces = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(rings) - 1) for i in range(k)] + [tuple(range(k)), tuple(range((len(rings) - 1) * k, len(rings) * k))]
        put.add([p for r in rings for p in r], [f[::-1] for f in faces] if side > 0 else faces, True)
    blob(put, (0, -.7, 28.6), (1.35, 1.45, 1.95))                      # rosto, barba e cabelo
    blob(put, (0, -1.35, 27.4), (.8, .7, .9))
    blob(put, (0, .1, 28.9), (1.75, 1.6, 1.95))
    for side in (-1, 1):
        blob(put, (side * 1.25, .1, 27), (.72, 1.0, 1.7))
    for k in range(5):                                                # manto caído na frente
        a = Vector((-2.6 + k * .55, -2.75, 20.5 - k * .9))
        put.beam(a, a + Vector((1.9, .1, -11 - k)), .34, .2, 8)
    m.add([(x + (p[0] * cos(turn) - p[1] * sin(turn)) * s, y + (p[0] * sin(turn) + p[1] * cos(turn)) * s, z + p[2] * s) for p in put.v], put.f, True)


def land(path):
    """Cristo no alto do Corcovado; embaixo, a baía, o Pão de Açúcar com o bondinho, a praia e os prédios."""
    reset()
    rnd = random.Random(4)
    view = Land((0, -600, 60), 760, 236)
    f = view.focal
    hill, sea, rock, sand, foam, house, roof_, statue, base, cable, cabin, trunk, frond, far, leafy, boat = (Mesh() for _ in range(16))
    d0 = 560                                                          # Corcovado: pico na janela do alto
    peak = (view.x(588, d0), view.y(d0), view.z(150, d0))
    def corcovado(x, y):
        dx, dy = (x - peak[0]), (y - peak[1]) * .8
        r = sqrt(dx * dx + dy * dy)
        k = 118 * (1 - math.exp(-r / 58)) + .32 * r
        rough = min(1, r / 30)
        z = peak[2] - k + rough * (13 * noise.noise(Vector((x / 32, y / 32, 2))) + 6 * noise.noise(Vector((x / 13, y / 13, 7))))
        side = max(0, (x - view.x(700, d0))) * .55                    # ombro que segue para a direita
        return max(z + side, -12)
    n = 240
    x0, x1, y0, y1 = peak[0] - 300, peak[0] + 330, peak[1] - 330, peak[1] + 170
    hill.add([(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, corcovado(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n)) for j in range(n + 1) for i in range(n + 1)],
             [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], True)
    for _ in range(2600):                                             # mata do morro: copas pequenas e juntas
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, peak[1] + 40)
        z = corcovado(x, y)
        if z > 0 and sqrt((x - peak[0]) ** 2 + (y - peak[1]) ** 2) > 13:
            leafy.ball((x, y, z + 1), rnd.uniform(3.4, 7), 8, .8)
    px, py, pz = peak
    base.lathe([(13, -8), (12.4, 0), (12.8, .4), (12.8, 1.6), (12, 2)], px, py, 36, z=pz)
    base.box(px - 4.8, px + 4.8, py - 4.4, py + 4.4, pz, pz + 8.6, .86)
    base.box(px - 4.7, px + 4.7, py - 4.3, py + 4.3, pz + 8.2, pz + 9.4)
    christ(statue, px, py, pz + 9.2, 2.95, .1)
    sea.box(-6000, 6000, -560, 9000, -1, 0)
    def dome(cx, depth, top, w, h_, seed, lean=0.):                   # morro de granito: paredão liso, mata no pé
        x, y, h = view.x(cx, depth), view.y(depth), view.z(top, depth)
        wx, k, rings = w * depth / f, 56, 26
        pts = []
        for j in range(rings + 1):
            t = j / rings
            r = (1 - t ** h_) ** .5
            for i in range(k):
                a = tau * i / k
                q = r * (1 + .09 * noise.noise(Vector((cos(a) * 1.6, sin(a) * 1.6, t * 2.2 + seed))))
                pts.append((x + wx * (q * cos(a) + lean * t), y + wx * .8 * q * sin(a), h * t))
        faces = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(rings) for i in range(k)]
        rock.add(pts, faces, True)
        for _ in range(420):
            a, t = rnd.random() * tau, abs(rnd.gauss(0, .13))
            r = (1 - min(.99, t) ** h_) ** .5
            leafy.ball((x + wx * r * cos(a), y + wx * .8 * r * sin(a), h * t), wx * rnd.uniform(.05, .1), 8, .8)
        return Vector((x + wx * lean, y, h))
    sugar = dome(158, 900, 192, 47, 2.5, 1.7, -.08)
    urca = dome(74, 800, 250, 44, 2.2, 4.4)
    cable.beam(sugar + Vector((0, 0, 2)), urca + Vector((0, 0, 2)), .8, .8, 6)
    mid = sugar.lerp(urca, .52)
    cabin.box(mid.x - 9, mid.x + 9, mid.y - 6, mid.y + 6, mid.z - 9, mid.z - 1)
    cable.beam((mid.x, mid.y, mid.z), (mid.x, mid.y, mid.z + 3), 1, 1, 6)
    # praia em curva, do pé do morro até a frente
    bay = lambda t: (view.x(262 - 235 * sin(pi * t * .55) ** 1.2, 150 + 520 * (1 - t) ** 1.5), view.y(150 + 520 * (1 - t) ** 1.5))
    line = [bay(k / 60) for k in range(61)]
    for (ax, ay), (bx, by), in zip(line, line[1:]):
        w = .055 * (ay + 600) + 6
        for m, a, b, z in ((foam, -w * .16, 0, .4), (sand, 0, w, .9), (base, w, w * 1.25, 1.4), (hill, w * 1.25, w * 7, 1.2)):
            m.add([(ax + a, ay, z), (ax + b, ay, z), (bx + b, by, z), (bx + a, by, z)], [(0, 1, 2, 3) if by < ay else (3, 2, 1, 0)])
    for k in range(3, 58):                                            # prédios claros e coqueiros do calçadão
        (ax, ay) = line[k]
        depth = ay + 600
        w = .055 * depth + 6
        for row in range(3):
            u = depth * .034
            h = u * rnd.uniform(1.3, 3.)
            x = ax + w * (1.6 + row * .9) + rnd.uniform(0, u)
            (house if rnd.random() < .7 else roof_).box(x, x + u * 1.05, ay - u * .4, ay + u * .5, 0, h)
        if k % 4 == 0 and depth < 420:
            palm(trunk, frond, ax + w * 1.1, ay, 1, depth * .085, k, wide=1.05)
    for bx, by, s in ((70, 350, 1.), (118, 372, 1.25), (100, 330, .8), (170, 318, .7)):
        d = view.deep(by)
        x, y, u = view.x(bx, d), view.y(d), d / f * 10 * s
        boat.add([(x - u, y, u * .1), (x + u, y, u * .1), (x + u * .6, y, -.3), (x - u * .7, y, -.3)], [(0, 3, 2, 1)])
        foam.add([(x - u * .1, y, u * .2), (x + u * .8, y, u * .3), (x - u * .1, y, u * 2.6)], [(0, 1, 2)])
        cabin.add([(x - u * .2, y, u * .2), (x - u * .2, y, u * 2.3), (x - u * .85, y, u * .3)], [(0, 1, 2)])
    for k, (cx, w, h) in enumerate(((330, 150, 62), (470, 210, 90), (40, 170, 58), (790, 200, 80), (205, 90, 40))):
        d = 5200
        x, r = view.x(cx, d), w * d / f
        far.lathe([(r, 0), (r * .8, h * 4), (r * .42, h * 6.4), (r * .12, h * 7.2), (.1, h * 7.3)], x, view.y(d), 40, lambda a, z, _k=k: 1 + .14 * sin(a * 3 + _k), z=-10)
    for name, m, mat in (('mata', hill, dict(color='#3fa83c', rough=.95, mottle=.6, second='#23803f', scale=.03)), ('copas', leafy, dict(color='#4dbb3f', rough=.9, mottle=.8, second='#1c7d3f', scale=.05)),
                         ('mar', sea, dict(color='#129fd6', rough=.18, mottle=.5, second='#23c6d2', scale=.006)), ('rocha', rock, dict(color='#c79f86', rough=.85, mottle=.7, second='#8d7a86', scale=.018, bump=.25)),
                         ('areia', sand, dict(color='#ffe6b0', rough=.95)), ('espuma', foam, dict(color='#ffffff', rough=.6)), ('predio', house, dict(color='#fff6e8', rough=.7)), ('predio2', roof_, dict(color='#ffc27a', rough=.7)),
                         ('pedra-sabao', statue, dict(color='#fff4df', rough=.6, mottle=.25, second='#e8d6c0', scale=.2)), ('pedestal', base, dict(color='#d9c3a8', rough=.8)), ('cabo', cable, dict(color='#40425c', rough=.6)),
                         ('bondinho', cabin, dict(color='#ff3b30', rough=.35, glow='#ff2a20', power=.15)), ('tronco', trunk, dict(color='#a8764a', rough=.9)), ('palma', frond, dict(color='#46b838', rough=.7, mottle=.6, second='#1f8a3e', scale=.2)),
                         ('longe', far, dict(color='#7fb4e0', rough=1.)), ('casco', boat, dict(color='#fffaf0', rough=.5))):
        m.make(name, material(name, **mat))
    ambient('#9ccfff', '#ffe9cc', .6)
    light('SUN', (-300, -330, 250), (0, 0, 40), '#fff0cc', 3.2, .03)
    view.shoot(path, 32)


def hibiscus(f, name, x, y, r, z, turn=0.):
    for k in range(5):
        a = turn + tau * k / 5
        f.poly(name, [(x + r * q * cos(a + d), y + r * q * sin(a + d)) for q, d in ((.12, -.5), (.72, -.52), (1., -.3), (1.06, 0), (1., .3), (.72, .52), (.12, .5))], z, z + 4 + k)
    f.beam('yellow', (x, y, z + 6), (x + r * .5, y - r * .42, z + 26), r * .08, r * .13, 8)


def tile(f, kind, y, x0=1, size=50):
    """Azulejo da Escadaria Selarón: quadrado colorido com desenho em relevo baixo."""
    cx, cy, h = x0 + size / 2, y + size / 2, size / 2
    ground_, ink, dot = (('yellow', 'green', 'blue'), ('blue', 'white', 'yellow'), ('white', 'blue', 'red'), ('green', 'yellow', 'red'))[kind]
    f.box(ground_, x0 + 1.5, x0 + size - 1.5, y + 1.5, y + size - 1.5, -20, 4)
    disc = lambda name, x, y, r, z: f.poly(name, [(x + r * cos(tau * i / 24), y + r * sin(tau * i / 24)) for i in range(24)], 0, z)
    if kind == 0:
        f.poly(ink, [(cx, cy - h * .82), (cx + h * .82, cy), (cx, cy + h * .82), (cx - h * .82, cy)], 0, 6)
        disc(dot, cx, cy, h * .36, 8)
    elif kind in (1, 3):
        for k in range(8):
            a = tau * k / 8
            f.poly(ink, [(cx + h * q * cos(a + d), cy + h * q * sin(a + d)) for q, d in ((.1, -.3), (.55, -.3), (.8, 0), (.55, .3), (.1, .3))], 0, 6)
        disc(dot, cx, cy, h * .24, 8)
    else:
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            a0 = {(-1, -1): 0, (1, -1): pi / 2, (1, 1): pi, (-1, 1): 3 * pi / 2}[(sx, sy)]
            o = (cx + sx * h * .9, cy + sy * h * .9)
            f.poly(ink, [o] + [(o[0] + h * .72 * cos(a0 + pi / 2 * i / 10), o[1] + h * .72 * sin(a0 + pi / 2 * i / 10)) for i in range(11)], 0, 6)
        disc(dot, cx, cy, h * .3, 8)


def frame(path):
    """Colunas de azulejo da Escadaria Selarón, com folhas de bananeira e hibiscos nos cantos."""
    reset()
    f = Frame('red', 'yellow', 'green', 'blue', 'white', 'gold', 'leaf', 'leaf2', 'rib', 'pink')
    f.box('white', -60, 52, 150, 1262, -40, -4)
    y, k = 176, 0
    while y < 1240:
        if k % 2:
            for x0 in (1, 26.5):                                      # faixa vermelha de azulejos lisos
                f.box('red', x0 + 1, x0 + 24, y + 1.5, y + 26, -20, 4)
            f.box('red', -40, -1, y + 1.5, y + 26, -20, 4)
            y += 28
        else:
            tile(f, k // 2 % 4, y)
            f.box('red', -40, -1, y + 1.5, y + 48.5, -20, 4)
            y += 51
        k += 1
    f.box('gold', 51, 57, 150, 1262, -40, 9)
    f.box('red', -60, 66, 1258, 1342, -60, 14)
    f.box('gold', -60, 70, 1252, 1262, -60, 20)
    f.box('gold', -60, 70, 1322, 1330, -60, 20)
    for name, x, y, a, size, z, w in (('leaf2', -20, -26, .12, 330, 40, .15), ('leaf', -14, -8, .34, 250, 60, .2), ('leaf2', -10, 30, .02, 200, 70, .22), ('leaf', -18, 40, .72, 190, 82, .23), ('leaf2', -22, 96, .42, 128, 92, .27),
                                      ('leaf', -20, 100, 1.02, 170, 98, .24), ('leaf2', -24, 150, 1.25, 150, 86, .26), ('leaf', -20, 20, -.18, 170, 88, .23)):
        broad_leaf(f, name, x, y, a, size, z, w, right=.5)
    for name, x, y, r, z, t in (('pink', 42, 60, 27, 118, .3), ('red', 92, 30, 21, 120, 1.), ('yellow', 20, 118, 21, 126, .7), ('pink', 142, 12, 16, 112, .1)):
        hibiscus(f, name, x, y, r, z, t)
    f.shoot(path, dict(red=dict(color='#e3202e', rough=.3), yellow=dict(color='#ffcf1f', rough=.3), green=dict(color='#12a455', rough=.3), blue=dict(color='#1c5fe0', rough=.3), white=dict(color='#fffaf0', rough=.35), gold=GOLD,
                       leaf=dict(color='#3fc23a', rough=.45, mottle=.4, second='#1f9a45', scale=.02), leaf2=dict(color='#17914a', rough=.45, mottle=.4, second='#0c6f45', scale=.02), rib=dict(color='#a5e05a', rough=.5), pink=dict(color='#ff3f8e', rough=.45)),
            sky=('#cfe6ff', '#ffe0b8', .66), sun=('#fff2d2', 1.5))
