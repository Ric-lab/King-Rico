"""Letreiros em relevo. Uso: python letreiro.py <baloo.ttf> <saida.png> <super|mega|max> [px_por_celula]. Uma célula por letra e a última com o ×N.
O relevo sai da distância até a borda de cada letra, com luz de cima à esquerda: contorno liso e canto redondo."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur
font, out, cell = sys.argv[1], sys.argv[2], int(sys.argv[4]) if len(sys.argv) > 4 else 264
K = 3; N = cell*K; U = N/264  # U: 1 px da célula final
# Corpo claro, corpo escuro, sombra do rebordo e miolo. O ×N tem a cor dele na roleta: ×2 roxo, ×5 vermelho rosado, ×10 laranja.
PINK, PURPLE, RED, ORANGE = ('#ff2f8e', '#c2006a', '#b00060', '#5a0a3c'), ('#9a34e0', '#5a12a4', '#4a0c90', '#33085e'), ('#ee1552', '#a80038', '#92002e', '#4c0018'), ('#ff7a12', '#c23c00', '#a83400', '#5a1a00')
# As três últimas: tamanho do ×N e onde o × acaba e o número começa, em células.
WORD, TIMES, body_of, times_of, big, left, right = {'super': ('SUPER', '×2', PINK, PURPLE, 162, .46, .475), 'mega': ('MEGA', '×5', PURPLE, RED, 162, .46, .475), 'max': ('MAX', '×10', RED, ORANGE, 126, .345, .35)}[sys.argv[3]]
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)])/255
def inside(mask): return edt(mask)-edt(~mask)
def grow(dist, r, soft): return blur((dist > -r*U).astype(float), soft*U) > .5
def drop(mask, n):
    m = mask.copy()
    for k in range(1, int(n*U)+1): m[k:] |= mask[:-k]
    return m
def light(mask, width, power=1.):
    """Normal de um rebordo arredondado e a luz que ele recebe."""
    d = np.clip(edt(mask)/(width*U), 0, 1); h = blur(np.sqrt(1-(1-d)**2)*width*U*power, 1.1*U)
    gy, gx = np.gradient(h); n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    l = np.array([-.34, -.72, .60]); l /= np.linalg.norm(l); half = l+[0, 0, 1]; half /= np.linalg.norm(half)
    return (n@l), np.clip(n@half, 0, 1)
def paint(canvas, mask, color, diffuse=None, shine=None, amount=.5, gloss=26, dark='#d96a00', depth=.75):
    a = np.clip(blur(mask.astype(float), .32*U), 0, 1)[..., None]; c = np.broadcast_to(color, canvas.shape[:2]+(3,)).copy()
    if diffuse is not None:
        k = (diffuse-.60)[..., None]; s = np.clip(-k*1.15, 0, depth)  # Sombra tingida, nunca cinza.
        c = np.where(k > 0, c+(1-c)*np.clip(k*1.05, 0, 1), c*(1-s)+rgb(dark)*s)
        c = c+(1-c)*np.clip(shine[..., None]**gloss*amount, 0, 1)
    canvas[..., :3] = canvas[..., :3]*(1-a)+c*a; canvas[..., 3:] = canvas[..., 3:]*(1-a)+a
def sign(text, size, tone):
    f = ImageFont.truetype(font, round(size*U)); im = Image.new('L', (N, N)); d = ImageDraw.Draw(im)
    if len(text) == 1: d.text((N/2, N*.455), text, 255, font=f, anchor='mm')
    else: d.text((N*left, N*.46), text[0], 255, font=f, anchor='rm'); d.text((N*right, N*.46), text[1:], 255, font=f, anchor='lm')
    core = np.array(im) > 127; dist = inside(core); face = grow(dist, 1.5, 2.2); dist = inside(face)
    wine, body, trim = grow(dist, 8, 3), grow(dist, 17, 5), grow(dist, 23.5, 6); canvas = np.zeros((N, N, 4)); y = np.linspace(0, 1, N)[:, None, None]
    deep = drop(trim, 11); shade = np.clip((np.arange(N)[:, None]/N-.2)/.8, 0, 1)[..., None]
    paint(canvas, deep, rgb('#c25a00')*(1-shade*.25)); paint(canvas, trim, rgb('#ffbe2a'), *light(trim, 5), .7, 18)
    paint(canvas, body, rgb(tone[0])*(1-shade*.16)+rgb(tone[1])*shade*.16, *light(body, 8), .55, 30, tone[2])
    paint(canvas, drop(wine, 3), rgb(tone[3]))
    rows = np.where(face.any(1))[0]; t = np.clip((np.arange(N)-rows[0])/(rows[-1]-rows[0]), 0, 1)
    ramp = np.dstack([np.interp(t, [0, .30, .62, 1], [rgb(h)[k] for h in ('#fffbe0', '#ffe95c', '#ffc31c', '#ff8a0a')]) for k in range(3)]).reshape(N, 1, 3)
    paint(canvas, face, np.broadcast_to(ramp, (N, N, 3)), *light(face, 15), .9, 30, '#ff8206', .62)
    # Reflexo macio na metade de cima, como esmalte.
    gloss = grow(dist, -7, 1.5) & (np.arange(N)[:, None] < rows[0]+(rows[-1]-rows[0])*.42)
    g = blur(gloss.astype(float), 2.2*U)[..., None]*.42*(1-t.reshape(N, 1, 1)); canvas[..., :3] += (1-canvas[..., :3])*g
    return Image.fromarray((np.clip(canvas, 0, 1)*255).astype('uint8'), 'RGBA').resize((cell, cell), Image.LANCZOS)
cells = [sign(c, 176, body_of) for c in WORD]+[sign(TIMES, big, times_of)]
sheet = Image.new('RGBA', (cell*len(cells), cell))
for i, art in enumerate(cells): sheet.paste(art, (i*cell, 0))
sheet.save(out)
