"""O castelo do Parque Real: conto de fadas com desenho próprio (o da Disney é marca registrada: nada das torres, do relógio nem do arco de luz dele).

Medidas da casa: x a partir do eixo, y para o fundo e z a partir do chão. CASA leva para a cena.
"""
from oficina import *
from scipy.interpolate import PchipInterpolator

EIXO, PE, S = 666, 472, .97
CASA = lambda x, y, z: (EIXO + S * x, S * y, U(PE) + S * z)
PEDRA = dict(aspero=.72, quina=.55, fundo=.8, alcance=11, relevo=.4)
TINTAS = dict(
    pedra=dict(cor='#fffaf6', outra='#fff0e6', blocos=(15, 7.6, .34), junta='#dcbcc4', fresta='#a684dc', **PEDRA),
    longe=dict(cor='#f2e8ff', outra='#e4d8fa', blocos=(13, 7, .34), junta='#bfa8dc', fresta='#8a72d4', **PEDRA),
    guarnicao=dict(cor='#ffffff', aspero=.45, verniz=.15, quina=.6, fresta='#a684dc', fundo=.75, alcance=7),
    telha=dict(cor='#2c78ff', aspero=.32, verniz=.5, quina=.2, fresta='#2a22a0', fundo=.55, alcance=4),
    forro=dict(cor='#1b3fb4', aspero=.6),
    ouro=OURO,
    espigao=dict(OURO, aspero=.46, cor='#e2a02c'),                        # a quina do telhado pega o sol de frente: ouro fosco, para não virar um fio branco
    estrela=dict(cor='#ffc93c', metal=.35, aspero=.3, verniz=.5, quina=.35, luz='#ffb020', forca=.12),
    vidro=dict(cor='#000000', vitral=('#fff0a8', '#ff9d2e', 1.5)),
    porta=dict(cor='#000000', vitral=('#fff3b8', '#ffa234', 1.7)),
    chumbo=dict(cor='#8a4a1c', metal=.4, aspero=.45, quina=.2),
    escuro=dict(cor='#7a3a5a', aspero=.7),
    lampada=dict(cor='#fff2c8', luz='#ffd486', forca=5., quina=0),
    pano=dict(cor='#d3122f', aspero=.55, veludo=.35, quina=.5, fresta='#7a0a4a', fundo=.5),
    esmalte=dict(cor='#1f4fe0', aspero=.25, verniz=.8, quina=.4))
_t = [(0, 1.), (.045, .905), (.11, .80), (.21, .675), (.35, .525), (.52, .37), (.7, .225), (.86, .105), (1., .02)]
CHAPEU = PchipInterpolator(*zip(*_t))                                    # beira aberta e ponta fina, como chapéu de bruxa


