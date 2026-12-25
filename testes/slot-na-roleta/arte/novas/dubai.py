import json

U = lambda y: 1823 - y
AR = ('#4a55c8', '#ffb468', .5)                                          # o céu da noite em cima e o clarão da cidade embaixo
LUZ = [((-300, -470, 210), '#ffd9a2', 2.1), ((430, -120, 230), '#a48bff', 1.3)]
OURO = dict(color='#ffc23c', rough=.26, metal=.8, glow='#ff9a1a', power=.1)
LAMPADA = dict(color='#fff3c4', glow='#ffcf5a', power=1.25)


def ogiva(w, nasce, c=.55, n=14):
    """Arco pontudo: contorno do pé esquerdo ao pé direito, em volta de x = 0."""
    R, t = w * (1 + c), math.acos(c / (1 + c))
    lado = [(-w * -c - R * cos(t * i / n), nasce + R * sin(t * i / n)) for i in range(n + 1)]
    return [(-w, 0.)] + lado + [(-x, z) for x, z in lado[-2::-1]] + [(w, 0.)]


def cupula(m, cx, cy, z, r, pomo=True, nome='ouro'):
    """Cúpula pontuda em gomos, com tambor, colar de lâmpadas e pomo."""
    m['parede'].lathe([(r * .92, 0), (r * .92, r * .5)], cx, cy, 32, z=z)
    m['ouro'].lathe([(r * .94, r * .46), (r * 1.1, r * .52), (r * 1.1, r * .62), (r * .9, r * .66)], cx, cy, 32, z=z)
    perfil = [(.92, .62), (1.02, .82), (1.04, 1.02), (.95, 1.3), (.74, 1.6), (.46, 1.88), (.2, 2.1), (.07, 2.26), (.01, 2.32)]
    m[nome].lathe([(r * a, r * b) for a, b in perfil], cx, cy, 48, lambda a, h: 1 + .05 * abs(sin(6 * a)), z=z)
    if pomo:
        m['ouro'].beam((cx, cy, z + r * 2.25), (cx, cy, z + r * 3.1), r * .07, r * .03, 8)
        m['ouro'].ball((cx, cy, z + r * 2.5), r * .13, 12)


