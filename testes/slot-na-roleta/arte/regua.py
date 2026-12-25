"""TESTE · mede as dez peças da slot no tamanho em que aparecem no celular (lado maior com 170 pixels), para ver se são do mesmo conjunto.
uso: python -B testes/slot-na-roleta/arte/regua.py          as peças de agora
     python -B testes/slot-na-roleta/arte/regua.py previa   as da prévia, para comparar
contorno: contraste da borda com o papel | L: claridade média | preto, branco: extremos | luz x, y: para onde escurece (negativo = luz da esquerda, de cima)
traço: detalhe fino | ouro: matiz, vivacidade e claridade do dourado. No fim, os pares mais fáceis de confundir (menor = mais parecidos)."""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from padrao import LADO, para_lab
from simbolos import AQUI, PECAS, Q, da_previa


def pega(nome, previa):
    onde = PECAS[nome][0]
    if isinstance(onde, int): return (da_previa('symbols-v7.webp') if previa else Image.open(AQUI / 'symbols-v7.webp').convert('RGBA')).crop((onde * Q, 0, onde * Q + Q, Q))
    return da_previa(onde) if previa else Image.open(AQUI / 'pecas' / f'roda-{nome}.webp').convert('RGBA')


def norma(im, lado, quadro):
    a = np.asarray(im)[..., 3] > 128; y, x = np.where(a); b = (x.min(), y.min(), x.max() + 1, y.max() + 1); w, h = b[2] - b[0], b[3] - b[1]; k = lado / max(w, h)
    p = im.convert('RGBa').crop(b).resize((round(w * k), round(h * k)), Image.LANCZOS).convert('RGBA'); o = Image.new('RGBA', (quadro, quadro)); o.paste(p, ((quadro - p.width) // 2, (quadro - p.height) // 2)); return o


def mede(nome, im):
    a = np.asarray(norma(im, LADO, 184), float) / 255; m = a[..., 3] > .5; q = para_lab(a[..., :3]); L = q[..., 0]; C = np.hypot(q[..., 1], q[..., 2]); H = np.degrees(np.arctan2(q[..., 2], q[..., 1])) % 360
    g = np.asarray(norma(im, 944, 1024), float) / 255; d = distance_transform_edt(g[..., 3] > .5); Y = ((para_lab(g[..., :3])[..., 0] + 16) / 116) ** 3
    yy, xx = np.mgrid[:184, :184]; k = np.linalg.lstsq(np.c_[(xx[m] - 92) / 85, (yy[m] - 92) / 85, np.ones(m.sum())], L[m], rcond=None)[0]
    ouro = (H > 58) & (H < 92) & (C > 38) & (L > 25) & m if PECAS[nome][1].get('ouro') else np.zeros_like(m); o = [np.median(v[ouro]) if ouro.any() else np.nan for v in (H, C, L)]
    traco = np.abs(L - gaussian_filter(np.where(m, L, L[m].mean()), 1.2))[distance_transform_edt(m) > 3].mean()
    longe = np.stack([gaussian_filter(np.where(m, q[..., c], v), 5) for c, v in enumerate((99, 0, 2))], -1)
    return [1.03 / (np.median(Y[(d > 2) & (d <= 8)]) + .05), L[m].mean(), np.percentile(L[m], 2), np.percentile(L[m], 98), k[0], k[1], traco, *o], longe


if __name__ == '__main__':
    r = {n: mede(n, pega(n, 'previa' in sys.argv)) for n in PECAS}
    print('peça     contorno     L  preto branco  luz x  luz y  traço | ouro: matiz viva  L')
    for n, (v, _) in r.items(): print(f'{n:9}' + ' '.join(f'{x:7.1f}' if i == 0 else f'{x:6.1f}' for i, x in enumerate(v)))
    n = list(r); pares = sorted((np.sqrt(((r[a][1] - r[b][1]) ** 2).sum(-1)).mean(), a, b) for i, a in enumerate(n) for b in n[:i])
    print('mais parecidas: ' + ' | '.join(f'{a} e {b} {d:.0f}' for d, a, b in pares[:5]))
