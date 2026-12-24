from kit import *

U = lambda y: 1823 - y


def monument(path):
    """Moinho de vento de frente, com base de tijolo, varanda e chapéu; as pás são outra peça."""
    def build(m):
        cx, cy = 590, 400
        turn = lambda prof: [(r, U(y)) for r, y in prof]
        def octagon(name, prof):
            pts = [(cx + r * cos(tau * (i + .5) / 8), cy + r * sin(tau * (i + .5) / 8), U(y)) for r, y in prof for i in range(8)]
            m[name].add(pts, [(k * 8 + i, k * 8 + (i + 1) % 8, k * 8 + 8 + (i + 1) % 8, k * 8 + 8 + i) for k in range(len(prof) - 1) for i in range(8)])
        octagon('brick', [(64, 290), (58, 208)])
        octagon('thatch', [(55, 206), (46, 170), (37, 118)])
        octagon('white', [(60, 211), (60, 205)])
        octagon('white', [(39.5, 122), (39.5, 116)])
        for i in range(8):                                            # quinas claras
            a = tau * (i + .5) / 8
            m['white'].beam((cx + 56 * cos(a), cy + 56 * sin(a), U(206)), (cx + 38 * cos(a), cy + 38 * sin(a), U(118)), 1.7, 1.5, 6)
        m['wood'].lathe(turn([(58, 212), (84, 209), (84, 205), (58, 204)]), cx, cy, 48)
        for i in range(32):
            a = tau * i / 32
            m['white'].beam((cx + 82 * cos(a), cy + 82 * sin(a), U(205)), (cx + 82 * cos(a), cy + 82 * sin(a), U(191)), 1.2, 1.2, 6)
            if i % 4 == 0:
                m['wood'].beam((cx + 80 * cos(a), cy + 80 * sin(a), U(208)), (cx + 60 * cos(a), cy + 60 * sin(a), U(232)), 1.8, 1.8, 6)
        for y in (191, 197.5):
            m['white'].lathe(turn([(81, y + 1.6), (83.4, y + 1), (83.4, y - 1), (81, y - 1.6)]), cx, cy, 48)
        m['cap'].lathe(turn([(43, 118), (45, 114), (43, 104), (36, 90), (24, 78), (10, 71), (.5, 69)]), cx, cy, 48)
        m['gold'].lathe(turn([(44, 119), (47, 116), (47, 113), (44, 111)]), cx, cy, 48)
        m['gold'].lathe(turn([(1.6, 70), (3.4, 66), (1.2, 62), (.2, 54)]), cx, cy, 16)
        for y0, y1, w, r in ((140, 160, 6.5, 44), (228, 262, 11, 62)):   # janela e porta acesas
            m['white'].box(cx - w - 2.5, cx + w + 2.5, cy - r - 3, cy, U(y1 + 1), U(y0 - 2.5))
            m['lit'].box(cx - w, cx + w, cy - r - 4, cy, U(y1), U(y0))
            m['white'].box(cx - .9, cx + .9, cy - r - 5, cy, U(y1), U(y0))
        for s in (-1, 1):
            m['white'].box(cx + s * 34 - 8, cx + s * 34 + 8, cy - 57, cy, U(252), U(226))
            m['lit'].box(cx + s * 34 - 6, cx + s * 34 + 6, cy - 58, cy, U(250), U(228))
    flat(path, build, dict(brick=dict(color='#c4543c', rough=.8, mottle=.5, second='#a03c34', scale=.06), thatch=dict(color='#fff0d2', rough=.8, mottle=.35, second='#f2d2a4', scale=.05), white=dict(color='#fff3de', rough=.55), wood=dict(color='#a85a34', rough=.7),
                           cap=dict(color='#d8402e', rough=.45), gold=GOLD, lit=dict(color='#ffc45a', rough=.4, glow='#ffae3a', power=.9)),
         ('#c4c0ff', '#ffc09a', .55), [((-420, -420, 330), '#fff0cc', 2.5)], 32)


