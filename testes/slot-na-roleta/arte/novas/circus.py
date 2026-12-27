import json
from pathlib import Path

FOGO = [((-460, -520, 380), '#ffe8c4', 2.5), ((420, -200, 200), '#ff8fd0', .8)]


def cena(path, m, looks, ar=('#b3a6ff', '#ffb09a', .6)):
    """A mesma câmera e a mesma luz para tudo: de frente, nunca de cima (dono, 25/12)."""
    for n, look in looks.items():
        if m[n].v:
            m[n].make(n, material(n, **look))
    ambient(*ar)
    for at, color, power in FOGO:
        light('SUN', at, (0, 0, 0), color, power, .06)
    shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=24)


LISO = dict(gold=GOLD, red=dict(color='#d3142f', rough=.45), cream=dict(color='#fff0d8', rough=.5), blue=dict(color='#2750d8', rough=.4), bulb=dict(color='#fff2c8', rough=.3, glow='#ffd884', power=.8))


def giro(x, y, r, n, turn=.5, frente=.15):
    """Os n gomos de um tambor que aparecem para quem olha: (k, ponto(u, v, para fora))."""
    for k in range(n):
        a = tau * (k + turn) / n
        if sin(a) < frente:
            yield k, (lambda u, v, d, c=cos(a), s=sin(a): (x + (r + d) * c - u * s, y + (r + d) * s + u * c, U(v)))


def degrau(m, x, y, r, v, alto, enfeite, n):
    """Um andar do estrado: beira de ouro e, na frente, losangos (creme) ou festão com lâmpadas (veludo)."""
    m['gold'].lathe([(r - 8, U(v + 11)), (r + 5, U(v + 9)), (r + 7, U(v + 4)), (r + 4, U(v)), (r - 60, U(v - 1))], x, y, 160)
    m['cream' if enfeite == 'losango' else 'red'].lathe([(r, U(v + alto)), (r, U(v + 6))], x, y, 160)
    meio = v + 6 + (alto - 6) / 2
    for k, P in giro(x, y, r, n, frente=.1):
        w = pi * r / n
        if enfeite == 'losango':
            q = (alto - 6) / 60
            m['red' if k % 2 else 'blue'].add([P(u * q, meio + z * q, 1) for u, z in ((-15, 0), (0, -18), (15, 0), (0, 18))], [(3, 2, 1, 0)])
            m['gold'].ball(P(w, meio, 1), 3.2 * q, 12)
        else:
            pts = [(-w * cos(pi * i / 12), v + 16 + (alto - 46) * sin(pi * i / 12)) for i in range(13)]
            for a, b in zip(pts, pts[1:]):
                m['gold'].beam(P(*a, 2), P(*b, 2), 2.4, 2.4, 8)
            m['gold'].ball(P(w, v + 16, 3), 5, 14)
            m['bulb'].ball(P(0, meio + 20, 3), 4.2, 14)


def curva(m, y, desde, quanto):
    """Sem tirar a câmera da frente: abaixo da altura do olho a beira redonda da frente desce um pouco, e a peça assenta no chão."""
    for malha in m.values():
        malha.v = [(a, b, c - quanto * max(0., U(c) - desde) * (y - b)) for a, b, c in malha.v]


def palco(path):
    """O estrado do carrossel: dois degraus redondos e uma beira de ouro, de pé na praça (dono, 25/12: a parede listrada até a roda não deixava ver o chão)."""
    reset()
    m = {n: Mesh() for n in LISO}
    x, y = 650, 400
    degrau(m, x, y, 196, 312, 60, 'losango', 26)
    degrau(m, x, y, 232, 366, 75, 'festao', 24)
    m['gold'].lathe([(248, U(463)), (268, U(461)), (271, U(455)), (268, U(449)), (252, U(444)), (212, U(437))], x, y, 160)
    m['blue'].lathe([(262, U(475)), (262, U(461))], x, y, 160)
    for k, P in giro(x, y, 262, 44, frente=.05):
        m['bulb'].ball(P(0, 468, 1), 3.4, 12)
    curva(m, y, 318, .0003)
    cena(path, m, LISO)


# O castelo (dono, 26/12: "o parque tem que ficar mais disney"): conto de fadas em cilindro, cone e parede, com desenho próprio. O da Disney é marca registrada: não copiar as torres, o relógio nem o arco de luz dele.
AZUIS = ('#4fa2ff', '#2f78f2')                                          # os dois tons dos gomos do telhado
PEDRAS = dict(ouro=dict(color='#ffc23a', rough=.26, metal=.7, glow='#ff9d1e', power=.14), pedra=dict(color='#fff4e8', rough=.75), fundo=dict(color='#eed9f6', rough=.75), muro=dict(color='#fff0e2', rough=.8, second='#ffe5d6', brick=(27, 13), joint='#e6bfc0'),
              telha=dict(color='#3a86f6', rough=.42), janela=dict(color='#ffe09a', rough=.35, glow='#ffbe48', power=1.), vao=dict(color='#7a2440', rough=.8), luz=dict(color='#ffe6ac', rough=.4, glow='#ffca62', power=1.15),
              pano=dict(color='#d8173a', rough=.6), estrela=dict(color='#ffd23e', rough=.35, glow='#ffb52e', power=.4))