class Castelo:
    def __init__(self, semente=5):
        self.m, self.lampadas, self.mastros, self.sorte = Pecas(), [], [], np.random.default_rng(semente)

    def fileiras(self, nome, ponto, comprimento, conta, passo, ate, some=lambda s, f: False):
        """Telhas de ponta redonda em fileiras desencontradas. ponto(s, f) dá o lugar e a normal, com s subindo e f de 0 a 1 de lado a lado."""
        a = np.array([-1, -.55, 0, .55, 1.])
        i = 0
        while i * passo < ate:
            s0, n = i * passo, conta(i * passo)
            for k in range(-1, n + 1):
                f0 = (k + .5 + .5 * (i % 2)) / n
                if some(s0, f0):
                    continue
                p = []
                for b in (0, .5, 1.):
                    s = s0 + passo * 1.7 * (1 - b) + passo * .5 * np.abs(a) ** 2.4 * b
                    for q, sq in zip(a, s):
                        lugar, normal = ponto(min(sq, comprimento), f0 + q * .5 / n * .98)
                        p.append(lugar + normal * (.1 + .85 * b + .5 * (1 - q * q) * b))
                for q, sq in zip(a, s):
                    lugar, normal = ponto(min(sq, comprimento), f0 + q * .5 / n * .98)
                    p.append(lugar - normal * .1)
                g = self.sorte.normal(0, 1, 3)
                tom = np.clip(np.array([1.02 + .22 * g[1], 1. + .1 * g[0] + .05 * g[1], 1. + .06 * g[0]]), .55, 1.5)
                self.m[nome].soma(p, [(l * 5 + c, l * 5 + c + 1, l * 5 + c + 6, l * 5 + c + 5) for l in range(3) for c in range(4)], None, tom)
            i += 1

    def telhado(self, cx, cy, z, R, h, passo=4.5, largo=5.3, bandeira=False, ponteira=1.):
        """Telhado em cone: forro, telhas, calha de ouro com lâmpadas e ponteira."""
        t = np.linspace(0, 1, 500)
        r, alt = R * CHAPEU(t), h * t
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(alt)))])
        dr, dz = np.gradient(r, s), np.gradient(alt, s)
        def ponto(q, f):
            a = tau * f
            c, e = cos(a), sin(a)
            rr, zz, nr, nz = (np.interp(q, s, k) for k in (r, alt, dz, -dr))
            return np.array((cx + rr * c, cy + rr * e, z + zz)), np.array((nr * c, nr * e, nz))
        corte = s[-1] * .9
        self.m['forro'].gira([(max(.2, a - .6), b) for a, b in zip(r[::12], alt[::12])], cx, cy, 48, z)
        self.fileiras('telha', ponto, s[-1], lambda q: max(7, round(tau * np.interp(q, s, r) / largo)), passo, corte, lambda q, f: sin(tau * f) > .35)
        m = self.m['ouro']
        m.gira([(R - 4, -3.4), (R + .2, -3.1), (R + 1.3, -1.9), (R + 1.3, -.9), (R + .4, .1), (R - 1.5, .5)], cx, cy, 96, z)
        self.m['guarnicao'].gira([(R * .6, -3.2), (R - 1, -3.2)], cx, cy, 64, z)
        rc, zc = np.interp(corte, s, r), z + np.interp(corte, s, alt)
        topo = z + h + 3
        m.gira([(rc + .3, zc - .8), (rc + 1.5, zc - .3), (rc + 1.6, zc + .7), (rc + .5, zc + 1.4), (rc * .72, zc + (topo - zc) * .55), (.9, topo)], cx, cy, 32)
        e = ponteira
        m.gira([(.8, topo - 1), (1.9 * e, topo), (.9, topo + .9)], cx, cy, 24)
        m.bola((cx, cy, topo + 3.1 * e), 2.7 * e, 24)
        m.gira([(1.3 * e, topo + 5.2 * e), (1.5 * e, topo + 6 * e), (.75 * e, topo + 6.8 * e), (.18, topo + (22 if bandeira else 15) * e)], cx, cy, 16)
        n = max(9, 2 * round(pi * R / 11) + 1)
        for a in np.linspace(-pi / 2 - 1.3, -pi / 2 + 1.3, n):
            self.lampada(cx + (R + 1.9) * cos(a), cy + (R + 1.9) * sin(a), z - 2., 1.35)
        if bandeira:
            self.mastros.append(CASA(cx, cy, topo + 21 * e))

    def lampada(self, x, y, z, r=1.3):
        self.m['lampada'].bola((x, y, z), r, 14)
        self.lampadas.append(CASA(x, y - r, z))

    def janela(self, P, w, h, peitoril=True, grade=2, borda=2.3, vidro_='vidro'):
        """Vão aceso com guarnição de pedra, filete de ouro, caixilho e peitoril."""
        m = self.m
        vidro(m[vidro_], P, w, h, .3)
        a = arco(w, h)
        varre(m['ouro'], P, a, [(-.15, .2), (-.15, 1.5), (.55, 1.9), (.75, 1.2)])
        varre(m['guarnicao'], P, a, [(.6, .1), (.6, 1.5), (1., 2.1), (borda - .3, 2.1), (borda, 1.6), (borda, -.6)])
        g = max(.28, w * .085)
        bloco(m['chumbo'], P, -g, g, 0, h + w * .97, .3, .95)
        for k in range(1, grade + 1):
            v = (h + w * .25) * k / (grade + .15)
            meia = w if v <= h else sqrt(max(0, w * w - (v - h) ** 2))
            bloco(m['chumbo'], P, -meia, meia, v - g * .8, v + g * .8, .3, .85, 4)
        bloco(m['guarnicao'], P, -1.1, 1.1, h + w + .5, h + w + borda + 1., 1., 2.9)
        if peitoril:
            bloco(m['guarnicao'], P, -w - borda - .9, w + borda + .9, -2.3, 0, -.5, 3.2, 6)

    def estrela(self, P, r, d0=0., d1=2.2):
        """Estrela de ouro facetada."""
        pontas = [((r if i % 2 == 0 else r * .46) * sin(tau * i / 10), (r if i % 2 == 0 else r * .46) * cos(tau * i / 10)) for i in range(10)]
        self.m['estrela'].soma([P(0, 0, d1)] + [P(a, b, d0 + .5) for a, b in pontas] + [P(a, b, d0 - .5) for a, b in pontas],
                            [(0, 1 + (i + 1) % 10, 1 + i) for i in range(10)] + [(1 + i, 1 + (i + 1) % 10, 11 + (i + 1) % 10, 11 + i) for i in range(10)])

    def dentes(self, P, u0, u1, v, n, alto=5.4, fora=3.2, meia=1.2):
        """Fila de mãos-francesas que segura uma beirada."""
        for u in np.linspace(u0, u1, n):
            perfilado(self.m['guarnicao'], P, meia, [(-.6, v), (.5, v + .3), (fora * .62, v + alto * .45), (fora, v + alto * .8), (fora, v + alto), (-.6, v + alto)], u)

    def torre(self, cx, cy, r, z, h, pedra='pedra', vaos=(), pe=0., bandeira=False, cordoes=(), luzes=True):
        """Torre redonda: rodapé, corpo de blocos, galeria acesa sobre mãos-francesas e telhado."""
        m = self.m
        g = r * 1.24 + .6                                                 # raio da galeria
        corpo = [(r + 3.4, -3), (r + 3.4, 6), (r + 1.2, 9.5)] if not pe else []
        m[pedra].gira(corpo + [(r + .5, pe or 10), (r, z - 25)], cx, cy, 80)
        anel = lambda q, alt, gordo=1.5: m['guarnicao'].gira([(q - .6, alt - gordo), (q + gordo * .8, alt - gordo * .8), (q + gordo * 1.15, alt), (q + gordo * .8, alt + gordo * .8), (q - .6, alt + gordo)], cx, cy, 80)
        if not pe:
            anel(r + 1.1, 10.4, 1.3)
        for alt in cordoes:
            anel(r + .1, alt)
        n = 2 * round(pi * r / 5.6)
        for k in range(n):
            a = -pi / 2 + tau * (k + .5) / n
            if sin(a) < .3:
                self.dentes(cilindro(cx, cy, r, a), 0, 0, z - 25, 1, 6.6, g - r + .4)
        anel(g - .2, z - 17.6, 1.2)
        m[pedra].gira([(g, z - 18), (g, z - 2)], cx, cy, 80)
        n = 2 * max(4, round(pi * g / 9.5))
        for k in range(n):
            a = -pi / 2 + tau * k / n
            if sin(a) < .15:
                P, w = cilindro(cx, cy, g, a, z - 14.6), min(2.5, pi * g / n * .5)
                vidro(m['vidro'], P, w, 5.6, .2, 10)
                varre(m['guarnicao'], P, arco(w, 5.6, 10), [(0, .1), (0, .8), (.9, .9), (1., -.4)])
        for ang, alt, w, alto in vaos:
            self.janela(cilindro(cx, cy, r, -pi / 2 + ang, alt), w, alto)
        self.telhado(cx, cy, z, r * 1.52, h, bandeira=bandeira)

    def ameias(self, x0, x1, y, fundo, z, n, pedra='pedra'):
        """Parapeito com dentes e capa de pedra clara."""
        passo = (x1 - x0) / (n - .42)
        for i in range(n):
            a = x0 + i * passo
            self.m[pedra].caixa(a, a + passo * .58, y, y + fundo, z, z + 8.2)
            self.m['guarnicao'].caixa(a - .7, a + passo * .58 + .7, y - .7, y + fundo + .7, z + 8.2, z + 10.4, .72)

    def estandarte(self, cx, topo, y, w=11.5, alto=52):
        """Pano vermelho com barra de ouro e a estrela do parque, preso num varão."""
        m, c, l = self.m, 13, 15
        def grade(meia, sobe, d):
            g = []
            for i in range(l):
                t = i / (l - 1)
                g.append([(cx + meia * q, y - d - 1.1 * sin(pi * (q * 1.5 + .5) + t * 1.2) * t, topo - sobe - (alto - 2 * sobe) * t * (1 - .2 * abs(q))) for q in np.linspace(-1, 1, c)])
            return g
        m['ouro'].folha(grade(w + 1.8, -1.4, .6))
        m['pano'].folha(grade(w, 0, 1.2))
        P = plano(cx, y, topo)
        m['ouro'].tubo([P(-w - 5, 1, 2.2), P(w + 5, 1, 2.2)], 1.25, 12)
        for q in (-1, 1):
            m['ouro'].bola(P(q * (w + 5.4), 1, 2.2), 2.1, 16)
        self.estrela(plano(cx, y - 2.6, topo - alto * .42), 7.6)

    def monta(self):
        m, T = self.m, self.torre
        frente = lambda x, y, z=0.: plano(x, y, z)
        # Lá atrás, a torre grande e as duas que sobem com ela
        T(-2, 72, 26, 318, 128, 'longe', [(q, 270, 5.6, 13) for q in (-.72, 0, .72)] + [(q, 236, 5.6, 13) for q in (-.72, 0, .72)], 150, True, (262,))
        T(-50, 60, 15.5, 266, 84, 'longe', [(q, 222, 3.6, 10) for q in (-.75, 0, .75)], 120)
        T(48, 62, 17, 284, 88, 'longe', [(q, 240, 4., 11) for q in (-.72, 0, .72)] + [(0, 214, 4., 9)], 120)
        # O palácio: janelas altas, cornija com dentes, telhado de quatro águas e três mansardas
        m['pedra'].caixa(-82, 86, -8, 60, 0, 190)
        P = frente(2, -8)
        self.dentes(P, -80, 80, 178, 33, 6., 3.4, 1.1)
        m['guarnicao'].caixa(-87, 91, -12.4, 62, 184, 188.4)
        m['ouro'].caixa(-88, 92, -13.6, 62, 188.4, 191.6)
        m['guarnicao'].caixa(-83.4, 87.4, -9.6, 60, 129, 132)
        A, B, C, D = (np.array(p, float) for p in ((-86, -12, 191.4), (90, -12, 191.4), (54, 20, 243), (-50, 20, 243)))
        L = np.linalg.norm((D + C - A - B) / 2)
        normal = np.cross(B - A, D - A)
        normal /= np.linalg.norm(normal)
        ponto = lambda s, f: ((A + (D - A) * s / L) * (1 - f) + (B + (C - B) * s / L) * f, normal)
        largura = lambda s: np.linalg.norm((B - A) * (1 - s / L) + (C - D) * s / L)
        m['forro'].soma([p - normal * .8 for p in (A, B, C, D)] + [(-50, 60, 243), (54, 60, 243), (90, 60, 191.4), (-86, 60, 191.4)], [(0, 1, 2, 3), (3, 2, 5, 4), (1, 6, 5, 2), (0, 3, 4, 7)])
        self.fileiras('telha', ponto, L, lambda s: round(largura(s) / 6.2), 5.2, L - 2, lambda s, f: not 0 <= f <= 1)
        for a, b in ((A, D), (B, C)):
            m['espigao'].tubo([a, b], 1.5, 14)
        m['ouro'].tubo([D + (-1, 0, 0), C + (1, 0, 0)], 1.9, 12)
        for x in np.linspace(-48, 52, 15):                                # crista do telhado
            m['ouro'].gira([(.9, 0), (1.5, 2.4), (.5, 3.8), (.15, 6.4)], x, 20, 12, 244.4)
        for cx in (-33, 2, 37):
            Q = frente(cx, -14)
            m['pedra'].caixa(cx - 9, cx + 9, -14, 26, 190, 209)
            m['pedra'].soma([Q(-9, 209, 0), Q(9, 209, 0), Q(0, 222.5, 0)], [(0, 1, 2)])
            for q in (-1, 1):
                a, b, c, d = (np.array(p, float) for p in (Q(q * 12, 204.6, 2.4), Q(0, 224.6, 2.4), (cx, 26, 224.6), (cx + q * 12, 26, 204.6)))
                m['telha'].soma([a, b, c, d], [(0, 1, 2, 3)], None, (.92, .95, 1.))
                m['ouro'].tubo([Q(q * 12.4, 204, 2.6), Q(0, 225, 2.6)], 1.25, 10)
                m['ouro'].bola(Q(q * 12.4, 203.8, 2.6), 1.9, 14)
            m['ouro'].gira([(1.2, 0), (2., 1.6), (.8, 3), (.2, 8)], cx, -16, 16, 225)
            self.janela(frente(cx, -14, 195.6), 4.2, 8.6, borda=1.9)
        for cx in (-57, -27.5, 2, 31.5, 61):
            self.janela(frente(cx, -8, 141), 6.4, 21, grade=3)
        T(-86, 0, 18.5, 220, 86, vaos=[(q, 168, 4.4, 11) for q in (-.8, 0, .8)] + [(q, 132, 4.4, 11) for q in (-.8, 0, .8)], cordoes=(158,))
        T(93, 0, 20, 206, 82, vaos=[(q, 154, 4.8, 11) for q in (-.8, 0, .8)] + [(q, 117, 4.8, 11) for q in (-.8, 0, .8)], bandeira=True, cordoes=(144,))
        # O muro da frente, com o portão aceso, as duas torres dele e as duas das pontas
        for x0, x1 in ((-160, -36), (36, 170)):
            m['pedra'].caixa(x0, x1, -60, -40, 0, 88)
            m['guarnicao'].caixa(x0, x1, -64, -40, 86, 90)
            m['guarnicao'].caixa(x0, x1, -62, -40, 9, 12)
            m['pedra'].caixa(x0, x1, -63, -40, -3, 9)
            self.dentes(frente((x0 + x1) / 2, -60), -(x1 - x0) / 2 + 4, (x1 - x0) / 2 - 4, 80, round((x1 - x0) / 6.4), 6., 3.6)
        self.ameias(-121, -72, -63, 11, 90, 5)
        self.ameias(76, 128, -63, 11, 90, 5)
        self.portal()
        for cx, r, z, h, vaos in ((-55, 17, 144, 64, [(0, 98, 4., 11), (0, 56, 4., 11)]), (55, 17, 144, 64, [(0, 98, 4., 11), (0, 56, 4., 11)]), (-140, 19.5, 118, 68, [(q, 62, 4.6, 12) for q in (-.8, 0, .8)]), (148, 19.5, 118, 68, [(q, 62, 4.6, 12) for q in (-.8, 0, .8)])):
            T(cx, -60, r, z, h, vaos=vaos, cordoes=(90,) if z > 130 else (52,))
        for cx in (-97, 101):
            self.estandarte(cx, 74, -61)
        m['guarnicao'].caixa(-166, 176, -84, -40, -4, -.5)

    def portal(self):
        """A casa do portão: vão fundo com luz de dentro, aduelas, grade levantada e o brasão com a estrela."""
        m, y, w, h, topo, n = self.m, -78, 20, 46, 122, 18
        P = plano(0, y, 0)
        caminho = arco(w, h, n)
        fora = []
        for u, v, a, b in caminho:
            fora.append((-38 if u <= 0 else 38, v) if b == 0 else ((38 * a / max(abs(a), abs(b) * 38 / (topo - h)), min(topo, h + 38 * b / max(abs(a), abs(b) * 38 / (topo - h))))))
        meio = [k for k, (u, v, a, b) in enumerate(caminho) if b > 0]
        pts, faces = [], []
        for (u, v, a, b), (x, z) in zip(caminho, fora):
            pts += [P(u, v, 0), P(x, z, 0)]
        faces += [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(caminho) - 1)]
        base = len(pts)
        pts += [P(-38, topo, 0), P(38, topo, 0)]
        esq = max(i for i in range(len(fora)) if fora[i][0] <= -37.99)
        dir_ = min(i for i in range(len(fora)) if fora[i][0] >= 37.99)
        faces += [(2 * esq + 1, 2 * esq + 3, base), (2 * dir_ + 1, base + 1, 2 * dir_ - 1)]
        m['pedra'].soma(pts, faces)
        for lado in (-38, 38):
            m['pedra'].soma([(lado, y, -3), (lado, -40, -3), (lado, -40, topo), (lado, y, topo)], [(0, 1, 2, 3)], [(0, 0), (38, 0), (38, topo), (0, topo)])
        varre(m['longe'], P, caminho, [(0, 0), (0, -30)])                  # paredes do túnel
        vidro(m['porta'], P, w, h, -30, 18)
        for k in range(23):                                                # aduelas, uma maior e uma menor
            u0, u1 = k / 23, (k + .94) / 23
            total = 2 * h + pi * w
            def em(t):
                s = t * total
                if s < h:
                    return -w, s, -1., 0.
                if s < h + pi * w:
                    a = pi - (s - h) / w
                    return w * cos(a), h + w * sin(a), cos(a), sin(a)
                return w, total - s, 1., 0.
            grande = k % 2 == 0
            cam = [em(u0 + (u1 - u0) * q / 3) for q in range(4)]
            perfil = [(.2, -4), (.2, 1.6), (.8, 2.4), ((7.6 if grande else 5.8) - .5, 2.4), (7.6 if grande else 5.8, 1.6), (7.6 if grande else 5.8, -1)]
            varre(m['guarnicao'], P, cam, perfil)
            for c in (cam[0], cam[-1]):
                m['guarnicao'].soma([P(c[0] + c[2] * q, c[1] + c[3] * q, d) for q, d in perfil], [tuple(range(len(perfil)))])
        varre(m['ouro'], P, caminho, [(-.4, -4), (-.4, 1.2), (.1, 2.2), (.9, 2.4), (1.3, 1.6)])
        for u in np.linspace(-w * .8, w * .8, 7):                          # a grade levantada, com as pontas à mostra
            alto = h + sqrt(max(0, w * w - u * u))
            pe = h - 1
            m['chumbo'].tubo([P(u, alto + 1, -9), P(u, pe, -9)], .95, 8)
            m['ouro'].gira([(.1, -4.6), (1.4, -1.2), (1., .4)], u, y + 9, 10, pe)
        for v in (h + 4, h + 12):
            meia = sqrt(max(0, w * w - (v - h) ** 2))
            m['chumbo'].tubo([P(-meia, v, -9.6), P(meia, v, -9.6)], .95, 8)
        for q in (-1, 1):                                                  # lanternas do portão
            x = q * 31.5
            m['ouro'].tubo([P(x, 61, 0), P(x, 63.5, 4), P(x, 61, 7)], .8, 8)
            m['lampada'].gira([(1.5, 0), (2.5, 5.4)], x, y - 7, 12, 51.6)
            m['ouro'].gira([(.3, 48.4), (1.9, 50.6), (2.2, 51.8), (1.2, 51.8)], x, y - 7, 12)
            m['ouro'].gira([(3.2, 57), (3.2, 57.9), (1.2, 60.4), (.4, 61.6)], x, y - 7, 12)
        m['guarnicao'].caixa(-40, 40, y - 4, -40, topo - 4, topo)
        self.dentes(P, -34, 34, topo - 10, 12, 6., 3.6)
        self.ameias(-38, 38, y - 3, 12, topo, 7)
        Q = plano(0, y, 92)
        m['ouro'].gira([(0, 0), (12.6, 0), (13.4, .8), (13.4, 2.6), (12.4, 3.4), (11., 3.4), (10.6, 2.)], 0, 0, 64)
        ouro = m['ouro']                                                   # o disco nasce deitado: fica de pé na parede
        d = ouro.v[-1]
        ouro.v[-1] = np.stack([d[:, 0], y - d[:, 2], 92 + d[:, 1]], 1)
        m['esmalte'].soma([Q(0, 0, 2.6)] + [Q(10.8 * cos(tau * i / 48), 10.8 * sin(tau * i / 48), 2.1) for i in range(48)], [(0, 1 + i, 1 + (i + 1) % 48) for i in range(48)])
        self.estrela(plano(0, y - 2.4, 91.6), 9.6, 0, 3.)
        for a in np.linspace(0, pi, 11):                                   # lâmpadas em volta do arco
            self.lampada((w + 10.4) * cos(a), y - 1.6, h + (w + 10.4) * sin(a), 1.3)


def acende(m):
    """Refletores no pé dos muros, luz do portão e das janelas grandes."""
    p = lambda x, y, z: CASA(x, y, z)
    for x, cor, forca in ((-97, '#ffc890', .7), (-18, '#ffc890', .3), (22, '#ffc890', .3), (101, '#ffc890', .7), (150, '#ff9ac8', .45)):
        foco(p(x, -112, 2), p(x, -50, 96), cor, 1.5e5 * forca, 5, 95, .8)
    for x, z, cor, forca in ((-30, 196, '#ffb0d8', .9), (34, 196, '#ffb0d8', .9)):      # a torre grande recebe luz de baixo
        foco(p(x, 24, z + 46), p(-2, 72, 300), cor, .9e5 * forca, 5, 100, .8)
    foco(p(0, -60, 34), p(0, -160, -20), '#ffc05a', 1.6e5, 9, 120, .6)


def ergue():
    c = Castelo()
    c.monta()
    for nome, malha in c.m.items():
        ob = malha.poe(nome, tinta(nome, **TINTAS[nome]))
        ob.location, ob.scale = CASA(0, 0, 0), (S, S, S)
    acende(c.m)
    return c
