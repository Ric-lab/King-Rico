from kit import *


def monument(path):
    """Estátua da Liberdade com pedestal, em metros."""
    reset()
    stone, copper, dark, flame, gold = (Mesh() for _ in range(5))
    for w, a, b, t in ((19, -6, 0, 1), (15, 0, 5, .97), (10.5, 5, 9, .96), (9, 9, 29, .86), (10.4, 29, 31.5, 1), (11.2, 31.5, 33, 1), (8.4, 33, 38, .92), (8.6, 38, 40, 1)):
        stone.box(-w, w, -w, w, a, b, t)
    for s in range(4):                                             # colunas e vão escuro em cada face
        for k in (-3, -1, 1, 3):
            p = (k * 1.9, -8.6)
            for _ in range(s):
                p = (-p[1], p[0])
            stone.beam((p[0], p[1], 13), (p[0] * .95, p[1] * .95, 25), .8, .7, 10)
    dark.box(-7, 7, -8.45, 8.45, 13.5, 24.5, .95)
    dark.box(-8.45, 8.45, -7, 7, 13.5, 24.5, .95)
    z0 = 40
    folds = lambda a, h: (1 + (.13 * sin(9 * a + .16 * h) + .07 * sin(16 * a - .3 * h + 1)) * min(1, max(0, (27 - h) / 9))) * (1 - .12 * abs(sin(a)))
    copper.lathe([(7.4, 0), (7, 1.5), (6.5, 6), (6, 12), (5.7, 17), (5.6, 21), (5.5, 24), (5.1, 26.5), (4, 28.6), (2.4, 30), (1.6, 31), (1.5, 33)], sides=120, shape=folds, z=z0)
    cape = [(6.7, 0), (6.8, 5), (6.5, 10), (6, 14.5), (5.2, 17.2), (3.4, 18.8)]                       # manto em diagonal
    n = 100
    copper.add([(r * (1 + .1 * sin(11 * tau * i / n + h * .3)) * cos(tau * i / n), r * .92 * (1 + .1 * sin(11 * tau * i / n + h * .3)) * sin(tau * i / n), z0 + 10.5 + h * .98 + 4.2 * (1 - h / 19) * cos(tau * i / n + 2.4))
                for r, h in cape for i in range(n)], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(5) for i in range(n)], True)
    copper.ball((0, -.3, z0 + 35.2), 2.35, 28, 1.22)
    copper.ball((0, .9, z0 + 35.5), 2.7, 24, 1.05)
    copper.beam((0, -2.5, z0 + 35.4), (0, -2.95, z0 + 34.7), .35, .5, 8)
    copper.lathe([(2.7, 36.3), (3, 36.6), (3.1, 37.9), (2.7, 38.2), (1.4, 38.9)], y=.1, sides=32, z=z0)
    for k in range(7):
        t = (k - 3) * .43
        copper.beam((2.6 * sin(t), .1, z0 + 37.4 + 1.2 * cos(t)), (7.4 * sin(t), .3, z0 + 37.4 + 6.4 * cos(t)), .42, .08, 6)
    copper.beam((-3.6, 0, z0 + 27.6), (-6.4, -.6, z0 + 35.5), 2.5, 1.9, 14)                           # braço da tocha
    copper.beam((-6.2, -.6, z0 + 34.5), (-7.4, -1, z0 + 44), 1.5, 1., 12)
    copper.ball((-7.4, -1, z0 + 44.6), 1.35, 16)
    copper.beam((-7.4, -1, z0 + 43), (-7.4, -1, z0 + 48), .55, .8, 10)
    gold.lathe([(.8, 47), (2.4, 48.4), (2.7, 48.8), (2.7, 49.7), (1.5, 50.1)], -7.4, -1, 24, z=z0)
    flame.lathe([(1.4, 50), (2, 51.4), (1.8, 53), (1, 55), (.05, 57.4)], -7.4, -1, 20, lambda a, h: 1 + .14 * sin(5 * a + h), z=z0)
    copper.beam((4.2, -.6, z0 + 26.5), (5.4, -2.2, z0 + 20.5), 2., 1.7, 14)                           # braço da tábua
    copper.beam((5.4, -2.2, z0 + 20.5), (4, -5.4, z0 + 21.5), 1.5, .9, 12)
    c, t = Vector((4.7, -5.2, z0 + 24)), .22
    ux, uz, uy = Vector((cos(t), 0, sin(t))), Vector((-sin(t), .28, cos(t))).normalized(), Vector((0, 1, -.28)).normalized()
    copper.add([c + ux * a * 2.3 + uz * b * 3.8 + uy * d * .55 for d in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
               [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    stone.make('pedra', material('pedra', '#d9a878', .75, mottle=.4, second='#a8705c', scale=.25))
    dark.make('vao', material('vao', '#6a3c4c', .9))
    copper.make('cobre', material('cobre', '#4fc4a2', .5, .1, mottle=.55, second='#2a8f8c', scale=.35))
    gold.make('ouro', material('ouro', '#ffbf3a', .25, .8, '#ffa51f', .3))
    flame.make('chama', material('chama', '#ffd34d', .4, glow='#ffb424', power=2.4))
    ambient('#7a6df0', '#ff8f6a', .5)
    light('SUN', (-200, -230, 150), (0, 0, 40), '#ffd6a0', 3.2, .05)
    light('SUN', (240, 60, 110), (0, 0, 40), '#ff6fb0', 2.2, .05)
    light('POINT', (-9, -7, z0 + 53), (0, 0, 0), '#ffb84a', 1600, 1)
    shoot(path, (560, 1000), (-40, -420, 26), (0, 0, 45.5), lens=122, samples=40)


def skyline(path):
    """Arranha-céus ao entardecer, com janelas acesas."""
    rnd = random.Random(21)
    def tower(m, x, w, top, depth, kind='wall', steps=()):
        y = 1823 - top
        widths = [(w, 1300, y)] + list(steps)
        for ww, a, b in widths:
            m[kind].box(x - ww / 2, x + ww / 2, depth, depth + ww * .7, a, b)
            cols, rows = max(2, int(ww / 5.2)), int((b - a - 5) / 7.5)
            for i in range(cols):
                for j in range(rows):
                    if rnd.random() < .6:
                        cx, cz = x - ww / 2 + (i + .5) * ww / cols, a + 4 + j * 7.5
                        m['lit' if rnd.random() < .75 else 'cool'].box(cx - 1.2, cx + 1.2, depth - .5, depth, cz, cz + 4)
    def build(m):
        x = -20
        while x < 890:
            w = rnd.uniform(26, 50)
            tower(m, x, w, rnd.uniform(250, 330), 200, 'far')
            x += w * .82
        x = -10
        while x < 890:
            w = rnd.uniform(24, 46)
            if not 560 < x < 700:
                tower(m, x, w, rnd.uniform(290, 385), 90)
            x += w * 1.12
        g = lambda y: 1823 - y
        tower(m, 138, 50, 270, 40, 'deco', [(36, g(270), g(226)), (24, g(226), g(202))])               # Empire State
        m['deco'].box(133, 143, 42, 52, g(202), g(190), .8)
        m['gold'].beam((138, 47, g(190)), (138, 47, g(150)), 2.2, .3, 8)
        tower(m, 452, 44, 208, 40, 'deco', [(32, g(208), g(176))])                                      # Chrysler
        for k in range(6):
            m['gold'].lathe([(15 - k * 2.2, g(176) + k * 5), (13.4 - k * 2.2, g(176) + k * 5 + 5)], 452, 56, 20)
        m['gold'].beam((452, 56, g(148)), (452, 56, g(96)), 3, .2, 8)
        m['glass'].box(738, 786, 40, 80, 1300, g(150), .62)                                             # One World Trade
        m['gold'].beam((762, 60, g(150)), (762, 60, g(104)), 1.8, .3, 8)
    flat(path, build, dict(
        far=dict(color='#8a5cc8', rough=.8), wall=dict(color='#4a3a92', rough=.7), deco=dict(color='#c98a7a', rough=.6, mottle=.4, second='#8a5a8a', scale=.03),
        gold=GOLD, glass=dict(color='#6fa8f0', rough=.1, metal=.5), lit=dict(color='#ffd98a', glow='#ffc04a', power=1.3), cool=dict(color='#ffeccc', glow='#ffd9a0', power=.8)),
        ('#6a5ce0', '#ff8f7a', .55), [((-300, -400, 260), '#ffb48a', 1.7), ((400, -200, 160), '#ff6fb0', .9)])


def frame(path, on=True):
    """Arranha-céus art déco dos dois lados, coroados de ouro; on acende todas as janelas."""
    reset()
    f = Frame('stone', 'rib', 'gold', 'lit', 'dim', 'base')
    f.box('stone', -40, 52, 250, 1330, -60, 0)
    for k, (w, top) in enumerate(((44, 206), (34, 168), (22, 134))):
        f.box('stone', -40, w, top, 256, -60, -6 - k * 6)
        f.box('gold', -40, w + 2, top, top + 5, -60, -4 - k * 6)
    f.box('gold', -40, 8, 96, 136, -40, -24, .3)
    for x in (1, 26, 51):
        f.box('rib', x - 3.2, x + 3.2, 244, 1262, -4, 9)
        f.poly('gold', [(x - 5, 262), (x, 236), (x + 5, 262), (x, 276)], 6, 13)
    for x in (13.5, 38.5):
        for r in range(26):
            y = 280 + r * 38
            f.box('lit' if on else 'dim', x - 6.5, x + 6.5, y, y + 25, 0, 2)
            f.box('rib', x - 9, x + 9, y + 27, y + 36, 0, 4)
            f.poly('gold', [(x, y + 28), (x + 3.4, y + 31.5), (x, y + 35), (x - 3.4, y + 31.5)], 3, 6)
    for y in (520, 824, 1128):
        f.box('gold', -40, 57, y - 4, y + 1, -10, 13)
    f.box('base', -40, 66, 1262, 1340, -60, 20)
    f.box('gold', -40, 69, 1258, 1268, -60, 23)
    for k in range(7):                                             # leque déco no pé
        a = pi / 2 + (k - 3) * .33
        f.beam('gold', (28, 1326, 22), (28 + 46 * cos(a) * .8, 1326 - 46 * sin(a), 22), 1.3)
    f.shoot(path, dict(stone=dict(color='#c98f86', rough=.7, mottle=.5, second='#9a6a92', scale=.02), rib=dict(color='#eebfa0', rough=.6), gold=GOLD,
                       lit=dict(color='#ffcf70', rough=.3, glow='#ff9e30', power=.7), dim=dict(color='#5a3f96', rough=.2, glow='#6a45b0', power=.18), base=dict(color='#5a3f86', rough=.4)),
            sky=('#8f86f0', '#ff8f88', .5), sun=('#ffd0a8', 1.5))


def frame_off(path):
    frame(path, False)
