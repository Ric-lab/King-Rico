# Bakes the King Rico interface for Unity from repository art and the CSS of the
# web preview (V-23). Nothing here is cut from a screenshot: every texture is drawn
# from a source SVG/webp or from the CSS numbers written below.
# Usage: python3 lab/Tools/bake.py <Resources dir> [mock.png]
import io, math, sys
import numpy as np
from PIL import Image, ImageFont
import cairosvg

OUT = sys.argv[1]
S = 3.0          # texture pixels per design pixel (design = 390 x 844 web pixels)
ROOT = 'assets/'
FONT = OUT + '/Baloo.ttf'
place = []       # name, x, y, w, h in design pixels (texture rect incl. padding)


def hexc(s, a=1.0):
    s = s.lstrip('#')
    if len(s) == 8: a = int(s[6:], 16) / 255; s = s[:6]
    return (int(s[0:2], 16) / 255, int(s[2:4], 16) / 255, int(s[4:6], 16) / 255, a)


def rgba(r, g, b, a=1.0): return (r / 255, g / 255, b / 255, a)


class Canvas:
    """Premultiplied RGBA in local CSS units. (0,0) is the element's top-left."""
    def __init__(self, w, h, f, pad=0):
        self.f, self.pad, self.w, self.h = f, pad, w, h   # f: design px per local unit
        self.k = S * f                                     # texture px per local unit
        self.W = int(math.ceil((w + 2 * pad) * self.k)); self.H = int(math.ceil((h + 2 * pad) * self.k))
        ys, xs = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        self.x = (xs + .5) / self.k - pad; self.y = (ys + .5) / self.k - pad
        self.a = np.zeros((self.H, self.W, 4), np.float32)

    def cov(self, d): return np.clip(.5 - d * self.k, 0, 1)

    def over(self, src, mask=None):
        if mask is not None: src = src * mask[..., None]
        self.a = src + self.a * (1 - src[..., 3:4])

    def solid(self, c):
        r, g, b, a = c
        return np.broadcast_to(np.array([r * a, g * a, b * a, a], np.float32), self.a.shape).copy()

    def blur(self, m, radius):   # CSS blur radius -> gaussian sigma radius/2
        sig = radius / 2 * self.k
        if sig < .3: return m
        n = int(sig * 3) + 1; t = np.arange(-n, n + 1, dtype=np.float32); g = np.exp(-t * t / (2 * sig * sig)); g /= g.sum()
        m = np.pad(m, ((n, n), (n, n)), mode='edge')
        m = sum(g[i] * m[i:i + m.shape[0] - 2 * n, :] for i in range(2 * n + 1))
        return sum(g[i] * m[:, i:i + m.shape[1] - 2 * n] for i in range(2 * n + 1))

    def shift(self, m, dx, dy, fill=0.0):
        out = np.full_like(m, fill); ix, iy = int(round(dx * self.k)), int(round(dy * self.k))
        H, W = m.shape[:2]
        ys, yd = (slice(0, H - iy), slice(iy, H)) if iy >= 0 else (slice(-iy, H), slice(0, H + iy))
        xs, xd = (slice(0, W - ix), slice(ix, W)) if ix >= 0 else (slice(-ix, W), slice(0, W + ix))
        out[yd, xd] = m[ys, xs]; return out

    def image(self, im, x, y, w, h):
        """Premultiplied layer of a PIL RGBA image stretched over a local box."""
        W, H = max(1, int(round(w * self.k))), max(1, int(round(h * self.k)))
        im = im.convert('RGBA').resize((W, H), Image.LANCZOS)
        arr = np.asarray(im, np.float32) / 255; arr[..., :3] *= arr[..., 3:4]
        lay = np.zeros_like(self.a); ox, oy = int(round((x + self.pad) * self.k)), int(round((y + self.pad) * self.k))
        x0, y0 = max(0, ox), max(0, oy); x1, y1 = min(self.W, ox + W), min(self.H, oy + H)
        if x1 > x0 and y1 > y0: lay[y0:y1, x0:x1] = arr[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        return lay

    def save(self, name, x, y, crop=True):
        """x, y: design position of the element's top-left."""
        a = self.a.copy(); al = a[..., 3:4]
        x0 = y0 = 0
        if crop:
            ys, xs = np.nonzero(a[..., 3] > 1 / 512)
            if len(xs):
                x0, x1, y0, y1 = max(0, xs.min() - 2), min(self.W, xs.max() + 3), max(0, ys.min() - 2), min(self.H, ys.max() + 3)
                a = a[y0:y1, x0:x1]; al = a[..., 3:4]
        a[..., :3] = np.where(al > 1e-5, a[..., :3] / np.maximum(al, 1e-5), 0)
        Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{OUT}/{name}.png')
        place.append((name, x - self.pad * self.f + x0 / S, y - self.pad * self.f + y0 / S, a.shape[1] / S, a.shape[0] / S))


def shrink(name, f):
    """Soft art (blurs, glows) needs less than S texture px per design px; Unity sizes sprites by design rect."""
    im = Image.open(f'{OUT}/{name}.png')
    im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS).save(f'{OUT}/{name}.png')


def svg(path, w, h, k, text=None):
    data = text if text is not None else open(path, 'rb').read()
    png = cairosvg.svg2png(bytestring=data if isinstance(data, bytes) else data.encode(), output_width=max(1, int(round(w * k))), output_height=max(1, int(round(h * k))))
    return Image.open(io.BytesIO(png)).convert('RGBA')


# ---- geometry and gradients -------------------------------------------------
def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    qx = np.abs(c.x - (x + w / 2)) - (w / 2 - r); qy = np.abs(c.y - (y + h / 2)) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def ellipse(c, x, y, w, h):   # approximate SDF of an ellipse box
    u = (c.x - (x + w / 2)) / (w / 2); v = (c.y - (y + h / 2)) / (h / 2)
    rr = np.sqrt(u * u + v * v)
    return (rr - 1) * np.minimum(w, h) / 2


def ramp(c, stops, t):
    pos = [p for p, _ in stops]; out = np.zeros(t.shape + (4,), np.float32)
    pre = [(r * a, g * a, b * a, a) for _, (r, g, b, a) in stops]
    for i in range(4): out[..., i] = np.interp(t, pos, [p[i] for p in pre])
    return out


def linear(c, stops, x, y, w, h, deg=180):
    if deg == 180: t = (c.y - y) / h
    elif deg == 90: t = (c.x - x) / w
    else: raise ValueError(deg)
    return ramp(c, stops, t)


def radial(c, stops, x, y, w, h, cx, cy, rx=None, ry=None, circle=False):
    px, py = x + w * cx, y + h * cy
    dx, dy = max(px - x, x + w - px), max(py - y, y + h - py)
    if rx is None:
        if circle: rx = ry = math.hypot(dx, dy)
        else: rx, ry = dx * math.sqrt(2), dy * math.sqrt(2)
    t = np.sqrt(((c.x - px) / rx) ** 2 + ((c.y - py) / ry) ** 2)
    return ramp(c, stops, t)


def box(c, d_border, d_pad, layers, shadows=(), border=None):
    """CSS box: d_border/d_pad are SDFs of the border and padding boxes.
    layers: list of (premultiplied field, 'border'|'padding') from top to bottom.
    shadows: (dx, dy, blur, spread, color, inset) like box-shadow, first is topmost."""
    cb, cp = c.cov(d_border), c.cov(d_pad)
    for dx, dy, bl, sp, col, inset in reversed([s for s in shadows if not s[5]]):
        m = c.cov(c.shift(d_border, dx, dy, 1e4) - sp)
        m = c.blur(m, bl) * (1 - cb)
        c.over(c.solid(col), m)
    for field, clip in reversed(layers): c.over(field, cb if clip == 'border' else cp)
    if border is not None: c.over(c.solid(border), np.clip(cb - cp, 0, 1))
    for dx, dy, bl, sp, col, inset in reversed([s for s in shadows if s[5]]):
        hole = c.cov(c.shift(d_pad, dx, dy, 1e4) + sp)
        m = (1 - c.blur(hole, bl)) * cp
        c.over(c.solid(col), m)


