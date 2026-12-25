import numpy as np

AGUA = ('#bfe0ff', '#ffd8dc', .75), [((-420, -430, 420), '#fff2dc', 2.3), ((420, -160, 200), '#ff9ac0', .7)]


def frame(path, on=True):
    """As colunas de torii e a cerejeira, agora sem lanterna nenhuma."""
    global lantern, light
    old = lantern, light
    lantern = lambda *a: None
    light = lambda kind, *a, **k: None if kind == 'POINT' else old[1](kind, *a, **k)
    _frame(path, on)
    lantern, light = old


def foto(path, box, looks, forma, scale=2.4, samples=24, **pele):
    """Bicho de argila, em pixels do quadro (y para baixo), fotografado no recorte box."""
    from clay import Clay, painted
    reset()
    k = Clay()
    forma(k)
    painted('bicho', *k.mesh(pele.pop('passo', .55)), **pele)
    ambient(*AGUA[0])
    for at, color, power in AGUA[1]:
        light('SUN', at, (0, 0, 0), color, power, .06)
    x0, y0, x1, y1 = box
    c = ((x0 + x1) / 2, 0, -(y0 + y1) / 2)
    shoot(path, (round((x1 - x0) * scale), round((y1 - y0) * scale)), (c[0], -900, c[2]), c, ortho=x1 - x0, samples=samples)


def carpa(path):
    """Carpa koi laranja e branca, em arco, no meio do pulo."""
    def forma(k):
        P = lambda x, y, z=0.: (x, z, -y)
        L, B, N = '#ff7a1e', '#fff6ec', '#ffb43a'
        k.tube([P(10, 30), P(24, 19), P(42, 16), P(58, 24), P(66, 34)], (6, 10.6, 10, 5.4, 2.4), B, 0)
        k.tube([P(12, 26, -2), P(24, 13.6, -2), P(42, 10.6, -2), P(57, 21, -1)], (4.6, 7.2, 6.6, 3.4), L, 1.2)
        k.tube([P(65, 33), P(75, 33, -1), P(84, 27, -3)], (2.6, 4.8, 1.2), L, 1.6, N, flat=.45)
        k.tube([P(65, 33), P(71, 43, 1), P(74, 53, 3)], (2.6, 4.8, 1.2), L, 1.6, N, flat=.45)
        k.tube([P(28, 8), P(38, 1), P(48, 6)], (2, 4.4, 1.4), N, 1.6, L, flat=.4)
        k.tube([P(26, 25, -8), P(30, 34, -13), P(37, 40, -15)], (2.4, 4, 1.2), N, 1.2, L, flat=.5)
        k.ball(P(15.6, 23, -8.4), (3, 1.6, 3), '#ffffff', .2)
        k.ball(P(15, 23.2, -9.8), (1.8, 1, 1.9), '#1b1c3a', .1)
        for s in (0, 5):
            k.tube([P(7, 32 + s * .3, -3), P(4, 37 + s * .5, -5), P(6 + s, 41, -6)], (.9, .7, .4), N, .3)
    foto(path, (-2, -6, 90, 58), None, forma, 2.4, rough=.2, coat=.6, passo=.4)


ALTURA = 200                                                             # a Skytree em pontos do quadro, do pé (escondido atrás da encosta) à ponta da antena
FUSTE = [(0, .078), (.1, .066), (.25, .054), (.4, .046), (.53, .042), (.7, .035), (.775, .031)]      # meia largura em cada altura, em partes da altura; larga demais para a de verdade, para se ler de longe
LUZES = {'': ('#8a55e8', .3), '_azul': ('#3b97ee', .34)}                 # o miolo aceso em roxo ou em azul, como na torre


