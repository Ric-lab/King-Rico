"""Teclas − e + que acompanham o SPIN: a lateral de dentro corre paralela à dele (LEAN), mesmo ouro com rampa,
tampa de safira em cúpula, brilho e símbolo aceso.

Uso: python3 scripts/bet-keys.py
Gera assets/machine/bet-key-{left,right}-{base,side,cap}-v7.svg. A direita é a esquerda espelhada; o reflexo diagonal
não espelha, porque a luz é uma só. As três camadas usam a mesma caixa, então o CSS só empilha (ui/park/spin-v7.css).
"""
from math import cos, pi, radians, sin
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'assets/machine'
WIDE = 122                                # o alvo de toque vai de 0,0 a 122,104
BOX = (-7, -7, 136, 122)                  # caixa comum das três camadas
TALL = 18                                 # altura da tampa acima do ouro
RAMP = 12                                 # altura da rampa de ouro
FLARE = 3                                 # quanto a rampa abre até o chão, como na base do SPIN
TILT = 33                                 # inclinação do sinal, igual à do valor no SPIN
LEAN = .29                                # inclinação da lateral do SPIN: anda .29 para o lado a cada 1 de altura
# Tampa da esquerda vista de cima: (y, começo, fim) do fundo e da frente. As duas laterais deitam para o SPIN;
# a de fora deita um pouco mais, porque está mais longe do centro da mesa.
NEAR = (65, 8, 90)
BACK = (4, NEAR[1] + (LEAN + .1) * 61, NEAR[2] + LEAN * 61)
MID = (BACK[1] + BACK[2] + NEAR[1] + NEAR[2]) / 4


def face():
    """Retângulo de cantos redondos deitado na mesa. A perspectiva vem das duas larguras; a barriga é a do SPIN."""
    (yb, lb, rb), (yf, lf, rf) = BACK, NEAR
    def put(u, v):                        # u da esquerda à direita, v do fundo à frente
        left, right, bow = lb + (lf - lb) * v, rb + (rf - rb) * v, 1 - (2 * u - 1) ** 2
        return left + (right - left) * u, yb + (yf - yb) * v + bow * (3.6 * v - 2.4 * (1 - v))
    ru, rv, pts = .15, .165, []
    for cu, cv, q in ((1 - ru, 1 - rv, 0), (ru, 1 - rv, 1), (ru, rv, 2), (1 - ru, rv, 3)):
        pts += [(cu + ru * cos(pi / 2 * (q + i / 12)), cv + rv * sin(pi / 2 * (q + i / 12))) for i in range(13)]
        if q in (0, 2):                   # frente e fundo curvos precisam de pontos no meio
            a, b = (1 - ru, ru) if q == 0 else (ru, 1 - ru)
            pts += [(a + (b - a) * i / 12, 1 if q == 0 else 0) for i in range(1, 12)]
    return [put(*p) for p in pts]


def draw_line(points, close=False):
    return 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in points) + ('Z' if close else '')


SHAPE = face()
CAP = draw_line(SHAPE, True)
FRONT = draw_line(SHAPE[7:29])            # quina da frente, de canto a canto
CREST = draw_line([(x, y + 2.8) for x, y in SHAPE[48:64]])   # quina do fundo, onde bate a luz
FLIP = f' transform="translate({WIDE} 0) scale(-1 1)"'

GOLD = '''<linearGradient id="shell" gradientUnits="userSpaceOnUse" x1="4" x2="116"><stop stop-color="#e89216"/><stop offset=".1" stop-color="#ffce46"/><stop offset=".48" stop-color="#fff3a3"/><stop offset=".9" stop-color="#ffcb37"/><stop offset="1" stop-color="#dc8011"/></linearGradient>
<linearGradient id="slope" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="24" y2="107"><stop stop-color="#f0a01f"/><stop offset=".68" stop-color="#dd820f"/><stop offset=".82" stop-color="#ffc238"/><stop offset=".93" stop-color="#e8890d"/><stop offset=".98" stop-color="#ffb728"/><stop offset="1" stop-color="#ffe389"/></linearGradient>'''
BLUE = '''<linearGradient id="body" x2="0" y2="1"><stop stop-color="#8fe3ff"/><stop offset=".42" stop-color="#1f9dff"/><stop offset="1" stop-color="#0a55e0"/></linearGradient>
<radialGradient id="dome" cx=".5" cy=".2" r=".82"><stop stop-color="#d4f7ff" stop-opacity=".8"/><stop offset=".4" stop-color="#45b8ff" stop-opacity=".45"/><stop offset=".8" stop-color="#0d55d8" stop-opacity=".5"/><stop offset="1" stop-color="#052c92" stop-opacity=".8"/></radialGradient>
<linearGradient id="gloss" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".78"/><stop offset=".6" stop-color="#e3f7ff" stop-opacity=".18"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="sheen" x2="1" y2="1"><stop offset=".38" stop-color="#fff" stop-opacity="0"/><stop offset=".47" stop-color="#fff" stop-opacity=".3"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="rim"><stop stop-color="#7cc8ff" stop-opacity=".3"/><stop offset=".5" stop-color="#f2fcff"/><stop offset="1" stop-color="#7cc8ff" stop-opacity=".3"/></linearGradient>
<linearGradient id="lit" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="17" y2="51"><stop stop-color="#fffdf0"/><stop offset="1" stop-color="#ffefbd"/></linearGradient>
<filter id="near" filterUnits="userSpaceOnUse" x="0" y="0" width="122" height="74"><feGaussianBlur stdDeviation="2.6"/></filter>'''
SIDE = '''<linearGradient id="cyl"><stop stop-color="#0b3fae"/><stop offset=".2" stop-color="#3a9bff"/><stop offset=".5" stop-color="#176bdc"/><stop offset=".8" stop-color="#3a9bff"/><stop offset="1" stop-color="#0b3fae"/></linearGradient>
<linearGradient id="fall" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="62" y2="88"><stop stop-color="#04184f" stop-opacity=".5"/><stop offset=".34" stop-color="#fff" stop-opacity=".12"/><stop offset=".8" stop-color="#04184f" stop-opacity=".26"/><stop offset="1" stop-color="#020f36" stop-opacity=".6"/></linearGradient>'''