def drop_shadow(c, layer, dx, dy, blur, col):
    m = c.blur(c.shift(layer[..., 3], dx, dy), blur)
    return c.solid(col) * m[..., None]


# ---- text -------------------------------------------------------------------
ASC, DESC = 1.078, .524   # Baloo 2 hhea, em units


def text_mask(c, txt, size, cx, top, line, spacing=0.0, stroke=0.0):
    """Alpha of text drawn centered at cx with its line box starting at top."""
    font = ImageFont.truetype(FONT, max(1, int(round(size * c.k))))
    adv = [font.getlength(ch) / c.k + spacing for ch in txt]
    x = cx - sum(adv) / 2
    base = top + (line - (ASC + DESC) * size) / 2 + ASC * size
    im = Image.new('L', (c.W, c.H), 0)
    from PIL import ImageDraw
    dr = ImageDraw.Draw(im)
    for ch, a in zip(txt, adv):
        dr.text(((x + c.pad) * c.k, (base + c.pad) * c.k), ch, font=font, fill=255, anchor='ls',
                stroke_width=int(round(stroke * c.k)), stroke_fill=255)
        x += a
    return np.asarray(im, np.float32) / 255


def css_text(c, txt, size, cx, top, line, fill, stroke_w, stroke_col, shadows, spacing=0.0):
    """-webkit-text-stroke with paint-order stroke fill, then text-shadow list (first on top)."""
    inner = text_mask(c, txt, size, cx, top, line, spacing)
    outer = text_mask(c, txt, size, cx, top, line, spacing, stroke_w / 2) if stroke_w else inner
    for dx, dy, bl, col in reversed(shadows):
        c.over(c.solid(col), c.blur(c.shift(outer, dx, dy), bl))
    if stroke_w: c.over(c.solid(stroke_col), outer)
    c.over(c.solid(fill), inner)


def warp(c, cx, cy, project):
    """Re-sample the canvas through project(x, y) -> (X, Y) about (cx, cy), local units."""
    # Solve the inverse for a projective map from four corners.
    pts = [(-200, -60), (200, -60), (200, 60), (-200, 60)]
    dst = [project(x, y) for x, y in pts]
    A, B = [], []
    for (x, y), (X, Y) in zip(pts, dst):   # map destination -> source
        A.append([X, Y, 1, 0, 0, 0, -x * X, -x * Y]); B.append(x)
        A.append([0, 0, 0, X, Y, 1, -y * X, -y * Y]); B.append(y)
    h = np.linalg.solve(np.array(A, np.float64), np.array(B, np.float64))
    X = c.x - cx; Y = c.y - cy
    den = h[6] * X + h[7] * Y + 1
    sx = (h[0] * X + h[1] * Y + h[2]) / den + cx; sy = (h[3] * X + h[4] * Y + h[5]) / den + cy
    fx = (sx + c.pad) * c.k - .5; fy = (sy + c.pad) * c.k - .5
    x0 = np.floor(fx).astype(int); y0 = np.floor(fy).astype(int); tx = (fx - x0)[..., None]; ty = (fy - y0)[..., None]
    def at(yy, xx):
        ok = (xx >= 0) & (xx < c.W) & (yy >= 0) & (yy < c.H)
        v = c.a[np.clip(yy, 0, c.H - 1), np.clip(xx, 0, c.W - 1)]
        return v * ok[..., None]
    c.a = (at(y0, x0) * (1 - tx) * (1 - ty) + at(y0, x0 + 1) * tx * (1 - ty) +
           at(y0 + 1, x0) * (1 - tx) * ty + at(y0 + 1, x0 + 1) * tx * ty)


# =============================================================================
# Reels: symbol cells exactly as background-size / position / clip-path.
CELL_W, CELL_H = 103.01, 99.16
CELLS_X = (10.8, 143.5, 276.19); CELLS_Y = (197.71, 325.65, 453.6)
SYMBOLS = {   # data-reel-symbol: art, size %, position %, clip % (top right bottom left)
    10: ('symbols-v7.webp', (1119.352227, 93.279352), (-0.383271, 74.397590), (5.0, 2.813765, 1.720648, 3.906883)),
    2: ('symbols-v7.webp', (1231.804401, 102.650367), (54.375383, 38.653137), (0, 0, 0, 0.479218)),
    0: ('symbols-v7.webp', (1237.857494, 103.154791), (72.628847, 91.510903), (0, 0, 0, 0)),
    6: ('symbols-v7.webp', (1196.883117, 99.740260), (63.497514, 312.5), (0.811688, 0, 0, 1.688312)),
    8: ('symbols/treasure-chest-v2.webp', (91.269565, 91.269565), (53.062749, 50.0), (4.365217, 4.097826, 4.365217, 4.632609)),
    5: ('symbols/shield-defense-rainbow-gold-v1.webp', (84.474849, 84.474849), (52.656817, 49.468637), (7.680080, 7.350101, 7.845070, 8.175050)),
    11: ('symbols-v7.webp', (1071.931915, 89.327660), (100.540052, 51.634769), (5.510638, 5.248936, 5.161702, 5.423404)),
    12: ('tony/head.webp', (95.806452, 95.806452), (31.781377, 61.842105), (2.593379, 2.860781, 1.600170, 1.332767)),
    13: ('tucker/head.webp', (90.120947, 90.120947), (43.089070, 58.365862), (5.765995, 5.622261, 4.113059, 4.256792)),
    7: ('symbols-v7.webp', (1196.883117, 99.740260), (63.497514, 312.5), (0.811688, 0, 0, 1.688312)),
    15: ('machine/controller-symbol-v1.webp', (93.333333, 93.333333), (47.5, 38.75), (2.583333, 3.5, 4.083333, 3.166667)),
    14: ('ray/head-v1.webp', (95.806452, 95.806452), (31.781377, 43.623482), (1.829372, 2.860781, 2.364177, 1.332767)),
}


def bake_symbols():
    lines = []
    for sym, (art, size, pos, clip) in SYMBOLS.items():
        src = Image.open(ROOT + art).convert('RGBA'); iw, ih = src.size
        bw, bh = size[0] / 100 * CELL_W, size[1] / 100 * CELL_H
        ox, oy = (CELL_W - bw) * pos[0] / 100, (CELL_H - bh) * pos[1] / 100
        t, r, b, l = [v / 100 for v in clip]
        u0, u1 = l * CELL_W, CELL_W * (1 - r); v0, v1 = t * CELL_H, CELL_H * (1 - b)
        # source rectangle of the visible part of the cell
        sx0, sx1 = (u0 - ox) / bw * iw, (u1 - ox) / bw * iw; sy0, sy1 = (v0 - oy) / bh * ih, (v1 - oy) / bh * ih
        W, H = int(round((u1 - u0) * S)), int(round((v1 - v0) * S))
        out = src.transform((W, H), Image.EXTENT, (sx0, sy0, sx1, sy1), Image.BICUBIC)
        # EXTENT samples outside the source as transparent black; keep that.
        out.save(f'{OUT}/s{sym}.png')
        lines.append(f'sym{sym} {u0:.3f} {v0:.3f} {u1 - u0:.3f} {v1 - v0:.3f}')
        motion(sym, out)
    return lines