def castelo(path):
    """Eixo em x = 655 e pé em y = 484. Ao lado da imagem vai um .json com o lugar das lâmpadas e a ponta dos dois mastros."""
    reset()
    m = {n: Mesh() for n in PEDRAS}
    X, Z, lampadas, mastros = 655, U(484), [], []

    def arco(cx, z0, w, alto, y, nome, folga=0., n=14):
        """Vão de ponta redonda, de frente: z0 é o pé, w a meia largura e alto onde o arco nasce."""
        q = w + folga
        pts = [(cx - q, z0 - folga * .6), (cx + q, z0 - folga * .6)] + [(cx + q * cos(pi * i / n), z0 + alto + q * sin(pi * i / n)) for i in range(n + 1)]
        m[nome].add([(X + x, y, Z + z) for x, z in pts], [tuple(range(len(pts)))])

    def janela(cx, z0, w, alto, y):
        arco(cx, z0, w, alto, y - .6, 'ouro', 2.2)
        arco(cx, z0, w, alto, y - 1.2, 'janela')
        m['ouro'].box(X + cx - w - 3.4, X + cx + w + 3.4, y - 3, y, Z + z0 - 3.8, Z + z0 - .6)

    def redonda(cx, y, r, z0, w, alto):
        """Janela numa torre redonda: a da frente e as duas de lado, que somem na curva."""
        for a in (-pi / 2 - .98, -pi / 2, -pi / 2 + .98):
            c, s = cos(a), sin(a)
            for nome, q, d in (('ouro', w + 1.8, .6), ('janela', w, 1.2)):
                pts = [(-q, z0 - (q - w) * .7), (q, z0 - (q - w) * .7)] + [(q * cos(pi * i / 10), z0 + alto + q * sin(pi * i / 10)) for i in range(11)]
                m[nome].add([(X + cx + (r + d) * c - u * s, y + (r + d) * s + u * c, Z + z) for u, z in pts], [tuple(range(len(pts)))])

    def estrela(cx, z, y, r):
        pontas = [(q * sin(tau * i / 10), q * cos(tau * i / 10)) for i in range(10) for q in ((r if i % 2 == 0 else r * .44),)]
        m['estrela'].add([(X + cx, y - 4, Z + z)] + [(X + cx + a, y, Z + z + b) for a, b in pontas], [(0, 1 + (i + 1) % 10, 1 + i) for i in range(10)])

    def torre(cx, y, r, z, h, pedra='pedra', vaos=(), pe=0., mastro=False, gomos=10):
        """Torre redonda: corpo liso, colar que se abre, beira de ouro e o telhado em cone, com nervuras de ouro e agulha."""
        m[pedra].lathe([(r, pe), (r, z - 20), (r + 1, z - 18), (r * 1.3, z - 8), (r * 1.3, z)], X + cx, y, 64, z=Z)
        m['ouro'].lathe([(r - 1, z - 23), (r + 2, z - 22), (r + 2, z - 19), (r - 1, z - 18)], X + cx, y, 64, z=Z)
        for vao in vaos:
            redonda(cx, y, r, *vao)
        r *= 1.52
        turned('telhado', [(r * q, Z + z + h * t) for q, t in ((1, 0), (.8, .1), (.56, .3), (.345, .55), (.15, .81))] + [(.9, Z + z + h)], X + cx, y, AZUIS, gomos, .03, ring=.05)
        m['ouro'].lathe([(r - 5, z - 5), (r + 1.8, z - 3.6), (r + 2.4, z - .4), (r - 2, z + 2.4)], X + cx, y, 64, z=Z)
        m['ouro'].ball((X + cx, y, Z + z + h + 1.5), 3.4, 14)
        m['ouro'].beam((X + cx, y, Z + z + h + 2), (X + cx, y, Z + z + h + (22 if mastro else 15)), 1.4, 1.1 if mastro else .3, 8)
        lampadas.extend((X + cx + (r + 2) * sin(a), Z + z - 2) for a in np.linspace(-1.25, 1.25, 2 * (max(3, round(r / 7)) // 2) + 1))
        if mastro:
            mastros.append((X + cx, Z + z + h + 21))

    def ameias(x0, x1, y0, y1, z, n):
        passo = (x1 - x0) / (n - .4)
        for i in range(n):
            m['muro'].box(X + x0 + i * passo, X + x0 + i * passo + passo * .6, y0, y1, Z + z, Z + z + 9.5)

    # Lá atrás, a torre grande e as duas que sobem com ela
    torre(-2, 70, 26, 318, 130, 'fundo', ((278, 6., 12), (232, 6., 12)), 150, True, 12)
    torre(-50, 60, 15.5, 266, 84, 'fundo', ((228, 4., 9),), 120)
    torre(48, 62, 17, 284, 88, 'fundo', ((245, 4.4, 10),), 120)
    # O palácio, com o telhado de quatro águas e três mansardas
    m['pedra'].box(X - 82, X + 86, -8, 60, Z, Z + 192)
    m['ouro'].box(X - 85, X + 89, -11, 60, Z + 187, Z + 194)
    m['telha'].box(X - 84, X + 88, -10, 74, Z + 194, Z + 240, .56)
    m['ouro'].beam((X - 46, 32, Z + 240), (X + 50, 32, Z + 240), 2., 2., 8)
    for cx in (-32, 2, 36):
        m['pedra'].prism([(X + cx - 9.5, Z + 193), (X + cx + 9.5, Z + 193), (X + cx + 9.5, Z + 210), (X + cx, Z + 224), (X + cx - 9.5, Z + 210)], -14, 24)
        for lado in (-1, 1):
            m['ouro'].beam((X + cx + lado * 13, -15, Z + 206), (X + cx, -15, Z + 226), 2., 2., 8)
        m['ouro'].ball((X + cx, -15, Z + 227), 2.8, 12)
        janela(cx, 199, 4., 9, -14)
    for cx in (-56, -27, 2, 31, 60):
        janela(cx, 143, 7., 20, -8)
    torre(-86, 0, 18.5, 220, 86, vaos=((182, 4.6, 10), (136, 4.6, 10)))
    torre(93, 0, 20, 206, 82, vaos=((168, 5., 11), (122, 5., 11)), mastro=True)
    # O muro da frente, com o portão aceso, as duas torres dele e as duas das pontas
    m['muro'].box(X - 160, X + 170, -60, -40, Z, Z + 92)
    m['ouro'].box(X - 160, X + 170, -62, -40, Z + 87, Z + 92)
    ameias(-120, -66, -60, -48, 92, 5)
    ameias(70, 126, -60, -48, 92, 5)
    m['muro'].box(X - 38, X + 38, -78, -40, Z, Z + 124)
    m['ouro'].box(X - 40, X + 40, -80, -40, Z + 119, Z + 125)
    ameias(-36, 36, -78, -64, 125, 6)
    for nome, w, y in (('ouro', 27, -79), ('vao', 22.5, -79.8), ('luz', 19.5, -80.6)):
        arco(0, 0, w, 48, y, nome)
    lampadas.extend((X + 27 * cos(a), Z + 48 + 27 * sin(a)) for a in np.linspace(0, pi, 9))
    estrela(0, 97, -80, 12.5)
    for cx, r, z, h, vaos in ((-55, 17, 144, 64, ((104, 4.2, 10), (54, 4.2, 10))), (55, 17, 144, 64, ((104, 4.2, 10), (54, 4.2, 10))), (-140, 19.5, 118, 68, ((76, 4.8, 11),)), (148, 19.5, 118, 68, ((76, 4.8, 11),))):
        torre(cx, -60, r, z, h, vaos=vaos)
    for cx in (-97, 101):                                                # estandarte no muro, com a mesma estrela da mureta
        pano = lambda w, topo, pe, bico: [(X + cx - w, Z + pe), (X + cx, Z + bico), (X + cx + w, Z + pe), (X + cx + w, Z + topo), (X + cx - w, Z + topo)]
        m['ouro'].prism(pano(14, 79, 31, 21), -63, -61)
        m['pano'].prism(pano(11.5, 79, 33, 25), -64.5, -62)
        m['ouro'].beam((X + cx - 16, -65, Z + 79), (X + cx + 16, -65, Z + 79), 2.2, 2.2, 8)
        estrela(cx, 55, -65, 8.4)
    # O embasamento, inteiro de ponta a ponta: a roda tapa metade do portão, e um degrau só dele aparecia como um dente solto
    m['ouro'].box(X - 164, X + 172, -84, -40, Z + 4, Z + 7.5)
    m['fundo'].box(X - 166, X + 174, -86, -40, Z - 3, Z + 4.4)
    cena(path, m, PEDRAS, ('#cabfff', '#ffcfd4', .66))
    onde = lambda pontos: [(round(float(x), 1), round(float(U(z)), 1)) for x, z in pontos]
    Path(path).with_suffix('.json').write_text(json.dumps(dict(lampadas=onde(lampadas), mastros=onde(mastros))))