def palacio(path):
    """O hotel-palácio dourado, meio cassino: arco gigante no meio, torres de cúpula, alas de janelas acesas e lâmpadas em toda beirada. Grava o lugar das lâmpadas."""
    X, B = 172, U(468)                                                   # o meio e o chão, em pontos do quadro
    fio = []                                                             # lâmpadas: (x, z) do quadro, na ordem em que o clarão corre
    def cordao(m, pts, y, passo=9.2, r=1.9):
        """Lâmpadas espaçadas ao longo de uma linha."""
        falta, linha = 0., []
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            d = math.hypot(xb - xa, zb - za)
            while falta <= d:
                linha.append((xa + (xb - xa) * falta / d, za + (zb - za) * falta / d))
                falta += passo
            falta -= d
        for x, z in linha:
            m['lampada'].ball((X + x, y, B + z), r, 10)
            fio.append((round(X + x, 1), round(U(B + z), 1)))
    def build(m):
        def bloco(x0, x1, y0, y1, z0, z1, nome='parede'):
            m[nome].box(X + x0, X + x1, y0, y1, B + z0, B + z1)
        def cornija(x0, x1, y0, y1, z, luzes=True):
            bloco(x0 - 2.5, x1 + 2.5, y0 - 3, y1 + 3, z, z + 4, 'ouro')
            bloco(x0 - 4, x1 + 4, y0 - 4.5, y1 + 4.5, z + 4, z + 6.5, 'ouro')
            if luzes:
                cordao(m, [(x0 - 2, z + 1.6), (x1 + 2, z + 1.6)], y0 - 4.6)
        def janela(cx, z, w, h, y, c=.55):
            """Janela de arco pontudo, acesa, com moldura de ouro."""
            arco = [(x, min(q, 1e9)) for x, q in ogiva(w, h, c, 8)]
            m['janela'].prism([(X + cx + x, B + z + q) for x, q in arco][::-1], y - 1, y + 1)
            for (xa, za), (xb, zb) in zip(arco, arco[1:]):
                m['ouro'].beam((X + cx + xa, y - 1.2, B + z + za), (X + cx + xb, y - 1.2, B + z + zb), 1.1, 1.1, 6)
            m['ouro'].box(X + cx - w - 1.6, X + cx + w + 1.6, y - 2.6, y, B + z - 2, B + z)
        # corpo do meio com o arco gigante, vazado
        w, nasce, meia, alto, y, fundo = 35, 66, 58, 158, -26, 30
        arco = ogiva(w, nasce, .7, 18)
        for s in (-1, 1):
            m['parede'].box(X + min(s * w, s * meia), X + max(s * w, s * meia), y, fundo, B, B + alto)
        for (xa, za), (xb, zb) in zip(arco[1:-1], arco[2:-1]):
            m['parede'].add([(X + xa, y, B + za), (X + xb, y, B + zb), (X + xb, y, B + alto), (X + xa, y, B + alto)], [(0, 1, 2, 3)])
            m['dentro'].add([(X + xa, y, B + za), (X + xa, fundo, B + za), (X + xb, fundo, B + zb), (X + xb, y, B + zb)], [(0, 1, 2, 3)], True)
        m['parede'].box(X - w, X + w, y, fundo, B + alto - 1, B + alto)
        for k, (d, nome) in enumerate(((3.5, 'ouro'), (13, 'ouro'))):   # duas molduras de ouro, e entre elas as lâmpadas grandes
            moldura = [(x * (1 + d / w), z * (1 + d * .55 / nasce)) for x, z in arco]
            for (xa, za), (xb, zb) in zip(moldura, moldura[1:]):
                m[nome].beam((X + xa, y - 1, B + za), (X + xb, y - 1, B + zb), 1.9, 1.9, 8)
        cordao(m, [(x * (1 + 8.2 / w), z * (1 + 8.2 * .55 / nasce)) for x, z in arco], y - 2.4, 8.4, 2.5)
        m['brilho'].prism([(X + x * .98, B + z * .99) for x, z in arco][::-1], fundo - 3, fundo)      # o fundo do salão, claro
        for k, q, yk in (('salao', .8, 4), ('salao2', .6, 14)):          # arcos cada vez menores e mais claros lá dentro
            dentro = [(x * q, z * (q + .08)) for x, z in arco]
            for (xa, za), (xb, zb) in zip(arco, arco[1:]):
                (ia, ja), (ib, jb) = ((x * q, z * (q + .08)) for x, z in ((xa, za), (xb, zb)))
                m[k].add([(X + ia, yk, B + ja), (X + ib, yk, B + jb), (X + xb, yk, B + zb), (X + xa, yk, B + za)], [(0, 1, 2, 3)])
            for (xa, za), (xb, zb) in zip(dentro, dentro[1:]):
                m['ouro'].beam((X + xa, yk - 1, B + za), (X + xb, yk - 1, B + zb), 1.2, 1.2, 6)
        for r, z, n in ((11, 78, 9), (7.5, 72, 7), (3.5, 67, 4)):        # o lustre
            for i in range(n):
                m['lampada'].ball((X + r * cos(tau * i / n + .3), -4 + r * .5 * sin(tau * i / n + .3), B + z), 1.9, 8)
            m['ouro'].lathe([(r - .6, 0), (r + .6, .6), (r + .6, 1.6), (r - .6, 2)], X, -4, 24, z=B + z + 1.6)
        m['ouro'].beam((X, -4, B + 66), (X, -4, B + 118), .8, .8, 6)
        cornija(-meia, meia, y, fundo, alto)
        m['parede'].box(X - 40, X + 40, y + 6, fundo - 6, B + alto + 6, B + alto + 24)
        cornija(-40, 40, y + 6, fundo - 6, alto + 24)
        for i in range(-2, 3):
            janela(i * 14.5, alto + 9, 4, 6, y + 6)
        cupula(m, X, 2, B + alto + 30, 25)
        for s in (-1, 1):                                                # torres
            t0, t1, topo = sorted((s * 58, s * 88))[0], sorted((s * 58, s * 88))[1], 146
            bloco(t0, t1, -34, 24, 0, topo)
            for z in (30, 70, 108):
                janela(s * 73, z, 7, 15, -34)
            for x in (t0 + 2.5, t1 - 2.5):                               # filetes de neon nas quinas
                m['neon'].beam((X + x, -35, B + 4), (X + x, -35, B + topo - 2), 1.1, 1.1, 8)
            cornija(t0, t1, -34, 24, topo)
            cupula(m, X + s * 73, -5, B + topo + 6, 13.5, nome='turquesa')
            a0, a1 = sorted((s * 88, s * 146))                           # alas
            bloco(a0, a1, -20, 24, 0, 84)
            for x in (102, 117, 132):
                for z in (12, 48):
                    janela(s * x, z, 4.6, 13, -20)
            cornija(a0, a1, -20, 24, 84)
            b0, b1 = sorted((s * 142, s * 166))
            bloco(b0, b1, -28, 24, 0, 96)
            for z in (16, 54):
                janela(s * 154, z, 5.4, 15, -28)
            cornija(b0, b1, -28, 24, 96)
            cupula(m, X + s * 154, -2, B + 102, 11)
        for k in range(4):                                               # escadaria e tapete vermelho
            m['marmore'].box(X - 50 - 7 * k, X + 50 + 7 * k, y - 12 - 9 * k, y, B - 3 * k - 3, B - 3 * k)
            m['tapete'].box(X - 17, X + 17, y - 12.6 - 9 * k, y, B - 3 * k - 3, B - 3 * k + .5)
        m['tapete'].box(X - 17, X + 17, y - 60, fundo, B - 12, B - 11)
    flat(path, build, dict(parede=dict(color='#ffbe62', rough=.6, mottle=.3, second='#ef8f3c', scale=.05, glow='#ff8a1a', power=.1), dentro=dict(color='#ffcf7a', rough=.5, glow='#ff9a2a', power=.5), brilho=dict(color='#fff3c0', glow='#ffdc80', power=1.), salao=dict(color='#ffa53a', glow='#ff8a1a', power=.55), salao2=dict(color='#ffc860', glow='#ffb030', power=.75), ouro=OURO, turquesa=dict(color='#17b7b4', rough=.3, metal=.35, glow='#0fa0a8', power=.25),
                           janela=dict(color='#fff0b0', glow='#ffc24a', power=1.15), lampada=LAMPADA, neon=dict(color='#ff7ad8', glow='#ff3fc0', power=1.6), marmore=dict(color='#ffe9c8', rough=.4), tapete=dict(color='#e0143c', rough=.6, glow='#c00a2c', power=.25)), AR, LUZ)
    with open(str(path).replace('.png', '.json'), 'w') as f:
        json.dump(fio, f)


