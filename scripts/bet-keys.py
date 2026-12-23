"""Teclas − e + com o acabamento do SPIN: ouro com rampa e fio de luz, tampa de safira em cúpula, brilho e símbolo aceso.

Uso: python3 scripts/bet-keys.py
Gera assets/machine/bet-key-{left,right}-{base,side,cap}-v6.svg. A direita é a esquerda espelhada; o reflexo diagonal
não espelha, porque a luz é uma só. As três camadas usam a mesma caixa, então o CSS só empilha (ui/park/spin-v7.css).
"""
from math import cos, pi, radians, sin
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'assets/machine'
BOX = (-7, -7, 104, 122)   # caixa comum, em pixels da tecla: o alvo de toque vai de 0,0 a 90,104
TALL = 20                  # altura da tampa acima do ouro
TILT = 33                  # inclinação do sinal, igual à do valor no SPIN
RAMP = 11                  # altura da rampa de ouro na frente
# Contorno da tampa da esquerda: borda de fora reta, borda de dentro acompanha o SPIN, frente e fundo com a mesma barriga dele.
CAP = 'M18 1.2Q45 -1.6 72 1.2Q85 2.6 80.3 18L67.6 62Q65.6 69 58.8 69.8Q38 72.4 18 69.8Q9 68.6 9 59.5V10.5Q9 2.2 18 1.2Z'
FRONT = 'M12.4 66.4Q14.6 68.6 18 69Q38 71.6 58.8 69Q63.6 68.4 65.6 64.6'
GOLD = '''<linearGradient id="shell" gradientUnits="userSpaceOnUse" x1="3" x2="88"><stop stop-color="#e89216"/><stop offset=".1" stop-color="#ffce46"/><stop offset=".48" stop-color="#fff3a3"/><stop offset=".88" stop-color="#ffcb37"/><stop offset="1" stop-color="#dc8011"/></linearGradient>
<linearGradient id="slope" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="20" y2="106"><stop stop-color="#f0a01f"/><stop offset=".7" stop-color="#dd820f"/><stop offset=".86" stop-color="#ffc238"/><stop offset=".94" stop-color="#e8890d"/><stop offset=".985" stop-color="#ffb728"/><stop offset="1" stop-color="#ffe389"/></linearGradient>'''
BLUE = '''<linearGradient id="body" x2="0" y2="1"><stop stop-color="#7fdcff"/><stop offset=".45" stop-color="#2b9dfb"/><stop offset="1" stop-color="#1160dc"/></linearGradient>
<radialGradient id="dome" cx=".5" cy=".2" r=".82"><stop stop-color="#c9f4ff" stop-opacity=".8"/><stop offset=".4" stop-color="#4db8ff" stop-opacity=".45"/><stop offset=".8" stop-color="#1259d2" stop-opacity=".5"/><stop offset="1" stop-color="#07318f" stop-opacity=".8"/></radialGradient>
<linearGradient id="gloss" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".78"/><stop offset=".6" stop-color="#e3f7ff" stop-opacity=".18"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="sheen" x2="1" y2="1"><stop offset=".4" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".34"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="rim"><stop stop-color="#7cc8ff" stop-opacity=".3"/><stop offset=".45" stop-color="#f2fcff"/><stop offset="1" stop-color="#7cc8ff" stop-opacity=".3"/></linearGradient>
<linearGradient id="lit" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="23" y2="49"><stop stop-color="#fffbe6"/><stop offset="1" stop-color="#ffedb4"/></linearGradient>
<filter id="glow" filterUnits="userSpaceOnUse" x="4" y="2" width="82" height="68"><feGaussianBlur stdDeviation="4.4"/></filter><filter id="near" filterUnits="userSpaceOnUse" x="4" y="2" width="82" height="68"><feGaussianBlur stdDeviation="2"/></filter>'''
SIDE = '''<linearGradient id="cyl"><stop stop-color="#06277a"/><stop offset=".24" stop-color="#2a86ea"/><stop offset=".5" stop-color="#1762c4"/><stop offset=".76" stop-color="#2f8df0"/><stop offset="1" stop-color="#062472"/></linearGradient>
<linearGradient id="fall" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="62" y2="92"><stop stop-color="#04184f" stop-opacity=".55"/><stop offset=".34" stop-color="#fff" stop-opacity=".12"/><stop offset=".8" stop-color="#04184f" stop-opacity=".34"/><stop offset="1" stop-color="#020f36" stop-opacity=".66"/></linearGradient>'''


def stack(a, b, step=1.):
    n = round((b - a) / step)
    return ''.join(f'<use href="#c" y="{a + i * step:g}"/>' for i in range(n + 1))