def base():
    ramp = lambda grow: ''.join(f'<use href="#c" y="{TALL + i}" stroke-width="{2 * (grow + FLARE * i / RAMP):.2f}"/>' for i in range(RAMP + 1))
    return GOLD + f'<mask id="r"><g fill="#fff" stroke="#fff" stroke-linejoin="round">{ramp(5)}</g></mask>', f'''<g stroke-linejoin="round"><g fill="#7d3a08" stroke="#7d3a08">{ramp(6.4)}</g>
<path fill="url(#slope)" mask="url(#r)" d="M-7 8H129V115H-7Z"/>
<path d="{CAP}" transform="translate(0 {TALL})" fill="url(#shell)" stroke="url(#shell)" stroke-width="9.4"/></g>
<path d="{FRONT}" transform="translate(-1.4 {TALL + 4.2}) scale(1.03 1)" fill="none" stroke="#fffac8" stroke-width="1.9" stroke-linecap="round"/>
<path d="{FRONT}" transform="translate(-3.4 {TALL + RAMP + 4}) scale(1.07 1)" fill="none" stroke="#fff3ae" stroke-width="1.4" stroke-linecap="round" opacity=".9"/>
<path d="{CAP}" transform="translate(0 {TALL + .6})" fill="#8f4a07" stroke="#a75a07" stroke-width="2.2"/>'''


def wall():
    rows = ''.join(f'<use href="#c" y="{i}"/>' for i in range(TALL + 1))
    return SIDE + f'<clipPath id="k">{rows}</clipPath>', f'''<g clip-path="url(#k)"><path fill="url(#cyl)" d="M6 0H114V92H6Z"/><path fill="url(#fall)" d="M6 0H114V92H6Z"/>
<path d="{FRONT}" transform="translate(0 {TALL - 1.6})" fill="none" stroke="#9fe0ff" stroke-width="1.6" stroke-linecap="round" opacity=".6"/></g>'''


def lying(x, y, plus):
    """O sinal deitado na tampa: longe afina, perto engrossa, e a haste acompanha a inclinação da tecla (lean)."""
    lean = (LEAN + .05) * (-1 if plus else 1)
    tilt, near, long, thick, soft = radians(TILT), 92, 22, 6.9, 4.4
    def bar(w, h):
        pts = [(sx * (w - soft) + soft * cos(t), sy * (h - soft) + soft * sin(t))
               for sx, sy, q in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3))
               for t in (pi / 2 * (q + k / 6) for k in range(7))]
        far = [near / (near - v * sin(tilt)) for _, v in pts]
        return draw_line([(x + u * k - lean * v * cos(tilt) * k, y + v * cos(tilt) * k) for (u, v), k in zip(pts, far)], True)
    return bar(long, thick) + (bar(thick, long) if plus else '')


def top(side):
    left = side == 'left'
    x, flip = (MID, '') if left else (WIDE - MID, FLIP)
    sign = lying(x, 34, not left)
    # Mesma receita do valor no SPIN: entalhe escuro em cima, fio claro embaixo e luz quente por dentro.
    line = lambda color, grow, dy=0, more='': f'<path d="{sign}" transform="translate(0 {dy})" fill="{color}" stroke="{color}" stroke-width="{grow}" stroke-linejoin="round"{more}/>'
    return BLUE + f'<clipPath id="k"><path d="{CAP}"{flip}/></clipPath>', f'''<g{flip}><path d="{CAP}" fill="url(#body)"/><path d="{CAP}" fill="url(#dome)"/></g>
<g clip-path="url(#k)"><ellipse cx="{x:.1f}" cy="15" rx="33" ry="17" fill="url(#gloss)"/><path fill="url(#sheen)" d="M10 0H112V70H10Z"/>
<g{flip}><path d="{CREST}" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" opacity=".85"/>
<path d="{FRONT}" transform="translate(0 -1.2)" fill="none" stroke="url(#rim)" stroke-width="2.2" stroke-linecap="round"/>
<path d="{CAP}" fill="none" stroke="#052a86" stroke-width="2.2" opacity=".5"/></g></g>
{line('#ffd976', 3, 0, ' filter="url(#near)" opacity=".8"')}{line('#c9f0ff', 1.8, 1.8, ' opacity=".9"')}{line('#04174f', 2, -1.9)}{line('#0a3a9d', 1.4)}{line('url(#lit)', 0)}'''


for side in ('left', 'right'):
    for name, (defs, art) in (('base', base()), ('side', wall()), ('cap', top(side))):
        if side == 'right' and name != 'cap':
            art = f'<g{FLIP}>{art}</g>'
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, BOX))}">\n<!-- Gerado por scripts/bet-keys.py -->\n<defs><path id="c" d="{CAP}"/>{defs}</defs>\n{art}\n</svg>\n'
        path = OUT / f'bet-key-{side}-{name}-v7.svg'
        path.write_text(svg)
        print(path.name, f'{len(svg) / 1024:.1f} KB')