def sails(path):
    """As quatro pás, de frente: giram por código (assets/scenes/mill-sails.webp)."""
    reset()
    m = {n: Mesh() for n in ('red', 'white', 'cloth', 'gold')}
    for k in range(4):
        a = pi / 2 * k
        p = lambda x, z, y=0.: (x * cos(a) - z * sin(a), y, x * sin(a) + z * cos(a))
        m['red'].beam(p(0, 0), p(0, 97), 2.6, 1.7, 8)
        for x in (4.5, 22):
            m['white'].beam(p(x, 24), p(x, 95), 1.1, 1.1, 6)
        for i in range(10):
            z = 24 + 71 * i / 9
            m['white'].beam(p(-3 if i % 3 == 0 else 0, z), p(22, z), 1., 1., 6)
        rows = [p(4.5 + 17.5 * i / 6, 25 + 69 * j / 12, 2 + 2.4 * sin(pi * i / 6)) for j in range(13) for i in range(7)]
        m['cloth'].add(rows, [(j * 7 + i, j * 7 + i + 1, j * 7 + i + 8, j * 7 + i + 7) for j in range(12) for i in range(6)], True)
    m['gold'].ball((0, -3, 0), 7.5, 24)
    m['red'].ball((0, -9, 0), 3.6, 18)
    for name, look in dict(red=dict(color='#d8342c', rough=.45), white=dict(color='#fff6e4', rough=.5), cloth=dict(color='#ffe0b4', rough=.7), gold=GOLD).items():
        m[name].make(name, material(name, **look))
    ambient('#fff0e4', '#ffd8b4', .8)
    light('SUN', (0, -500, 200), (0, 0, 0), '#fff2d4', 1.5, .06)
    shoot(path, (440, 440), (0, -900, 0), (0, 0, 0), ortho=200, samples=32)


def frame(path):
    """Casas de canal em tijolo: empena em degraus e janelas acesas, uma cor só."""
    reset()
    f = Frame('brick', 'white', 'glass', 'dark', 'gold')
    f.box('brick', -40, 50, 262, 1330, -60, 0)
    for k, (x, y) in enumerate(((44, 226), (33, 190), (22, 154), (11, 118))):      # empena em degraus
        f.box('brick', -40, x, y, y + 37, -60, 0)
        f.box('white', -40, x + 4, y - 6, y + 1, -60, 7)
    f.box('white', -40, 55, 256, 266, -60, 8)
    f.lathe('gold', 2, 0, [(.2, 84), (5, 92), (5, 100), (2, 108), (7, 113)], 16)
    for y in (300, 500, 700, 900, 1100):
        a, b = 4, 36
        f.box('white', a - 5, b + 5, y - 6, y + 112, -4, 5)
        f.box('glass', a, b, y, y + 108, 4, 7)
        for x in ((a + b) / 2,):
            f.box('white', x - 1.4, x + 1.4, y, y + 108, 6, 9)
        for q in (36, 72):
            f.box('white', a, b, y + q - 1.2, y + q + 1.2, 6, 9)
        f.box('white', a - 8, b + 8, y - 14, y - 5, -4, 10)
        f.box('white', a - 8, b + 8, y + 112, y + 119, -4, 12)
        f.box('white', -40, 53, y + 150, y + 156, -60, 6)
    f.box('white', -40, 60, 1268, 1280, -60, 16)
    f.box('dark', -40, 64, 1280, 1342, -60, 22)
    f.shoot(path, dict(brick=dict(color='#c8583a', rough=.85, mottle=.5, second='#a8402f', scale=.05), white=dict(color='#ffeed6', rough=.6), glass=dict(color='#ffb85a', rough=.25, glow='#ffa63a', power=.8), dark=dict(color='#8a3428', rough=.6), gold=GOLD), sky=('#b4b0f0', '#ffa888', .55), sun=('#ffe6c0', 1.5))