def base(side):
    ramp = lambda grow: f'<g stroke-width="{2 * grow}">{stack(TALL, TALL + RAMP)}</g>'
    return GOLD + f'<mask id="r"><g fill="#fff" stroke="#fff" stroke-linejoin="round">{ramp(5.4)}</g></mask>', f'''<g stroke-linejoin="round"><g fill="#7d3a08" stroke="#7d3a08">{ramp(6.8)}</g>
<path fill="url(#slope)" mask="url(#r)" d="M-4 8H94V108H-4Z"/>
<path d="{CAP}" transform="translate(0 {TALL})" fill="url(#shell)" stroke="url(#shell)" stroke-width="9.6"/></g>
<path d="{FRONT}" transform="translate(-1.2 {TALL + 4.4}) scale(1.03 1)" fill="none" stroke="#fffac8" stroke-width="1.9" stroke-linecap="round"/>
<path d="{FRONT}" transform="translate(-1.6 {TALL + RAMP + 3}) scale(1.04 1)" fill="none" stroke="#fff3ae" stroke-width="1.4" stroke-linecap="round" opacity=".9"/>
<path d="{CAP}" transform="translate(0 {TALL + .6})" fill="#8f4a07" stroke="#a75a07" stroke-width="2.2"/>'''


def wall(side):
    return SIDE + f'<clipPath id="k">{stack(0, TALL)}</clipPath>', f'''<g clip-path="url(#k)"><path fill="url(#cyl)" d="M8 -2H83V95H8Z"/><path fill="url(#fall)" d="M8 -2H83V95H8Z"/>
<path d="{FRONT}" transform="translate(0 {TALL - 1.4})" fill="none" stroke="#9fe0ff" stroke-width="1.4" stroke-linecap="round" opacity=".55"/></g>'''


def lying(x, y, plus):
    """O sinal deitado na tampa: a mesma inclinação do valor no SPIN (rotateX 33 graus), com a perspectiva mais curta,
    porque um traço liso mostra menos a inclinação do que um número. Longe afina, perto engrossa."""
    tilt, near, long, thick, soft = radians(TILT), 74, 16.6, 5.1, 3.6
    def bar(w, h):
        pts = [(sx * (w - soft) + soft * cos(t), sy * (h - soft) + soft * sin(t))
               for sx, sy, q in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3))
               for t in (pi / 2 * (q + k / 6) for k in range(7))]
        far = [near / (near - v * sin(tilt)) for _, v in pts]
        return 'M' + 'L'.join(f'{x + u * k:.2f} {y + v * cos(tilt) * k:.2f}' for (u, v), k in zip(pts, far)) + 'Z'
    return bar(long, thick) + (bar(thick, long) if plus else '')


def top(side):
    x = 42.6 if side == 'left' else 47.4
    sign = lying(x, 35.5, side == 'right')
    # Mesma receita do valor no SPIN: entalhe escuro em cima, fio claro embaixo e luz quente por dentro.
    line = lambda color, grow, dy=0, more='': f'<path d="{sign}" transform="translate(0 {dy})" fill="{color}" stroke="{color}" stroke-width="{grow}" stroke-linejoin="round"{more}/>'
    shape = f'<g{"" if side == "left" else FLIP}><path d="{CAP}" '
    return BLUE + f'<clipPath id="k"><path d="{CAP}"{"" if side == "left" else FLIP}/></clipPath>', f'''{shape}fill="url(#body)"/><path d="{CAP}" fill="url(#dome)"/></g>
<g clip-path="url(#k)"><ellipse cx="{x + (2 if side == 'left' else -2)}" cy="13" rx="31" ry="17" fill="url(#gloss)"/><path fill="url(#sheen)" d="M5 -3H85V73H5Z"/>
<g{"" if side == "left" else FLIP}><path d="M19 4Q45 1.2 71 4" fill="none" stroke="#fff" stroke-width="2.3" stroke-linecap="round" opacity=".85"/>
<path d="{FRONT}" transform="translate(0 -1.2)" fill="none" stroke="url(#rim)" stroke-width="2" stroke-linecap="round"/>
<path d="{CAP}" fill="none" stroke="#052a86" stroke-width="2.2" opacity=".5"/></g></g>
{line('#ffb92e', 7, 0, ' filter="url(#glow)" opacity=".85"')}{line('#fff0a8', 3.6, 0, ' filter="url(#near)"')}{line('#d3f3ff', 1.9, 1.7, ' opacity=".95"')}{line('#04174f', 1.9, -1.9)}{line('#0a2f7d', 1.5)}{line('url(#lit)', 0)}'''


FLIP = ' transform="translate(90 0) scale(-1 1)"'
for side in ('left', 'right'):
    for name, draw in (('base', base), ('side', wall), ('cap', top)):
        defs, art = draw(side)
        if side == 'right' and name != 'cap':
            art = f'<g{FLIP}>{art}</g>'
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, BOX))}">\n<!-- Gerado por scripts/bet-keys.py -->\n<defs><path id="c" d="{CAP}"/>{defs}</defs>\n{art}\n</svg>\n'
        path = OUT / f'bet-key-{side}-{name}-v6.svg'
        path.write_text(svg)
        print(path.name, f'{len(svg) / 1024:.1f} KB')
