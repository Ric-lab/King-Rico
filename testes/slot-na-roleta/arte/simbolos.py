"""TESTE · coroa e capa mais altas, para encher o mesmo quadrado do baú (dono, 25/12).
Parte da pintura aprovada em assets/symbols-v7.png e muda só a forma: na coroa crescem as hastes e a faixa, com as bolas redondas
e a safira na proporção de sempre; na capa cresce o tecido entre o broche e a barra dourada.
Depois, as dez peças que caem na slot passam pela mesma direção de arte (padrao.py).
uso: python -B testes/slot-na-roleta/arte/simbolos.py  ->  arte/symbols-v7.webp (folha da prévia com coroa, capa, moeda e diamante trocados) e arte/pecas/ (as outras seis)"""
import io
import re
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_fill_holes, distance_transform_edt, gaussian_filter, map_coordinates

AQUI = Path(__file__).resolve().parent
BASE = re.search(r"BASE='(\w+)'", (AQUI.parent / 'montar.mjs').read_text())[1]      # a mesma prévia fixa do teste
Q, K = 512, 3                                                    # quadro da folha e quantas vezes maior se trabalha


def da_previa(nome):
    return Image.open(io.BytesIO(subprocess.check_output(['git', 'show', f'{BASE}:assets/{nome}'], cwd=AQUI))).convert('RGBA')


def quadro(folha, n):
    a = np.asarray(folha.crop((n * Q, 0, n * Q + Q, Q)), float) / 255
    a = a.copy(); a[..., 3] = ((a[..., 3] - .1) / .9).clip(0, 1)  # some com a poeira quase transparente em volta
    a[..., :3] *= a[..., 3:]                                      # cor já multiplicada: a borda não pega franja escura
    return a


def tapa(a, brilho=(1., .9, .4)):
    """a pintura original tem um furo na haste direita da coroa, por onde o papel aparecia: vira o brilho que continua logo abaixo dele"""
    al = a[..., 3]; cheio = binary_fill_holes(al > .5); miolo = distance_transform_edt(cheio) > 5
    furo = binary_dilation(al < .5, iterations=4) & (al < .97) & miolo
    a = np.where((miolo & ~furo)[..., None], a / np.maximum(al, .2)[..., None], a); al = a[..., 3]      # véu quase opaco no meio do ouro: fecha
    bom = (al > .97) & (distance_transform_edt(~furo) > 2.5); w = gaussian_filter(bom.astype(float), 5)[..., None]
    volta = np.stack([gaussian_filter(a[..., k] * bom, 5) for k in range(3)], -1) / np.maximum(w, 1e-4)
    m = gaussian_filter((distance_transform_edt(~furo) <= 2.5).astype(float), .8)[..., None]
    luz = gaussian_filter((distance_transform_edt(furo) > 2).astype(float), 1.6)[..., None] * .8
    cor = volta * (1 - luz) + np.array(brilho) * luz; b = a.copy()
    b[..., :3] = a[..., :3] * (1 - m) + cor * m; b[..., 3:] = np.maximum(a[..., 3:], m)
    return b


def curva(nos):
    """de altura velha para altura nova, sem quina: nos = [(y velho, inclinação)...]"""
    y = np.arange(-200, Q + 200, .25)
    s = gaussian_filter(np.interp(y, *zip(*nos)), 16)
    return y, np.concatenate([[0], np.cumsum((s[1:] + s[:-1]) / 2 * .25)])


def torce(a, fonte):
    """fonte(x, y novo) -> (x, y velho), em pontos do quadro; amostra K vezes mais fino e reduz"""
    n = Q * K; yy, xx = np.mgrid[0:n, 0:n]; x, y = (xx + .5) / K, (yy + .5) / K
    fx, fy = fonte(x, y)
    return np.stack([map_coordinates(a[..., c], [fy - .5, fx - .5], order=3, mode='constant').clip(0, 1) for c in range(4)], -1)


def fecha(a):
    n = a.reshape(Q, K, Q, K, 4).mean((1, 3)); al = n[..., 3:]
    n[..., :3] = np.where(al > 1e-4, n[..., :3] / np.maximum(al, 1e-4), 0)
    n[al[..., 0] < .012] = 0
    return Image.fromarray((n.clip(0, 1) * 255 + .5).astype('uint8'))


# ---- Coroa -----------------------------------------------------------------------------------------------------------------
# bola: centro x, centro y, raio, e a linha do pescoço (altura no centro, queda por ponto para a direita)
BOLAS = [(249.5, 133, 47.5, 167, 0), (55.5, 211, 39, 238, -.2), (440.5, 211, 39, 238, .2), (144.5, 241, 26.5, 257, 0), (353.5, 241, 26.5, 257, 0)]
HEX = np.array([(249.5, 217), (299, 247), (299, 320), (249.5, 357.5), (200, 320), (200, 247)])


