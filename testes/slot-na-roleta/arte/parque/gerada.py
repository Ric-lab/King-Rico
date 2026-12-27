"""Da pintura do gerador de imagem para o jogo: veste a cena com a moldura, recorta o que passa na frente dos fogos e dos cavalos e grava as medidas.

python gerada.py saída [pasta-dos-cavalos]

As fontes estão em gerada/: a cena pintada (cena.webp), a moldura do jogo com o vão transparente (moldura.webp) e os recortes do castelo e da barra da lona.
Como a cena foi pintada está em pinta.py.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from jogo import TELA, cavalos, grava, justa, no_quadro, olho, recorta
from quadro import W, H, FUNDO

AQUI = Path(__file__).parent / 'gerada'
# Medidas na pintura, em pontos do quadro (863 x 1823).
CARROSSEL = (37.755, 229.234, 302.05)                                     # canto e lado do pedaço em que ele foi pintado
CASTELO = (430, 0, 800, 210)                                              # até onde os fogos chegam por trás das torres e da cortina
CAIXA, BARRA, MIOLO = (72, 356, 308, 474), (72, 356, 308, 392), (164, 385, 218, 467)
EIXO, TABLADO, RAIO = 188.4, 466.6, 80                                    # o meio do carrossel, a altura do piso dele e a volta dos cavalos
JANELAS = [[662.6, 224.8, 5.4], [624.2, 343.4, 8.1], [672.6, 343.4, 8.1], [719.6, 343.4, 8.1], [673.4, 283.4, 4.8], [580.8, 323.2, 4.8], [766.6, 337.4, 5.2], [533.8, 426.2, 4.8], [673.6, 452, 13]]
LAMPADAS = [[x, y, k % 2] for k, (x, y) in enumerate([(76.4, 366), (88.3, 365.2), (104.6, 364.4), (121.6, 363.3), (145.1, 362.5), (168.4, 362.1), (194.6, 362.1), (219.3, 362.6), (243.4, 363.4), (262.5, 364.4), (279.8, 365.3), (292.2, 366.5), (302.4, 367.4)])]


def pinta(cena):
    """A cena na largura do jogo. Ela acaba atrás da roda: o fim da praça é esticado até o piso."""
    lado, pe = TELA[0], round((FUNDO + 6) / H * TELA[1])
    g = cv2.resize(cena, (lado, round(lado * cena.shape[0] / cena.shape[1])), interpolation=cv2.INTER_AREA)
    corte = round(560 / H * TELA[1])
    sobra, falta = len(g) - 1 - corte, pe - corte                            # estica cada vez mais, sem quina: as linhas do chão entortam de leve em vez de quebrar
    de = np.r_[np.arange(corte), corte + sobra * (1 - (1 - np.arange(falta) / falta) ** (falta / sobra))].astype('f4')
    g = cv2.remap(g, np.arange(lado, dtype='f4')[None].repeat(pe, 0), de[:, None].repeat(lado, 1), cv2.INTER_LINEAR)
    return np.clip(g + (g - cv2.GaussianBlur(g, (0, 0), .9)) * .35, 0, 1)   # devolve o fio que a redução tira


def cheia(nome, x, y, lado):
    """Um recorte guardado, no lugar dele dentro da pintura do jogo."""
    r = np.asarray(Image.open(AQUI / nome).convert('L'), 'f4') / 255
    k = TELA[0] / W
    r = cv2.warpAffine(r, np.float32([[lado * k / r.shape[1], 0, x * k], [0, lado * k / r.shape[1], y * k]]), TELA, flags=cv2.INTER_AREA)
    return r.clip(0, 1)


def volta(n=48):
    """O meio da foto do cavalo na volta. A haste acaba 54,8 abaixo do meio e encosta no tablado, que é visto um nada de cima."""
    t = 2 * np.pi * np.arange(n) / n
    return [[round(float(EIXO + RAIO * np.sin(a)), 2), round(float(TABLADO - 54.8 + 2.2 * np.cos(a)), 2)] for a in t]


def main(saida, manada=None):
    saida = Path(saida)
    cena = np.asarray(Image.open(AQUI / 'cena.webp').convert('RGB'), 'f4') / 255
    frente = np.asarray(Image.open(AQUI / 'moldura.webp').convert('RGBA'), 'f4') / 255
    moldura = frente[..., 3]
    fim = frente[..., :3].copy()
    dentro = pinta(cena)
    fim[:len(dentro)] = fim[:len(dentro)] * moldura[:len(dentro), :, None] + dentro * (1 - moldura[:len(dentro), :, None])
    grava(saida / 'roda-circus.webp', Image.fromarray(olho(fim)), 170_000, (88, 86, 84, 82, 80, 76))
    castelo, caixa, barra, miolo = (justa(c) for c in (CASTELO, CAIXA, BARRA, MIOLO))
    grava(saida / 'roda-cover-circus.webp', recorta(fim, np.maximum(cheia('castelo.png', 0, 0, W), moldura), castelo), 40_000, (88, 84, 80, 76), alpha_quality=90)
    lona = cheia('barra.png', *CARROSSEL)
    tambor = np.zeros(TELA[::-1], 'f4')
    x0, y0, x1, y1 = miolo
    tambor[y0:y1, x0:x1] = 1
    a, b = recorta(fim, lona, barra), recorta(fim, cv2.GaussianBlur(tambor, (0, 0), .6), miolo)
    junto = Image.new('RGBA', (a.width + b.width, max(a.height, b.height)))
    junto.paste(a, (0, 0))
    junto.paste(b, (a.width, 0))
    grava(saida / 'roda-carousel.webp', junto, 30_000, (92, 88, 84), alpha_quality=95)
    if manada:                                                               # os cavalos continuam fotografados em três dimensões (cavalo.py), com o rosa puxado para o creme e o ouro da pintura
        grava(saida / 'roda-horse.webp', cavalos(manada, (.99, 1.07, .97)), 70_000, (72, 66, 60, 54), alpha_quality=50)
    livre = lambda p: moldura[min(TELA[1] - 1, round(p[1] * TELA[1] / H)), min(TELA[0] - 1, max(0, round(p[0] * TELA[0] / W)))] < .05       # luz atrás da coluna ou da cortina não acende por cima dela
    fora = dict(cobre=no_quadro(castelo), caixa=no_quadro(caixa), barra=no_quadro(barra), miolo=no_quadro(miolo), volta=volta(),
                roda=[p for p in LAMPADAS if livre(p)], janelas=[p for p in JANELAS if livre(p)])
    (saida / 'parque.mjs').write_text('// Gerado por arte/parque/gerada.py: o que se mexe no Parque Real, em pontos do quadro (863 × 1823).\nexport const PARQUE=' + json.dumps(fora) + ';\n')
    print(len(fora['roda']), 'lâmpadas no carrossel e', len(fora['janelas']), 'janelas no castelo')


if __name__ == '__main__':
    main(*sys.argv[1:3])
