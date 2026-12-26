"""A Terra que gira no céu da Lua: o mapa simplificado, a fita com a volta inteira do planeta e a sombra parada por cima dela.

Costas do Natural Earth (domínio público), do pacote npm world-atlas 2.0.2, licença ISC. O mapa só precisa ser refeito se o traço mudar:
python -B terra.py land-110m.json        grava terra.png (1440 × 720, preto e branco), ao lado deste arquivo
"""
import json
import sys
from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, label, map_coordinates

MAPA = Path(__file__).with_name('terra.png')
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def desenha(fonte):
    """O contorno dos continentes, arredondado, sem ilhota nem recorte miúdo."""
    t = json.load(open(fonte))
    (kx, ky), (ox, oy) = t['transform']['scale'], t['transform']['translate']
    arcos = [np.cumsum(np.array(a), 0) * (kx, ky) + (ox, oy) for a in t['arcs']]
    def anel(ids):
        q = [arcos[i] if i >= 0 else arcos[~i][::-1] for i in ids]
        return np.concatenate([q[0]] + [a[1:] for a in q[1:]])
    L, A = 5760, 2880
    im = Image.new('L', (L, A))
    d = ImageDraw.Draw(im)
    poe = lambda p: [((x + 180) / 360 * L, (90 - y) / 180 * A) for x, y in p]
    for g in t['objects']['land']['geometries']:
        for pol in (g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]):
            d.polygon(poe(anel(pol[0])), fill=255)
            for b in pol[1:]:
                d.polygon(poe(anel(b)), fill=0)
    d.line(poe([(-98, 17.5), (-91, 15.5), (-86, 13), (-83.6, 10), (-81, 8.4), (-77.4, 7.6)]), fill=255, width=80, joint='curve')      # o istmo da América Central sumia
    liso = gaussian_filter(np.asarray(im) / 255., (13, 13), mode=('nearest', 'wrap')) > .5
    for alvo in (liso, ~liso):
        n, k = label(alvo)
        area = np.bincount(n.ravel(), minlength=k + 1)
        for i in range(1, k + 1):
            if area[i] < 9000:
                liso[n == i] ^= True
    Image.fromarray(np.uint8(liso * 255)).resize((1440, 720), Image.LANCZOS).save(MAPA, optimize=True)


def cores(lon, lat):
    """A cor do planeta em cada ponto (graus): mar, terra por clima, gelo e nuvens."""
    mapa = np.asarray(Image.open(MAPA)).astype('float32') / 255
    alt, larg = mapa.shape
    terra = map_coordinates(mapa, [((90 - lat) / 180 * alt - .5).clip(0, alt - 1), ((lon + 180) % 360) / 360 * larg - .5], order=1, mode='wrap')
    dentro = lambda x, y, rx, ry: np.exp(-((((lon - x + 180) % 360 - 180) / rx) ** 2 + ((lat - y) / ry) ** 2) ** 2)
    seco = np.clip(sum(dentro(*q) for q in ((8, 23, 28, 9), (45, 25, 14, 10), (62, 37, 16, 8), (100, 42, 20, 7), (134, -25, 13, 8), (-109, 32, 9, 9), (20, -24, 8, 8), (-69, -30, 5, 14))), 0, 1)
    gelo = np.clip(np.maximum((lat - 66) / 5, (-lat - 63) / 4) + dentro(-42, 73, 14, 13) * 1.4, 0, 1)
    raso = map_coordinates(gaussian_filter(mapa, (9, 9), mode=('nearest', 'wrap')), [((90 - lat) / 180 * alt - .5).clip(0, alt - 1), ((lon + 180) % 360) / 360 * larg - .5], order=1, mode='wrap')
    p = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]
    mar = p(rgb('#1668e6'), rgb('#29b6f2'), np.clip(raso * 1.7, 0, 1))
    chao = p(p(rgb('#2fae4e'), rgb('#7cc94a'), np.clip((np.abs(lat) - 18) / 30, 0, 1)), rgb('#f2c25c'), seco)
    c = p(mar, chao, terra)
    c = p(c, rgb('#f8fbff'), gelo * np.maximum(terra, (np.abs(lat) > 74)))
    media, desvio = regua()
    return p(c, np.ones(3), np.clip(((nublado(lon, lat) - media) / desvio - .95) / .5, 0, 1) * .94)


def nublado(lon, lat, semente=4):
    """Nuvens: ruído na própria esfera, esticado para os lados, por isso a fita emenda sem risco. Entre 239 sortes, esta deixa o Brasil e a África quase limpos."""
    a, b = np.radians(lon), np.radians(lat)
    sorte = np.random.default_rng(semente)
    ponto = np.stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b) * 2.3])
    ponto = ponto + .25 * np.sin(ponto[::-1] * 5)
    return sum(peso * map_coordinates(sorte.random((64, 64, 64)).astype('float32'), [(k + 2.6) * passo % 63 for k in ponto], order=3, mode='wrap') for passo, peso in ((4.2, 1.), (9, .42), (19, .14)))


@cache
def regua():
    """Média e desvio do ruído no planeta inteiro: um pedaço da fita sai com as mesmas nuvens da fita toda."""
    n = nublado(*np.meshgrid(np.arange(-180, 180, 3.), np.degrees(np.arcsin(np.linspace(.985, -.985, 66)))))
    return n.mean(), n.std()


def fita(r, s=2, de=0, ate=None):
    """A volta inteira do planeta numa fita que emenda: no jogo ela corre para a direita por baixo da sombra. Largura 2πr mais o disco; altura já achatada nos polos."""
    volta, n = round(2 * np.pi * r) * s, round(2 * r * s)
    v, u = np.mgrid[:n, de:volta + n if ate is None else ate].astype(float)
    return cores((u + .5) / volta * 360 - 180, np.degrees(np.arcsin((1 - (v + .5) / n * 2).clip(-1, 1))))


def janela(r, lon0=-52, s=2):
    """O pedaço da fita com o meridiano lon0 no meio, do jeito que o jogo mostra: é ele que vai pintado no fundo, para nada pular quando o planeta começa a girar."""
    volta, n = round(2 * np.pi * r) * s, round(2 * r * s)
    x = round(((lon0 + 180) / 360 * volta - n / 2) % volta)
    return fita(r, s, x, x + n)


def sombra(r, s=2, luz=(-.62, .42, .66)):
    """O que fica parado por cima da fita: noite do lado de cá, brilho do lado do Sol e a beira azul da atmosfera. Cor e alfa."""
    n = round(2 * r * s)
    v, u = (np.mgrid[:n, :n] + .5) / n * 2 - 1
    d = np.hypot(u, v)
    z = np.sqrt((1 - d * d).clip(0))
    l = np.array(luz) / np.linalg.norm(luz)
    claro = u * l[0] - v * l[1] + z * l[2]
    noite = np.clip((.42 - claro) / .75, 0, 1) ** 1.15 * .9
    aro = np.clip((d - .8) / .2, 0, 1) ** 2 * np.clip(claro + .35, 0, 1) * .85
    sol = np.clip((claro - .86) / .14, 0, 1) ** 2 * .32
    cor, a = np.broadcast_to(rgb('#060a3a'), (n, n, 3)), noite
    for tom, k in ((rgb('#8fe6ff'), aro), (np.ones(3), sol)):
        soma = k + a * (1 - k)
        cor, a = (tom * k[..., None] + cor * (a * (1 - k))[..., None]) / np.maximum(soma, 1e-4)[..., None], soma
    return cor, a


if __name__ == '__main__':
    desenha(sys.argv[1])
