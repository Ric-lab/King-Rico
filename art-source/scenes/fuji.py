from kit import *

U = lambda y: 1823 - y


def monument(path, on=True):
    """Monte Fuji com neve e o pagode vermelho de cinco andares; on acende as janelas."""
    def build(m):
        cx, cy, foot, tall, wide, n, k = 505, 700, U(330), 262, 560, 220, 70
        def height(t, a):
            e = max(0, 1 - t) ** 1.75
            ridge = wave(a, 4, 5, 5) * 10 * sin(pi * min(1, t * 1.15)) ** .8 + abs(wave(a, 9, 4, 11)) * 9 * (t * (1 - t) * 4)
            return min(tall * e + ridge, tall * .905 + wave(a, 2, 3, 2) * 4)
        pts = [(cx + wide * t * cos(tau * i / n), cy + wide * t * .8 * sin(tau * i / n), foot + height(t, tau * i / n)) for t in ((j / k) ** 1.25 for j in range(k + 1)) for i in range(n)]
        snow, rock = [], []
        for j in range(k):
            for i in range(n):
                z = height((j / k) ** 1.25, tau * i / n) / tall
                (snow if z > .5 + .13 * wave(tau * i / n, 6, 5, 7) else rock).append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
        m['snow'].add(pts, snow, True)
        m['rock'].add(pts, rock, True)
        x, y = 678, 60                                              # pagode
        sizes = [(38, 250, 27), (35, 214, 25), (32, 180, 23), (29, 147, 21), (26, 116, 19)]
        m['base'].box(x - 34, x + 34, y - 34, y + 34, U(300), U(284))
        for i, (w, eave, body) in enumerate(sizes):
            m['red'].box(x - body, x + body, y - body, y + body, U(eave + 34), U(eave - 4))
            for q in (-.62, 0, .62):
                m['cream'].box(x + q * body - 5, x + q * body + 5, y - body - .8, y - body, U(eave + 26), U(eave + 8))
            m['gold'].box(x - body - 3.5, x + body + 3.5, y - body - 3.5, y + body + 3.5, U(eave + 30), U(eave + 28))
            roof(m['tile'], x, y, U(eave), w + 9, body * .72 if i < 4 else 2, 17 if i < 4 else 24, 9)
            m['red'].box(x - w - 3, x + w + 3, y - w - 3, y + w + 3, U(eave + 3.5), U(eave + .5))
        m['gold'].beam((x, y, U(94)), (x, y, U(44)), 1.7, .8, 8)
        for q in range(7):
            m['gold'].lathe([(1, 0), (5.6 - q * .5, 1), (1, 2.4)], x, y, 14, z=U(86 - q * 5))
        m['gold'].ball((x, y, U(43)), 2.8, 12)
    flat(path, build, dict(
        snow=dict(color='#fff4fa', rough=.7), rock=dict(color='#5f86d8', rough=.85, mottle=.5, second='#8f7fd0', scale=.02), base=dict(color='#cdb9c8', rough=.8),
        red=dict(color='#e23a24', rough=.45), cream=dict(color='#5a2c08', rough=.6, glow='#ffc24e', power=1.15) if on else dict(color='#5b2440', rough=.35), tile=dict(color='#2f5f7c', rough=.45), gold=GOLD),
        ('#a9b8ff', '#ffb0c0', .62), [((-420, -330, 420), '#ffe2c4', 2.5), ((420, -120, 160), '#ff9ac0', .8)], 32)


def lantern(f, x, y, s=1.):
    """Lanterna de papel com franja."""
    z = 44
    f.beam('dark', (x, y - 60 * s, z), (x, y, z), 1.1)
    f.lathe('dark', x, z, [(9 * s, y), (10 * s, y + 3), (10 * s, y + 7 * s)], 24)
    f.lathe('paper', x, z, [(q * s, y + (6 + 48 * k / 16) * s) for k, q in ((k, 21.5 * sin(pi * (.17 + .66 * k / 16)) + (.7 if k % 2 else 0)) for k in range(17))], 32)
    f.lathe('dark', x, z, [(10 * s, y + 53 * s), (10 * s, y + 57 * s), (7 * s, y + 59 * s)], 24)
    f.beam('gold', (x, y + 59 * s, z), (x, y + 86 * s, z), 2.4 * s, 3.6 * s, 10)


def frame(path, on=True):
    """Colunas de torii em vermelhão, cerejeiras e lanternas; on acende as lanternas."""
    reset()
    f = Frame('red', 'dark', 'gold', 'paper', 'stone', 'core', 'pink', 'pale', 'rose', 'bark')
    f.lathe('red', 24, 0, [(27, 150), (28, 700), (30, 1206)], 48)
    f.lathe('dark', 24, 0, [(31, 1206), (33, 1210), (34, 1282)], 48)
    for y in (330, 640, 950):
        f.lathe('gold', 24, 0, [(28, y), (31, y + 3), (31, y + 15), (28, y + 18)], 48)
        f.lathe('dark', 24, 0, [(28.6, y - 10), (30, y - 8), (30, y)], 48)
        f.lathe('dark', 24, 0, [(30, y + 18), (30, y + 26), (28.6, y + 28)], 48)
    f.lathe('gold', 24, 0, [(31, 1196), (34, 1199), (34, 1209), (31, 1212)], 48)
    f.box('stone', -40, 66, 1282, 1300, -60, 40, 1)
    f.box('stone', -40, 76, 1300, 1342, -60, 50, 1)
    f.box('red', -40, 128, 196, 218, -26, 26)                        # travessa do torii
    f.box('dark', -40, 134, 190, 197, -28, 28)
    f.box('gold', 126, 135, 192, 220, -29, 29)
    for a, b, r in (((-20, 60, 70), (60, 48, 70), 7), ((-10, 70, 74), (34, 116, 76), 4)):
        f.beam('bark', a, b, r, r * .6, 8)
    f.foliage(CORNER, [('pink', 6), ('pale', 5), ('rose', 2)], 'core', leaf=7.4, each=150, petal=True)
    lantern(f, 92, 262, 1.)
    for x in (92, 771) if on else ():
        light('POINT', (x, -110, 1823 - 300), (x, 0, 0), '#ff9a5c', 16000, 12)
    f.shoot(path, dict(red=dict(color='#e8361c', rough=.32), dark=dict(color='#2a1b34', rough=.35), gold=GOLD, paper=dict(color='#ff7a34', rough=.5, glow='#ff8426', power=.95) if on else dict(color='#d8502e', rough=.6),
                       stone=dict(color='#c7b6c9', rough=.85, mottle=.5, second='#98869f', scale=.03), core=dict(color='#d95f95', rough=.9), pink=dict(color='#ff9cc4', rough=.6),
                       pale=dict(color='#ffe0ec', rough=.6), rose=dict(color='#f4659c', rough=.6), bark=dict(color='#5c3340', rough=.8)),
            sky=('#b6b4ff', '#ffb8b0', .55), sun=('#ffe6c8', 1.55))


def monument_off(path):
    monument(path, False)


def frame_off(path):
    frame(path, False)
