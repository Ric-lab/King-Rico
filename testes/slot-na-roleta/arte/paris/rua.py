"""O gerador entortou a rua na pintura de partida. Aqui ela volta reta de coluna a coluna: o asfalto e a luz são os da pintura, a quina torta e os riscos de ladrilho saem, e a faixa branca fica regular.
python rua.py pintura.png reta.png       (a saída é gerada/cena.webp, e as outras horas foram pintadas em cima dela)"""
import sys

import cv2
import numpy as np
from PIL import Image

T, B = 757, 878                                                              # onde a rua começa e acaba, na pintura


def entre(a, b, w):
    """1 entre a e b, com a borda suave."""
    v = np.arange(w) + .5
    return np.clip(np.minimum(v - a, b - v) + .5, 0, 1).astype('f4')


def asfalto(p):
    w = p.shape[1]
    liso = np.dstack([cv2.medianBlur((p[T + 4:B - 3, 160:1000, c] * 255).astype('u1'), 31) for c in range(3)]).astype('f4') / 255
    liso = cv2.resize(cv2.GaussianBlur(liso, (0, 0), 12, borderType=cv2.BORDER_REPLICATE), (840, B - T))
    rua = np.concatenate([np.repeat(liso[:, :1], 160, 1), liso, np.repeat(liso[:, -1:], w - 1000, 1)], 1)
    rua = cv2.GaussianBlur(rua, (0, 0), sigmaX=14, sigmaY=2, borderType=cv2.BORDER_REPLICATE)
    grao = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, rua.shape[:2]).astype('f4'), (0, 0), 1.1)
    v = (np.arange(T, B) - T) / (B - T)
    rua *= (1 + .018 * grao / grao.std())[..., None] * (1 - .16 * np.exp(-v * 14) - .05 * np.exp(-(1 - v) * 16))[:, None, None]      # o grão do piso e a sombra da guia
    z, faixa = 4, np.zeros(((B - T) * 4, w * 4), 'f4')
    for k in range(-6, 7):
        a = 576 + (k - .5) * 115 + 23
        if 0 < a + 69 and a < w:
            faixa[int((827 - T - 3) * z):int((827 - T + 3.4) * z), int(max(a, 0) * z):int(min(a + 69, w) * z)] = 1
    faixa = cv2.resize(faixa, (w, B - T), interpolation=cv2.INTER_AREA)[..., None]
    return rua * (1 - faixa) + np.array([.93, .93, .95], 'f4') * faixa


def calcada(p, novo):
    """A calçada de lá, inteira até as fachadas."""
    for limpa, a, b, peso in ((slice(170, 290), 56, 176, (176 - np.arange(56, 176)) / 20), (slice(880, 1000), 986, 1100, (np.arange(986, 1100) - 986) / 20)):
        cor = cv2.GaussianBlur(np.repeat(np.median(p[736:T, limpa], 1, keepdims=True), 3, 1), (0, 0), .8)[:, 1:2]
        q = (np.clip(peso, 0, 1)[None] * np.clip((np.arange(736, T) - 738) / 5, 0, 1)[:, None])[..., None].astype('f4')
        novo[736:T, a:b] = novo[736:T, a:b] * (1 - q) + cor * q


def na_frente(h, w):
    """As fachadas e os postes, que passam na frente da rua."""
    m = np.zeros((h, w), 'f4')
    m[T - 24:B + 4] = np.maximum(entre(-9, 65.2, w), entre(1090.2, w + 9, w))[None]
    y = np.abs(np.arange(h)[:, None] - 746.5)
    for cx, a, b in ((101, 96.6, 104.9), (1053, 1048.7, 1057.2)):
        m[T - 24:B + 4] = np.maximum(m[T - 24:B + 4], entre(a, b, w)[None])
        anel = 1 - np.hypot(np.abs(np.arange(w) - cx)[None] / 11.2, y / 9.4)
        m = np.maximum(m, np.clip(anel * 9 + .5, 0, 1).astype('f4'))
    return cv2.GaussianBlur(m, (0, 0), .45)[..., None]


if __name__ == '__main__':
    p = np.asarray(Image.open(sys.argv[1]).convert('RGB'), 'f4') / 255
    novo, r = p.copy(), slice(T - 24, B + 4)
    novo[T:B] = asfalto(p)
    calcada(p, novo)
    m = na_frente(*p.shape[:2])
    novo[r] = novo[r] * (1 - m[r]) + p[r] * m[r]
    Image.fromarray((novo.clip(0, 1) * 255 + .5).astype('u1')).save(sys.argv[2])