def hexagono(folga=0):
    yy, xx = np.mgrid[0:Q, 0:Q] + .5; c = HEX.mean(0); d = np.full((Q, Q), 1e9)
    for p, q in zip(HEX, np.roll(HEX, -1, 0)):
        n = np.array([-(q - p)[1], (q - p)[0]]) / np.hypot(*(q - p))
        if n @ (c - p) < 0: n = -n
        d = np.minimum(d, (xx - p[0]) * n[0] + (yy - p[1]) * n[1])
    return np.clip(d + folga + .5, 0, 1)


def aquece(a):
    """os reflexos cinzentos do ouro viram amarelo claro; a safira não entra"""
    c = a[..., :3] / np.maximum(a[..., 3:], 1e-4); v = c.max(-1); s = 1 - c.min(-1) / np.maximum(v, 1e-4)
    m = np.clip((.34 - s) / .12, 0, 1) * np.clip((v - .5) / .1, 0, 1) * (1 - hexagono(-11)) * np.clip((.97 - c.min(-1)) / .06, 0, 1)
    m = gaussian_filter(m, .7)[..., None]; claro = np.array([1., .95, .62]) * (.55 + .45 * v[..., None])
    return np.concatenate([(c * (1 - m) + np.maximum(claro, c * [1, .97, .8]) * m) * a[..., 3:], a[..., 3:]], -1)


def coroa(a, haste=1.68, faixa=1.24, boca=1.1, joia=1.25):
    # 1. tira a safira e fecha o buraco com a cor dos dois lados, linha por linha
    a = aquece(a); m = hexagono(4)[..., None]; limpo = a.copy()
    for y in range(208, 368):
        cols = np.where(m[y, :, 0] > 0)[0]
        if not len(cols): continue
        l, r = cols[0] - 2, cols[-1] + 2; t = ((np.arange(l, r + 1) - l) / (r - l))[:, None]; t = t * t * (3 - 2 * t)
        limpo[y, l:r + 1] = a[y, l - 3:l + 1].mean(0) * (1 - t) + a[y, r:r + 4].mean(0) * t
    liso = np.stack([gaussian_filter(limpo[..., c], (5, 2)) for c in range(4)], -1)
    w = m * np.clip((332 - np.arange(Q)) / 18, 0, 1)[:, None, None]      # perto da boca não desfoca: puxaria o escuro de dentro
    limpo = limpo * (1 - w) + liso * w
    # 2. estica hastes, faixa e boca; cada bola sobe inteira com o próprio pescoço
    vy, ny = curva([(-200, haste), (285, haste), (325, faixa), (352, faixa), (375, boca), (900, boca)])
    novo = lambda y: np.interp(y, vy, ny); velho = lambda y: np.interp(y, ny, vy)
    topo = novo(167) - (167 - 85.5); base = novo(418); alto = base - topo; pe = (Q - alto) / 2 - topo     # centra no quadro
    def fonte(x, y):
        y = y - pe; fy = velho(y)
        for cx, cy, r, pesc, cai in BOLAS:
            sobe = novo(pesc) - pesc; yv = y - sobe; linha = pesc + cai * (x - cx)
            perto = np.abs(x - cx) < r + 7
            if cai:                                                # haste inclinada: do pescoço para baixo volta aos poucos ao resto do corpo
                desce = 300.; t = np.clip((y - sobe - linha) / (novo(desce) - sobe - linha), 0, 1)
                leve = np.clip((r + 34 - np.abs(x - cx)) / 30, 0, 1)
                corpo = linha + (desce - linha) * t; fy = np.where((yv >= linha) & (y < novo(desce)), corpo * leve + fy * (1 - leve), fy)
            fy = np.where(perto & (yv < linha) & (yv > cy - r - 8), yv, fy)
            fy = np.where(perto & (yv <= cy - r - 8), -50, fy)
        return x, fy
    corpo = torce(limpo, fonte)
    # 3. a safira volta inteira, maior por igual nos dois lados
    j = a * hexagono(.6)[..., None]; cx, cy = HEX[:, 0].mean(), (HEX[0, 1] + HEX[3, 1]) / 2; ny_ = novo(cy) + pe - 1
    safira = torce(j, lambda x, y: ((x - cx) / joia + cx, (y - ny_) / joia + cy))
    # sombra curta do engaste sobre o ouro
    s = gaussian_filter(np.roll(safira[..., 3], 3 * K, 0), 2.6 * K)[..., None] * .42 * corpo[..., 3:]
    corpo[..., :3] = corpo[..., :3] * (1 - s) + np.array([.42, .16, .0]) * s * corpo[..., 3:]
    return fecha(safira + corpo * (1 - safira[..., 3:]))


