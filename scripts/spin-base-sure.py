"""Base do SPIN com o SURE WIN entalhado: o trilho e as letras fazem parte do ouro, só o botão desliza por cima.

Uso: python3 scripts/spin-base-sure.py (fontTools e brotli)
Gera assets/machine/spin-base-sure.svg (desligado) e spin-base-sure-on.svg (ligado).
As letras viram contorno: imagem de fundo não carrega fonte. O caminho do botão está em RAIL e vale também em royal-ui.mjs.
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import math

ROOT = Path(__file__).resolve().parents[1]
# A frente da base é uma rampa curva. O trilho segue a mesma barriga: x de L a R, altura Y nas pontas e SAG a mais no meio.
L, R, Y, SAG, HALF = 38, 239, 157.5, 7.2, 15.5
RAIL = f'M{L+HALF} {Y+.4} Q138.5 {Y+.4+2*SAG*.86:.2f} {R-HALF} {Y+.4}'


def curve(x, dy=0):
    t = (x - L) / (R - L)
    return Y + dy + 4 * SAG * t * (1 - t)


def groove(grow=0, dy=0):
    h, a, b = HALF + grow, L + HALF, R - HALF
    top = f'M{a} {curve(a, dy) - h:.2f}Q138.5 {2 * curve(138.5, dy) - curve(a, dy) - h:.2f} {b} {curve(b, dy) - h:.2f}'
    low = f'Q138.5 {2 * curve(138.5, dy) - curve(a, dy) + h:.2f} {a} {curve(a, dy) + h:.2f}'
    return f'{top}A{h} {h} 0 0 1 {b} {curve(b, dy) + h:.2f}{low}A{h} {h} 0 0 1 {a} {curve(a, dy) - h:.2f}Z'


def letters(text='SURE WIN', size=28, weight=800, gap=1.1):
    font = TTFont(ROOT / 'assets/fonts/baloo2-latin.woff2')
    glyphs, names, k = font.getGlyphSet(location={'wght': weight}), font.getBestCmap(), size / font['head'].unitsPerEm
    cap = font['OS/2'].sCapHeight * k
    wide = [glyphs[names[ord(c)]].width * k + gap for c in text]
    x, out = 138.5 - (sum(wide) - gap) / 2, []
    for c, w in zip(text, wide):
        mid = x + (w - gap) / 2
        slope = math.atan2(curve(mid + 1) - curve(mid - 1), 2)
        cos, sin = math.cos(slope) * k, math.sin(slope) * k
        half = (w - gap) / 2 / k
        # Letra de pé sobre a curva, com o meio da altura no meio do trilho.
        ox, oy = mid - half * cos - sin * cap / 2 / k, curve(mid) + cap / 2 * math.cos(slope) - half * sin
        pen = SVGPathPen(glyphs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
        glyphs[names[ord(c)]].draw(TransformPen(pen, (cos, sin, sin, -cos, ox, oy)))
        out.append(pen.getCommands())
        x += w
    return ''.join(out)


SHELL = '''    <linearGradient id="shell">
      <stop stop-color="#87420a"/><stop offset=".035" stop-color="#e89216"/>
      <stop offset=".1" stop-color="#ffce46"/><stop offset=".48" stop-color="#fff3a3"/>
      <stop offset=".9" stop-color="#ffcb37"/><stop offset=".97" stop-color="#dc8011"/><stop offset="1" stop-color="#783507"/>
    </linearGradient>
    <linearGradient id="slope" x2="0" y2="1">
      <stop stop-color="#fff7b9"/><stop offset=".14" stop-color="#ffcc45"/>
      <stop offset=".65" stop-color="#eb8e0f"/><stop offset=".94" stop-color="#ffbf2e"/><stop offset="1" stop-color="#ffe389"/>
    </linearGradient>
    <linearGradient id="lip" x2="0" y2="1">
      <stop stop-color="#ae5607"/><stop offset=".85" stop-color="#ffca39"/><stop offset="1" stop-color="#fffbd0"/>
    </linearGradient>'''
BODY = '''  <!-- One continuous shell. The top ends at the tangent of the front slope. -->
  <path fill="url(#shell)" stroke="#853e09" stroke-width="2" d="M35 78Q138 60 242 78L260 121Q262 130 269 152L275 171Q278 183 265 185Q139 201 12 185Q0 183 2 171L8 152Q15 130 17 121Z"/>
  <path fill="url(#lip)" d="M35 78Q138 60 242 78L260 129Q261 134 255 135Q138 153 22 135Q16 134 17 129Z"/>
  <path fill="url(#slope)" d="M18 133Q138 152 259 133L274 169Q277 178 265 180Q138 196 12 180Q1 178 3 169Z"/>
  <path fill="none" stroke="#fffac8" stroke-width="2.5" stroke-linecap="round" d="M6 169L18 137Q19 133 24 134Q138 151 253 134Q258 133 259 137L271 169"/>
  <path fill="none" stroke="#fff3ae" stroke-width="2" d="M9 177Q138 194 268 177"/>'''
# Fundo do rasgo (sombra em cima, luz embaixo), parede de dentro e letras em relevo.
STATES = {
    'spin-base-sure': dict(floor=('#2b0b4e', '#4d1c86', '#6b30ad'), wall='#1d0536', ink='#1f0639', face=('#fffbe0', '#ffe07a', '#f7a823'), glow=''),
    'spin-base-sure-on': dict(floor=('#004a35', '#00955a', '#18cf78'), wall='#00301f', ink='#003a26', face=('#ffffff', '#fdffe9', '#ffe98a'),
                              glow='<path fill="none" stroke="#c9ffd9" stroke-opacity=".55" stroke-width="1.6" d="{inner}"/>'),
}
word = letters()
for name, s in STATES.items():
    stops = lambda c: ''.join(f'<stop offset="{o}" stop-color="{v}"/>' for o, v in zip((0, .5, 1), c))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 277 195">
  <!-- Gerado por scripts/spin-base-sure.py -->
  <defs>
{SHELL}
    <linearGradient id="floor" x2="0" y2="1">{stops(s['floor'])}</linearGradient>
    <linearGradient id="face" x2="0" y2="1">{stops(s['face'])}</linearGradient>
    <clipPath id="in"><path d="{groove()}"/></clipPath>
  </defs>
{BODY}
  <!-- Rasgo no ouro: a borda de cima faz sombra, a de baixo pega luz. -->
  <path fill="#fff4b4" d="{groove(2.2, 1.5)}"/>
  <path fill="#a75a07" d="{groove(2, -.7)}"/>
  <path fill="url(#floor)" d="{groove()}"/>
  <g clip-path="url(#in)"><path fill="none" stroke="{s['wall']}" stroke-opacity=".62" stroke-width="7" d="{groove(1.5, 1.2)}"/>{s['glow'].format(inner=groove(-4.5, 1))}</g>
  <path fill="{s['ink']}" stroke="{s['ink']}" stroke-width="3.4" stroke-linejoin="round" transform="translate(0 1.3)" d="{word}"/>
  <path fill="url(#face)" d="{word}"/>
</svg>
'''
    (ROOT / 'assets/machine' / f'{name}.svg').write_text(svg)
    print(name, len(svg) // 1024, 'KB')
print('trilho do botão:', RAIL)