def khalifa(path, forca=.5):
    """O Burj Khalifa em pixels do quadro: três asas de tubos que recuam em espiral, um anel de luz a cada andar e a agulha."""
    X, B, H = 666, U(476), 468
    def build(m):
        def tubo(x, y, r, h, sides=28):
            m['vidro'].lathe([(r, 0), (r, h - 2), (r * .86, h), (.01, h + .4)], X + x, y, sides, z=B)
            for z in range(10, int(h) - 5, 11):
                m['luz'].lathe([(r + .12, z), (r + .42, z + .2), (r + .42, z + 3.2), (r + .12, z + 3.4)], X + x, y, sides, z=B)
            m['ouro'].lathe([(r + .2, h - 4.4), (r + 1.2, h - 3.8), (r + 1.2, h - 2), (r + .2, h - 1.4)], X + x, y, sides, z=B)
        for w in range(3):
            a = math.radians((-78, 42, 162)[w])
            for k in range(7):
                h = H * (.77 - .098 * k - .034 * ((w * 2 + k) % 3))
                r = 9.5 + 8.6 * k
                tubo(r * cos(a), r * sin(a), 8.4 - .1 * k, h)
        tubo(0, 0, 10.5, H * .805)
        for r, z0, z1 in ((7, .8, .845), (4.8, .84, .885), (3, .88, .925)):
            m['vidro'].lathe([(r, H * z0), (r, H * z1 - 1), (r * .8, H * z1)], X, 0, 24, z=B)
            m['luz'].lathe([(r + .2, H * z1 - 4), (r + .6, H * z1 - 3.4), (r + .6, H * z1 - 1.4), (r + .2, H * z1 - 1)], X, 0, 24, z=B)
        m['aco'].beam((X, 0, B + H * .92), (X, 0, B + H), 1.8, .5, 10)
        m['ponta'].ball((X, 0, B + H), 2.2, 14)
        for r, h in ((86, 8), (76, 14), (64, 20)):                       # embasamento
            m['base'].lathe([(r, 0), (r, h - 1), (r - 2, h), (.1, h)], X, 6, 64, z=B)
            m['luz'].lathe([(r + .2, h - 4), (r + .6, h - 3.6), (r + .6, h - 1.8), (r + .2, h - 1.4)], X, 6, 64, z=B)
    flat(path, build, dict(vidro=dict(color='#4f74d8', rough=.22, metal=.35, glow='#2a49c0', power=.18), luz=dict(color='#ffe6a8', glow='#ffd27a', power=forca), aco=dict(color='#c9d6ff', rough=.3, metal=.4), ouro=OURO, ponta=dict(color='#ff8a8a', glow='#ff3a3a', power=2.),
                           base=dict(color='#c99a78', rough=.5)), AR, LUZ)