# ---- Capa ------------------------------------------------------------------------------------------------------------------
def capa(a, tecido=1.66, barra=1.0):
    vy, ny = curva([(-200, 1), (199, 1), (232, tecido), (300, tecido), (342, barra), (900, barra)])
    novo = lambda y: np.interp(y, vy, ny); topo, base = novo(47.5), novo(446.5); pe = (Q - (base - topo)) / 2 - topo
    return fecha(torce(a, lambda x, y: (x, np.interp(y - pe, ny, vy))))


# ---- Moeda -----------------------------------------------------------------------------------------------------------------
def moedas(q, disco=.56):
    """três moedas de frente, uma atrás e duas na frente (dono, 26/12: "a moeda não funciona bem porque, por ser redonda, encobre os efeitos azuis, verdes e rosa").
    Um disco só tapava o medalhão inteiro; entre as três sobram vãos por onde a cor aparece. A arte é a da moeda aprovada, reduzida, e o conjunto ocupa o mesmo lugar e o mesmo lado maior."""
    a = np.asarray(q, float) / 255; y, x = np.where(a[..., 3] > .5); lado = max(np.ptp(x), np.ptp(y)) + 1; cx, cy = (x.min() + x.max() + 1) / 2, (y.min() + y.max() + 1) / 2
    a = a.copy(); a[..., :3] *= a[..., 3:]; r = lado; lado *= 1.018; d = lado * disco; s = lado - d; alto = s * .866 + d; topo = cy - alto / 2 + d / 2; r /= d
    n = Q * K; yy, xx = np.mgrid[0:n, 0:n]; X, Y = (xx + .5) / K, (yy + .5) / K; tudo = np.zeros((n, n, 4))
    suave = np.stack([gaussian_filter(a[..., c], .42 * r) for c in range(4)], -1)      # reduzir sem serrilhar
    for px, py in ((cx, topo), (cx + s / 2, topo + s * .866), (cx - s / 2, topo + s * .866)):
        m = np.stack([map_coordinates(suave[..., c], [(Y - py) * r + cy - .5, (X - px) * r + cx - .5], order=3, mode='constant').clip(0, 1) for c in range(4)], -1)
        # contorno e sombra curta: separam uma moeda da outra, no mesmo marrom do contorno das peças
        disc = np.hypot(X - px, Y - py); borda = np.clip(d / 2 + lado * .010 - disc + .5, 0, 1); sombra = np.clip((d / 2 + lado * .045 - np.hypot(X - px, Y - py - lado * .012)) / (lado * .05), 0, 1) * .55
        k = np.maximum(borda, sombra)[..., None] * tudo[..., 3:]; tudo[..., :3] = tudo[..., :3] * (1 - k) + np.array([.24, .09, .02]) * k
        tudo = m + tudo * (1 - m[..., 3:])
    return fecha(tudo)


# ---- As dez peças, com a receita de padrao.py ------------------------------------------------------------------------------
PECAS = {'coroa': (7, dict(ouro=True)), 'capa': (0, dict(ouro=True, vermelho=True)), 'moeda': (6, dict(ouro=True)), 'diamante': (8, {}),
         'bau': ('symbols/treasure-chest-red-v4.webp', dict(ouro=True, vermelho=True)), 'escudo': ('symbols/shield-defense-blue-cross-v1.png', dict(ouro=True)),
         'joia': ('symbols/gem-swap-emerald-v1.png', dict(ouro=True, aro=True)), 'tony': ('tony/head.webp', dict(vilao=True)),
         'tucker': ('tucker/head.webp', dict(vilao=True)), 'ray': ('ray/head-v1.webp', dict(vilao=True, frio=True))}


def faz(nome):
    from padrao import padrao
    onde, ajuste = PECAS[nome]
    if nome in ('coroa', 'capa'):
        q = quadro(da_previa('symbols-v7.png'), onde); q = coroa(tapa(q)) if nome == 'coroa' else capa(q)      # pintura sem perda
    elif isinstance(onde, int): q = da_previa('symbols-v7.webp').crop((onde * Q, 0, onde * Q + Q, Q)); q = moedas(q) if nome == 'moeda' else q
    else:
        lado = 640 if ajuste.get('vilao') else Q; q = da_previa(onde)
        if q.width != lado: q = q.convert('RGBa').resize((lado, lado), Image.LANCZOS).convert('RGBA')
    return nome, padrao(q, **ajuste)


if __name__ == '__main__':
    from multiprocessing import Pool
    folha = da_previa('symbols-v7.webp'); pasta = AQUI / 'pecas'; pasta.mkdir(exist_ok=True)      # os outros quadros da folha ficam como estão
    with Pool(4) as p:
        for nome, q in p.imap(faz, PECAS):
            onde = PECAS[nome][0]
            if isinstance(onde, int): folha.paste(q, (onde * Q, 0))
            else: q.save(pasta / f'roda-{nome}.webp', quality=94, method=6)
    folha.save(AQUI / 'symbols-v7.webp', quality=95, method=6)
