from kit import *

GORES, R, EAVE, TOP = 32, 26., 8.5, 17.                           # panos da lona, raio, beiral e cumeeira em metros
APEX = Vector((3.6, 23., 0))


def skin(t, a):
    """Lona entre a cumeeira (t = 0) e o beiral (t = 1): curva de tenda, com o pano cedendo entre as costelas."""
    r = R * t
    z = EAVE + (TOP - EAVE) * (1 - t) ** 1.55
    slack = abs(sin(a * GORES / 2)) ** .8
    return APEX + Vector((r * sin(a), r * cos(a), z - .75 * slack * t * (1.25 - t)))


def tent(path):
    """Por dentro da lona real: gomos vermelhos e creme, cordões de luz e cortina ao fundo."""
    reset()
    red, cream, gold, bulb, drape, fringe = (Mesh() for _ in range(6))
    fine, rows = 8, 26
    for g in range(GORES):
        m = red if g % 2 else cream
        pts = [skin(.035 + .965 * j / rows, tau * (g + i / fine) / GORES) for j in range(rows + 1) for i in range(fine + 1)]
        m.add(pts, [(j * (fine + 1) + i, j * (fine + 1) + i + 1, (j + 1) * (fine + 1) + i + 1, (j + 1) * (fine + 1) + i) for j in range(rows) for i in range(fine)], True)
        a0 = tau * g / GORES
        for j in range(rows):                                         # costela dourada
            gold.beam(skin(.035 + .965 * j / rows, a0) - Vector((0, 0, .05)), skin(.035 + .965 * (j + 1) / rows, a0) - Vector((0, 0, .05)), .075, .075, 6)
        if g % 2 == 0:                                                # cordão de lâmpadas a cada dois gomos
            for j in range(2, 23):
                t = .06 + .92 * j / 23
                bulb.ball(skin(t, a0) - Vector((0, 0, .32 + .25 * sin(pi * (j % 7) / 7))), .085 + .05 * t, 10)
        va = [tau * (g + i / 12) / GORES for i in range(13)]           # sanefa em meia-lua com franja
        edge = [skin(1, a) for a in va]
        low = [p - Vector((0, 0, .6 + 1.5 * sin(pi * i / 12) ** .7)) for i, p in enumerate(edge)]
        (cream if g % 2 else red).add([p * 1 for p in edge] + low, [(i, i + 1, 14 + i, 13 + i) for i in range(12)], True)
        for p, q in zip(low, low[1:]):
            gold.beam(p, q, .13, .13, 6)
    n = 560                                                            # cortina ao fundo, em pregas
    wall = [APEX + Vector(((R - .6 + .34 * sin(a * 120)) * sin(a), (R - .6 + .34 * sin(a * 120)) * cos(a), z)) for z in (EAVE + 1, -16) for a in (tau * i / n for i in range(n))]
    drape.add(wall, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], True)
    red.make('vermelho', material('vermelho', '#ee2f3e', .75, glow='#ff2436', power=.3))
    cream.make('creme', material('creme', '#fff0d2', .75, glow='#ffd9a0', power=.34))
    gold.make('ouro', material('ouro', **GOLD))
    bulb.make('luz', material('luz', '#fff3c4', .4, glow='#ffe08a', power=3.2))
    drape.make('cortina', material('cortina', '#8a34e0', .7, glow='#6a1fc0', power=.12))
    for m in bpy.data.materials:                                       # o brilho é só aparência: quem ilumina são as duas luzes
        m.cycles.emission_sampling = 'NONE'
    ambient('#ffd9a8', '#ffb48a', .42)
    light('POINT', APEX + Vector((0, -2, 12.5)), (0, 0, 0), '#ffe2a8', 2600, 2.5)
    light('POINT', (0, 6, 6), (0, 0, 0), '#ffc08a', 1500, 3)
    # horizonte em y = 760, o mesmo do piso
    shoot(path, (863, 1823), (0, -1, 2.2), (0, 30, 2.2), lens=36 * 980 / 1823, samples=32, rise=(760 - 911.5) / 1823)