def khalifa_on(path):
    """O mesmo prédio com todos os anéis acesos: é o que a onda de luz mostra."""
    khalifa(path, 2.4)


def vela(path):
    """O hotel em forma de vela, pequeno, do outro lado da água: mastro reto, pano branco curvo com faixas de luz e a trave em X."""
    X, B, H = 742, U(472), 196
    borda = lambda t: 62 * sin(pi * min(1, .5 + .5 * (1 - t))) ** .62 if t < 1 else 0      # a barriga da vela, do pé ao alto
    def build(m):
        n = 40
        curva = [(62 * (1 - (k / n) ** 2.6), H * k / n) for k in range(n + 1)]
        for (xa, za), (xb, zb) in zip(curva, curva[1:]):
            for s in range(10):                                          # pano: cresce para fora no meio
                u0, u1 = s / 10, (s + 1) / 10
                P = lambda x, z, u: (X + x * u, -20 * sin(pi * u) * (1 - (z / H) ** 3) - 2, B + z)
                m['pano'].add([P(xa, za, u0), P(xa, za, u1), P(xb, zb, u1), P(xb, zb, u0)], [(0, 1, 2, 3)], True)
        for z in range(12, H - 20, 13):
            x = 62 * (1 - (z / H) ** 2.6)
            pts = [(X + x * u, -20 * sin(pi * u) * (1 - (z / H) ** 3) - 3.2, B + z) for u in (i / 10 for i in range(11))]
            for a, b in zip(pts, pts[1:]):
                m['luz'].beam(a, b, 1.1, 1.1, 6)
        for a, b in zip(curva, curva[1:]):
            m['aco'].beam((X + a[0], -2, B + a[1]), (X + b[0], -2, B + b[1]), 1.6, 1.6, 8)
        m['aco'].beam((X - 1, 0, B), (X - 1, 0, B + H + 34), 3, 1, 12)
        m['disco'].lathe([(1, 0), (13, 2), (13, 4), (1, 5)], X + 10, 4, 32, z=B + H - 26)      # o heliponto redondo
        m['base'].box(X - 14, X + 74, -26, 20, B - 4, B + 9)
        for i in range(8):
            m['luz'].box(X - 9 + i * 10.4, X - 3 + i * 10.4, -27, -25, B + .5, B + 6)
    flat(path, build, dict(pano=dict(color='#ffffff', rough=.5, glow='#c9b8ff', power=.4), luz=LAMPADA, aco=dict(color='#cfe0ff', rough=.35), disco=dict(color='#ffd98a', glow='#ffb040', power=.5), base=dict(color='#d9a06c', rough=.6)), AR, LUZ)


