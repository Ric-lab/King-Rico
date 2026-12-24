"""Estandarte chinês de seda vermelha com um dragão bordado a ouro, desenhado por curvas (sem Blender).

banner(largura, altura) devolve RGBA de 0 a 1. As medidas do desenho são pixels do quadro; S é quantas vezes maior ele é riscado.
"""
import cv2
import numpy as np

S = 8


def smooth(points, n=14, closed=False):
    """Linha que passa por todos os pontos (Catmull-Rom)."""
    p = [np.array(q, float) for q in points]
    p = [p[-1]] + p + p[:2] if closed else [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out if closed else out + [p[-2]])


class Ink:
    """Folha onde cada peça de ouro é uma mancha com altura própria, para o bordado ganhar relevo."""
    def __init__(self, w, h):
        self.w, self.h = w * S, h * S
        self.height = np.zeros((self.h, self.w), 'float32')
        self.line = np.zeros((self.h, self.w), 'float32')               # linhas escuras do bordado
        self.fire = np.zeros((self.h, self.w), 'float32')               # onde o ouro vira laranja (juba e crista)

    def blank(self):
        return np.zeros((self.h, self.w), 'uint8')

    def lay(self, mask, thick=3., base=0., fire=0.):
        """Bordado estufado: sobe da beira até thick e fica por cima do que já estava."""
        d = cv2.distanceTransform((mask > 127).astype('uint8'), cv2.DIST_L2, 5) / S
        up = base + thick * np.sqrt(np.clip(1 - (1 - np.clip(d / thick, 0, 1)) ** 2, 0, 1))
        on = mask > 127
        edge = cv2.dilate(mask, np.ones((3, 3), 'uint8'), iterations=round(.42 * S / 2)) > 127
        self.line[edge & ~on & (self.height > 0)] = 1                   # contorno escuro sobre a peça de trás
        self.line[on] = 0
        self.height[on] = up[on]
        self.fire[on] = fire

    def shape(self, points, **look):
        m = self.blank()
        cv2.fillPoly(m, [np.round(smooth(points, closed=True) * S * 16).astype('int32')], 255, cv2.LINE_AA, 4)
        self.lay(m, **look)

    def stroke(self, points, radii, **look):
        """Pincelada que engorda e afina."""
        p = smooth(points, 20)
        r = np.interp(np.linspace(0, len(radii) - 1, len(p)), np.arange(len(radii)), radii)
        m = self.blank()
        for (x0, y0), (x1, y1), a, b in zip(p, p[1:], r, r[1:]):
            for t in np.linspace(0, 1, 5):
                cv2.circle(m, (round((x0 + (x1 - x0) * t) * S * 16), round((y0 + (y1 - y0) * t) * S * 16)), round((a + (b - a) * t) * S * 16), 255, -1, cv2.LINE_AA, 4)
        self.lay(m, **look)

    def scratch(self, points, r=.45):
        cv2.polylines(self.line, [np.round(smooth(points, 10) * S * 16).astype('int32')], False, 1., max(1, round(r * S)), cv2.LINE_AA, 4)


def cloud(ink, x, y, s, face=1):
    """Nuvem da sorte: três caracóis e um rabicho."""
    for dx, dy, r in ((-5, 1, 3.2), (0, -1.6, 4.2), (5, 1, 3.2)):
        t = np.linspace(0, 2.15 * np.pi, 22)
        q = r * s * (1 - .62 * t / t[-1])
        ink.stroke([(x + face * (dx * s + a * np.cos(b)), y + dy * s + a * np.sin(b)) for a, b in zip(q, t + np.pi * .5)], [.9 * s, .8 * s, .7 * s], thick=1.)
    ink.stroke([(x - face * 9 * s, y + 4.4 * s), (x, y + 5 * s), (x + face * 13 * s, y + 3.6 * s)], [.5 * s, 1.2 * s, .3 * s], thick=1.)


