"""TESTE · coroa e capa mais altas, para encher o mesmo quadrado do baú (dono, 25/12).
Parte da pintura aprovada em assets/symbols-v7.png e muda só a forma: na coroa crescem as hastes e a faixa, com as bolas redondas
e a safira na proporção de sempre; na capa cresce o tecido entre o broche e a barra dourada.
Depois, coroa, capa, moeda e diamante ganham o acabamento que baú, escudo e joia de troca já têm: contorno fino e escuro na cor da
própria peça, um filete de luz logo por dentro dele e detalhe mais nítido.
uso: python -B testes/slot-na-roleta/arte/simbolos.py  ->  arte/symbols-v7.webp (a folha inteira da prévia, só com esses quatro quadros trocados)"""
import io
import re
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_dilation, binary_fill_holes, distance_transform_edt, gaussian_filter, map_coordinates, zoom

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


# ---- Acabamento comum ------------------------------------------------------------------------------------------------------
def acabamento(img, contorno=.85, largura=4.4, filete=.32, nitidez=.5, forro=0., dourado=False, claro=1.):
    """largura do contorno em pontos, para uma peça de 490: medida no baú e no escudo"""
    a = np.asarray(img, float) / 255; al = a[..., 3]; c = a[..., :3].copy(); dentro = al > .5
    ys, xs = np.where(dentro); largura = largura * max(np.ptp(ys), np.ptp(xs)) / 490
    # fora da peça repete a cor da borda, para nenhuma conta puxar preto do vazio
    _, (iy, ix) = distance_transform_edt(~dentro, return_indices=True); c = c[iy, ix]
    Y = lambda q: q @ np.array([.2126, .7152, .0722])
    if dourado:                                                    # reflexo cinza no ouro vira amarelo claro; o azul da safira fica
        v = c.max(-1); sat = 1 - c.min(-1) / np.maximum(v, 1e-4); quente = c[..., 0] >= c[..., 2] - .12
        quente = quente & ~binary_fill_holes(binary_closing(c[..., 2] - c[..., 0] > .15, iterations=9))      # a safira inteira fica de fora
        m = gaussian_filter((np.clip((.5 - sat) / .15, 0, 1) * np.clip((.985 - c.min(-1)) / .04, 0, 1) * quente), .8)[..., None]
        c = c * (1 - m) + np.clip(Y(c)[..., None] * np.array([1.22, 1.0, .5]), 0, 1) * m
    if forro:                                                      # preto por dentro da capa vira vinho: continua fundo, mas é pano
        m = np.clip(1 - Y(c) / .10, 0, 1)[..., None] ** 1.2; c = c + m * np.array([.30, .012, .035]) * forro
    # detalhe: realce fino e um pouco de volume, só na luz, para não mudar a cor
    y = Y(c); y2 = y + nitidez * (y - gaussian_filter(y, 1.6)) + .12 * (y - gaussian_filter(y, 9))
    c = c * (np.clip(y2, .02, 1.06) / np.maximum(y, .02))[..., None] * claro
    # distância até a borda, contada no contorno suave da transparência
    fino = zoom(gaussian_filter(al, .9), K, order=1, grid_mode=True, mode='nearest')
    d = distance_transform_edt(fino > .5).reshape(Q, K, Q, K).mean((1, 3)) / K; ds = gaussian_filter(d, 2.5)
    gy, gx = np.gradient(ds); n = np.maximum(np.hypot(gx, gy), 1e-3); luz = np.clip((gx * .55 + gy * .84) / n, 0, 1)   # borda virada para cima e para a esquerda
    f = np.exp(-((d - largura - 2.6) / 1.7) ** 2) * luz * filete; c = c + f[..., None] * (np.array([1., .97, .9]) - c).clip(0)
    e = contorno * np.clip((largura + 1.2 - d) / 2.4, 0, 1); borda = np.stack([gaussian_filter(c[..., k], 3) for k in range(3)], -1)
    azul = np.clip((borda[..., 2] - borda[..., 0]) / .2, 0, 1)[..., None]
    escuro = borda * .36 * (np.array([1., .55, .7]) * (1 - azul) + np.array([1., .7, 1.]) * azul); c = c * (1 - e[..., None]) + escuro * e[..., None]
    return Image.fromarray((np.dstack([c.clip(0, 1), al]) * 255 + .5).astype('uint8'))


if __name__ == '__main__':
    folha = da_previa('symbols-v7.png')      # pintura sem perda da coroa e da capa
    nova = da_previa('symbols-v7.webp')      # os outros quadros são os que o jogo usa hoje
    for n, nome, desenha, ajuste in ((7, 'coroa', coroa, dict(dourado=True)), (0, 'capa', capa, dict(forro=1., claro=1.07)), (6, 'moeda', None, {}), (8, 'diamante', None, {})):
        q = desenha(tapa(quadro(folha, n)) if nome == 'coroa' else quadro(folha, n)) if desenha else nova.crop((n * Q, 0, n * Q + Q, Q))
        q = acabamento(q, **ajuste); nova.paste(q, (n * Q, 0)); x0, y0, x1, y1 = q.split()[3].point(lambda v: 255 * (v > 128)).getbbox()
        print(nome, 'largura', x1 - x0, 'altura', y1 - y0, 'razão', round((y1 - y0) / (x1 - x0), 3), (x0, y0, x1, y1))
    nova.save(AQUI / 'symbols-v7.webp', quality=95, method=6)