def predios(path):
    """Os prédios da cidade lá atrás, com janelas acesas."""
    rnd = random.Random(12)
    def build(m):
        x = -20
        while x < 890:
            w = rnd.uniform(22, 44)
            h = rnd.uniform(60, 150) * (1. if 240 < x < 640 else .92)
            y = rnd.uniform(0, 40)
            m['torre' if rnd.random() < .6 else 'torre2'].box(x, x + w, y, y + 30, U(480), U(476) + h)
            topo = rnd.random()
            if topo < .3:
                m['torre'].box(x + w * .2, x + w * .8, y + 4, y + 26, U(476) + h, U(476) + h + 12, .3)
            elif topo < .6:
                m['torre2'].beam((x + w / 2, y + 12, U(476) + h), (x + w / 2, y + 12, U(476) + h + 22), 1.2, .6, 6)
                m['aviso'].ball((x + w / 2, y + 12, U(476) + h + 22), 1.7, 8)
            colunas = max(2, int(w / 7))
            for i in range(colunas):
                for z in range(8, int(h) - 6, 9):
                    if rnd.random() < .5:
                        u = x + (i + .5) * w / colunas
                        m[rnd.choice(('janela', 'janela', 'fria'))].box(u - 1.7, u + 1.7, y - .6, y, U(476) + z, U(476) + z + 4.4)
            x += w + rnd.uniform(-3, 5)
    flat(path, build, dict(torre=dict(color='#3a3f9c', rough=.6), torre2=dict(color='#5247ad', rough=.6), janela=dict(color='#ffe0a0', glow='#ffbe55', power=1.), fria=dict(color='#bfe6ff', glow='#8fd0ff', power=.8), aviso=dict(color='#ff6a6a', glow='#ff3030', power=1.6)), AR, LUZ)


def palmeiras(path):
    """Tamareiras da beira do lago, com luzinhas enroladas no tronco."""
    def build(m):
        for k, (x, y, h) in enumerate(((58, 474, 92), (296, 476, 78), (596, 480, 84), (742, 486, 70), (796, 492, 96))):
            palm(m['tronco'], m['folha'], x, 0, U(y), h, k + 2, lean=.06, fronds=15, wide=.82)
            for i in range(26):
                a, t = i * 1.25, i / 26
                r = h * (.056 - .024 * t)
                if sin(a) < .35:
                    m['lampada'].ball((x + r * cos(a), -abs(r * sin(a)) - 1, U(y) + h * .9 * t + 2), 1.5, 8)
    flat(path, build, dict(tronco=dict(color='#a8703c', rough=.8), folha=dict(color='#3fae5a', rough=.6, mottle=.6, second='#1c7a52', scale=.2), lampada=LAMPADA), AR, LUZ)