# Motion copies, as reel-tape.js filters the moving film: feGaussianBlur stdDeviation
# ".35 amount" (amount 4 and 8 here); the diamond stays sharp with saturate(1.15)
# brightness(1.07); Tony's face only gets blur(amount*.22px). Padded BLUR_PAD design px.
BLUR_PAD = (6, 26)


def gauss(m, sig, axis):
    if sig < .3: return m
    n = int(sig * 3) + 1; t = np.arange(-n, n + 1, dtype=np.float32); g = np.exp(-t * t / (2 * sig * sig)); g /= g.sum()
    pad = [(0, 0)] * m.ndim; pad[axis] = (n, n); m = np.pad(m, pad)
    L = m.shape[axis] - 2 * n
    return sum(g[i] * (m[i:i + L] if axis == 0 else m[:, i:i + L]) for i in range(2 * n + 1))


def motion(sym, im):
    px, py = int(round(BLUR_PAD[0] * S)), int(round(BLUR_PAD[1] * S))
    a = np.asarray(im, np.float32) / 255; a[..., :3] *= a[..., 3:4]
    a = np.pad(a, ((py, py), (px, px), (0, 0)))
    for tag, amount in (('n', 4), ('m', 8)):
        b = a.copy()
        if sym == 0:
            lum = (b[..., :3] * [.2126, .7152, .0722]).sum(-1, keepdims=True)
            b[..., :3] = np.clip((lum + (b[..., :3] - lum) * 1.15) * 1.07, 0, b[..., 3:4])
        else:
            sx, sy = (amount * .22, amount * .22) if sym == 12 else (.35, amount)
            b = gauss(gauss(b, sy * S, 0), sx * S, 1)
        al = b[..., 3:4]; b[..., :3] = np.where(al > 1e-5, b[..., :3] / np.maximum(al, 1e-5), 0)
        Image.fromarray((np.clip(b, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{OUT}/{tag}{sym}.png')
        if sym not in (0, 12): shrink(f'{tag}{sym}', .5)   # blurred by 4-8 design px: half resolution is enough


# ---- reel window strips ---------------------------------------------------------
def bake_reels():
    # Gold seal bars above and below the reels (::before / ::after of .park-reel-frame).
    f = .9546   # frame local -> design, vertical
    for name, top, hgt, shadows in (
        ('bar_top', -1, 9, [(0, 2, 0, 0, rgba(255, 255, 248, .98), True), (0, 4, 8, 0, rgba(32, 16, 8, .34), False), (0, -5, 12, 0, rgba(22, 18, 44, .26), False)]),
        ('bar_bot', 383.84 / f - 8 + 1, 8, [(0, 1.5, 0, 0, rgba(255, 255, 244, .95), True), (0, 6, 12, 0, rgba(16, 40, 6, .48), False), (0, 12, 22, 0, rgba(12, 32, 4, .32), False)])):
        c = Canvas(4, hgt + 48, f, 0)
        c.y = c.y - 24   # 24 local units of room above and below the bar
        d = rrect(c, -100, 0, 204, hgt, 0)
        gold = linear(c, [(0, hexc('fffee8')), (.22, hexc('ffe474')), (.58, hexc('e6a218')), (.88, hexc('9e5606')), (1, hexc('6b3603'))], 0, 0, 4, hgt)
        box(c, d, d, [(gold, 'border')], shadows)
        c.save(name, 0, 0, crop=False); place[-1] = (name, -4, 183.31 + (top - 24) * f, 398, (hgt + 48) * f)
    # Reel divider (5 local px wide gold rod) and the vertical shade of .park-reel-effects.
    c = Canvas(5, 4, 1.0207)
    c.over(linear(c, [(0, rgba(82, 42, 8, .18)), (.36, rgba(218, 154, 36, .65)), (.54, rgba(255, 250, 214, .85)), (.74, rgba(164, 102, 16, .52)), (1, rgba(82, 42, 8, .14))], 0, 0, 5, 4, 90))
    c.save('divider', 0, 0, crop=False); place[-1] = ('divider', 0, 0, 5 * 1.0207, 383.84)
    c = Canvas(4, 384, .99958)
    c.over(ramp(c, [(0, rgba(62, 28, 10, .30)), (12 / 384, rgba(62, 28, 10, .08)), (24 / 384, rgba(0, 0, 0, 0)), (1 - 26 / 384, rgba(0, 0, 0, 0)), (1 - 12 / 384, rgba(62, 28, 10, .10)), (1, rgba(62, 28, 10, .32))], c.y / 384))
    c.save('reel_shade', 0, 0, crop=False); place[-1] = ('reel_shade', -2.0, 183.31, 394, 383.84)
    # Idle velvet (.park-grid-shade) with its light mask: 3x tall, top third solid.
    c = Canvas(4, 384 * 3, 1)
    t = c.y / (384 * 3)            # 0 top .. 1 bottom of the mask image
    up = 1 - t                     # "to top" gradient coordinate
    m = np.clip((up - .42) / .16, 0, 1)
    col = ramp(c, [(0, rgba(46, 16, 88, .25)), (1, rgba(34, 12, 68, .29))], np.mod(c.y, 384) / 384)
    c.over(col, m)
    c.save('velvet', 0, 0, crop=False); place[-1] = ('velvet', 0, 0, 4, 384 * 3)


def bake_sky():
    c = Canvas(4, 314.76, 1)
    c.over(ramp(c, [(0, hexc('1978e0')), (.6, hexc('3b9ef5')), (1, hexc('8ad4ff'))], c.y / 314.76))
    c.save('sky_grad', 0, 0, crop=False); place[-1] = ('sky_grad', -120.2, -129.87, 630.4, 314.76)
    # Cloud sprites of the living sky: the same 830 x 427 window the canvas copies.
    for i, art in enumerate(('central', 'left-center')):
        Image.open(ROOT + f'circus/cloud-win/{art}.webp').convert('RGBA').crop((260, 0, 1090, 427)).resize((415, 214), Image.LANCZOS).save(f'{OUT}/cloud{i}.png')


# ---- HUD ---------------------------------------------------------------------
GEAR = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path fill='#6b2e05' d='M19.4 13a7.5 7.5 0 0 0 0-2l2-1.6-2-3.4-2.4 1a7.6 7.6 0 0 0-1.7-1L15 3.5h-4L10.7 6a7.6 7.6 0 0 0-1.7 1l-2.4-1-2 3.4 2 1.6a7.5 7.5 0 0 0 0 2l-2 1.6 2 3.4 2.4-1a7.6 7.6 0 0 0 1.7 1l.3 2.5h4l.3-2.5a7.6 7.6 0 0 0 1.7-1l2.4 1 2-3.4zM13 15.5a3.5 3.5 0 1 1 0-7 3.5 3.5 0 0 1 0 7z' transform='translate(-1 0)'/></svg>")
PLAY = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 32'><defs><linearGradient id='g' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#ff6b78'/><stop offset='.52' stop-color='#e52542'/><stop offset='1' stop-color='#aa1029'/></linearGradient></defs>"
        "<rect x='2' y='4.5' width='36' height='25.5' rx='8.5' fill='#70091b'/><rect x='2' y='2' width='36' height='25.5' rx='8.5' fill='url(#g)' stroke='#ffe599' stroke-width='2.2'/>"
        "<path d='M8 6.3h24' stroke='#fff' stroke-opacity='.48' stroke-width='2' stroke-linecap='round'/>"
        "<path d='M16 9.3c0-1.15 1.25-1.85 2.25-1.25l8.5 5.2c.95.58.95 1.92 0 2.5l-8.5 5.2c-1 .6-2.25-.1-2.25-1.25Z' fill='#70091b' transform='translate(0 1.4)'/>"
        "<path d='M16 9.3c0-1.15 1.25-1.85 2.25-1.25l8.5 5.2c.95.58.95 1.92 0 2.5l-8.5 5.2c-1 .6-2.25-.1-2.25-1.25Z' fill='#fffaf0'/></svg>")


def ferris():
    cars = ''
    colors = ['#ff395c', '#09d4ea', '#ff9d26', '#ff486e', '#50d745', '#19c5ff', '#ff9532', '#ee3cac']
    for i, col in enumerate(colors):
        a = -math.pi / 2 + i * math.pi / 4; x, y = 50 + 32 * math.cos(a), 40 + 32 * math.sin(a)
        cars += (f"<g transform='translate({x} {y})'><path stroke='#ffe79c' stroke-width='3' d='M0 0L{50 - x} {40 - y}'/>"
                 f"<rect x='-9' y='-6' width='18' height='16' rx='6' fill='{col}' stroke='#792043' stroke-width='2'/>"
                 "<rect x='-6' y='-4' width='12' height='6' rx='3' fill='#fffbda'/><path d='M-6 5Q-4 8 4 7' stroke='#fff' opacity='.65' stroke-width='2' fill='none'/></g>")
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 92'><defs>"
            "<linearGradient id='r' x2='0' y2='1'><stop stop-color='#fffabe'/><stop offset='.33' stop-color='#ffb315'/><stop offset='.64' stop-color='#fff39f'/><stop offset='1' stop-color='#ef8a09'/></linearGradient>"
            "<radialGradient id='h' cx='35%' cy='28%' r='70%'><stop stop-color='white'/><stop offset='.35' stop-color='#ffdf42'/><stop offset='1' stop-color='#e77b00'/></radialGradient></defs>"
            "<path d='M25 84L50 40L75 84' stroke='#532077' stroke-width='11' fill='none'/><path d='M25 84L50 40L75 84' stroke='#ffdb52' stroke-width='6' fill='none'/>"
            "<circle cx='50' cy='40' r='32' fill='#7947bb' stroke='#72204c' stroke-width='7'/><circle cx='50' cy='40' r='32' fill='none' stroke='url(#r)' stroke-width='4'/>"
            + cars +
            "<circle cx='50' cy='40' r='10' fill='url(#h)' stroke='#ffef96' stroke-width='3'/><rect x='15' y='80' width='70' height='9' rx='4' fill='#ffbb21' stroke='#9c4930' stroke-width='3'/></svg>")


HUD = .8609   # local HUD px -> design px


def disc(c, x, y):
    d_b = rrect(c, x, y, 60, 60, 30); d_p = rrect(c, x + 3, y + 3, 54, 54, 27)
    px, py = x + 30, y + 3 + 54 * .44
    ang = (np.degrees(np.arctan2(c.x - px, -(c.y - py))) + 8) % 24
    stripes = c.solid(rgba(255, 255, 255, .1)) * (ang < 12)[..., None]
    purple = radial(c, [(0, hexc('b56dff')), (.56, hexc('782ec9')), (1, hexc('461183'))], x + 3, y + 3, 54, 54, .5, .34, circle=True)
    gold = linear(c, [(0, hexc('fff5c0')), (.46, hexc('ffd257')), (1, hexc('c57b0c'))], x, y, 60, 60)
    box(c, d_b, d_p, [(stripes, 'padding'), (purple, 'padding'), (gold, 'border')],
        [(0, 0, 0, 1.5, hexc('6b2e05'), False), (0, 3, 0, 0, hexc('6b2e05'), False), (0, 6, 10, 0, rgba(18, 4, 36, .32), False),
         (0, 2, 1, 0, rgba(255, 255, 255, .5), True), (0, -3, 5, 0, rgba(34, 4, 68, .65), True)])


def pill(c, x, y, label):
    d_b = rrect(c, x, y, 66, 22, 11); d_p = rrect(c, x + 2, y + 2, 62, 18, 9)
    box(c, d_b, d_p, [(linear(c, [(0, hexc('8f43e8')), (1, hexc('581ba1'))], x + 2, y + 2, 62, 18), 'padding'),
                      (linear(c, [(0, hexc('fff5c0')), (.52, hexc('ffd257')), (1, hexc('c57b0c'))], x, y, 66, 22), 'border')],
        [(0, 0, 0, 1, hexc('6b2e05'), False), (0, 2.5, 0, 0, hexc('6b2e05'), False), (0, 1, 0, 0, rgba(255, 255, 255, .45), True)])
    css_text(c, label, 14.5, x + 33, y + 11 - 7.25, 14.5, hexc('fff9e4'), 0, None, [(0, 1.5, 0, hexc('340a63'))], spacing=-.2)


def bake_hud():
    # Menu gear: 44 local circle (41 x 1.0732), radial gold, gear at 58%.
    c = Canvas(44, 44, HUD, pad=6)
    d = rrect(c, 0, 0, 44, 44, 22)
    box(c, d, d, [(radial(c, [(0, hexc('fff3c4')), (.45, hexc('ffd257')), (1, hexc('c27a0a'))], 0, 0, 44, 44, .35, .30, circle=True), 'border')],
        [(0, 0, 0, 2, hexc('6b2e05'), False), (0, 3, 0, 0, hexc('6b2e05'), False), (0, 2, 0, 0, rgba(255, 255, 255, .6), True)])
    c.over(c.image(svg(None, 44 * .58, 44 * .58, c.k, GEAR), 22 - 44 * .29, 22 - 44 * .29, 44 * .58, 44 * .58))
    c.save('menu', 355.0 - 22 * HUD, 45.2 - 22 * HUD)
    # Park entry (left) and ad reward (right): 66 x 72 local buttons.
    for name, left, art in (('park', 6.59, 'park'), ('ad', 326.59, 'ad')):
        c = Canvas(66, 72, HUD, pad=10)
        disc(c, 3, 0)
        if art == 'park':
            im = svg(None, 48, 44.16, c.k, ferris())   # 41.3 x 39.6 design
            c.over(c.image(im, 8.96, 5.96, 48, 44.16))
            pill(c, 0, 50, 'Park')
        else:
            lay = np.zeros_like(c.a)
            p = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=PLAY.encode(), output_width=int(36 * c.k), output_height=int(29 * c.k)))).rotate(6, Image.BICUBIC, expand=True)
            ow, oh = p.size[0] / c.k, p.size[1] / c.k
            play = c.image(p, 27 - ow / 2, 23.5 - oh / 2, ow, oh)
            c.over(drop_shadow(c, play, 0, 2, 2, rgba(28, 4, 52, .55))); c.over(play)
            coin = Image.open(ROOT + 'symbols/sym-coin.webp').convert('RGBA').resize((int(27 * c.k), int(27 * c.k)), Image.LANCZOS).rotate(-8, Image.BICUBIC, expand=True)
            ow, oh = coin.size[0] / c.k, coin.size[1] / c.k
            cl = c.image(coin, 45.5 - ow / 2, 32.5 - oh / 2, ow, oh)
            c.over(drop_shadow(c, cl, 0, 2, 2, rgba(28, 4, 52, .6))); c.over(cl)
            pill(c, 0, 50, '+1.000')
        c.save(name, left, 125.7 + 18.94 - 72 * HUD)
    # Wallet plate as a 9-slice (min width 130, height 32.5, radius 17, scale 1.25).
    f = 1.25 * HUD
    c = Canvas(130, 32.5, f, pad=12)
    d_b = rrect(c, 0, 0, 130, 32.5, 17); d_p = rrect(c, 2, 2, 126, 28.5, 15)
    box(c, d_b, d_p, [(linear(c, [(0, hexc('fffdef')), (.65, hexc('fff0c8')), (1, hexc('f7d894'))], 2, 2, 126, 28.5), 'border')],
        [(0, 3, 0, 0, hexc('9c5b0e'), False), (0, 6, 14, 0, rgba(10, 22, 48, .42), False), (0, 2, 0, 0, rgba(255, 255, 255, .88), True)],
        border=hexc('f4bc38'))
    c.save('wallet', 6.89, 25.78, crop=False)
    # Counters: 68 x 55 pearl medallions.
    c = Canvas(68, 55, .86, pad=14)
    d_b = ellipse(c, 0, 0, 68, 55); d_p = ellipse(c, 2.5, 2.5, 63, 50)
    box(c, d_b, d_p, [(radial(c, [(0, hexc('ffffff')), (.56, hexc('fff4d2')), (1, hexc('ecc272'))], 2.5, 2.5, 63, 50, .5, .22, 63 * 1.15, 50 * .88), 'border')],
        [(0, 2.5, 1, 0, hexc('ffffff'), True), (0, -3, 5, 0, rgba(178, 108, 20, .42), True), (0, 4, 0, 0, hexc('c7831e'), False),
         (0, 6, 0, 0, hexc('7a480d'), False), (0, 10, 10, 0, rgba(18, 32, 12, .42), False)], border=hexc('f0b02e'))
    c.save('counter', 0, 0); place[-1] = ('counter', -14 * .86, -14 * .86, 96 * .86, 83 * .86)


