"""Relevo do globo: os continentes de verdade vistos de frente, com o Brasil no meio, simplificados para o traço do jogo.
land-110m.json vem do pacote npm world-atlas 2.0.2 (licença ISC; dados do Natural Earth, domínio público).
python -B globo.py land-110m.json globo.npz [lon lat]   ->  altura (0 a 1) e terra (0 a 1) num quadro do tamanho do disco"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur, label
fonte, saida = sys.argv[1:3]; lon0, lat0 = (float(v) for v in (sys.argv[3:5] or (-52, -4)))
t = json.load(open(fonte)); kx, ky = t['transform']['scale']; ox, oy = t['transform']['translate']
arcos = []
for a in t['arcs']:
    p = np.cumsum(np.array(a), 0); arcos.append(np.c_[p[:, 0] * kx + ox, p[:, 1] * ky + oy])
def anel(ids):
    q = []
    for i in ids:
        a = arcos[i] if i >= 0 else arcos[~i][::-1]; q.append(a if not q else a[1:])
    return np.concatenate(q)
W, H = 7200, 3600; im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
def poe(p): return [((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in p]
for g in t['objects']['land']['geometries']:
    for pol in (g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]):
        d.polygon(poe(anel(pol[0])), fill=255)
        for b in pol[1:]: d.polygon(poe(anel(b)), fill=0)
# o istmo da América Central é fino demais e sumia ao arredondar a costa: entra mais grosso
d.line(poe([(-98, 17.5), (-91, 15.5), (-86, 13), (-83.6, 10), (-81, 8.4), (-77.4, 7.6)]), fill=255, width=96, joint='curve')
m = np.asarray(im) > 127; N = 1200; v, u = np.mgrid[1:-1:N * 1j, -1:1:N * 1j]; r = np.hypot(u, v); dentro = r < 1
c = np.arcsin(np.clip(r, 0, 1)); la, lo = np.radians(lat0), np.radians(lon0); rr = np.maximum(r, 1e-9)
lat = np.arcsin(np.clip(np.cos(c) * np.sin(la) + v * np.sin(c) * np.cos(la) / rr, -1, 1)); lon = lo + np.arctan2(u * np.sin(c), rr * np.cos(la) * np.cos(c) - v * np.sin(la) * np.sin(c))
x = ((np.degrees(lon) + 180) % 360) / 360 * W; y = (90 - np.degrees(lat)) / 180 * H
terra = m[y.astype(int).clip(0, H - 1), x.astype(int) % W] & dentro
s = blur(terra.astype(float), N * .0085) > .5                               # costa arredondada, sem recorte miúdo
s &= r < .985
for alvo, minimo in ((s, .0022), (~s & dentro, .0016)):                      # some com ilhota e com lago
    n, k = label(alvo); area = np.bincount(n.ravel(), minlength=k + 1)
    for i in range(1, k + 1):
        if area[i] < minimo * N * N: s[n == i] ^= True
s &= dentro; dist = edt(s) - edt(~s); larg = N * .012; q = np.clip(dist / larg, 0, 1)
np.savez_compressed(saida, altura=np.sqrt(1 - (1 - q) ** 2).astype('f4'), terra=np.clip(dist / 3 + .5, 0, 1).astype('f4'))
Image.fromarray((s * 200 + dentro * 55).astype('uint8')).resize((400, 400), Image.LANCZOS).save(saida.replace('.npz', '.png'))
