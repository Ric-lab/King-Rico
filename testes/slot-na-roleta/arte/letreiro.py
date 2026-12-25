"""As lâmpadas do letreiro de Dubai prontas em imagem, em três levas lado a lado (uma em cada três lâmpadas por leva).

python letreiro.py cenas          lê cenas/novos.mjs e grava cenas/roda-bulb.webp, roda-bulbs-arch.webp e roda-bulbs-palace.webp
Antes cada leva era uma sombra CSS por lâmpada, numa camada do tamanho da tela: abrir Dubai travava o celular (dono, 25/12).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ARCO, PALACIO = (32, 0, 136, 212), (0, 268, 356, 216)                   # recortes no quadro (x, y, largura, altura); o jogo usa os mesmos em vida.mjs
CENTRO, OURO = np.array([255, 253, 240.]), np.array([255, 181, 46.])


def erf(t):
    s, t = np.sign(t), np.abs(t)
    return s * (1 - (1 + .278393 * t + .230389 * t ** 2 + .000972 * t ** 3 + .078108 * t ** 4) ** -4)


def leva(pontos, raio, caixa, f):
    """Miolo claro e halo dourado de cada ponto, com fundo transparente: o desenho das sombras de antes."""
    x0, y0, w, h = caixa
    yy, xx = (np.mgrid[:round(h * f), :round(w * f)] + .5) / f
    halo, miolo = np.zeros(xx.shape), np.zeros(xx.shape)
    for x, y in pontos:
        d = np.hypot(xx - (x - x0), yy - (y - y0))
        halo = 1 - (1 - halo) * (1 - .78 * (.5 - .5 * erf((d - raio * .9 - 1) / (raio * 1.414))))
        miolo = np.maximum(miolo, .5 - .5 * erf((d - raio) / (raio * .3 * 1.414)))
    halo[halo < .012] = 0
    a = 1 - (1 - halo) * (1 - miolo)
    cor = (CENTRO * miolo[..., None] + OURO * (halo * (1 - miolo))[..., None]) / np.maximum(a, 1e-4)[..., None]
    return np.dstack([cor, a * 255]).clip(0, 255)


if __name__ == '__main__':
    pasta = Path(sys.argv[1])
    texto = (pasta / 'novos.mjs').read_text()
    dubai = json.loads(texto[texto.index('=') + 1:texto.rindex(';')])['dubai']
    def grava(nome, quadros):
        im = Image.fromarray((np.concatenate(quadros, 1) + .5).astype('uint8'))
        im.save(pasta / f'roda-{nome}.webp', quality=84, alpha_quality=86, method=6)
        print(nome, im.size, (pasta / f'roda-{nome}.webp').stat().st_size)
    um = [(10, 9.5 + 57 * k) for k in (-1, 0, 1)]                       # a coluna reta: uma lâmpada a cada 57 pontos, repetida pelo jogo
    grava('bulb', [leva(um, 4.1, (0, 0, 20, 57), 2)])
    grava('bulbs-arch', [leva([p[:2] for p in dubai['colunas'][0] if p[2] == g and p[1] < 200], 4.1, ARCO, 1.5) for g in range(3)])
    grava('bulbs-palace', [leva([p[:2] for p in dubai['palacio'] if p[2] == g], 2.2, PALACIO, 1.5) for g in range(3)])
