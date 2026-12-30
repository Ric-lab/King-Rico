"""Os recortes da cena de sol do Egito: python recortes.py lê gerada/cena.webp e grava piramides.png e esfinge.png.

A cena é uma pintura só, inteira, como Londres e Nova York (dono, 30/12). O contorno das pirâmides é reta, então ele é desenhado aqui; o da Esfinge sai da própria pintura.
gerada.py usa os dois para a pedra não mudar de desenho de uma hora para outra, e o das pirâmides também para as nuvens passarem por trás.
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).parent / 'gerada'
W, H = 1152, 1200
# O contorno medido na pintura: a pirâmide grande e a do meio. A Esfinge fica na frente da do meio, e o pé das três some na areia.
GRANDE = ((503, 612), (558, 522), (636, 416), (712.5, 320), (792, 215.5), (798, 204.5), (807, 196), (883, 101.5), (890, 95.5), (897, 94.5), (903, 98), (954, 153.5), (1005, 213), (1053, 267), (1090, 312), (1090, 616), (960, 617), (700, 617), (600, 613))
DO_MEIO = ((172, 612), (172, 508), (245, 415), (290, 356), (361, 271), (426, 351), (427.5, 361), (490, 432), (557.5, 523), (504, 612), (502, 617), (330, 619), (280, 612))
CERCA = (106, 376, 272, 626)                                                # onde a Esfinge está, com folga
borra = lambda v, s: cv2.GaussianBlur(v, (0, 0), s)


def forma(quinas, z=4):
    m = Image.new('L', (W * z, H * z))
    ImageDraw.Draw(m).polygon([(x * z, y * z) for x, y in quinas], fill=255)
    return borra(np.asarray(m.resize((W, H), Image.LANCZOS), 'f4') / 255, .6)


def estatua(cena):
    """A Esfinge, separada do céu, da pirâmide e da areia pela cor."""
    x0, y0, x1, y1 = CERCA
    m = np.full((H, W), cv2.GC_BGD, 'u1')
    m[y0:y1, x0:x1] = cv2.GC_PR_BGD
    for quinas, valor in ((((190, 380), (150, 392), (108, 482), (128, 505), (118, 580), (112, 616), (268, 616), (262, 580), (250, 505), (268, 480), (230, 392)), cv2.GC_PR_FGD),
                          (((190, 392), (156, 402), (126, 478), (150, 500), (136, 575), (130, 604), (166, 608), (172, 596), (214, 596), (222, 608), (254, 604), (246, 575), (236, 500), (250, 478), (222, 402)), cv2.GC_FGD)):
        m[forma(quinas, 2) > .5] = valor
    cv2.grabCut((cena[..., ::-1] * 255).astype('u1').copy(), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    m = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype('u1')
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), 'u1')), cv2.MORPH_CLOSE, np.ones((5, 5), 'u1'))
    _, partes, medidas, _ = cv2.connectedComponentsWithStats(m)
    return borra((partes == 1 + medidas[1:, 4].argmax()).astype('f4'), .7)


def main():
    cena = np.asarray(Image.open(AQUI / 'cena.webp').convert('RGB'), 'f4') / 255
    moldura = np.asarray(Image.open(AQUI / 'moldura.png').convert('L'), 'f4') / 255
    esfinge = estatua(cena) * (1 - moldura)
    piramides = np.maximum(forma(GRANDE), forma(DO_MEIO)) * (1 - moldura) * (1 - esfinge)
    for nome, m in (('piramides.png', piramides), ('esfinge.png', esfinge)):
        Image.fromarray((m.clip(0, 1) * 255 + .5).astype('u1')).save(AQUI / nome, optimize=True)


if __name__ == '__main__':
    main()