def skytree(path, cor=''):
    """A Tokyo Skytree: treliça branca que afina com o miolo aceso, dois mirantes abertos para cima com janelas douradas e a antena."""
    reset()
    s = {n: Mesh() for n in ('miolo', 'trelica', 'casco', 'janela', 'lampada', 'antena', 'topo')}
    raio = lambda z: float(np.interp(z, *zip(*FUSTE))) * ALTURA
    s['miolo'].lathe([(raio(z) * .86, z * ALTURA) for z, _ in FUSTE], 0, 0, 40)
    alto, passos, voltas = FUSTE[-1][0], 54, 6
    for sentido in (-1, 1):
        for k in range(voltas):
            fio = [(raio(alto * i / passos) * cos(a), raio(alto * i / passos) * sin(a), alto * ALTURA * i / passos) for i in range(passos + 1) for a in (tau * k / voltas + sentido * i * .17,)]
            for a, b in zip(fio, fio[1:]):
                s['trelica'].beam(a, b, .62, .62, 6)
    for i in range(1, 17):
        z = alto * i / 17
        s['trelica'].lathe([(raio(z) - .5, z * ALTURA - .5), (raio(z) + .55, z * ALTURA - .5), (raio(z) + .55, z * ALTURA + .5), (raio(z) - .5, z * ALTURA + .5)], 0, 0, 32)
    def mirante(z, r0, r1, h):
        z, r0, r1, h = (v * ALTURA for v in (z, r0, r1, h))
        r = lambda q: r0 + (r1 - r0) * q ** .8
        s['casco'].lathe([(r0 * .8, z - h * .12)] + [(r(q), z + h * q) for q in (0, .2, .36)], 0, 0, 48)
        s['janela'].lathe([(r(q) + .15, z + h * q) for q in (.36, .5, .66)], 0, 0, 48)
        s['casco'].lathe([(r(q), z + h * q) for q in (.66, .8, 1)] + [(r1 * .96, z + h * 1.1), (r1 * .6, z + h * 1.22), (.1, z + h * 1.24)], 0, 0, 48)
        for k in range(18):
            a = tau * k / 18
            s['lampada'].ball((r1 * 1.02 * cos(a), r1 * 1.02 * sin(a), z + h * .98), .95, 10)
    mirante(.525, .048, .082, .056)
    mirante(.695, .038, .06, .04)
    z = lambda q: q * ALTURA
    s['antena'].lathe([(5.4, z(.775)), (5.4, z(.79)), (3.2, z(.795)), (3.0, z(.9)), (1.9, z(.905)), (1.6, z(.965)), (.7, z(.97)), (.35, z(.995))], 0, 0, 24)
    for q in (.82, .845, .87, .9):
        s['lampada'].lathe([(3.1, z(q) - .8), (3.7, z(q) - .5), (3.7, z(q) + .5), (3.1, z(q) + .8)], 0, 0, 24)
    s['topo'].ball((0, 0, z(.994)), 1.5, 16)
    acesas = [(x * r, z(h) + d) for h, r, d, xs in ((.525, .082, .98 * .056 * ALTURA, (-.99, -.6, 0, .6, .99)), (.695, .06, .98 * .04 * ALTURA, (-.98, -.5, .5, .98)), *((q, 0., 0, (0,)) for q in (.82, .845, .87, .9))) for x in (v * ALTURA for v in xs)]
    for i, q in enumerate(v for v in (.14 + .055 * k for k in range(11)) if v < .5 or .6 < v < .69):      # no fuste, em zigue-zague pela frente da treliça
        x = (-.62, .62, 0)[i % 3] * raio(q)
        s['lampada'].ball((x, -sqrt(max(0, raio(q) ** 2 - x * x)) - .6, z(q)), 1., 10)
        acesas.append((x, z(q)))
    if not cor:
        import json
        path.with_suffix('.json').write_text(json.dumps([[round(x, 1), round(q, 1), i % 3] for i, (x, q) in enumerate(acesas)]))
    tom, forca = LUZES[cor]
    looks = dict(miolo=dict(color=tom, rough=.5, glow=tom, power=forca), trelica=dict(color='#f4f3ff', rough=.4), casco=dict(color='#dfe2f6', rough=.35), janela=dict(color='#ffb92e', rough=.4, glow='#ffa81e', power=.7),
                 lampada=dict(color='#ffd36a', rough=.4, glow='#ffc23e', power=.8), antena=dict(color='#eceefb', rough=.4), topo=dict(color='#ff5f6d', rough=.4, glow='#ff4a5c', power=1.6))
    for n in s:
        s[n].make(n, material(n, **looks[n]))
    ambient('#c4ccff', '#ffd3e0', .8)
    light('SUN', (-420, -330, 420), (0, 0, 0), '#ffeeda', 2.2, .08)
    light('SUN', (420, -120, 160), (0, 0, 0), '#ff9ac0', .5, .08)
    shoot(path, (60 * 5, (ALTURA + 10) * 5), (0, -900, ALTURA / 2 + 3), (0, 0, ALTURA / 2 + 3), ortho=60, samples=40)


def skytree_azul(path):
    skytree(path, '_azul')