def head(ink, x, y, s):
    """Cabeça de perfil, olhando para a direita, boca aberta. (x, y) é a nuca."""
    P = lambda *q: [(x + a * s, y + b * s) for a, b in q]
    for a, b, c in (((-3, -5), (-12, -10), (-19, -8)), ((-5, -1), (-14, -2), (-20, 2)), ((-4, 4), (-12, 7), (-16, 13)), ((-1, 8), (-6, 14), (-7, 21)), ((3, 10), (1, 16), (2, 22))):
        ink.stroke(P(a, b, c), [3.6 * s, 2.8 * s, .3 * s], thick=2., fire=1.)                 # juba em chamas
    for a in (((0, -8), (-6, -15), (-15, -18), (-20, -16)), ((-7, -15.4), (-10, -21), (-9, -25))):
        ink.stroke(P(*a), [2.1 * s, 1.7 * s, .5 * s], thick=1.6)                              # chifre
    ink.shape(P((-5, 5), (2, 11), (12, 14.6), (20, 13.4), (21, 10.6), (14, 9.6), (8, 5), (4, 0)), thick=2.4)          # queixo
    ink.stroke(P((9, 8.4), (14, 9.6), (19, 7.4), (22.4, 8.6)), [1.6 * s, 1.5 * s, .4 * s], thick=1.2, fire=1.)          # língua
    ink.shape(P((-6, -5), (-1, -9.4), (6, -9), (10, -5.4), (17, -5.2), (22, -7.6), (26, -5.6), (26.4, -1), (23, 2.2), (17, 1.6), (11, 3.4), (5, 6), (-3, 6)), thick=3.4)   # crânio e focinho
    for a, b in ((22.6, 4.8), (18.4, 3.6), (14.4, 3.2)):                                       # dentes
        ink.stroke(P((a, b - 3), (a - .4, b + 1.6)), [1.1 * s, .2 * s], thick=.9)
    for a in (16.6, 12.4):
        ink.stroke(P((a, 10.6), (a + .4, 6.8)), [1. * s, .2 * s], thick=.9)
    ink.stroke(P((-1, -8), (4, -9.8), (9, -7.6), (11.4, -9.6)), [1.4 * s, 2.2 * s, .5 * s], thick=1.8, fire=1.)          # sobrancelha
    ink.stroke(P((23.4, -4), (29, -8), (31, -14), (27.4, -17.4)), [1. * s, .9 * s, .4 * s], thick=1.)                   # bigode
    ink.stroke(P((13, 14), (12, 19), (15, 23)), [1.7 * s, 1.2 * s, .2 * s], thick=1.2, fire=1.)                         # barba
    ink.stroke(P((18, 13.4), (19, 17), (22, 19.6)), [1.4 * s, 1. * s, .2 * s], thick=1.2, fire=1.)
    ink.stroke(P((-3, -3), (-8, -5.6), (-11, -3)), [2.4 * s, 2. * s, .4 * s], thick=1.6)                                # orelha
    c = tuple(int(round(v * S)) for v in P((5.6, -3.4))[0])
    eye = [ink.blank() for _ in range(2)]
    cv2.circle(eye[0], c, round(2.7 * s * S), 255, -1, cv2.LINE_AA)
    cv2.circle(eye[1], (c[0] + round(.6 * s * S), c[1]), round(1.35 * s * S), 255, -1, cv2.LINE_AA)
    nose = P((23.6, -3.4))[0]
    cv2.circle(ink.line, tuple(int(round(v * S)) for v in nose), round(.9 * s * S), 1., -1, cv2.LINE_AA)
    return eye