# ---- spin key and bet keys -----------------------------------------------------
M = ROOT + 'machine/'
SPIN_X, SPIN_Y, SF = 75.89, 606.59, 238.22 / 277


def stack(c, files, x, y, w, h):
    for f in reversed(files): c.over(c.image(svg(M + f, w, h, c.k), x, y, w, h))


def bake_keys():
    c = Canvas(277, 165, SF, pad=26)
    stack(c, ['spin-base-aaa-v1.svg', 'spin-king-base-gold-v1.svg'], 0, 0, 277, 165)
    body = c.a.copy(); c.a[:] = 0
    c.over(drop_shadow(c, body, 0, 9, 9, rgba(18, 34, 10, .5))); c.over(body)
    c.save('spin_base', SPIN_X, SPIN_Y)
    c = Canvas(277, 143, SF); stack(c, ['spin-side-gloss-aaa-v1.svg', 'spin-king-side-purple-v2.svg'], 0, 0, 277, 143)
    c.save('spin_edge', SPIN_X, SPIN_Y - 6 * SF)
    c = Canvas(277, 107, SF); stack(c, ['spin-cap-gloss-aaa-v1.svg', 'spin-king-cap-purple-v1.svg'], 0, 0, 277, 107)
    c.save('spin_face', SPIN_X, SPIN_Y - 6 * SF)
    # Washes shown while active: warm light on the cap, a veil on the side (both masked by their art).
    c = Canvas(277, 107, SF); cap = c.image(svg(M + 'spin-king-cap-purple-v1.svg', 277, 107, c.k), 0, 0, 277, 107)
    c.over(radial(c, [(0, rgba(255, 250, 214, .32)), (.65, rgba(255, 232, 160, .08)), (1, rgba(0, 0, 0, 0))], 0, 0, 277, 107, .5, .35), cap[..., 3])
    c.save('spin_wash', SPIN_X, SPIN_Y - 6 * SF)
    c = Canvas(277, 143, SF); side = c.image(svg(M + 'spin-king-side-purple-v2.svg', 277, 143, c.k), 0, 0, 277, 143)
    c.over(c.solid(rgba(255, 233, 215, .12)), side[..., 3]); c.save('side_wash', SPIN_X, SPIN_Y - 6 * SF)
    # Rim flash: the outline path, 8 px gold with white and amber glows.
    rim = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 277 107'><path d='M138 3 Q177 3 205 8 Q223 10 229 27 L248 83 Q251 92 237 95 Q139 111 40 96 Q26 94 28 84 L48 26 Q53 10 72 8 Q107 3 138 3Z' "
           "fill='none' stroke='#ffdf70' stroke-width='8' stroke-linejoin='round'/></svg>")
    c = Canvas(277, 107, SF, pad=30); lay = c.image(svg(None, 277, 107, c.k, rim), 0, 0, 277, 107)
    for blur, col in ((8, hexc('ffffff')), (16, hexc('ffd43b')), (24, hexc('ffae14'))):
        lay = lay + drop_shadow(c, lay, 0, 0, blur, col) * (1 - lay[..., 3:4])
    c.over(lay); c.save('spin_rim', SPIN_X, SPIN_Y - 6 * SF)
    # Good Luck bar: track, rainbow fill (revealed left to right), bolt.
    path = 'M28 137Q138.5 154 249 137'
    tr = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 277 165'><path d='{path}' fill='none' stroke='#593006' stroke-opacity='.58' stroke-width='7.5' stroke-linecap='round'/></svg>"
    c = Canvas(277, 165, SF); c.over(c.image(svg(None, 277, 165, c.k, tr), 0, 0, 277, 165)); c.save('luck_track', SPIN_X, SPIN_Y)
    stops = ['#8e24ff', '#6830ff', '#174fff', '#008dff', '#00cfff', '#00e7bc', '#00c65a', '#91df21', '#ffdf22', '#ffb314', '#ff861c', '#ff4c36', '#f52364']
    grad = ''.join(f"<stop offset='{i / 12:.3f}' stop-color='{s}'/>" for i, s in enumerate(stops))
    fl = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 277 165'><defs><linearGradient id='l' gradientUnits='userSpaceOnUse' x1='28' y1='0' x2='249' y2='0'>{grad}</linearGradient></defs>"
          f"<path d='{path}' fill='none' stroke='url(#l)' stroke-width='7.5' stroke-linecap='round'/></svg>")
    c = Canvas(277, 165, SF); lay = c.image(svg(None, 277, 165, c.k, fl), 0, 0, 277, 165)
    c.over(drop_shadow(c, lay, 0, 0, 4, rgba(255, 232, 120, .95))); c.over(lay); c.save('luck_fill', SPIN_X, SPIN_Y)
    bolt = Image.open(M + 'meter-bolt-rainbow-v1.webp').convert('RGBA')
    bw = 20 * bolt.size[0] / bolt.size[1]
    c = Canvas(277, 165, SF); lay = c.image(bolt, 251 - bw / 2, 125, bw, 20)
    hsv = lay.copy()  # saturate(1.3)
    lum = (.2126 * hsv[..., 0] + .7152 * hsv[..., 1] + .0722 * hsv[..., 2])[..., None]
    lay[..., :3] = np.clip(lum + (hsv[..., :3] - lum) * 1.3, 0, lay[..., 3:4])
    c.over(drop_shadow(c, lay, 0, 1, 2, rgba(74, 30, 0, .72))); c.over(lay); c.a *= .92
    c.save('luck_bolt', SPIN_X, SPIN_Y)
    # Bet keys: 90 x 104 base, side at -4 (101 tall), cap at -4 (78 tall).
    for side, left in (('left', 12.25), ('right', 300.35)):
        f = 77.4 / 90
        c = Canvas(90, 104, f, pad=20); c.over(c.image(svg(M + f'bet-key-{side}-base-v4.svg', 90, 104, c.k), 0, 0, 90, 104))
        body = c.a.copy(); c.a[:] = 0; c.over(drop_shadow(c, body, 0, 7, 7, rgba(18, 36, 12, .45))); c.over(body)
        c.save(f'bet_{side}_base', left, 634.54)
        c = Canvas(90, 101, f); c.over(c.image(svg(M + f'bet-key-{side}-side-v4.svg', 90, 101, c.k), 0, 0, 90, 101))
        c.save(f'bet_{side}_edge', left, 631.1)
        c = Canvas(90, 78, f); cap = c.image(svg(M + f'bet-key-{side}-cap-v4.svg', 90, 78, c.k), 0, 0, 90, 78); c.over(cap)
        gloss = Canvas(90, 78, f)
        g2 = linear(gloss, [(0, rgba(255, 255, 255, .28)), (.48, rgba(0, 0, 0, 0)), (1, rgba(10, 44, 96, .28))], 0, 0, 90, 78)
        g1 = radial(gloss, [(0, rgba(255, 255, 255, .55)), (.52, rgba(210, 242, 255, .16)), (.62, rgba(0, 0, 0, 0))], 0, 0, 90, 78, .5, .16, 90 * .88, 78 * .48)
        gloss.over(g2); gloss.over(g1)
        c.over(gloss.a, cap[..., 3])
        icon = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'>" +
                ("<path d='M5 12H19' fill='none' stroke='#114278' stroke-width='4' stroke-linecap='round'/>" if side == 'left' else
                 "<line x1='5' y1='12' x2='19' y2='12' stroke='#114278' stroke-width='4' stroke-linecap='round'/><line x1='12' y1='5' x2='12' y2='19' stroke='#114278' stroke-width='4' stroke-linecap='round'/>") + '</svg>')
        ic = Canvas(90, 78, f); ix = 26.5 if side == 'left' else 33.5
        ic.over(ic.image(svg(None, 30, 30, ic.k, icon), ix, 23.5, 30, 30))
        def proj(x, y):   # perspective(140px) rotateX(32deg) scaleY(.92)
            y2 = y * .92; z = y2 * math.sin(math.radians(32)); s = 140 / (140 - z)
            return x * s, y2 * math.cos(math.radians(32)) * s
        warp(ic, ix + 15, 23.5 + 15, proj)
        sh1 = drop_shadow(ic, ic.a, 0, -1.2, 0, rgba(8, 28, 58, .65)); ic.a = ic.a + sh1 * (1 - ic.a[..., 3:4])
        sh2 = drop_shadow(ic, ic.a, 0, 1.6, 0, rgba(210, 242, 255, .88)); ic.a = ic.a + sh2 * (1 - ic.a[..., 3:4])
        c.over(ic.a)
        c.save(f'bet_{side}_face', left, 631.1)