# Os dois maneki-neko: medidas do próprio gato (0 = chão do pedestal, 103 = ponta da orelha). m = 1 é o da esquerda, que acena com a pata
# esquerda dele, e m = -1 o da direita, espelhado, que acena com a direita. A pintura é um desenho chapado visto de frente; volume e luz vêm do Blender.
PRATA = dict(color='#e3e9f4', rough=.2, metal=.8, glow='#a9bbe0', power=.12)
GATOS = {
    'e': dict(m=1, traco='#241a26', orelha='#e0202f', mancha='#ffc02a', miolo='#241a26', iris='#ffbe2c', nariz='#ff6f93', bochecha='#ff9db4', almofada='#ff86a8', unha='#e79a12',
              coleira=dict(color='#dc1a2e', rough=.3), metal=GOLD, lenco=('#ff9cbc', '#ffc23a', '#e0202f', '#fff4f0')),
    'd': dict(m=-1, traco='#1c2a6e', orelha='#8a4be0', mancha='#41c56c', miolo='#2358dc', iris='#ffd42e', nariz='#9b63e8', bochecha='#c9b2ff', almofada='#a27cf0', unha='#9aa7bd',
              coleira=dict(color='#7a3bd8', rough=.3), metal=PRATA, lenco=('#3f8df0', '#ffd42e', '#41c56c', '#f3ecff')),
}
K, LX, TOPO, PE_ = 20, 48, 118, -4                                       # pintura: pontos por medida, meia largura, alto e baixo
QUADRO, PIVO = (-64, 64, -68, 120), (-6, 46)                             # recorte (x0, x1, z0, z1) do gato e o ombro (y, z) onde a pata dobra
ACENO = {'e': (0, 48, 28, 116), 'd': (-16, 48, 28, 116)}                 # recorte do aceno, medido para o lado da pata; no da direita a sombra dela corre pela coleira
# O outro braço: o da esquerda dobra para fora e segura o martelo ao lado do rosto; o da direita abraça o peixe na frente da barriga.
BRACO = {'e': dict(tubo=([(-17, -4, 46), (-29, -9, 34), (-35, -19, 34), (-36.4, -26, 41)], [8.6, 8.2, 7.4, 6.6]), mao=((-36.6, -28, 43.6), (7.2, 6.4, 6.8)), unhas=(-36.8, 45.4, 49), mancha=(-27.4, 31, 4.6, 5.8, -30)),
         'd': dict(tubo=([(-19, -6, 47), (-29.5, -13, 38), (-24, -28, 30), (-16, -35, 30)], [8.6, 8.4, 7.6, 7.2]), mao=((-14.4, -37, 30.4), (7.8, 6.6, 6.8)), unhas=(-14.4, 28.6, 32.6), mancha=(-31, 40.5, 4.4, 6.4, 24))}
PASSOS, DOBRA = 14, 40                                                   # quadros do aceno e quanto a pata desce para a frente, em graus


