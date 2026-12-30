"""python agua.py: a água lisa do Taj Mahal e do Mediterrâneo, que agua.mjs põe para andar.

As duas pinturas têm risquinhos brancos desenhados. Parados eram onda; andando viravam cobrinha. Aqui eles saem (mediana na vertical) e fica só a cor da água,
com o reflexo do horizonte, em imagem pequena. Roda depois de chao.py."""
import cv2
import numpy as np
from PIL import Image
from pathlib import Path

CENAS = Path(__file__).resolve().parent.parent / 'cenas'
LUGARES = {'taj-mahal': (51, 812, 505), 'mediterranean': (51, 812, 491)}        # onde os pilares acabam e onde a água começa, os mesmos números de vida.mjs
for lugar, (x0, x1, topo) in LUGARES.items():
    img = np.asarray(Image.open(CENAS / f'roda-{lugar}.webp').convert('RGB'))
    k = img.shape[1] / 863
    agua = cv2.resize(img[round(topo * k):round(1366 * k), round((x0 + 8) * k):round((x1 - 8) * k)], (x1 - x0, 1366 - topo), interpolation=cv2.INTER_AREA)
    lisa = agua.astype('f4')
    for _ in range(2):
        lisa = cv2.medianBlur(lisa.clip(0, 255).astype('u1'), 61).astype('f4')
    lisa = cv2.GaussianBlur(lisa, (0, 0), 14, borderType=cv2.BORDER_REPLICATE)
    perto = np.clip((np.arange(len(agua)) - 40) / 70, 0, 1)[:, None, None]        # no horizonte o reflexo pintado fica
    pronta = (agua * (1 - perto) + lisa * perto).clip(0, 255).astype('u1')
    pronta = np.concatenate([pronta, np.repeat(pronta[-1:], 1416 - 1366, 0)])       # atrás do aro a cor continua, para a onda não buscar o vazio
    Image.fromarray(cv2.resize(pronta, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA)).save(CENAS / f'roda-agua-{lugar}.webp', quality=88, method=6)
    print(lugar, (CENAS / f'roda-agua-{lugar}.webp').stat().st_size // 1024, 'KB')