def dragon(ink, cx, top, foot, sway, girth, pitch):
    """Corpo que serpenteia de cima a baixo, com escamas, crista, quatro patas e a pérola."""
    n = 1400
    t = np.linspace(0, 1, n)
    y = top + (foot - top) * t
    x = cx + sway * np.sin((y - top) / pitch * 2 * np.pi + .4) * np.clip(1.15 - .3 * t, 0, 1)
    way = np.stack([x, y], 1)
    d = np.gradient(way, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    side = np.stack([-d[:, 1], d[:, 0]], 1)
    r = girth * np.minimum(1, .8 + t * 3) * (1 - .93 * np.clip((t - .72) / .28, 0, 1) ** 1.3)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
    back = np.where(side[:, 1:] < 0, side, -side)                       # a crista fica do lado de cima
    at = lambda q: int(np.searchsorted(run, q))
    for q in np.arange(10, run[-1] - 8, 7.4):                           # crista de fogo
        i = at(q)
        a = way[i] + back[i] * r[i] * .7
        ink.stroke([a, a + back[i] * r[i] * .55 + d[i] * r[i] * .1, a + back[i] * r[i] * .95 + d[i] * r[i] * .75], [r[i] * .38, r[i] * .28, .15], thick=1.2, fire=1.)
    for q, out in ((.13, 1), (.30, -1), (.52, 1), (.68, -1)):           # patas
        i = at(run[-1] * q)
        w = np.array([out, 0.])
        a = way[i] + w * r[i] * .5
        knee = a + w * 8.5 + (0, 5)
        paw = knee + (-out * 1.5, 9)
        ink.stroke([a, knee, paw], [r[i] * .56, r[i] * .42, r[i] * .34], thick=2.)
        ink.stroke([knee, knee + (out * 3.4, -3.4), knee + (out * 5, -8)], [1.7, 1.2, .2], thick=1.1, fire=1.)
        for k in (-1.3, -.3, .7, 1.6):
            ink.stroke([paw, paw + (k * 2.6, 3.2), paw + (k * 3.6 - out * .6, 7)], [1.6, 1.3, .15], thick=1.1)
    tail, e = way[-1], d[-1]
    for k in (-1, -.35, .35, 1):                                        # ponta da cauda em chama
        ink.stroke([way[-60], tail + e * 6 + (k * 7, 0), tail + e * 17 + (k * 6.4, 0)], [1.6, 2., .2], thick=1.2, fire=1.)
    ink.stroke(way[::20], list(r[::20]), thick=girth * .9)
    for q in np.arange(4, run[-1] - 24, 4.6):                           # escamas e placas da barriga
        i = at(q)
        for k in ((-.62, 0, .62) if int(q / 4.6) % 2 else (-.31, .31)):
            c = way[i] - back[i] * r[i] * (.02 - k * .98)
            if r[i] < 2:
                continue
            ink.scratch([c + side[i] * r[i] * .33 - d[i] * r[i] * .1, c + d[i] * r[i] * .34, c - side[i] * r[i] * .33 - d[i] * r[i] * .1], .3)
    return way


def banner(w=46, h=830):
    ink = Ink(w, h)
    cx = w / 2
    way = dragon(ink, cx - 1.4, 72, h - 150, 8.6, 6.4, 122)
    eyes = head(ink, way[0][0] - 7, 62, .8)
    t = np.linspace(0, 2 * np.pi, 15)[:-1]
    ink.shape([(cx + 6 + 4.6 * np.cos(a), 27 + 4.6 * np.sin(a)) for a in t], thick=4.4)                 # pérola em chamas
    for a in (-2.5, -1.9, -1.2, -.6):
        ink.stroke([(cx + 6 + 5 * np.cos(a), 27 + 5 * np.sin(a)), (cx + 6 + 8.4 * np.cos(a + .2), 27 + 8.4 * np.sin(a + .2)), (cx + 6 + 11 * np.cos(a - .15), 27 + 11 * np.sin(a - .15))], [1.5, 1., .15], thick=1., fire=1.)
    for x, y, s, face in ((14, h - 104, .95, 1), (32, h - 82, .9, -1), (15, h - 60, .85, 1), (31, h - 40, .7, -1)):
        cloud(ink, x, y, s, face)
    y, x = (np.mgrid[:h * S, :w * S] + .5) / S
    # pano: seda com ondas verticais, barra dourada e ponta em bico
    tip = h - 16 - 13 * np.abs((x - cx) / cx)
    cloth = (y < tip).astype(float)
    wave = .5 + .5 * np.sin(x / w * 2 * np.pi * 1.5 + .7 + y / 210)
    weave = .5 + .5 * np.sin(x * 2.1) * np.sin(y * 2.1)
    red = np.array([[.60, .02, .08], [.93, .10, .13]])
    tone = np.clip(.25 + .6 * wave + .08 * weave, 0, 1)[..., None]
    img = red[0] * (1 - tone) + red[1] * tone
    inside = np.minimum(np.minimum(x, w - x), np.minimum(y - 2, (tip - y) * .94))
    trim = ((inside > 1.1) & (inside < 3.3)) | ((inside > 4.3) & (inside < 4.9))
    ink.height[trim & (ink.height == 0)] = 1.
    # relevo do bordado: luz do alto à esquerda, sombra curta no pano
    height = cv2.GaussianBlur(ink.height, (0, 0), S * .28)
    gy, gx = np.gradient(height * S)
    shade = np.clip(.56 - .30 * (gx * .7 + gy) / np.sqrt(1 + gx ** 2 + gy ** 2) * 1.7, 0, 1)[..., None]
    gold = np.stack([np.interp(shade[..., 0], (0, .35, .62, 1), c) for c in ((.55, .93, 1., 1.), (.24, .60, .82, .97), (.02, .10, .24, .72))], -1)
    fire = np.stack([np.interp(shade[..., 0], (0, .35, .62, 1), c) for c in ((.60, .98, 1., 1.), (.12, .42, .62, .88), (.02, .06, .12, .50))], -1)
    hot = cv2.GaussianBlur(ink.fire, (0, 0), S * .3)[..., None]
    gold = gold * (1 - hot) + fire * hot
    gold = gold * (1 - .62 * cv2.GaussianBlur(ink.line, (0, 0), S * .07)[..., None])
    on = cv2.GaussianBlur((ink.height > 0).astype('float32'), (0, 0), S * .1)[..., None]
    drop = cv2.GaussianBlur(np.roll((ink.height > 0).astype('float32'), (round(1.4 * S), round(.8 * S)), (0, 1)), (0, 0), S * .7)[..., None]
    img = img * (1 - .5 * drop)
    img = img * (1 - on) + gold * on
    for m, color in zip(eyes, ((1., .98, .9), (.12, .03, .05))):
        a = (m / 255.)[..., None]
        img = img * (1 - a) + np.array(color) * a
    # franja
    comb = (.5 + .5 * np.sin(x * 2 * np.pi / 2.4)) > .22
    fringe = (y >= tip) & (y < tip + 12) & (x > 1) & (x < w - 1) & comb
    f = np.clip(1 - (y - tip) / 16, .3, 1)[..., None] * np.array([1., .74, .2])
    img = np.where(fringe[..., None], f, img)
    out = np.dstack([np.clip(img, 0, 1), np.clip(cloth + fringe, 0, 1)])
    return cv2.resize(out.astype('float32'), (w, h), interpolation=cv2.INTER_AREA), out


if __name__ == '__main__':
    import sys
    small, big = banner()
    for name, a in (('', small), ('-grande', cv2.resize(big.astype('float32'), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))):
        cv2.imwrite(sys.argv[1] + name + '.png', (a[..., [2, 1, 0, 3]] * 255 + .5).astype('uint8'))