class Pintura:
    """Papel pintado visto de frente, em medidas do gato."""
    def __init__(self, cor, m):
        from PIL import Image, ImageDraw
        self.im, self.m = Image.new('RGB', (2 * LX * K, (TOPO - PE_) * K), cor), m
        self.d = ImageDraw.Draw(self.im)

    def p(self, x, z):
        return (self.m * x + LX) * K, (TOPO - z) * K

    def area(self, pts, cor, macio=0.):
        from PIL import Image, ImageDraw, ImageFilter
        pts = [self.p(*q) for q in pts]
        if not macio:
            return self.d.polygon(pts, fill=cor)
        v = Image.new('L', self.im.size)
        ImageDraw.Draw(v).polygon(pts, fill=255)
        self.im.paste(cor, (0, 0), v.filter(ImageFilter.GaussianBlur(macio * K)))

    def oval(self, x, z, rx, rz, cor, gira=0., macio=0.):
        c, s = cos(radians(gira)), sin(radians(gira))
        self.area([(x + rx * cos(a) * c - rz * sin(a) * s, z + rx * cos(a) * s + rz * sin(a) * c) for a in (tau * i / 72 for i in range(72))], cor, macio)

    def traco(self, pts, grosso, cor, reto=False):
        """Pincelada de pontas redondas; grosso pode ser uma lista (afina e engorda)."""
        from clay import curve
        if not reto:
            pts = [q[:2] for q in curve([(*q, 0) for q in pts], 14)]
        grosso = grosso if isinstance(grosso, (list, tuple)) else (grosso, grosso)
        n = len(pts) - 1
        for i in range(n):
            passos = max(2, int(((pts[i + 1][0] - pts[i][0]) ** 2 + (pts[i + 1][1] - pts[i][1]) ** 2) ** .5 * 9))
            for j in range(passos + 1):
                t = (i + j / passos) / n * (len(grosso) - 1)
                k = min(int(t), len(grosso) - 2)
                r = (grosso[k] + (grosso[k + 1] - grosso[k]) * (t - k)) / 2 * K
                x, z = self.p(*(pts[i][q] + (pts[i + 1][q] - pts[i][q]) * j / passos for q in (0, 1)))
                self.d.ellipse((x - r, z - r, x + r, z + r), fill=cor)

    def veste(self, nome, v, f, rough=.22, coat=.5, glow=0.):
        """Malha com esta pintura projetada de frente."""
        v, f = np.asarray(v, float), np.asarray(f)
        malha = bpy.data.meshes.new(nome)
        malha.from_pydata(v.tolist(), [], f.tolist())
        malha.polygons.foreach_set('use_smooth', [True] * len(malha.polygons))
        uv = np.stack([(v[:, 0] + LX) / (2 * LX), (v[:, 2] - PE_) / (TOPO - PE_)], 1)
        malha.uv_layers.new(name='uv').data.foreach_set('uv', uv[f.ravel()].astype('float32').ravel())
        foto = bpy.data.images.new(nome, *self.im.size)
        cor = np.ones((*self.im.size[::-1], 4), 'float32')
        cor[..., :3] = np.asarray(self.im)[::-1] / 255.
        foto.pixels.foreach_set(cor.ravel())
        m = bpy.data.materials.new(nome)
        m.use_nodes = True
        no, casca = m.node_tree.nodes.new('ShaderNodeTexImage'), m.node_tree.nodes['Principled BSDF']
        no.image, no.extension = foto, 'EXTEND'
        m.node_tree.links.new(no.outputs['Color'], casca.inputs['Base Color'])
        casca.inputs['Roughness'].default_value = rough
        casca.inputs['Coat Weight'].default_value, casca.inputs['Coat Roughness'].default_value = coat, .12
        if glow:
            m.node_tree.links.new(no.outputs['Color'], casca.inputs['Emission Color'])
            casca.inputs['Emission Strength'].default_value = glow
        malha.materials.append(m)
        malha.update()
        o = bpy.data.objects.new(nome, malha)
        bpy.context.collection.objects.link(o)
        return o


BRANCO = '#faf9f8'


def flor(t, x, z, r, cor, meio):
    for i in range(5):
        a = tau * i / 5 + pi / 2
        t.oval(x + r * .62 * cos(a), z + r * .62 * sin(a), r * .46, r * .46, cor)
    t.oval(x, z, r * .34, r * .34, meio)


