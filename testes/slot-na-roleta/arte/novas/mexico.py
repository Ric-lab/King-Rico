import math

U = lambda y: 1823 - y
AR = ('#a6e6ee', '#ffc9a0', .6)                                          # o turquesa do céu em cima e o quente da praça embaixo
SOL = [((400, -430, 300), '#fff0cc', 2.55), ((-420, -280, 150), '#ff9cc2', .55)]      # sol do fim da tarde, da direita: é dele que nasce a serpente de luz na escadaria


def cena(path, build, looks, sol=SOL, samples=24):
    """Peça em pixels do quadro, com a câmera na altura dos olhos: tudo de frente, nada visto de cima."""
    reset()
    m = {n: Mesh() for n in looks}
    build(m)
    for n, look in looks.items():
        m[n].v and m[n].make(n, material(n, **look))
    ambient(*AR)
    for at, color, power in sol:
        light('SUN', at, (0, 0, 0), color, power, .04)
    shoot(path, (863, 1823), (431.5, -2900, 911.5), (431.5, 0, 911.5), ortho=863, samples=samples)


# El Castillo, a pirâmide de Kukulkán: nove andares de cantos redondos, uma escadaria no meio de cada lado e o templo quadrado no alto. Medidas em metros (55,3 de base,
# 24 até a plataforma e 6 de templo), com a altura um pouco puxada para ela não ficar baixa ao lado do King.
MEIO, CHAO, METRO, SOBE = 664, 450, 6.7, 1.2                            # o meio e o pé no quadro, pontos por metro e quanto a altura cresce
ANDAR, RECUO = 24 / 9, 1.99
DEGRAUS, CORRIMAO = (4.4, 30), (4.4, 6.5)                                # meia largura e quantos; onde o corrimão começa e acaba


def quadra(a, r, n=6):
    """Contorno de um quadrado de meia largura a com os cantos redondos de raio r."""
    return [(sx * (a - r) + r * cos(-pi / 2 + pi / 2 * (k + i / n)), sy * (a - r) + r * sin(-pi / 2 + pi / 2 * (k + i / n)))
            for k, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))) for i in range(n + 1)]


