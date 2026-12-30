"""python tira.py: a tira de água ao fundo do Monte Fuji, do Rio e de Sydney, que agua.mjs põe para andar.

Sai uma imagem por lugar: em cima a água lisa (sem os risquinhos pintados, que andando viram cobrinha, e com o que está na frente dela trocado pela água vizinha),
embaixo o recorte em cinza: branco onde é água, preto no gato, no arco, na Ópera, na areia. Roda depois de chao.py."""
import cv2
import numpy as np
from PIL import Image
from pathlib import Path

CENAS = Path(__file__).resolve().parent.parent / 'cenas'
REMENDO = CENAS.parent.parent / 'arte/cenas/roda-roo-patch.webp', (36, 370, 158, 550)      # o chão e a água atrás da mãe canguru, de fundos_novos.py
# onde os pilares acabam, onde a água começa e onde acaba: os mesmos números de vida.mjs
LUGARES = {'fuji': (51, 811, 394, 492), 'rio': (57, 806, 339, 420), 'sydney': (48, 815, 402, 494)}


def pedaco(img, k, x0, x1, y0, y1):
    return cv2.resize(img[round(y0 * k):round(y1 * k), round(x0 * k):round(x1 * k)], ((x1 - x0) * 2, (y1 - y0) * 2), interpolation=cv2.INTER_AREA)


def enche(m):                                     # tapa os buracos de dentro
    cont, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    return cv2.drawContours(np.zeros_like(m), cont, -1, 255, -1)


for lugar, (x0, x1, topo, base) in LUGARES.items():
    img = np.asarray(Image.open(CENAS / f'roda-{lugar}.webp').convert('RGB')).copy()
    k = img.shape[1] / 863
    if lugar == 'sydney':                         # a mãe canguru é uma peça que se mexe: atrás dela a água também anda
        art, (a, b, c, d) = REMENDO
        img[round(b * k):round(d * k), round(a * k):round(c * k)] = np.asarray(Image.open(art).convert('RGB').resize((round(c * k) - round(a * k), round(d * k) - round(b * k))))
    q = pedaco(img, k, x0, x1, topo, base)
    r, g, bl = (q[..., i].astype('i4') for i in range(3))
    if lugar == 'fuji':                           # os dois gatos e os pedestais, na frente de uma água lilás
        fundo = cv2.medianBlur(q[:, 300:1150], 31).mean(1, keepdims=True)
        frente = np.zeros(q.shape[:2], 'u1')
        for ex, dx, laje, bloco in ((108, 192, (95, 205), (102, 198)), (671, 765, (658, 768), (665, 761))):
            e, f = (ex - x0) * 2, (dx - x0) * 2
            alto = (424 - topo) * 2                  # o gato pela cor; a laje e o bloco são retos
            dif = np.abs(q[:alto, e:f].astype('f4') - fundo[:alto]).max(2)
            m = cv2.morphologyEx((dif > 26).astype('u1') * 255, cv2.MORPH_CLOSE, np.ones((7, 7), 'u1'))
            n, rot, info, _ = cv2.connectedComponentsWithStats(m)
            m = enche(((rot == 1 + info[1:, 4].argmax()) * 255).astype('u1'))
            frente[:alto, e:f] = m
            for (a, b), y0, y1 in ((laje, 423, 438), (bloco, 438, base)):
                frente[(y0 - topo) * 2:(y1 - topo) * 2, (a - x0) * 2:(b - x0) * 2] = 255
        agua = 255 - frente
        agua[(489 - topo) * 2:] = 0               # a calçada
    else:
        agua = ((bl - r > 28) & (g - r > 18)).astype('u1') * 255
        agua = cv2.morphologyEx(agua, cv2.MORPH_CLOSE, np.ones((5, 9), 'u1'))
        agua = cv2.morphologyEx(agua, cv2.MORPH_OPEN, np.ones((5, 5), 'u1'))
        if lugar == 'rio':                        # junto do horizonte o reflexo é claro, mas também é água; só o mastro fica de fora
            agua[:(350 - topo) * 2, :(498 - x0) * 2] = agua[:(362 - topo) * 2, (500 - x0) * 2:] = 255
            agua[:, round((747 - x0) * 2):round((750 - x0) * 2)] = 0
    dentro = cv2.erode(agua, np.ones((3, 3), 'u1'))
    # A água lisa: o que não é água recebe a cor da vizinha, os riscos saem na mediana e o reflexo largo fica.
    peso = (cv2.erode(agua, np.ones((9, 9), 'u1')) > 0).astype('f4')
    peso[:, :10] = peso[:, -10:] = 0             # a cor do pilar não entra
    soma, conta = q.astype('f4') * peso[..., None], peso
    lisa, falta = np.zeros_like(soma), np.ones_like(peso)
    for sx, sy in ((6, 6), (24, 10), (90, 10), (160, 40)):
        P = cv2.GaussianBlur(conta, (0, 0), sx, sigmaY=sy)
        V = cv2.GaussianBlur(soma, (0, 0), sx, sigmaY=sy) / np.maximum(P, 1e-6)[..., None]
        usa = falta * np.clip((P - .02) / .2, 0, 1)
        lisa += V * usa[..., None]
        falta -= usa
    lisa += V * falta[..., None]
    lisa = cv2.medianBlur(lisa.clip(0, 255).astype('u1'), 25)
    lisa = cv2.GaussianBlur(lisa, (0, 0), 5, borderType=cv2.BORDER_REPLICATE)
    mascara = cv2.GaussianBlur(dentro, (0, 0), 1)
    folha = np.concatenate([lisa, np.repeat(mascara[..., None], 3, 2)])
    destino = CENAS / f'roda-agua-{lugar}.webp'
    Image.fromarray(folha).save(destino, quality=86, method=6)
    print(lugar, folha.shape, destino.stat().st_size // 1024, 'KB')