# =============================================================================
# Win celebration: paylines, the pulsing .park-win-fx halo, and the vfx sparkles.
def bake_win():
    # Paylines: 5 px rods, transparent -> #fff3b0 -> transparent, box-shadow 0 0 12px 3px.
    # Lengths in design px (reels local x 1.02073 / y .99958; the diagonal 520 local).
    for name, L in (('line_h', 386 * 1.02073), ('line_v', 382 * .99958), ('line_d', 525.4)):
        c = Canvas(L, 5, 1.0, pad=20)
        d = rrect(c, 0, 0, L, 5, 3)
        g = ramp(c, [(0, rgba(255, 214, 90, 0)), (.5, hexc('fff3b0')), (1, rgba(255, 214, 90, 0))], c.x / L)
        box(c, d, d, [(g, 'border')], [(0, 0, 12, 3, rgba(255, 200, 60, .9), False)])
        c.save(name, 0, 0, crop=False); shrink(name, .5)
    # Halo: radial-gradient(ellipse, #ffe79900 40%, #ffd34d22 64%, #ffc13a55 84%, #ffc13a00),
    # border-radius 50%, box-shadow keyframes of parkReelWin at 0% and 50%.
    W, H = 116.35, 117.94
    # Five frames of the 0% -> 50% interpolation (box-shadow lengths and colors).
    def mix(c0, c1, t):
        a0, a1 = hexc(c0), hexc(c1); al = a0[3] + (a1[3] - a0[3]) * t
        rgb = [(a0[i] * a0[3] + (a1[i] * a1[3] - a0[i] * a0[3]) * t) / max(al, 1e-6) for i in range(3)]
        return (*rgb, al)
    for f in range(5):
        t = f / 4
        shadows = [(0, 0, 15 + 8 * t, 3 + 3 * t, mix('ffce5266', 'ffbd46bb', t), True), (0, 0, 6 + 3 * t, 0, mix('ffc74833', 'ffcf6866', t), False)]
        c = Canvas(W, H, 1.0, pad=14)
        d = ellipse(c, 0, 0, W, H)
        g = radial(c, [(0, hexc('ffe79900')), (.40, hexc('ffe79900')), (.64, hexc('ffd34d22')), (.84, hexc('ffc13a55')), (1, hexc('ffc13a00'))], 0, 0, W, H, .5, .5)
        box(c, d, d, [(g, 'border')], shadows)
        c.save(f'winfx{f}', 0, 0, crop=False); shrink(f'winfx{f}', .5)
    # Good Luck lock ring (.park-lock-fx): radial-gradient(ellipse, #79ffb000 40%, #79ffb022 68%, #49e68c44 86%,
    # #49e68c00), border-radius 50%, inset box-shadow keyframes of parkReelLock at 0% and 50% (the opacity
    # .75 -> 1 is applied at runtime). Same box as the prize halo.
    for f in range(5):
        t = f / 4
        c = Canvas(W, H, 1.0, pad=2)
        d = ellipse(c, 0, 0, W, H)
        g = radial(c, [(0, hexc('79ffb000')), (.40, hexc('79ffb000')), (.68, hexc('79ffb022')), (.86, hexc('49e68c44')), (1, hexc('49e68c00'))], 0, 0, W, H, .5, .5)
        box(c, d, d, [(g, 'border')], [(0, 0, 14 + 8 * t, 3 + 2 * t, mix('60ee9a66', '8cffb399', t), True)])
        c.save(f'lockfx{f}', 0, 0, crop=False); shrink(f'lockfx{f}', .5)
    # Gemini sparkle (drawGeminiSparkle) at r = 1 -> 48 texture px; aura reaches 1.15 r.
    from PIL import ImageDraw
    R = 48; N = int(R * 2.4); o = N / 2
    def star(rad, ss=4):
        im = Image.new('L', (N * ss, N * ss), 0); pts = []
        corners = [(0, -rad), (rad, 0), (0, rad), (-rad, 0), (0, -rad)]
        for (x0, y0), (x1, y1) in zip(corners, corners[1:]):
            for i in range(24):   # quadratic curve with control point at the center
                t = i / 24; x = (1 - t) ** 2 * x0 + t * t * x1; y = (1 - t) ** 2 * y0 + t * t * y1
                pts.append(((o + x) * ss, (o + y) * ss))
        ImageDraw.Draw(im).polygon(pts, fill=255)
        return np.asarray(im.resize((N, N), Image.LANCZOS), np.float32) / 255
    ys, xs = np.mgrid[0:N, 0:N].astype(np.float32); xs = xs + .5 - o; ys = ys + .5 - o
    aura_t = np.hypot(xs, ys) / (R * 1.15)
    aura_a = np.clip(1 - aura_t, 0, 1) * .52
    outer, inner = star(R), star(R * .36)
    t = np.clip(((xs + ys) / (2 * R) + 1) / 2, 0, 1)   # linear gradient from (-r,-r) to (r,r)
    for k, col in enumerate(('fff9d6', 'ffd44c', 'ffae2b')):
        stops = [hexc('fff7bd'), hexc(col), hexc('e68c08')]
        rgb = np.stack([np.interp(t, [0, .5, 1], [s[i] for s in stops]) for i in range(3)], -1)
        aura_rgb = np.stack([np.interp(aura_t, [0, 1], [255 / 255, 255 / 255]), np.interp(aura_t, [0, 1], [210 / 255, 180 / 255]), np.interp(aura_t, [0, 1], [64 / 255, 32 / 255])], -1)
        pm = np.concatenate([aura_rgb * aura_a[..., None], aura_a[..., None]], -1)
        pm = np.concatenate([rgb, np.ones_like(t)[..., None]], -1) * outer[..., None] + pm * (1 - outer[..., None])
        wa = inner * .92
        pm = np.concatenate([np.ones_like(rgb), np.ones_like(t)[..., None]], -1) * wa[..., None] + pm * (1 - wa[..., None])
        al = pm[..., 3:4]; pm[..., :3] = np.where(al > 1e-5, pm[..., :3] / np.maximum(al, 1e-5), 0)
        Image.fromarray((np.clip(pm, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{OUT}/spark{k}.png')


# =============================================================================
# Forest cameos (circus-aaa-fx.js drawWalker / drawPerchedTucker): the art split by
# the same clip rectangles and wing polygons, each part kept at full image size.
def bake_bolts():
    """Good Luck bolts (ui/park/goodluck-energy.js): the three 9:16 sprites' red channel, the grey level
    the page tints (halo in the bar's color, white core); Rico/UIBolt does it on the GPU."""
    for i in range(3):
        Image.open(f'{ROOT}machine/goodluck-bolt-{i + 1}.webp').convert('RGB').getchannel('R').save(f'{OUT}/bolt{i}.png')


FLIGHT_S = min(260, .62 * 390, .33 * 844)   # bigwin-flight.js plane box at the 390 x 844 view (241.8 px)
TIERS = ('GRANDE PRÊMIO', 'MEGA PRÊMIO', 'SUPER PRÊMIO')


def bake_flight():
    """Big win flight (ui/park/bigwin-flight.js/.css). The plane image split as its masks split it:
    plane-body-mask.svg keeps the body and the hub, plane-propeller-mask.svg the two blades, which the
    page blurs (filter: blur(1.4px), the ghost 1px, in the S px plane box) before the mask cuts them.
    The front is the body below 47% (clip-path), drawn over the pilot. Sky and space are the two halves
    of the scenery atlas; the lawn carries the ground's mask (transparent to #000 at 22%) in its alpha,
    the box being as tall as the image (background-size auto 100%)."""
    from PIL import ImageDraw
    N = 768
    plane = Image.open(ROOT + 'circus/bonus-plane.webp').convert('RGBA').resize((N, N), Image.LANCZOS)

    def keep(im, rects):
        m = Image.new('L', (N * 4, N * 4), 0); dr = ImageDraw.Draw(m)
        for x0, y0, x1, y1 in rects: dr.rectangle([x0 * N * 4, y0 * N * 4, x1 * N * 4 - 1, y1 * N * 4 - 1], fill=255)
        a = np.asarray(im, np.float32).copy(); a[..., 3] *= np.asarray(m.resize((N, N), Image.LANCZOS), np.float32) / 255
        return Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8), 'RGBA')

    def blur(im, sigma):   # premultiplied gaussian, sigma in image px
        a = np.asarray(im, np.float32) / 255; a[..., :3] *= a[..., 3:4]
        b = gauss(gauss(a, sigma, 0), sigma, 1); al = b[..., 3:4]
        b[..., :3] = np.where(al > 1e-5, b[..., :3] / np.maximum(al, 1e-5), 0)
        return Image.fromarray(np.clip(b * 255 + .5, 0, 255).astype(np.uint8), 'RGBA')

    body = keep(plane, [(0, 0, .872, 1), (.872, .435, 1, .547)])
    body.save(f'{OUT}/plane_body.png')
    body.crop((0, round(.47 * N), N, N)).save(f'{OUT}/plane_front.png')
    blades = [(.872, .21, .98, .435), (.872, .547, .985, .775)]
    for name, sig in (('plane_rotor', 1.4), ('plane_ghost', 1.0)):
        keep(blur(plane, sig * N / FLIGHT_S), blades).crop((round(.872 * N), round(.21 * N), round(.985 * N), round(.775 * N))).save(f'{OUT}/{name}.png')
    # .park-propeller-disc: left 88% top 22%, 9% x 54% of the box, radial ellipse, blur(.5px).
    w, h = .09 * FLIGHT_S, .54 * FLIGHT_S
    c = Canvas(w, h, 1, pad=2)
    c.over(radial(c, [(.2, hexc('fff0ba0a')), (.65, hexc('fff9df33')), (.72, hexc('fff6db09')), (.74, (0, 0, 0, 0)), (1, (0, 0, 0, 0))], 0, 0, w, h, .5, .5))
    c.a = np.stack([c.blur(c.a[..., i], 1.0) for i in range(4)], -1)   # blur(.5px): sigma .5
    c.save('plane_disc', 0, 0, crop=False)
    atlas = Image.open(ROOT + 'circus/flight-scenery-atlas.webp').convert('RGB')
    W2 = atlas.width // 2
    atlas.crop((0, 0, W2, atlas.height)).save(f'{OUT}/flight_sky.png')
    atlas.crop((W2, 0, atlas.width, atlas.height)).save(f'{OUT}/flight_space.png')
    # .park-flight-highsky gradient: #164b9eaa, #3b8bd466 55%, #a6e7ff22 (top to bottom).
    c = Canvas(4, 256, 1 / S)
    c.over(linear(c, [(0, hexc('164b9eaa')), (.55, hexc('3b8bd466')), (1, hexc('a6e7ff22'))], 0, 0, 4, 256))
    c.save('flight_high', 0, 0, crop=False)
    bank = Image.open(ROOT + 'circus/flight-cloud-bank.webp').convert('RGBA')
    bank.resize((768, round(768 * bank.height / bank.width)), Image.LANCZOS).save(f'{OUT}/flight_cloud.png')
    lawn = Image.open(ROOT + 'scenes/circus-garden-lawn-v2.webp').convert('RGBA')
    lawn = lawn.resize((round(1024 * lawn.width / lawn.height), 1024), Image.LANCZOS)
    a = np.asarray(lawn, np.float32).copy(); a[..., 3] *= np.clip((np.arange(1024) + .5) / 1024 / .22, 0, 1)[:, None]
    Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/flight_lawn.png')
    svg('ui/park/flight-stars.svg', 390, 663, 2).save(f'{OUT}/flight_stars.png')
    # .park-bigwin-score>span at the 390 px view (font clamp(27px, 8vw, 38px), line-height normal), its
    # text-shadows and stroke; the result phase adds filter: drop-shadow(0 0 9px #ffe38b99).
    size = min(38, max(27, .08 * 390)); line = (ASC + DESC) * size
    for i, label in enumerate(TIERS):
        c = Canvas(380, line, 1, pad=30)
        css_text(c, label, size, 190, 0, line, hexc('fff8cc'), 1.4, hexc('7d480a'),
                 [(0, 3, 0, hexc('7a4208')), (0, 6, 0, rgba(48, 20, 4, .48)), (0, 0, 18, rgba(255, 220, 96, .72))], spacing=1)
        glow = drop_shadow(c, c.a, 0, 0, 9, hexc('ffe38b99'))
        c.save(f'tier{i}', -190, 0)
        c.a = glow; c.save(f'tier{i}_glow', -190, 0)


def bake_cameos():
    from PIL import ImageDraw
    def part(im, name, rects=(), polys=(), evenodd=False):
        W, H = im.size; ss = 4
        m = Image.new('L', (W * ss, H * ss), 0); dr = ImageDraw.Draw(m)
        for x0, y0, x1, y1 in rects: dr.rectangle([x0 * W * ss, y0 * H * ss, x1 * W * ss - 1, y1 * H * ss - 1], fill=255)
        for pts in polys: dr.polygon([(x * W * ss, y * H * ss) for x, y in pts], fill=0 if evenodd else 255)
        m = m.resize((W, H), Image.LANCZOS)
        out = im.copy(); a = np.asarray(out, np.float32); a[..., 3] *= np.asarray(m, np.float32) / 255
        Image.fromarray(a.astype(np.uint8), 'RGBA').save(f'{OUT}/{name}.png'); shrink(name, .5)   # shown at <= 64 stage px
    for kind, art, legs in (('tony', 'tony/body-v2.webp', [(.24, .65), (.62, 1)]), ('ray', 'ray/cameo-body-v1.webp', [(.10, .51), (.48, .79)])):
        im = Image.open(ROOT + art).convert('RGBA')
        for i, (l, r) in enumerate(legs): part(im, f'{kind}_leg{i}', [(l, .74, r, 1)])
        part(im, f'{kind}_body', [(0, 0, 1, .78)] + ([(.78, .6, 1, 1)] if kind == 'ray' else []))
    im = Image.open(ROOT + 'tucker/cameo-body-v1.webp').convert('RGBA')
    left = [(0, .49), (.27, .49), (.41, .55), (.43, .65), (.36, .71), (.08, .83), (0, .83)]
    right = [(.63, .53), (.70, .46), (.76, .43), (.80, .40), (.805, .40), (.81, .35), (1, .30), (1, .80), (.63, .76)]
    part(im, 'tucker_lw', polys=[left]); part(im, 'tucker_rw', polys=[right])
    part(im, 'tucker_body', [(0, 0, 1, 1)], [left, right], evenodd=True)


def bake_labels():
    stakes = ['1', '2,5', '5', '10', '25', '50', '100', '250', '500', '1.000', '2.500', '5.000', '10.000']
    for i, t in enumerate(stakes):
        size = 56 if len(t) <= 5 else 44
        c = Canvas(277, 107, SF, pad=12)
        # label box: inset 2px 20px 10px inside the 277 x 107 face; line box centered.
        cx, top = 138.5, 2 + (95 - size) / 2
        # Chrome paints this label without a visible stroke ring: cream fill over its shadows.
        css_text(c, t, size, cx, top, size, hexc('fff8dc'), 0, None,
                 [(0, -1.8, 0, rgba(26, 4, 54, .92)), (0, 1.6, 0, rgba(235, 196, 255, .88)), (0, 0, 6, rgba(255, 245, 190, .96)), (0, 0, 12, rgba(255, 212, 96, .78))], spacing=.01 * size)
        def proj(x, y):
            w = 1 - .00232709 * y
            return x / w, .78835 * y / w
        warp(c, 138.5, 49.5, proj)
        c.save(f'label{i}', SPIN_X, SPIN_Y - 6 * SF)
        # Lit copy, revealed while the key is held or the reels run.
        c = Canvas(277, 107, SF, pad=14)
        css_text(c, t, size, cx, top, size, hexc('ffffff'), 0, None,
                 [(0, -1.8, 0, rgba(26, 4, 54, .84)), (0, 1.6, 0, rgba(255, 244, 210, .96)), (0, 0, 8, rgba(255, 250, 214, 1)), (0, 0, 14, rgba(255, 218, 108, .92))], spacing=.01 * size)
        warp(c, 138.5, 49.5, proj)
        c.save(f'lit{i}', SPIN_X, SPIN_Y - 6 * SF)


def mock(path):
    """Idle composition for checking against the web preview without Unity."""
    Z, G = 2, 200                                   # scale, margin in output pixels
    base = Image.new('RGBA', (390 * Z + 2 * G, 844 * Z + 2 * G), (0, 0, 0, 255))
    def put(im, x, y, w, h, clip=None):
        im = im.convert('RGBA').resize((max(1, round(w * Z)), max(1, round(h * Z))), Image.LANCZOS)
        if clip:
            lay = Image.new('RGBA', base.size); lay.alpha_composite(im, (round(x * Z) + G, round(y * Z) + G))
            m = Image.new('L', base.size, 0); m.paste(255, tuple(round(v * Z) + G for v in clip))
            lay.putalpha(Image.fromarray((np.asarray(lay.getchannel('A'), np.float32) * np.asarray(m, np.float32) / 255).astype(np.uint8)))
            base.alpha_composite(lay); return
        base.alpha_composite(im, (round(x * Z) + G, round(y * Z) + G))
    P = {n: (x, y, w, h) for n, x, y, w, h in place}
    tex = lambda n: Image.open(f'{OUT}/{n}.png')
    put(Image.open(ROOT + 'scenes/circus-garden-lawn-v2.webp'), 195 - 237.5, 0, 475, 844)
    sky = np.zeros((315, 4, 4), np.float32)
    t = (np.arange(315) + .5) / 315
    for i, (a, b, cc) in enumerate(zip((25, 120, 224), (59, 158, 245), (138, 212, 255))):
        sky[:, :, i] = np.interp(t, [0, .6, 1], [a, b, cc])[:, None]
    sky[..., 3] = 255
    put(Image.fromarray(sky.astype(np.uint8), 'RGBA'), -120.2, -129.87, 630.4, 314.76)
    for art in ('circus/sky-horizon-aaa-v1.webp', 'circus/park-horizon-fg-v1.webp'):
        put(Image.open(ROOT + art), -65, -108.7, 520, 292.7)
    put(Image.open(ROOT + 'king-rico/violet-v3/master.webp'), 91.97, 44.76, 203.48, 204.34)
    put(Image.new('RGBA', (4, 4), (255, 249, 236, 255)), -2, 183.31, 394, 383.84)
    win = (0, 183.31, 390, 567.15)
    grid = [[0, 8, 6], [10, 6, 6], [5, 11, 10]]
    for r in range(3):
        for col in range(3):
            k = grid[r][col]; dx, dy, w, h = [float(v) for v in SYM[k]]
            put(tex(f's{k}'), CELLS_X[col] + dx, CELLS_Y[r] + dy, w, h)
    put(tex('reel_shade'), *P['reel_shade'])
    for x in (128.65, 261.35): put(tex('divider'), x - 2.55, 183.31, 5.1, 383.84)
    for col in range(3): put(tex('velvet'), -4.05 + col * 132.7, 183.31, 132.69, 383.84 * 3, clip=win)
    for b in ('bar_top', 'bar_bot'): put(tex(b), *P[b])
    for name in ('park', 'ad', 'menu', 'wallet'): put(tex(name), *P[name])
    for nm in ('spin_base', 'spin_edge', 'spin_face', 'label3', 'luck_track', 'luck_bolt'): put(tex(nm), *P[nm])
    for s in ('left', 'right'):
        for part in ('base', 'edge', 'face'): put(tex(f'bet_{s}_{part}'), *P[f'bet_{s}_{part}'])
    cx, cy, cw, ch = P['counter']
    for x in (16.55, 315.0): put(tex('counter'), x + cx, 737.74 + cy, cw, ch)
    base.crop((G, G, G + 390 * Z, G + 844 * Z)).convert('RGB').save(path)


if __name__ == '__main__':
    lines = bake_symbols()
    SYM = {int(l.split()[0][3:]): l.split()[1:] for l in lines}
    bake_sky(); bake_reels(); bake_hud(); bake_keys(); bake_labels(); bake_win(); bake_cameos(); bake_bolts(); bake_flight()
    with open(f'{OUT}/bake.txt', 'w') as fh:
        for l in lines: fh.write(l + '\n')
        for n, x, y, w, h in place: fh.write(f'{n} {x:.3f} {y:.3f} {w:.3f} {h:.3f}\n')
    if len(sys.argv) > 2: mock(sys.argv[2])