def neko(path, lado):
    """O gato no pedestal, de pata erguida e com tudo na mão; ao lado dele no disco, o recorte de cada passo do aceno (-aceno-01...)."""
    from mathutils import Matrix
    from clay import Clay
    reset()
    g, passo = GATOS[lado], float(os.environ.get('PASSO', .5))
    m, braco = g['m'], BRACO[lado]
    P = lambda x, y, z: (m * x, y, z)
    # pintura do corpo
    t = Pintura(BRANCO, m)
    for q in (-1, 1):
        t.area([(q * 14.6, 90.6), (q * 25.8, 88.4), (q * 22.7, 101.6)], g['orelha'])
    t.oval(-5.4, 95.4, 7.6, 5.2, g['mancha'], 10)                        # manchas no alto da cabeça
    t.oval(4.6, 96.4, 5, 3.6, g['miolo'], -10)
    for x, z, rx, rz, gira in ((25.4, 17, 5.8, 8, -8), braco['mancha']):      # coxa e cotovelo
        t.oval(x, z, rx, rz, g['mancha'], gira)
        t.oval(x + .3, z, rx * .52, rz * .56, g['miolo'], gira)
    for q in (-1, 1):
        t.oval(q * 17.4, 69.2, 4.6, 3., g['bochecha'], macio=1.1)
        t.oval(q * 10.4, 77, 5.7, 6.5, g['traco'])
        t.oval(q * 10.4, 76.6, 4.9, 5.7, g['iris'])
        t.oval(q * 10.2, 77, 4., 5.1, g['traco'])
        t.oval(q * 10.2 - m * 1.4, 79.2, 1.55, 1.85, '#ffffff')          # o brilho fica do mesmo lado nos dois olhos
        t.oval(q * 10.2 + m * 1.5, 74.4, .8, .9, '#ffffff')
        t.traco([(q * 4.6, 79.6), (q * 8.4, 83.6), (q * 13.4, 83.4), (q * 17.6, 79.8)], [.5, 1.3, 1.3, .5], g['traco'])
        t.traco([(q * 7, 88), (q * 10, 89.2), (q * 13, 88.4)], [.5, 1.2, .5], g['traco'])
        for a, b in (((15.8, 72.6), (26, 75.2)), ((16, 70), (26.6, 70)), ((15.6, 67.4), (25.4, 64.8))):
            t.traco([(q * a[0], a[1]), (q * (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .4), (q * b[0], b[1])], [.7, .6, .25], g['traco'])
        t.traco([(0, 68.4), (q * 1.4, 66.4), (q * 3.8, 66.2), (q * 5.6, 68)], [.9, .9, .9, .6], g['traco'])
        for k in (-1, 0, 1):                                             # unhas dos pés
            t.traco([(q * 15 + k * 3.7, 2.4), (q * 15 + k * 3.7, 6.4)], [1.3, .8], g['unha'], True)
    t.area([(-2.7, 72.4), (2.7, 72.4), (.6, 69.4), (-.6, 69.4)], g['nariz'])
    t.oval(0, 71.8, 2.8, 1.3, g['nariz'])
    x, z0, z1 = braco['unhas']
    for k in (-1, 0, 1):
        t.traco([(x + k * 3.5, z0 + abs(k) * .6), (x + k * 3.4, z1)], [1.3, .8], g['unha'], True)
    fundo, beira, uma, outra = g['lenco']                                # lencinho no peito
    meia = lambda rx, rz: [(rx * cos(a), 56 - rz * sin(a)) for a in (pi * i / 40 for i in range(41))]
    t.area(meia(21, 21.5), beira)
    t.area(meia(19.4, 19.8), fundo)
    for x, z, r, c in ((-12.4, 47.4, 4.2, outra), (12.8, 47, 4.2, uma), (0, 40.6, 4.4, outra), (-6.6, 42, 2.4, uma), (7.4, 42.6, 2.6, outra)):
        flor(t, x, z, r, c, beira)
    c = Clay()
    c.ball(P(0, 3, 27), (25, 19, 29), BRANCO)
    c.ball(P(0, -3, 43), (19, 14.5, 17), BRANCO, 8)
    for q in (-1, 1):
        c.ball(P(q * 19.5, -5, 14), (13, 15, 14), BRANCO, 5)
        c.ball(P(q * 15, -21, 4.8), (8.4, 9, 5), BRANCO, 1.6)
        c.ball(P(q * 11, -10, 70.5), (14.4, 13, 11.4), BRANCO, 9)
        c.cone(P(q * 18.4, -4, 87), P(q * 22.8, -4, 103), 8.4, 1.6, BRANCO, 1.4, flat=.55)
        c.ball(P(q * 20.6, -14.6, 93), (5.6, 8, 8.6), None, 1, cut=True)
        c.ball(P(q * 4, -25.4, 68.2), (5., 4., 4.), BRANCO, 3)
    c.ball(P(0, -5, 76), (26, 21, 21.4), BRANCO, 5)
    c.tube([P(*q) for q in braco['tubo'][0]], braco['tubo'][1], BRANCO, 2.4)
    c.ball(P(*braco['mao'][0]), braco['mao'][1], BRANCO, 1.4)
    t.veste('corpo', *c.mesh(passo)[:2])
    # a pata que acena, com as almofadinhas à mostra
    t = Pintura(BRANCO, m)
    t.oval(36.4, 73, 5.2, 8.4, g['mancha'])
    t.oval(36.6, 73, 2.8, 5, g['miolo'])
    t.oval(34.4, 99.8, 4.9, 3.9, g['almofada'])
    t.oval(32, 98.8, 2.5, 2.5, g['almofada'])
    t.oval(36.8, 98.8, 2.5, 2.5, g['almofada'])
    for x, z, gira in ((28, 104, 24), (32.1, 107, 8), (36.7, 107, -8), (40.8, 104, -24)):
        t.oval(x, z, 1.75, 2.3, g['almofada'], gira)
    c = Clay()
    c.tube([P(10, 2, 41), P(25, -5, 45), P(33.4, -11, 58), P(35, -12, 76), P(34.4, -14, 94)], [8, 9.4, 9, 8, 7.8], BRANCO)
    c.ball(P(34.4, -16, 102.4), (10, 8.8, 9.6), BRANCO, 3)
    for x, z in ((27.8, 105.8), (32, 108.8), (36.8, 108.8), (41, 105.8)):
        c.ball(P(x, -17.4, z), (3.1, 5.6, 3.7), BRANCO, 1.6)
    pata = t.veste('pata', *c.mesh(passo)[:2])
    # coleira e guizo
    s = {n: Mesh() for n in ('coleira', 'metal', 'fenda')}
    volta = [P(20.6 * cos(a), -4 - 15.6 * sin(a), 55.4 - 2.2 * sin(a)) for a in (pi * i / 30 for i in range(31))]
    for a, b in zip(volta, volta[1:]):
        s['coleira'].beam(a, b, 2.9, 2.9, 16)
        for z in (-2.7, 2.7):
            s['metal'].beam((a[0], a[1] - .9, a[2] + z), (b[0], b[1] - .9, b[2] + z), .75, .75, 8)
    s['metal'].ball(P(0, -23.4, 49.6), 5.1, 36)
    s['metal'].lathe([(5.2, .9), (5.8, .5), (5.8, -.5), (5.2, -.9)], *P(0, -23.4, 0)[:2], 36, z=49.8)
    s['fenda'].beam(P(0, -28.2, 47.2), P(0, -26.6, 45), .8, .8, 8)
    s['fenda'].ball(P(0, -28.4, 47.6), 1.1, 12)
    for n, look in (('coleira', g['coleira']), ('metal', g['metal']), ('fenda', dict(color=g['traco'], rough=.6))):
        s[n].make(n, material(n, **look))
    for coisa in ((martelo, koban) if lado == 'e' else (peixe, cristal)):    # na mão, o objeto que contrasta com as cores do gato (pedido do dono); na base, o dele
        coisa(P, g, passo)
    pedestal()
    ambient('#dce8ff', '#fff1ee', .82)
    light('SUN', (-420, -430, 420), (0, 0, 0), '#fff6e6', 2.05, .12)
    light('SUN', (420, -160, 200), (0, 0, 0), '#ffd3de', .42, .12)
    fino = 3.75 * float(os.environ.get('HI', 1.5)) / 1.5                  # pontos por medida: o triplo do que aparece na cena (GATO, em fundos.py)
    def foto(nome, quadro):
        x0, x1, z0, z1 = quadro
        x0, x1 = sorted((m * x0, m * x1))
        alvo = ((x0 + x1) / 2, 0, (z0 + z1) / 2)
        shoot(path.with_name(f'{path.stem}{nome}.png'), (round((x1 - x0) * fino), round((z1 - z0) * fino)), (alvo[0], -900, alvo[2]), alvo, ortho=x1 - x0, samples=32)
    foto('', QUADRO)
    y, z = PIVO
    for k in range(1, PASSOS):
        vira = radians(DOBRA) * (1 - cos(pi * k / (PASSOS - 1))) / 2
        pata.matrix_world = Matrix.Translation((0, y, z)) @ Matrix.Rotation(vira, 4, 'X') @ Matrix.Translation((0, -y, -z))
        foto(f'-aceno-{k:02d}', ACENO[lado])


def pedestal():
    """Pedestal de pedra: laje, moldura, duas fiadas de blocos grandes e a base."""
    from mathutils import Matrix
    laje, blocos = Mesh(), Mesh()
    laje.box(-44, 44, -46, 26, -8, 0)
    laje.box(-41.5, 41.5, -43, 24, -11.5, -8)
    blocos.box(-38.5, 38.5, -44, 18, -48, 0)                             # as juntas contam daqui: nenhuma cai na quina
    laje.box(-42.5, 42.5, -44, 25, -66, -57.5)
    laje.make('laje', material('laje', '#ebe7ec', .8, mottle=.45, second='#b9b2c4', scale=.12))
    blocos.make('blocos', material('blocos', '#d6d1da', .85, second='#b5aec1', brick=(44, 23), joint='#7b738f'), Matrix.Translation((0, 4, -11.5)))


def peixe(P, g, passo):
    """Um tai vermelho na mão."""
    from clay import Clay
    t = Pintura('#ee2f45', g['m'])
    t.traco([(-20, 19.6), (-8, 18.6), (4, 22.4), (13, 26.6)], [3, 6.4, 6.4, 3], '#ffb6c4')
    for k, (x, z) in enumerate((x, z) for x in (-13, -8, -3) for z in (24.4, 29, 33.6)):
        t.traco([(x - 1.2 + z * .1, z + 2.1), (x + 1. + z * .1, z), (x - 1.2 + z * .1, z - 2.1)], .75, '#b3142c')
    t.traco([(4.4, 38), (6.6, 32.6), (5.6, 26)], [.6, 1.1, .6], '#a81028')
    t.oval(10.6, 33.8, 2.5, 2.6, '#ffffff')
    t.oval(10.9, 33.8, 1.5, 1.7, '#241a26')
    t.oval(10.5, 34.5, .5, .5, '#ffffff')
    for a, b in (((-26, 21.6), (-34, 21.4)), ((-25, 18.6), (-29.4, 12)), ((-26.4, 20), (-32.6, 16.6)), ((-9, 36), (-10, 41)), ((-4, 37), (-4, 42)), ((1, 38), (2, 42.4))):
        t.traco([a, b], [1.1, .6], '#ffc23a', True)
    c = Clay()
    c.tube([P(-23, -28, 22.4), P(-13, -29, 25.4), P(0, -29.6, 29), P(12, -29.6, 32)], [3.4, 8.2, 9, 6.2], '#ee2f45', 0)
    c.tube([P(-21, -28, 22.6), P(-30, -28, 20.6), P(-38, -28, 21.6)], [2.8, 4.6, 1.6], '#ee2f45', 2, flat=.45)
    c.tube([P(-21, -28, 22.6), P(-27, -28, 15.6), P(-31, -28, 9)], [2.8, 4.6, 1.6], '#ee2f45', 2, flat=.45)
    c.tube([P(-13, -29, 33), P(-4, -29, 39.6), P(5, -29, 39)], [2, 4, 1.4], '#ee2f45', 1.6, flat=.4)
    c.tube([P(16.4, -30.6, 32), P(18.6, -31, 32.4)], [2.6, 2.2], '#ee2f45', 1)
    t.veste('peixe', *c.mesh(passo)[:2], rough=.2)


def koban(P, g, passo):
    """A moeda oval de ouro na base, com 千万両 (dez milhões de ryō)."""
    x, z, rx, rz, gira = 8.4, 13.2, 9.8, 13.2, radians(-13)
    U_ = lambda u, v: (x + u * cos(gira) - v * sin(gira), z + u * sin(gira) + v * cos(gira))
    t = Pintura('#ffc02c', g['m'])
    for i in range(-6, 7):
        t.traco([U_(-9, i * 2), U_(9, i * 2)], .35, '#e89a14', True)
    letra = {'千': [[(.74, .98), (.5, .9), (.22, .84)], [(.02, .56), (.98, .56)], [(.5, .88), (.5, 0)]],
             '万': [[(.04, .9), (.96, .9)], [(.42, .9), (.4, .56), (.08, .02)], [(.4, .6), (.84, .6), (.8, .16), (.6, .06)]],
             '両': [[(.04, .94), (.96, .94)], [(.14, 0), (.14, .68), (.87, .68), (.87, .04), (.76, .08)], [(.5, .94), (.5, .32)], [(.32, .52), (.32, .3), (.69, .3), (.69, .52)]]}
    for k, nome in enumerate('千万両'):
        for risco in letra[nome]:
            t.traco([U_((u - .5) * 8.6, 9.6 - 6.8 * k - (1 - v) * 5.8) for u, v in risco], 1.15, '#241a26', True)
    borda = [U_(rx * cos(a), rz * sin(a)) for a in (tau * i / 64 for i in range(64))]
    v = [P(a, -40, b) for a, b in borda] + [P(x, -40.6, z)] + [P(a, -36.6, b) for a, b in borda]
    f = [(64, i, (i + 1) % 64) for i in range(64)] + [((i + 1) % 64, i, 65 + i) for i in range(64)] + [((i + 1) % 64, 65 + i, 65 + (i + 1) % 64) for i in range(64)]
    if g['m'] < 0:
        f = [q[::-1] for q in f]
    t.veste('koban', v, f, rough=.28, coat=.3, glow=.06)
    aro = Mesh()
    for a, b in zip(borda, borda[1:] + borda[:1]):
        aro.beam(P(a[0], -40, a[1]), P(b[0], -40, b[1]), 1.05, 1.05, 10)
    aro.make('aro', material('aro', **GOLD))


def martelo(P, g, passo):
    """O uchide no kozuchi, o martelo da fortuna: um barril dourado de cintas roxas num cabo reto, de pé na mão, com a tampa virada para quem olha."""
    from mathutils import Matrix
    m = g['m']
    s = {n: Mesh() for n in ('amarelo', 'roxo', 'aros', 'tampa', 'joia', 'cabo')}
    raio = lambda z: 11.6 - 1.9 * (z / 12.5) ** 2
    s['amarelo'].lathe([(raio(z), z) for z in (-12.5 + 25 * i / 16 for i in range(17))], 0, 0, 56)
    for q in (-1, 1):
        def volta(nome, *perfil):
            s[nome].lathe([(r, q * z) for r, z in perfil][::q], 0, 0, 56)
        for nome, z0, z1, sai in (('roxo', 6.6, 10.8, .9), ('aros', 5.7, 6.8, 1.1)):
            volta(nome, (raio(z0) - .4, z0), (raio(z0) + sai, z0 + .3), (raio(z1) + sai, z1 - .3), (raio(z1) - .4, z1))
        volta('roxo', (9.9, 12.2), (10.1, 13.2), (8.3, 13.2), (8.1, 12.4))
        volta('tampa', (8.4, 12.6), (.01, 12.6))
        volta('aros', (5, 12.5), (5, 13.4), (3.8, 13.6), (3.6, 12.6))
        s['joia'].ball((0, 0, q * 12.4), 3.8, 28)
    s['cabo'].lathe([(2.9, -9), (2.7, -25)], 0, 0, 24)                   # acaba dentro da mão
    looks = dict(amarelo=dict(color='#ffc928', rough=.28), roxo=dict(color='#7a3bd8', rough=.3), aros=PRATA, tampa=dict(color='#ffe79a', rough=.35), joia=dict(color='#2f74ee', rough=.15), cabo=dict(color='#6a31c4', rough=.35))
    pega = Matrix.Translation(P(-42.8, -28, 66)) @ Matrix.Rotation(-m * radians(12), 4, 'Y')      # inclinado para fora, para não encostar no rosto
    deita = pega @ Matrix.Rotation(m * radians(38), 4, 'Z') @ Matrix.Rotation(radians(90), 4, 'Y')
    for n in s:
        s[n].make(n, material(n, **looks[n]), pega if n == 'cabo' else deita)


def cristal(P, g, passo):
    """A bola de cristal na base, numa almofada: vidro azulado, com a luz desenhada."""
    m, x, z, r = g['m'], 3.4, 13.6, 10
    almofada = Mesh()
    almofada.lathe([(.1, 0), (9.4, .3), (11, 2.4), (9.6, 4.6), (4, 5.4), (.1, 5.2)], *P(x, -34, 0)[:2], 48)
    almofada.make('almofada', material('almofada', color='#7a3bd8', rough=.3))
    borla = Mesh()
    borla.lathe([(11.1, 1.8), (11.7, 2.4), (11.1, 3)], *P(x, -34, 0)[:2], 48)
    borla.make('borla', material('borla', **PRATA))
    t = Pintura('#6f9df5', m)
    for k in range(26):
        q = k / 25
        a, b = (0x5f, 0x8c, 0xf0), (0xf2, 0xf9, 0xff)
        t.oval(x + m * 1.6 * q, z - 2.4 * q, r * 1.05 * (1 - q * .82), r * 1.05 * (1 - q * .82), '#%02x%02x%02x' % tuple(round(u + (v - u) * q ** 1.2) for u, v in zip(a, b)))
    t.traco([(x - m * 7, z + 1.6), (x - m * 6, z + 5), (x - m * 2.8, z + 7.4)], [1.2, 2.4, 1.2], '#ffffff')
    t.oval(x + m * 5.4, z - 5.4, 1.5, 1., '#ffffff', 40 * m)
    for a in range(4):
        u, v = cos(pi * a / 2), sin(pi * a / 2)
        t.traco([(x + m * 1.6, z - 1), (x + m * 1.6 + 4.6 * u, z - 1 + 4.6 * v)], [1.3, .15], '#ffffff', True)
    bola = Mesh()
    bola.ball(P(x, -35, z), r, 72)
    t.veste('cristal', bola.v, bola.f, rough=.04, coat=1., glow=.22)


def neko_e(path):
    neko(path, 'e')


def neko_d(path):
    neko(path, 'd')