def monument(path):
    """Coroa real pendurada na cumeeira, com pedras e coroa de luzes."""
    reset()
    gold, velvet, blue, ruby, bulb = (Mesh() for _ in range(5))
    n, pts = 240, 8
    def rim(a):
        return 2.1 + 2.5 * abs(cos(a * pts / 2)) ** 3.2
    for r0, r1, flip in ((3.2, 3.75, False), (3.05, 3.6, True)):
        verts = [((r0 + (r1 - r0) * h / 4.6) * cos(a), (r0 + (r1 - r0) * h / 4.6) * sin(a), h) for a in (tau * i / n for i in range(n)) for h in (0, 1.1, rim(a))]
        faces = [q for i in range(n) for k in range(2) for q in [(i * 3 + k, ((i + 1) % n) * 3 + k, ((i + 1) % n) * 3 + k + 1, i * 3 + k + 1)]]
        gold.add(verts, [f[::-1] for f in faces] if flip else faces, True)
    for i in range(n):                                                 # filete na borda recortada
        a, b = tau * i / n, tau * (i + 1) / n
        q = lambda t: ((3.12 + .55 * rim(t) / 4.6) * cos(t), (3.12 + .55 * rim(t) / 4.6) * sin(t), rim(t))
        gold.beam(q(a), q(b), .1, .1, 8)
    gold.lathe([(3.1, -.25), (3.5, -.2), (3.55, .05), (3.35, .2), (3.35, .95), (3.6, 1.1), (3.55, 1.35), (3.2, 1.4)], sides=96)
    velvet.lathe([(3., .2), (3.05, 1.8), (2.7, 2.9), (1.9, 3.7), (.9, 4.1), (.05, 4.2)], sides=96, shape=lambda a, h: 1 + .045 * sin(16 * a))
    velvet.lathe([(3.05, .02), (.05, .02)], sides=64)
    for k in range(pts):
        a = tau * k / pts
        gold.ball((3.72 * cos(a), 3.72 * sin(a), 4.95), .42, 24)
        gem = blue if k % 2 == 0 else ruby
        gem.ball((3.56 * cos(a), 3.56 * sin(a), 2.75), .36, 20, 1.35)
        c = tau * (k + .5) / pts
        ruby.ball((3.44 * cos(c), 3.44 * sin(c), .58), .25, 16)
        blue.ball((3.44 * cos(a), 3.44 * sin(a), .58), .3, 16)
        arc = [((3.6 - 3.5 * t ** 2.2) * cos(a), (3.6 - 3.5 * t ** 2.2) * sin(a), 4.7 + 2.2 * sin(pi / 2 * t)) for t in (j / 10 for j in range(11))]
        if k % 2 == 0:
            for p, q in zip(arc, arc[1:]):
                gold.beam(p, q, .2, .2, 8)
    gold.ball((0, 0, 7.4), .75, 28)
    gold.beam((0, 0, 7.9), (0, 0, 20), .09, .09, 8)
    for i in range(28):
        a = tau * i / 28
        bulb.ball((3.62 * cos(a), 3.62 * sin(a), -.42), .19, 12)
    gold.make('ouro', material('ouro', '#ffcb33', .22, .6, '#ffb81a', .1))
    velvet.make('veludo', material('veludo', '#8a2be0', .75, glow='#7a1fd0', power=.15))
    blue.make('safira', material('safira', '#1f7bff', .08, .1, '#1c62ff', .5))
    ruby.make('rubi', material('rubi', '#ff2a4a', .08, .1, '#ff1f3f', .45))
    bulb.make('luz', material('luz', '#fff3c4', .4, glow='#ffe39a', power=3.5))
    ambient('#fff2dc', '#ffd9b0', .8)
    light('SUN', (-60, -90, 90), (0, 0, 3), '#fff2d0', 2.6, .1)
    light('AREA', (30, -34, -6), (0, 0, 3), '#ff7fb0', 1600, 14)
    shoot(path, (800, 1000), (0, -46, -1.5), (0, 0, 5.4), lens=92, samples=48)


