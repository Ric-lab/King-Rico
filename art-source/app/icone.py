"""Ícone do aplicativo e capa que o celular mostra antes de o jogo abrir: o King Rico do jogo, sorrindo.

O Android monta a capa com este ícone sobre a cor `background_color` do manifest. Por isso o fundo daqui
termina exatamente nessa cor: a capa emenda na tela de carregamento sem quadrado em volta.
Trocou de King? Rode de novo com outro número em VERSAO e atualize `manifest.webmanifest` e `scripts/build.mjs`:
o Chrome só troca o ícone de quem já instalou quando o endereço do arquivo muda.
Uso: python3 art-source/app/icone.py
"""
import importlib.util
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets/app'
VERSAO = 3
NIGHT, GLOW = (np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], 'float32') / 255 for c in ('250626', '8c1f74'))
SIDE = 1024


def face():
    """Rosto, coroa e capa em 1280 x 1280."""
    spec = importlib.util.spec_from_file_location('cajado', ROOT / 'scripts/characters/king-rico-cajado.py')
    poses = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(poses)
    poses.SIZE = 1280
    twin = {n: poses.clean(poses.cell(n)) for n in ('master', 'cheerRise')}
    rico = np.array(poses.king('happy', twin, cajado=False)).astype('float32') / 255
    r, g, b = (rico[..., i] for i in range(3))
    # O busto acaba na barra dourada da capa e no broche: braços, mãos e barriga ficam de fora.
    trim = ((r > .5) & (r - b > .3) & (g > .22)) | (b > r + .18)
    trim[:585], trim[748:], trim[:, :340], trim[:, 962:] = 0, 0, 0, 0
    trim = cv2.morphologyEx(trim.astype('uint8'), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    _, parts, stats, _ = cv2.connectedComponentsWithStats(trim)
    trim = parts == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    cols = np.flatnonzero(trim.any(0))
    end = np.full(1280, 648.)                                                      # fora da capa só existe orelha
    low = 1279 - np.argmax(trim[::-1, cols], 0)
    end[cols] = cv2.medianBlur(low.astype('float32').reshape(1, -1), 5).ravel()
    keep = (np.arange(1280)[:, None] <= end[None]).astype('float32')
    solid = np.minimum(rico[..., 3], cv2.GaussianBlur(keep, (0, 0), 1.2))
    a = np.clip((cv2.GaussianBlur(solid, (0, 0), 4) - .5) / .3, 0, 1)             # alisa orelha e barra
    rico[..., 3] = a
    return rico


def icon(rico, wide, top):
    """`wide`: largura das orelhas no ícone; `top`: onde começa a coroa. Tudo em fração do lado."""
    yy, xx = np.mgrid[:SIDE, :SIDE].astype('float32') / SIDE
    d = np.sqrt(((xx - .5) / .47) ** 2 + ((yy - .5) / .47) ** 2)
    light = (np.clip(1 - d, 0, 1) ** 1.25)[..., None]
    img = NIGHT + (GLOW - NIGHT) * light
    k = wide * SIDE / 966                                    # as orelhas ocupam 966 pixels do desenho
    m = np.float32([[k, 0, SIDE / 2 - 642 * k], [0, k, top * SIDE - 40 * k]])
    pre = np.dstack([rico[..., :3] * rico[..., 3:], rico[..., 3]])
    pre = cv2.warpAffine(pre, m, (SIDE, SIDE), flags=cv2.INTER_CUBIC).clip(0, 1)
    a = pre[..., 3:]
    shade = np.roll(cv2.GaussianBlur(pre[..., 3], (0, 0), 22), 16, 0)[..., None]
    img = img * (1 - .45 * shade * (1 - a))
    img = img * (1 - a) + pre[..., :3]
    soft = cv2.GaussianBlur(img, (0, 0), 3)
    img = np.where(a > .02, img + (img - soft) * .55, img)   # o rosto continua nítido no tamanho de um dedo
    return Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype('uint8'))


def main():
    rico = face()
    full = icon(rico, .96, .16)
    # O Android recorta este num círculo ou num quadrado de cantos redondos: rosto, coroa e broche ficam dentro da área segura.
    safe = icon(rico, 1.0, .145)
    for image, name, size in ((full, 'icon', 192), (full, 'icon', 512), (safe, 'icon-recorte', 512), (safe, 'apple-touch-icon', 180)):
        file = OUT / (f'{name}-v{VERSAO}.png' if name.startswith('apple') else f'{name}-v{VERSAO}-{size}.png')
        image.resize((size, size), Image.LANCZOS).save(file, optimize=True)
        print(file.relative_to(ROOT), file.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
