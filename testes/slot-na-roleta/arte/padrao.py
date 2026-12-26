"""TESTE · uma direção de arte só para as dez peças que caem na slot (dono, 25/12: "padroniza todos os assets com a mesma direção
artística"). Toda peça passa pela mesma receita, nesta ordem, com os mesmos números:
  1. ouro     um dourado só: a cor do ouro depende apenas da luz do ponto (OURO), e a metade clara e a escura têm o mesmo peso em todas
  2. vermelho capa e baú com o mesmo vermelho (VERMELHO)
  3. tons     o ponto mais escuro e o mais claro no mesmo lugar da escala, e a claridade média na mesma faixa
  4. luz      vem de cima, um pouco da esquerda
  5. traço    a mesma quantidade de detalhe no tamanho do celular
  6. contorno escuro, quente ou frio conforme a peça, com 1% do lado maior, e um filete de luz por dentro
Não muda a silhueta nem o enquadramento: tamanho e lugar na tela ficam como estavam. Medidas antes e depois: regua.py."""
import numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes, distance_transform_edt, gaussian_filter, zoom

LADO = 170                                                       # lado maior da peça na tela de um celular de 390 x 844, em pixels
# claridade, matiz e vivacidade (CIE Lab): a rampa do aro da roleta e da coroa do King
OURO = np.array([(0, 40, 10), (14, 45, 36), (29, 50, 55), (47, 56, 76), (60, 63, 86), (71, 72, 90), (82, 83, 86), (89, 91, 60), (95, 97, 30), (100, 99, 10)], float)
VERMELHO = np.array([(0, 24, 8), (10, 28, 34), (22, 33, 58), (36, 37, 82), (46, 39, 95), (54, 39, 98), (64, 34, 74), (78, 28, 38), (100, 22, 5)], float)
_M = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]); _B = np.array([.9505, 1, 1.089])