def piramide(path):
    P = lambda x, y, z: (MEIO + x * METRO, y * METRO, U(CHAO) + z * METRO * SOBE)
    def anel(m, nome, a0, a1, z0, z1, r, tampa=False):
        baixo, cima = quadra(a0, r), quadra(a1, r)
        n = len(baixo)
        m[nome].add([P(x, y, z0) for x, y in baixo] + [P(x, y, z1) for x, y in cima], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + ([tuple(range(n, 2 * n))] if tampa else []))
    def caixa(m, nome, x0, x1, y0, y1, z0, z1):
        m[nome].add([P(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    def build(m):
        for k in range(9):
            a, z = 27.65 - k * RECUO, k * ANDAR
            anel(m, 'pedra', a, a - .8, z, z + ANDAR - .5, 2.2)
            anel(m, 'claro', a - .5, a - .5, z + ANDAR - .5, z + ANDAR, 2.2, True)      # a beira clara de cada andar
            ini, fim, n = CORRIMAO[1] + .7, a - 2.1, 3 if k < 8 else 2
            for s in (-1, 1):                                            # os painéis em relevo, três de cada lado da escadaria
                for i in range(n):
                    x0, x1 = (ini + (fim - ini) * (i + q) / n for q in (.1, .9))
                    x0, x1 = sorted((s * x0, s * x1))
                    z0, z1 = z + .42, z + ANDAR - .95
                    f = lambda q: -(a - .8 * (q - z) / (ANDAR - .5)) - .28
                    v = [P(x, f(q) + e, q) for e in (0, .5) for x, q in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
                    m['painel'].add(v, [(0, 1, 2, 3), (3, 2, 6, 7), (1, 5, 6, 2), (0, 3, 7, 4), (0, 4, 5, 1)])
        pe, alto = -33.2, -10.4                                          # a escadaria sai da frente da pirâmide
        w, n = DEGRAUS
        for k in range(n):
            z0, z1, y = 24 * k / n, 24 * (k + 1) / n, pe + (alto - pe) * k / n
            caixa(m, 'degrau', -w, w, y, y + 4, z0, z1 - .26)
            caixa(m, 'claro', -w, w, y - .14, y + 4, z1 - .26, z1)
        for s in (-1, 1):
            x0, x1 = sorted(s * q for q in CORRIMAO)
            perfil = [(pe - 1., 0), (alto - 1.2, 24.4), (alto + 6, 24.4), (pe + 6, 0)]
            m['corrimao'].add([P(x, y, z) for x in (x0, x1) for y, z in perfil], [(0, 4, 5, 1), (0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2)])
            caixa(m, 'corrimao', x0, x1, alto - 1.2, alto + 5, 22, 24.4)
            serpente(m, s * sum(CORRIMAO) / 2, pe - 1.)
        templo(m)
    def serpente(m, cx, y):
        """A cabeça de Kukulkán no pé do corrimão: focinho largo, boca aberta, presas e os olhos."""
        for nome, x, d, z0, z1 in (('corrimao', 1.75, 0, 0, .7), ('boca', 1.45, .3, .7, 1.55), ('corrimao', 1.75, -.35, 1.5, 2.45), ('corrimao', 1.35, .1, 2.45, 3.05)):
            caixa(m, nome, cx - x, cx + x, y - 2.4 + d, y + 1, z0, z1)
        for k in range(-3, 4):                                           # o penacho, em leque atrás da cabeça
            a = k * .42
            x0, z0 = cx + 1.2 * sin(a), 1.7 + 1.2 * cos(a)
            m['jade' if k % 2 else 'pluma'].beam(P(x0, y + .6, z0), P(x0 + 1.5 * sin(a), y + .6, z0 + 1.35 * cos(a)), .5 * METRO, .3 * METRO, 10)
        for s in (-1, 1):
            caixa(m, 'dente', cx + s * 1.02 - .2, cx + s * 1.02 + .2, y - 2.8, y - 2.2, .95, 1.55)
            m['olho'].ball(P(cx + s * 1.2, y - 2.6, 2.05), .3 * METRO, 14)
    def templo(m):
        z = 24
        caixa(m, 'claro', -7.6, 7.6, -9.2, 9, z - .1, z + .5)
        z += .5
        a, porta = 6.7, 2.5
        for x0, x1 in ((-a, -porta), (porta, a)):
            caixa(m, 'pedra', x0, x1, -8.2, 8, z, z + 3.1)
        caixa(m, 'pedra', -porta, porta, -8.2, 0, z + 2.6, z + 3.1)
        caixa(m, 'vao', -porta, porta, -7., 0, z, z + 2.6)
        for x in (-.92, .92):                                            # as duas colunas-serpente da porta
            caixa(m, 'claro', x - .36, x + .36, -8.4, -7.7, z, z + 2.6)
        z += 3.1
        for k, (d, h) in enumerate(((.35, .32), (.75, .34), (.35, .32))):      # a moldura de três fios
            caixa(m, 'claro' if k == 1 else 'pedra', -a - d, a + d, -8.2 - d, 8, z, z + h)
            z += h
        caixa(m, 'pedra', -a + .1, a - .1, -8.1, 8, z, z + 1.7)
        for x in (-4.4, 0, 4.4):                                         # as máscaras de Chaac no friso
            caixa(m, 'jade', x - .95, x + .95, -8.45, -8, z + .3, z + 1.45)
        z += 1.7
        caixa(m, 'claro', -a - .5, a + .5, -8.6, 8, z, z + .5)
        for k in range(7):
            x = -a + .7 + k * (2 * a - 1.4) / 6
            caixa(m, 'pedra', x - .55, x + .55, -8.3, -7.4, z + .5, z + 1.6)
    cena(path, build, dict(pedra=dict(color='#fbc478', rough=.85, mottle=.45, second='#e59a52', scale=.05), painel=dict(color='#ffdc9e', rough=.85), claro=dict(color='#ffecbe', rough=.7), degrau=dict(color='#e6a964', rough=.85), corrimao=dict(color='#ffe2ac', rough=.75),
                           vao=dict(color='#5a2238', rough=.9, glow='#ff8a2e', power=.32), boca=dict(color='#c22f3c', rough=.7), dente=dict(color='#ffffff', rough=.5), olho=dict(color='#17a08c', rough=.3), jade=dict(color='#23b39a', rough=.5), pluma=dict(color='#ff6a4d', rough=.6)))


# A Parroquia de San Miguel Arcángel, em San Miguel de Allende: a fachada gótica de pedra rosa, com a torre do meio e as dos lados descendo em degraus.
def ogiva(w, nasce, c=.55, n=10):
    """Arco pontudo: contorno do pé esquerdo ao pé direito, em volta de x = 0."""
    R, t = w * (1 + c), math.acos(c / (1 + c))
    lado = [(w * c - R * cos(t * i / n), nasce + R * sin(t * i / n)) for i in range(n + 1)]
    return [(-w, 0.)] + lado + [(-x, z) for x, z in lado[-2::-1]] + [(w, 0.)]


def igreja(path):
    X, B = 170, U(446)
    def build(m):
        def bloco(nome, x0, x1, y0, y1, z0, z1, topo=1.):
            m[nome].box(X + min(x0, x1), X + max(x0, x1), y0, y1, B + z0, B + z1, topo)
        def pinaculo(cx, y, z, r, h):
            """Agulha de pedra em cima de um pilar, com a bolinha na ponta."""
            bloco('rosa', cx - r, cx + r, y - r, y + r, z, z + h * .34)
            bloco('claro', cx - r * 1.3, cx + r * 1.3, y - r * 1.3, y + r * 1.3, z + h * .34, z + h * .42)
            m['rosa'].lathe([(r * 1.05, 0), (r * .5, h * .3), (.2, h * .56)], X + cx, y, 8, z=B + z + h * .42, smooth=False)
        def arco(cx, y, z, w, alto, fundo, aduelas=1):
            """Vão em ogiva, com a beira clara em volta."""
            q = ogiva(w, alto - w * 1.45)
            m[fundo].prism([(X + cx + a, B + z + b) for a, b in q][::-1], y - .6, y + 1)
            for k in range(aduelas):
                e = 1.6 + k * 3.4
                p = ogiva(w + e, alto - w * 1.45)
                for (xa, za), (xb, zb) in zip(p, p[1:]):
                    m['claro' if k % 2 == 0 else 'rosa'].beam((X + cx + xa, y - 1.6, B + z + za), (X + cx + xb, y - 1.6, B + z + zb), 1.6, 1.6, 6)
        def sino(cx, y, z, r):
            m['ouro'].lathe([(r, 0), (r * .8, r * .25), (r * .62, r * .9), (r * .45, r * 1.35), (.1, r * 1.55)], X + cx, y, 24, z=B + z)
        def andar(cx, y, w, z, h, vao=None, pilar=3.2, agulha=0., bate=False, aduelas=1):
            """Um degrau de torre: parede, pilares nos cantos, cornija clara e o vão em ogiva."""
            bloco('rosa', cx - w, cx + w, y, y + 2 * w, z, z + h)
            for s in (-1, 1):
                bloco('rosa', cx + s * w - pilar, cx + s * w + pilar, y - pilar, y + pilar, z, z + h)
                if agulha:
                    pinaculo(cx + s * w, y, z + h, pilar * .8, agulha)
            bloco('claro', cx - w - pilar - 1, cx + w + pilar + 1, y - pilar - 1.4, y + 2 * w, z + h - 3.4, z + h)
            if vao:
                arco(cx, y, z + 1, *vao, 'vao', aduelas)
                if bate:
                    sino(cx, y - 1, z + vao[1] * .3, vao[0] * .62)
        def cruz(cx, y, z, h):
            m['ouro'].ball((X + cx, y, B + z), h * .16, 14)
            bloco('ouro', cx - h * .06, cx + h * .06, y - 1, y + 1, z, z + h)
            bloco('ouro', cx - h * .24, cx + h * .24, y - 1, y + 1, z + h * .56, z + h * .68)
        def agulha(cx, y, z, r, h):
            """O teto pontudo de oito lados da torre."""
            m['teto'].lathe([(r, 0), (r * .62, h * .36), (r * .28, h * .72), (.6, h)], X + cx, y, 8, z=B + z, smooth=False)
            for k in range(8):
                a = tau * k / 8
                pts = [(r * 1.02, 0), (r * .64, h * .36), (r * .3, h * .72), (.7, h)]
                for (ra, za), (rb, zb) in zip(pts, pts[1:]):
                    m['claro'].beam((X + cx + ra * cos(a), y + ra * sin(a), B + z + za), (X + cx + rb * cos(a), y + rb * sin(a), B + z + zb), .8, .7, 6)
        bloco('claro', -101, 101, -34, 40, 0, 4)
        for s in (-1, 1):
            andar(s * 82, -2, 15, 4, 58, (6.4, 40), 3, 15)               # as torres de fora
            andar(s * 82, 0, 10.5, 62, 26, (4.6, 19), 2.4, 10, True)
            agulha(s * 82, 10, 88, 10, 24)
            cruz(s * 82, 10, 112, 9)
            andar(s * 52, -8, 17, 4, 82, (7, 56), 3.4, 18)               # as do meio do caminho
            andar(s * 52, -5, 12.5, 86, 36, (5.8, 27), 2.8, 13, True)
            agulha(s * 52, 7, 122, 12, 32)
            cruz(s * 52, 7, 154, 11)
        andar(0, -18, 33, 4, 90, (15, 64), 5, 22, aduelas=3)             # a torre principal, com o portal
        arco(0, -19, 5, 11, 46, 'porta')
        andar(0, -14, 26, 94, 45, (8, 34), 4, 17, aduelas=2)
        andar(0, -10, 20, 139, 37, (8.4, 29), 3.4, 14, True)
        andar(0, -6, 13.5, 176, 18, (4.6, 13), 2.6, 10)
        agulha(0, 7, 194, 12.5, 32)
        cruz(0, 7, 226, 13)
    cena(path, build, dict(rosa=dict(color='#ff9dac', rough=.8, mottle=.4, second='#ff7f9c', scale=.05), claro=dict(color='#ffd9cc', rough=.75), teto=dict(color='#f4607f', rough=.7), vao=dict(color='#6b2350', rough=.9), porta=dict(color='#8a3524', rough=.7), ouro=dict(color='#ffc43a', rough=.35, metal=.4, glow='#ff9a1a', power=.1)))


# As colunas são estelas de pedra jade, com os números maias em ouro: cada ponto vale um e cada barra vale cinco. No alto, folhas e cravos-de-defunto, a flor das festas do México.
NUMEROS = (7, 13, 3, 11, 18, 6, 9, 2, 16, 12, 8, 14)
FOLHAS = [(6, 12, 34, 60), (50, 0, 28, 66), (92, -8, 24, 60), (18, 58, 30, 74), (60, 32, 24, 80), (2, 104, 25, 66), (36, 86, 19, 84), (4, 140, 16, 70), (128, -14, 19, 54)]
CRAVOS = [(28, 36, 16, 122), (66, 12, 13, 118), (12, 82, 14, 122), (100, -1, 11, 112), (50, 66, 12, 126), (6, 126, 11, 116), (86, 32, 9, 120), (36, 106, 9, 122), (0, 12, 13, 116), (124, 6, 8, 106)]


def frame(path):
    reset()
    f = Frame('jade', 'fundo', 'gold', 'ouro', 'leaf', 'fresh', 'core', 'laranja', 'media', 'amarela')
    y0, y1, n = 200, 1240, len(NUMEROS)
    f.box('fundo', -60, 50, y0, y1, -40, 0)
    f.box('jade', 46, 55.6, y0, y1, -40, 8.6)
    h = (y1 - y0) / n
    for k, numero in enumerate(NUMEROS):
        a = y0 + k * h
        f.box('jade', -60, 56, a - 7, a + 7, -40, 9)                     # a pedra em volta de cada número
        f.box('jade', -60, 1.5, a, a + h, -40, 8.6)
        f.box('gold', -60, 57, a - 1.6, a + 1.6, -40, 11)
        barras, pontos, x = numero // 5, numero % 5, 23.5
        alto = barras * 11 + (13 if pontos else 0)
        y = a + h / 2 - alto / 2
        if pontos:
            for i in range(pontos):
                f.ball('ouro', x + (i - (pontos - 1) / 2) * 10.4, y + 5, 2, 3.9, 18)
            y += 13
        for i in range(barras):
            f.beam('ouro', (x - 15, y + 5.5 + i * 11, 2), (x + 15, y + 5.5 + i * 11, 2), 3.7, 3.7, 14)
            for s in (-1, 1):
                f.ball('ouro', x + s * 15, y + 5.5 + i * 11, 2, 3.7, 14)
    for a, b, x, z in ((150, 164, 74, 30), (164, 180, 66, 22), (180, 196, 60, 15)):      # capitel em degraus
        f.box('jade', -60, x, a, b, -60, z)
        f.box('gold', -60, x + 1.4, b - 2.4, b + .8, -60, z + 1.6)
    f.box('gold', -60, 77, 145, 151, -60, 33)
    for a, b, x, z in ((1240, 1262, 62, 16), (1262, 1290, 68, 22), (1290, 1342, 74, 28)):
        f.box('jade', -60, x, a, b, -60, z)
        f.box('gold', -60, x + 1.4, a - .8, a + 2.6, -60, z + 1.6)
    f.foliage(FOLHAS, [('leaf', 5), ('fresh', 4)], 'core', leaf=9, each=74)
    for s in (0, 1):
        for n, (x, y, r, z) in enumerate(CRAVOS):                        # coroas de pétalas, abertas para a frente: a de fora mais escura, o miolo amarelo
            if s and x > 90:
                continue
            c = Vector((x if s == 0 else f.W - x, -z, f.H - y))
            olha = Vector(((-1 if s else 1) * .3 * sin(n * 1.7 + 1), -1, .32 * cos(n * 2.3))).normalized()
            u = olha.cross(Vector((0, 0, 1))).normalized()
            v = u.cross(olha)
            for k, (longe, sobe, tam, quantas, cor) in enumerate(((.98, -.1, .4, 15, 'laranja'), (.76, .14, .37, 13, 'laranja'), (.53, .32, .33, 11, 'media'), (.3, .45, .27, 8, 'amarela'))):
                for i in range(quantas):
                    a = tau * (i + .5 * (k % 2)) / quantas + n
                    d = u * cos(a) + v * sin(a)
                    l = d.cross(olha)
                    p = c + d * r * longe + olha * r * sobe
                    f.m[cor].add([p - d * r * tam + olha * r * .1, p - l * r * tam * .55, p + d * r * tam * .3 - l * r * tam * .42 + olha * r * .1, p + d * r * tam * .62 + olha * r * .02,
                                  p + d * r * tam * .3 + l * r * tam * .42 + olha * r * .1, p + l * r * tam * .55], [(0, 1, 2, 3, 4, 5)])
            f.m['amarela'].ball(c + olha * r * .42, r * .2, 10)
            f.m['core'].ball(c - olha * r * .3, r * .7, 12)
    f.shoot(path, dict(jade=dict(color='#17a37e', rough=.55, mottle=.35, second='#0f7f6a', scale=.03), fundo=dict(color='#0a5a52', rough=.8), gold=GOLD, ouro=dict(color='#ffc43a', rough=.4, glow='#ff9a1a', power=.08), leaf=dict(color='#1f8f4d', rough=.5), fresh=dict(color='#6cc24a', rough=.5),
                       core=dict(color='#14533a', rough=.9), laranja=dict(color='#ff6f0f', rough=.6), media=dict(color='#ff9a14', rough=.6), amarela=dict(color='#ffcb2e', rough=.6)), sky=('#c8f0f0', '#ffe0c0', .6), sun=('#fff4dc', 1.45))


# Trajineras, os barcos de festa de Xochimilco: casco raso e pintado, toldo com franja, a portada de flores com o nome e, na popa, o remador com a vara. Vistas de lado, em metros.
BARCO = (-8.1, 7.9, -.75, 4.55)                                          # o recorte: x e altura, em metros
NOME = (0., 3.36, 5.0, 1.0)                                              # onde o nome vai pintado: meio, altura, largura e altura das letras


def trajinera(path, casco, faixa, toldo, placa, nome, sentido=1):
    reset()
    m = {n: Mesh() for n in ('casco', 'faixa', 'toldo', 'placa', 'branco', 'poste', 'mesa', 'folha', 'rosa', 'laranja', 'amarela', 'azul', 'chapeu', 'skin', 'top', 'trim', 'leg', 'wrap', 'shoe', 'dark')}
    X = lambda x: x * sentido
    def chapa(nome_, pts, y0, y1):
        pts = [(X(x), z) for x, z in pts]
        m[nome_].prism(pts if sentido > 0 else pts[::-1], y0, y1)
    chapa('casco', [(-6.9, .95), (-6.2, .1), (-5.2, -.7), (5.0, -.7), (6.3, .15), (7.3, 1.3), (6.9, 1.34), (5.7, .82), (-5.8, .82), (-6.6, 1.05)], -1.3, 1.3)
    chapa('branco', [(-6.62, 1.08), (-5.8, .84), (5.7, .84), (6.92, 1.37), (6.88, 1.56), (5.64, 1.0), (-5.74, 1.0), (-6.6, 1.24)], -1.36, 1.36)
    for k in range(12):                                                  # losangos pintados no casco
        x = -5.05 + k * .92
        chapa('faixa', [(x - .4, .42), (x, .1), (x + .4, .42), (x, .74)], -1.36, -1.2)
    for x in (-4.5, -2.25, 0, 2.25, 4.5):
        for y in (-1.15, 1.15):
            m['poste'].beam((X(x), y, .9), (X(x), y, 2.7), .1, .1, 10)
    m['mesa'].box(-3.9, 3.9, -.45, .45, 1.35, 1.5)
    m['branco'].box(-3.9, 3.9, -.5, -.42, 1.12, 1.5)
    for x, cor, cabelo in ((-3.3, 'rosa', 'dark'), (-1.2, 'azul', 'chapeu'), (1.1, 'laranja', 'dark'), (3.2, 'branco', 'chapeu')):      # quem passeia, do lado de lá da mesa
        m[cor].ball((X(x), .8, 1.62), .44, 14, 1.1)
        m['skin'].ball((X(x), .74, 2.2), .31, 14)
        if cabelo == 'chapeu':
            m['chapeu'].lathe([(.6, 0), (.62, .06), (.3, .12), (.24, .36), (.02, .4)], X(x), .74, 20, z=2.32)
        else:
            m['dark'].ball((X(x), .82, 2.28), .32, 14)
    m['toldo'].box(-5.0, 5.0, -1.45, 1.45, 2.66, 2.84)
    m['toldo'].box(-4.7, 4.7, -1.2, 1.2, 2.84, 3.05, .9)
    for k in range(14):                                                  # a franja recortada do toldo
        a = -5.0 + k * 10 / 14
        w = 10 / 28
        cor = ('branco', 'faixa')[k % 2]
        m[cor].prism([(a, 2.7), (a + .06, 2.45), (a + w, 2.24), (a + 2 * w - .06, 2.45), (a + 2 * w, 2.7)], -1.56, -1.44)
    arco = [(3.2 * cos(pi * k / 22), 2.72 + 1.52 * sin(pi * k / 22) ** .8) for k in range(23)]
    m['placa'].prism(arco, -1.8, -1.58)
    for k in range(17):                                                  # a grinalda em volta da portada
        a = pi * k / 16
        x, z = 3.26 * cos(a), 2.72 + 1.58 * sin(a) ** .8
        m[('laranja', 'rosa', 'amarela', 'branco')[k % 4]].ball((x, -1.86, z), .29, 12)
        m['folha'].ball((x * 1.04, -1.7, z + .1), .27, 10)
    # O remador na popa: de branco, chapéu de palha, a vara fincada na água atrás dele.
    s, x = .235, X(-6.15)
    pose = dict(hip=0., lean=10., head=4., arm0=(58, 96), arm1=(38, 74), leg0=(14, -4), leg1=(-16, -10))
    P, c, _ = figure(m, pose, s, x, 1.02, True, sentido)
    hx, _, hz = P((c[0], c[1] + .62))
    m['chapeu'].lathe([(q * s, h * s) for q, h in ((2.25, 0), (2.3, .16), (1.12, .4), (.98, 1.3), (.05, 1.45))], hx, 0, 24, z=hz)
    m['poste'].beam((x + sentido * 1.02, -.42, 4.45), (x - sentido * .95, -.42, -.75), .085, .085, 10)
    look = dict(casco=dict(color=casco, rough=.45), faixa=dict(color=faixa, rough=.5), toldo=dict(color=toldo, rough=.6), placa=dict(color=placa, rough=.6), branco=dict(color='#fff8ea', rough=.6), poste=dict(color='#ffd98a', rough=.6), mesa=dict(color='#ff8a3c', rough=.7),
                folha=dict(color='#2fa24f', rough=.7), rosa=dict(color='#ff4f9d', rough=.6), laranja=dict(color='#ff8412', rough=.6), amarela=dict(color='#ffd02e', rough=.6), azul=dict(color='#2f7fe0', rough=.6), chapeu=dict(color='#ffe09a', rough=.8), skin=dict(color='#c4804e', rough=.65),
                top=dict(color='#fffaf0', rough=.7), trim=dict(color='#e8304a', rough=.7), leg=dict(color='#fff4e2', rough=.7), wrap=dict(color='#c4804e', rough=.7), shoe=dict(color='#8a5232', rough=.7), dark=dict(color='#54303a', rough=.8))
    for n, mat in look.items():
        m[n].v and m[n].make(n, material(n, **mat))
    ambient(*AR)
    for at, color, power in SOL:
        light('SUN', at, (0, 0, 0), color, power, .04)
    x0, x1, z0, z1 = BARCO if sentido > 0 else (-BARCO[1], -BARCO[0], *BARCO[2:])
    c = ((x0 + x1) / 2, (z0 + z1) / 2)
    shoot(path, (round((x1 - x0) * 34), round((z1 - z0) * 34)), (c[0], -90, c[1]), (c[0], 0, c[1]), ortho=x1 - x0, samples=32)


def lupita(path):
    trajinera(path, '#e8307c', '#ffd02e', '#ffc21f', '#fff3d6', 'LUPITA', 1)


def reyrico(path):
    trajinera(path, '#1f6fd8', '#ff5aa6', '#ff5a3c', '#fff3d6', 'REY RICO', -1)
