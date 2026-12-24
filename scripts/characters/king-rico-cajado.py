"""Monta o King do jogo já com o cajado na mão: uma imagem pronta por pose.

Entrada: os 12 desenhos aprovados de `poses-violet-v3/` (com o cetro antigo) e o mestre do cajado.
O cetro antigo sai, a orelha e a capa que ele cobria voltam do outro lado do próprio King,
o cajado entra por trás dos dedos e a borda serrilhada é alisada. Nada é repintado à mão.
Trocar de cajado = trocar CAJADO, GRIP e rodar de novo: python3 scripts/characters/king-rico-cajado.py
"""
from multiprocessing import Pool
from pathlib import Path
import sys
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'art-source/king-rico/poses-violet-v3'
CAJADO = ROOT / 'art-source/king-rico/cajado-serpentina-v2.png'
OUT = ROOT / 'assets/king-rico/violet-v4'
POSES = 'master blink wink look happy sad surprised crouch2 cheerRise cheer cheerFall land'.split()
# Tudo em unidades do quadro de 400. Mão, escala do cetro antigo e altura da ponta do cajado em cada desenho.
HAND = {'surprised': (97, 241, .96, 386), 'cheerFall': (94, 218, .96, 367), 'crouch2': (91, 259, .96, 379)}
STAND = (88, 241, 1, 386)
HEIGHT = 270          # altura do cajado: o centro da esmeralda fica na base dos olhos (dono, 23/12)
SHAFT = (330, 1700)   # onde o cabo liso começa e acaba no mestre, em pixels
SQUASH = .84          # só o cabo encurta: esmeralda e ponteira guardam a forma, e a fita dá as mesmas voltas
GRIP = 1.2            # o cabo passa este tanto à direita do meio dos dedos
K = 3.2               # pixels de trabalho por unidade (1280 no quadro)
SIZE = 640            # imagem final

yy, xx = np.mgrid[0:1280, 0:1280] / K


def cell(name):
    return np.array(Image.open(SRC / f'{name}.webp').convert('RGBA'))


def clean(raw):
    """Tira a sombra e a névoa do recorte, alisa o contorno e troca a cor suja da borda pela de dentro."""
    rgb, a = raw[..., :3].astype(np.float32), raw[..., 3]
    hi, lo = rgb.max(2), rgb.min(2)
    shadow = (hi - lo < 26) & (np.mgrid[0:512, 0:512][0] > 462) & (hi < 196)
    solid = (a > 140) & ~shadow
    solid = nd.binary_opening(solid, iterations=2)
    floor = np.mgrid[0:512, 0:512][0] > 468
    solid = np.where(floor, nd.binary_opening(solid, iterations=6), solid)
    parts, n = nd.label(solid)
    solid = parts == 1 + np.argmax(nd.sum(solid, parts, range(1, n + 1)))
    solid = nd.binary_fill_holes(solid) & ((a > 90) | nd.binary_erosion(solid, iterations=3))
    core = nd.binary_erosion(solid, iterations=3)
    near = nd.distance_transform_edt(~core, return_distances=False, return_indices=True)
    rgb = np.where(core[..., None], rgb, rgb[near[0], near[1]])
    big = cv2.resize(rgb, (1280, 1280), interpolation=cv2.INTER_CUBIC).clip(0, 255)
    edge = cv2.GaussianBlur(cv2.resize(solid.astype(np.float32), (1280, 1280), interpolation=cv2.INTER_LINEAR), (0, 0), 3.4)
    return big, np.clip((edge - .5) / .26, 0, 1)


def soft(mask, sigma):
    return cv2.GaussianBlur(mask.astype(np.float32), (0, 0), sigma * K)


def fit(moving, still, box, free):
    """Encaixa o lado espelhado em cima do lado de verdade, medindo só onde os dois aparecem."""
    x0, y0, x1, y1 = [int(v * K) for v in box]
    gray = lambda c: cv2.cvtColor((c[0] * c[1][..., None]).astype(np.uint8), cv2.COLOR_RGB2GRAY)[y0:y1, x0:x1].astype(np.float32)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        _, warp = cv2.findTransformECC(gray(still), gray(moving), warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 220, 1e-6),
                                       (free[y0:y1, x0:x1] * 255).astype(np.uint8), 9)
    except cv2.error:
        print('  sem encaixe automático em', box)
    full = np.eye(3, dtype=np.float64); full[:2] = warp
    move = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1.]])
    m = (move @ full @ np.linalg.inv(move))[:2]
    take = lambda im, how: cv2.warpAffine(im, m, (1280, 1280), flags=how | cv2.WARP_INVERSE_MAP)
    rgb, a = take(moving[0].astype(np.float32), cv2.INTER_LINEAR), take(moving[1].astype(np.float32), cv2.INTER_LINEAR)
    # Mesma luz dos dois lados.
    both = np.zeros_like(free); both[y0:y1, x0:x1] = free[y0:y1, x0:x1]
    both &= (a > .98) & (still[1] > .98)
    if both.sum() > 500:
        rgb = (rgb * np.clip(still[0][both].mean() / rgb[both].mean(), .85, 1.18)).clip(0, 255)
    return rgb, a