def para_lab(c):
    x = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ _M.T / _B
    f = np.where(x > .008856, np.cbrt(np.maximum(x, 1e-9)), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def de_lab(q):
    fy = (q[..., 0] + 16) / 116; f = np.stack([fy + q[..., 1] / 500, fy, fy - q[..., 2] / 200], -1)
    x = np.where(f > .2069, f ** 3, (f - 16 / 116) / 7.787) * _B; r = x @ np.linalg.inv(_M).T
    return np.where(r <= .0031308, r * 12.92, 1.055 * np.maximum(r, 1e-9) ** (1 / 2.4) - .055).clip(0, 1)


def rampa(L, R):
    h = np.radians(np.interp(L, R[:, 0], R[:, 1])); c = np.interp(L, R[:, 0], R[:, 2]); return c * np.cos(h), c * np.sin(h)


def degrau(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def desfoca(q, s): return gaussian_filter(q, (s, s) + (0,) * (q.ndim - 2))


def pedras(L, A, B, dentro):
    """as pedrinhas coloridas do aro da joia de troca não são ouro: acha cada uma pela distância da cor do aro"""
    ys, xs = np.where(dentro); cx, cy, r = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, np.ptp(xs) / 2
    yy, xx = np.mgrid[:L.shape[0], :L.shape[1]]; d = np.hypot(xx - cx, yy - cy) / r; aro = (d > .80) & (d < .985)
    m = [np.median(q[aro]) for q in (L, A, B)]; longe = np.hypot(A - m[1], B - m[2]) > 34
    return aro, desfoca(((desfoca((longe & aro).astype(float), r * .012) > .45)).astype(float), r * .008)


def padrao(im, ouro=False, vermelho=False, vilao=False, aro=False, media=None, frio=False):
    a = np.asarray(im.convert('RGBA'), float) / 255; al = a[..., 3]; cheio = binary_fill_holes(al > .5); dentro = al > .5
    ys, xs = np.where(dentro); lado = max(np.ptp(ys), np.ptp(xs)) + 1; e = lado / LADO      # quantos pontos da arte cabem em um pixel do celular
    _, (iy, ix) = distance_transform_edt(~(al > .8), return_indices=True); c = a[..., :3][iy, ix]     # fora da peça repete a cor da borda
    q = para_lab(c); L, A, B = q[..., 0].copy(), q[..., 1].copy(), q[..., 2].copy()
    C, H = np.hypot(A, B), np.degrees(np.arctan2(B, A)) % 360

    # 1. ouro
    if ouro:
        m = degrau(H, 40, 56) * (1 - degrau(H, 98, 112)) * degrau(C, 14, 34)
        brilho = degrau(desfoca(m, 1.6 * e), .45, .8) * degrau(L, 82, 92) * (1 - degrau(C, 14, 34)); m = np.maximum(m, brilho)      # clarão branco no meio do ouro
        if aro: m = m * (1 - pedras(L, A, B, dentro)[1])
        ok = (m > .6) & dentro; p = np.percentile(L[ok], (3, 10, 50, 90, 98)); alvo = np.array([32, 56, 77, 91, 97.5])
        novo = np.interp(L, np.r_[0, p, 100], np.r_[0, alvo, 100]); L = L + (novo - L) * m * .75
        ra, rb = rampa(L, OURO); A, B = A + (ra - A) * m * .92, B + (rb - B) * m * .92

    # 2. vermelho
    if vermelho:
        m = np.maximum(1 - degrau(H, 40, 54), degrau(H, 340, 352)) * np.maximum(degrau(C, 16, 36), degrau(C, 3, 10) * (1 - degrau(L, 18, 28))); m = np.maximum(m, (1 - degrau(L, 12, 24)) * (1 - degrau(C, 6, 14))); ra, rb = rampa(L, VERMELHO); A, B = A + (ra - A) * m * .8, B + (rb - B) * m * .8

    # 3. tons: mesmo preto, mesmo branco, claridade média na mesma faixa
    p2, p98 = np.percentile(L[dentro], (2, 98)); L = np.interp(L, [0, p2, p98, 100], [0, p2 + (11 - p2) * .8, p98 + (97 - p98) * .8, 100])
    alvo = np.clip(L[dentro].mean(), 47 if vermelho else 52, 64) if media is None else media
    for _ in range(4): k = (alvo - L[dentro].mean()) * 1.35; L = L + k * 4 * (L / 100) * (1 - L / 100)

    # 4. luz de cima, um pouco da esquerda: corrige metade do que falta para a inclinação comum
    yy, xx = np.mgrid[:L.shape[0], :L.shape[1]]; u, v = (xx - xs.mean()) / (lado / 2), (yy - ys.mean()) / (lado / 2)
    kx, ky, _ = np.linalg.lstsq(np.c_[u[dentro], v[dentro], np.ones(dentro.sum())], L[dentro], rcond=None)[0]
    f = .35 if vilao else .55; L = L + ((np.clip(-2.5 - kx, -9, 9) * u + np.clip(-6 - ky, -9, 9) * v) * f) * 4 * (L / 100) * (1 - L / 100) * 1.1

    # 5. traço: o detalhe que se vê no celular (de 1 a 3 pixels de lá) na mesma medida para todas
    def fino(l): b = desfoca(l, 1.2 * e); return np.abs(l - b)[miolo].mean()
    miolo = distance_transform_edt(dentro) > 3 * e; base = desfoca(L, 1.2 * e); g = np.clip(4.3 / max(fino(desfoca(L, .4 * e)), .1), .82, 1.55)
    det = L - base; L = base + np.sign(det) * np.abs(det) ** .96 * g; media_ = desfoca(L, 5 * e); L = media_ + (L - media_) * (1.08 if vilao else 1.03)

    if not vilao: L = np.where(L < 22, 11 + np.maximum(L, 0) * .5, L)      # sombra funda continua sendo a cor da peça, nunca preto
    if vermelho: ra, rb = rampa(L, VERMELHO); s = m * (1 - degrau(L, 22, 32)); A, B = A + (ra - A) * s, B + (rb - B) * s

    # 6. contorno e filete de luz, pela distância até a borda
    fora = binary_fill_holes(al > .5); d = distance_transform_edt(zoom(desfoca(al * fora, .9), 3, order=1, grid_mode=True, mode='nearest') > .5)
    d = d.reshape(L.shape[0], 3, L.shape[1], 3).mean((1, 3)) / 3; larg = lado * .0100; ds = desfoca(d, lado * .005)
    gy, gx = np.gradient(ds); n = np.maximum(np.hypot(gx, gy), 1e-3); luz = np.clip((gx * .45 + gy * .89) / n, 0, 1)
    f = np.exp(-((d - larg * 1.6) / (larg * .42)) ** 2) * luz; L = L + (97 - L).clip(0) * f * .26
    k = np.clip((larg * 1.22 - d) / (larg * .5), 0, 1); Lb = desfoca(L, lado * .008); Cb, Ab, Bb = desfoca(np.hypot(A, B), lado * .008), desfoca(A, lado * .008), desfoca(B, lado * .008)
    esc = 9 + Lb * .13; azul = degrau(-Bb, 4, 18); quente = 1 - azul
    # quente: marrom avermelhado; frio: azul-marinho. A cor da borda entra só como tempero.
    ea = quente * (13 + Ab * .12) + azul * 10; eb = quente * (9 + Bb * .10) - azul * 27
    if frio: ea, eb = 4 + 0 * ea, -11 + 0 * eb
    L, A, B = L * (1 - k) + esc * k, A * (1 - k) + ea * k, B * (1 - k) + eb * k
    return Image.fromarray((np.dstack([de_lab(np.stack([L.clip(0, 100), A, B], -1)), al]) * 255 + .5).astype('uint8'))