def frame(path):
    """Mastros listrados com lâmpadas e cortina de veludo roxo com franja dourada."""
    reset()
    f = Frame('red', 'cream', 'gold', 'bulb', 'velvet', 'shade')
    x0, r, sides = 22, 25, 96
    for s in (0, 1):                                                    # listra em espiral, espelhada
        cx, turn = (x0, 1) if s == 0 else (863 - x0, -1)
        rows = 120
        ring = lambda j: [(cx + r * cos(tau * i / sides + turn * j * .15), r * sin(tau * i / sides + turn * j * .15), 1823 - (150 + 1110 * j / rows)) for i in range(sides)]
        for name, keep in (('red', 0), ('cream', 1)):
            v = [p for j in range(rows + 1) for p in ring(j)]
            f.m[name].add(v, [(j * sides + i, j * sides + (i + 1) % sides, (j + 1) * sides + (i + 1) % sides, (j + 1) * sides + i) for j in range(rows) for i in range(sides) if (i // 16) % 2 == keep], True)
    for y in (420, 700, 980):
        f.lathe('gold', x0, 0, [(25, y - 24), (30, y - 20), (30, y - 13), (27, y - 10), (27, y + 10), (30, y + 13), (30, y + 20), (25, y + 24)], 64)
        for k in range(16):
            a = tau * k / 16
            f.lathe('bulb', x0 + 28 * cos(a), 28 * abs(sin(a)), [(.2, y - 6), (4, y - 4), (5.6, y), (4, y + 4), (.2, y + 6)], 14)
    f.lathe('gold', x0, 0, [(25, 1226), (33, 1232), (33, 1242), (28, 1250), (40, 1268), (42, 1280), (36, 1288)], 64)
    f.box('velvet', -60, 74, 1286, 1344, -60, 48)
    f.box('gold', -60, 78, 1282, 1292, -60, 52)
    f.box('gold', -60, 78, 1332, 1344, -60, 52)
    star = [(26 + (17 if k % 2 == 0 else 7) * sin(tau * k / 10), 1313 - (17 if k % 2 == 0 else 7) * cos(tau * k / 10)) for k in range(10)]
    f.poly('gold', star, 46, 54)
    # cortina: pregas que descem do alto e se juntam no laço dourado
    n, rows = 90, 40
    for s in (0, 1):
        v = []
        for j in range(rows + 1):
            t = j / rows
            y = -20 + 330 * t
            wide = 46 + 74 * (1 - smooth_step(0, 1, t)) ** 1.15
            for i in range(n + 1):
                q = i / n
                x = -44 + (wide + 44) * q
                z = 62 + (11 - 5 * t) * sin(q * 9 * tau / 2 + .8 * t) + 10 * q
                v.append((x if s == 0 else 863 - x, -z, 1823 - y - 16 * q * (1 - t)))
        f.m['velvet'].add(v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(rows) for i in range(n)], True)
        hem = [v[j * (n + 1) + n] for j in range(rows + 1)]
        for p, q in zip(hem, hem[1:]):
            f.m['gold'].beam(Vector(p) + Vector((0, -3, 0)), Vector(q) + Vector((0, -3, 0)), 3.6, 3.6, 8)
        tail = []
        for j in range(17):                                             # cauda abaixo do laço
            t = j / 16
            for i in range(n + 1):
                q = i / n
                x = -44 + (90 + 24 * t) * q
                tail.append((x if s == 0 else 863 - x, -(60 + 10 * sin(q * 9 * tau / 2) + 8 * q), 1823 - (318 + 74 * t - 20 * q * t)))
        f.m['velvet'].add(tail, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(16) for i in range(n)], True)
        for i in range(0, n, 2):
            a, b = tail[16 * (n + 1) + i], tail[16 * (n + 1) + i + 2]
            f.m['gold'].beam(a, b, 3, 3, 6)
            f.m['gold'].beam(a, (a[0], a[1], a[2] - 13), 1.7, 1.1, 5)
    f.box('gold', -50, 52, 304, 322, 40, 92)
    f.lathe('bulb', 30, 94, [(.2, 304), (7, 307), (9.5, 313), (7, 319), (.2, 322)], 24)
    f.shoot(path, dict(red=dict(color='#ee2438', rough=.35), cream=dict(color='#fff2d8', rough=.35), gold=GOLD, bulb=dict(color='#fff3c4', rough=.4, glow='#ffe08a', power=2.4),
                       velvet=dict(color='#7a2be6', rough=.6, glow='#5a12c0', power=.12)),
            sky=('#d8c0ff', '#ffc08a', .55), sun=('#fff0d0', 1.6))


def smooth_step(a, b, v):
    t = min(1, max(0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)