def blend(rgb, a, new, w):
    """Mistura com alfa pré-multiplicado, para a emenda não escurecer a borda."""
    w = w[..., None]
    a2 = a[..., None] * (1 - w) + new[1][..., None] * w
    c = rgb * a[..., None] * (1 - w) + new[0] * new[1][..., None] * w
    return np.where(a2 > 1e-3, c / np.maximum(a2, 1e-3), new[0]), a2[..., 0]


def over(rgb, a, top, ta):
    ta = ta[..., None]
    out = ta + a[..., None] * (1 - ta)
    return np.where(out > 1e-3, (top * ta + rgb * a[..., None] * (1 - ta)) / np.maximum(out, 1e-3), top), out[..., 0]


def king(name, twin, cajado=True):
    """`cajado=False` devolve o King de mãos vazias, para recortes só do rosto (ícone do aplicativo)."""
    hx, hy, s, foot = HAND.get(name, STAND)
    rgb, a = clean(cell(name))
    u, v = (xx - hx) / s, (yy - hy) / s
    # Onde estava o cetro antigo.
    old = ((u / 34) ** 2 + ((v + 73) / 30) ** 2 < 1) | (np.hypot(u, v + 114) < 19) | \
          ((np.abs(u) < 17.5) & (v > -112) & (v < -18)) | ((np.abs(u) < 11.5) & (v > -60) & (v < 78)) | \
          ((np.abs(u) < 19) & (v > 30) & (v < 80)) | ((u > 0) & (u < 20) & (v > 25) & (v < 42))
    g = rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])
    box = (u > -36) & (u < 27) & (v > -25) & (v < 27)
    fist = box & (g < 6) & ~((rgb[..., 0] > 150) & (rgb[..., 2] < 90) & (rgb[..., 1] > 70)) & (a > .5) & (rgb.max(2) > 74) & \
        ~((v > 17) & (u > 6) & (rgb.min(2) > 120))
    fist = nd.binary_opening(fist, iterations=5)
    parts, n = nd.label(fist)
    if n:
        fist = np.isin(parts, 1 + np.flatnonzero(nd.sum(fist, parts, range(1, n + 1)) > 1500))
    hole = nd.binary_dilation(old, iterations=6) & ~nd.binary_dilation(fist, iterations=2)
    free = ~nd.binary_dilation(old, iterations=14) & ~box
    flip = lambda c: (c[0][:, ::-1], c[1][:, ::-1])
    self_ = flip((rgb, a))
    ear = fit(self_ if name not in ('cheer', 'cheerRise') else flip(twin['master']), (rgb, a),
              (hx - 60, hy - 205, hx + 45, hy - 38), free & (xx < hx + 45 * s))
    # Do outro lado vem só orelha: nada de gola, braço ou vazio entre a orelha e a mão.
    er = ear[0]
    lobe = (er[..., 2] > er[..., 1] + 25) & (er[..., 0] > er[..., 1] + 12) & (er[..., 0] < er[..., 2] * 1.3)
    lobe = nd.binary_opening(lobe & (ear[1] > .5), iterations=6)
    lobe = cv2.morphologyEx(lobe.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71))) > 0
    pure = nd.binary_erosion(lobe & (er[..., 2] > er[..., 1] + 25) & (er[..., 0] < er[..., 2] * 1.15), iterations=5)
    near = nd.distance_transform_edt(~pure, return_distances=False, return_indices=True)
    er = np.where(pure[..., None], er, er[near[0], near[1]])
    ear = (er,  np.clip((soft(lobe, .6) - .5) * 3 + .5, 0, 1) * np.clip((-42 - v) / 2, 0, 1))
    cape = fit(self_ if name in ('cheerFall', 'crouch2') else flip(twin['cheerRise']), (rgb, a),
               (hx - 45, hy + 26, hx + 40, min(398, hy + 140)), free & (xx < hx + 40 * s))
    # E da capa, só o pano: a unha da outra mão não vem junto.
    cr = cape[0]
    cloth = (cr[..., 0] > cr[..., 2] * 2.4) & (cr[..., 0] > 60)
    near = nd.distance_transform_edt(~nd.binary_erosion(cloth, iterations=5), return_distances=False, return_indices=True)
    cape = (np.where((cloth & (v > 34))[..., None], cr, cr[near[0], near[1]]), cape[1] * ~((u < -6) & (v < 44)))
    w = np.clip(soft(hole, 2.2) * 2, 0, 1)
    up = np.clip((hy - 8 - yy) / 6, 0, 1)
    body, ba = blend(rgb, a, ear, w * up)
    # Fecha a falhinha que sobra na ponta de baixo da orelha.
    tip = (u > 4) & (u < 52) & (v > -78) & (v < -40)
    whole = cv2.morphologyEx(ba.astype(np.float32), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
    skin = nd.binary_erosion((ba > .98) & (body[..., 2] > body[..., 1] + 25) & (body[..., 0] < body[..., 2] * 1.15), iterations=4)
    near = nd.distance_transform_edt(~skin, return_distances=False, return_indices=True)
    fill = tip & (whole > ba + .02)
    body = np.where(fill[..., None], body[near[0], near[1]], body)
    ba = np.where(fill, whole, ba)
    body, ba = blend(body, ba, cape, w * np.clip((yy - hy - 8) / 6, 0, 1))
    # Entre os dedos e o polegar aparecia o cabo verde: atrás do cajado fica a palma.
    hollow = box & (u < 14) & (v < 21) & nd.binary_closing(fist, iterations=26) & ~fist
    body = np.where((soft(hollow, .5) > .3)[..., None], np.float32([64, 26, 96]), body)
    ba = np.maximum(ba, soft(hollow, .4) * hollow)

    staff = np.array(Image.open(CAJADO).convert('RGBA'))
    a0, a1 = SHAFT
    pole = np.array(Image.fromarray(staff[a0:a1]).resize((staff.shape[1], round((a1 - a0) * SQUASH)), Image.LANCZOS))
    staff = np.concatenate([staff[:a0], pole, staff[a1:]])
    ys, xs = np.where(staff[..., 3] > 40)
    top, end = ys.min(), ys.max()
    k = HEIGHT * s / (end - top)
    row = int(end - (foot - hy) / k)
    line = np.flatnonzero(staff[row - 60:row + 60, :, 3].mean(0) > 60)
    mid = (line[0] + line[-1]) / 2
    m = np.float32([[k * K, 0, (hx + GRIP - mid * k) * K], [0, k * K, (foot - end * k) * K]])
    pre = staff.astype(np.float32); pre[..., :3] *= pre[..., 3:] / 255
    pre = cv2.warpAffine(cv2.GaussianBlur(pre, (0, 0), .45 / (k * K)), m, (1280, 1280), flags=cv2.INTER_AREA)
    sa = pre[..., 3] / 255 * cajado
    st = pre[..., :3] / np.maximum(sa[..., None], 1e-3)

    # Sombra do cajado no corpo e dos dedos no cajado: é o que prende um no outro.
    cast = np.roll(soft(sa, 1.5), (int(1.6 * K), int(1.8 * K)), (0, 1))
    body = body * (1 - .36 * cast[..., None] * (1 - sa[..., None]))
    hand = np.clip((soft(fist, .42) - .32) / .36, 0, 1) * np.minimum(1, a * 1.0)
    st = st * (1 - .42 * np.clip(np.roll(soft(fist, 1.1), int(1.1 * K), 0) * 1.2, 0, 1)[..., None])
    out, oa = over(body, ba, st.clip(0, 255), sa)
    out, oa = over(out, oa, rgb, hand)
    im = np.dstack([out * oa[..., None], oa * 255]).clip(0, 255).astype(np.float32)
    im = cv2.resize(im, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
    al = im[..., 3:] / 255
    return Image.fromarray(np.dstack([(im[..., :3] / np.maximum(al, 1e-3)), im[..., 3]]).clip(0, 255).round().astype(np.uint8), 'RGBA')


def make(name):
    twin = {n: clean(cell(n)) for n in ('master', 'cheerRise')}
    king(name, twin).save(OUT / f'{name}.webp', 'WEBP', quality=93, method=6)
    print(name, (OUT / f'{name}.webp').stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    cv2.setNumThreads(1)
    with Pool(4) as pool:
        pool.map(make, sys.argv[1:] or POSES, 1)