def frame(path):
    """Colunas de ouro com treliça árabe acesa por trás, arco de lóbulos nos cantos e um cordão de lâmpadas em toda a beira. Grava o lugar das lâmpadas."""
    reset()
    f = Frame('ouro', 'escuro', 'brilho', 'lampada', 'roxo', 'turquesa', 'rubi')
    f.box('roxo', -60, 60, 178, 1262, -60, -10)
    f.box('brilho', 4, 44, 206, 1250, -10, -8)                           # a luz atrás da treliça
    PASSO = 42
    for k in range(25):                                                  # treliça: estrela de oito pontas e cruz, em ouro
        cy, cx = 226 + k * PASSO, 24
        R = 18.5
        for t0 in (0, pi / 4):
            q = [(cx + R * cos(t0 + pi / 4 + pi / 2 * i), cy + R * sin(t0 + pi / 4 + pi / 2 * i)) for i in range(4)]
            for a, b in zip(q, q[1:] + q[:1]):
                f.beam('ouro', (*a, -4), (*b, -4), 1.7, 1.7, 6)
        f.poly('rubi' if k % 2 else 'turquesa', [(cx + 6.4 * cos(tau * i / 8 + pi / 8), cy + 6.4 * sin(tau * i / 8 + pi / 8)) for i in range(8)], -8, 0)
        for s in (-1, 1):
            f.beam('ouro', (cx, cy + s * R * 1.0, -4), (cx, cy + s * PASSO / 2, -4), 1.7, 1.7, 6)
            f.beam('ouro', (cx + s * R, cy, -4), (cx + s * 23, cy, -4), 1.7, 1.7, 6)
    for x0, x1, z in ((-40, 2, 6), (45, 62, 8)):
        f.box('ouro', x0, x1, 178, 1262, -20, z)
    f.box('escuro', 49.5, 57.5, 186, 1256, 7, 9)
    fio = [(53.5, y) for y in range(1246, 196, -19)]
    f.box('ouro', -60, 70, 1258, 1342, -60, 16)
    f.box('escuro', -60, 64, 1274, 1310, 10, 18)
    for x in range(4, 64, 12):
        f.poly('ouro', [(x + 5 * cos(tau * i / 4), 1292 + 9 * sin(tau * i / 4)) for i in range(4)], 10, 21)
    f.box('ouro', -60, 74, 1252, 1262, -60, 24)
    f.box('ouro', -60, 74, 1322, 1331, -60, 24)
    f.box('ouro', -60, 70, 170, 186, -40, 20)                            # capitel, de onde nasce o arco
    f.box('ouro', -60, 74, 164, 172, -44, 26)
    # arco de lóbulos: sobe do capitel até o alto do quadro
    lobos = [(66, 164), (72, 128), (84, 94), (102, 62), (127, 33), (158, 8), (190, -14)]
    beira = [lobos[0]]
    for (xa, ya), (xb, yb) in zip(lobos, lobos[1:]):                     # cada lóbulo é meia-lua cavada no ouro
        mx, my, r = (xa + xb) / 2, (ya + yb) / 2, math.hypot(xb - xa, yb - ya) / 2
        a0 = math.atan2(ya - my, xa - mx)
        beira += [(mx + r * cos(a0 + pi * i / 12), my + r * sin(a0 + pi * i / 12) * 1.) for i in range(1, 13)]
    f.poly('roxo', [(-60, 164), (-60, -40), (190, -40)] + beira[::-1], -30, 2)
    for (xa, ya), (xb, yb) in zip(beira, beira[1:]):
        f.beam('ouro', (xa, ya, 2), (xb, yb, 2), 4.2, 4.2, 8)
    for cx, cy, R in ((26, 122, 17), (30, 78, 17), (52, 40, 17), (24, 34, 12), (92, 18, 13)):      # estrelas de ouro no roxo
        for t0 in (0, pi / 4):
            q = [(cx + R * cos(t0 + pi / 4 + pi / 2 * i), cy + R * sin(t0 + pi / 4 + pi / 2 * i)) for i in range(4)]
            for a, b in zip(q, q[1:] + q[:1]):
                f.beam('ouro', (*a, 4), (*b, 4), 1.6, 1.6, 6)
        f.poly('turquesa', [(cx + R * .36 * cos(tau * i / 8 + pi / 8), cy + R * .36 * sin(tau * i / 8 + pi / 8)) for i in range(8)], 0, 6)
    andado = 0.
    for (xa, ya), (xb, yb) in zip(beira, beira[1:]):                     # as lâmpadas seguem pela beira do arco
        andado += math.hypot(xb - xa, yb - ya)
        if andado > 15.5 and yb > -6:
            fio.append((xb - 9 * .75, yb - 9 * .6))
            andado = 0.
    for x, y in fio:
        f.ball('lampada', x, y, 12, 4.1)
    f.shoot(path, dict(ouro=dict(color='#ffb92e', rough=.3, metal=.7, glow='#ff9a1a', power=.12), escuro=dict(color='#3a0f5c', rough=.5), roxo=dict(color='#3d1a86', rough=.5, mottle=.4, second='#2a0f66', scale=.03), brilho=dict(color='#8a1f9e', glow='#c01fb8', power=.55),
                       lampada=LAMPADA, turquesa=dict(color='#17c4bc', rough=.25, glow='#0fb0b0', power=.3), rubi=dict(color='#ff2f78', rough=.25, glow='#ff1f60', power=.3)), sky=('#8f8cff', '#ffb468', .6), sun=('#ffe2b0', 1.5))
    with open(str(path).replace('.png', '.json'), 'w') as g:
        json.dump([(round(x, 1), round(y, 1)) for x, y in fio], g)
