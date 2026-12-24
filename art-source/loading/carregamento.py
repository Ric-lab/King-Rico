"""Tela de carregamento: palco vazio (palco.webp) + o King Rico do jogo, acenando com o cajado.

O King sai do mesmo script das poses do jogo, em tamanho dobrado: trocou de cajado ou de King lá, rode de novo aqui.
Uso: python3 art-source/loading/carregamento.py   (refaz assets/brand/loading-king-rico-v2*.webp)
"""
import importlib.util
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / 'assets/brand'
WIDE, CENTER, FEET = 780, 384, 1026      # lado do desenho do King no palco, meio dos pés e linha do chão, em pixels


def king():
    spec = importlib.util.spec_from_file_location('cajado', HERE.parents[1] / 'scripts/characters/king-rico-cajado.py')
    poses = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(poses)
    poses.SIZE = 1280
    twin = {n: poses.clean(poses.cell(n)) for n in ('master', 'cheerRise')}
    return np.array(poses.king('cheerRise', twin)).astype('float32') / 255


def main():
    stage = np.array(Image.open(HERE / 'palco.webp').convert('RGB')).astype('float32') / 255
    h, w = stage.shape[:2]
    yy, xx = np.mgrid[:h, :w].astype('float32')
    rico = king()
    # farelos do recorte entre a barra da capa e os pés: a abertura tira o que é fino e alisa as unhas
    low = rico[1196:, :, 3]
    clean = cv2.GaussianBlur(cv2.morphologyEx((low > .5).astype('uint8'), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33))).astype('float32'), (0, 0), 2.6)
    rico[1196:, :, 3] = np.minimum(low, np.clip((clean - .42) / .3, 0, 1))
    rico[..., :3] *= rico[..., 3:]
    rico = cv2.resize(rico, (WIDE, WIDE), interpolation=cv2.INTER_AREA)
    x0, y0 = CENTER - WIDE // 2, round(FEET - WIDE * 625 / 640)
    piece = np.zeros((h, w, 4), 'float32')
    a, b = max(0, x0), min(w, x0 + WIDE)
    piece[y0:y0 + WIDE, a:b] = rico[:h - y0, a - x0:b - x0]
    alpha = piece[..., 3]
    # clarão quente atrás dele: o roxo do King não some no roxo da cortina
    glow = np.exp(-(((xx - CENTER) / 300) ** 2 + ((yy - 560) / 350) ** 2) * 1.5)[..., None]
    img = 1 - (1 - stage) * (1 - np.array([.95, .34, .30]) * .62 * glow * np.clip((900 - yy) / 90, 0, 1)[..., None])
    # sombra no chão: uma larga e macia, outra curta colada nos pés e na ponta do cajado
    floor = np.exp(-(((xx - CENTER) / 250) ** 2 + ((yy - FEET + 6) / 26) ** 2) ** 1.3)
    foot = np.zeros((h, w), 'float32')
    strip = alpha[FEET - 34:FEET + 6].max(0)
    foot[FEET - 12:FEET + 7] = strip
    foot = cv2.GaussianBlur(foot, (0, 0), 12, sigmaY=6)
    img = img * (1 - np.clip(.5 * floor + .62 * foot, 0, .85)[..., None] * np.array([.86, 1., .92]))
    # luz dos holofotes no contorno de cima
    edge = np.clip(alpha - np.roll(cv2.GaussianBlur(alpha, (0, 0), 2.4), 5, 0), 0, 1)[..., None] * alpha[..., None]
    img = img * (1 - alpha[..., None]) + piece[..., :3]
    img = 1 - (1 - img) * (1 - edge * np.array([1., .80, .52]) * .34)
    out = Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype('uint8'))
    out.save(OUT / 'loading-king-rico-v2.webp', 'WEBP', quality=90, method=6)
    out.resize((128, 228), Image.LANCZOS).save(OUT / 'loading-king-rico-v2-preview.webp', 'WEBP', quality=80, method=6)
    return out


if __name__ == '__main__':
    main()
