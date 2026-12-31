"""Os dois carros de Paris, das pinturas do gerador para a folha do jogo: o 2CV vermelho e o ônibus dos anos 30, de dia e de noite, com as medidas de cada um.

python carros.py saída      grava roda-cars.webp, roda-cars-lit.webp e gerada/carros.json (que gerada.py põe em paris.mjs)

O gerador pintou cada um em fundo de cor lisa. De noite é o mesmo carro, no escuro, com farol, lanterna e janelas acesas.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ARTE = Path(__file__).parents[1]
sys.path += [str(ARTE / 'luz')]
from aros import lin, srgb                                      # noqa: E402

AQUI, K = Path(__file__).parent / 'gerada', 1080 / 863
# largura no quadro, altura do chão, para que lado anda, volta inteira em ms, quanto da volta ele leva para cruzar a rua e em que ponto da volta a cena abre
JEITO = {'carro': dict(larga=92, y=560, lado=1, tempo=31000, anda=.56, atraso=1500), 'onibus': dict(larga=136, y=525, lado=-1, tempo=47000, anda=.5, atraso=36000)}


def solta(nome):
    """Tira o fundo liso e devolve cor, recorte e de onde ele começa na pintura. A sombra que o gerador pôs no chão vira sombra de verdade, meio transparente."""
    p = np.asarray(Image.open(AQUI / f'{nome}.webp').convert('RGB'), 'f4') / 255
    fundo = np.median(np.concatenate([p[:12].reshape(-1, 3), p[:, :12].reshape(-1, 3), p[:, -12:].reshape(-1, 3)]), 0)
    tela = fundo > .5                                                          # os canais que brilham no fundo: verde num, vermelho e azul no outro
    sobra = p[..., tela].min(2) - p[..., ~tela].max(2)                          # quanto da cor do fundo há em cada ponto
    a = 1 - np.clip((sobra / (fundo[tela].min() - fundo[~tela].max()) - .08) / .72, 0, 1)
    c = (p - fundo * (1 - a[..., None])) / np.maximum(a[..., None], .06)
    teto = c[..., ~tela].max(2, keepdims=True) + .02
    c[..., tela] = np.minimum(c[..., tela], np.maximum(teto, c[..., tela] - np.maximum(c[..., tela].min(2, keepdims=True) - teto, 0)))      # o reflexo do fundo na lataria
    if nome == 'carro':                                                        # o gerador puxou para o ferrugem: a lataria volta ao vermelho
        lata = np.clip((c[..., 0] - c[..., 1] - .22) / .16, 0, 1)[..., None]
        c = c * (1 - lata) + c * np.array([1.06, .50, .62], 'f4') * lata
    lab, n = nd.label(a > .6)
    carro = nd.binary_dilation(lab == 1 + int(np.argmax(nd.sum(a > .6, lab, range(1, n + 1)))), iterations=2)
    a = a * carro
    ys, xs = np.nonzero(a > .6)
    baixo = (np.arange(len(a))[:, None] > ys.max() - 60) & (a < .93) & ~nd.binary_erosion(a > .93, iterations=2)
    c[baixo] = c[baixo].min(1, keepdims=True) * .5 + np.array([.03, .03, .05])        # embaixo do carro: sombra, sem a cor do fundo
    cinza = np.clip((np.arange(len(a)) - ys.max() + 26) / 8, 0, 1)[:, None, None]
    c = c * (1 - cinza) + c.min(2, keepdims=True) * cinza                      # e o reflexo do fundo no chão entre os pneus
    y0, y1, x0, x1 = ys.min() - 2, ys.max() + 3, xs.min() - 2, xs.max() + 3
    return c.clip(0, 1)[y0:y1, x0:x1], a[y0:y1, x0:x1], (x0, y0)


def main(saida):
    saida, dia, noite, fora = Path(saida), [], [], []
    luzes, F = json.loads((AQUI / 'luzes-dos-carros.json').read_text()), 2      # F: em dobro, para o carro sair nítido também no tablet
    for nome, jeito in JEITO.items():
        c, a, (x0, y0) = solta(nome)
        h, w = a.shape
        L, S = round(jeito['larga'] * K * F), 8                                 # S: a sombra embaixo dos pneus
        esc = L / w
        A = round(h * esc)
        pr = cv2.resize(np.dstack([c * a[..., None], a]), (L, A), interpolation=cv2.INTER_AREA)
        a = pr[..., 3]
        c = pr[..., :3] / np.maximum(a[..., None], 1e-3)
        y, x = np.mgrid[:A, :L].astype('f4')
        x, y = (x + .5) / esc + x0, (y + .5) / esc + y0                          # em pontos da pintura
        n, an = lin(c.clip(0, 1)) * np.array([.085, .10, .19]), a.copy()        # a mesma noite da rua
        for tipo, px, py, rx, ry, cor, forca in luzes[nome]:
            cor = lin(np.array([int(cor[i:i + 2], 16) for i in (1, 3, 5)]) / 255)
            if tipo == 'janela':                                               # o vão do vidro aceso por dentro; o caixilho escuro da pintura continua
                m = np.clip(np.minimum(rx - np.abs(x - px), ry - np.abs(y - py)) / 2 + .5, 0, 1)
                vao = (m * (1 - a) + m * a * .10)[..., None]
                n = (n * an[..., None] * (1 - vao) + cor * forca * vao * (1.1 - .35 * ((y - py) / ry * .5 + .5))[..., None]) / np.maximum(an[..., None] * (1 - vao) + vao, 1e-3)
                an = np.maximum(an, m * (a < .98))
            else:
                r = np.hypot((x - px) / rx, (y - py) / ry)
                n = n + cor * forca * (np.clip(1.4 - r, 0, 1) + .07 * np.exp(-(r / 2.4) ** 2))[..., None]
        # a sombra no asfalto, de pneu a pneu
        t = np.linspace(-1, 1, L)[None]
        v = (np.arange(A + S)[:, None] - (A - 5)) / 9.
        somb = .5 * np.exp(-v ** 2) * np.clip((1 - np.abs(t)) * 7, 0, 1)
        for lista, cor, alfa in ((dia, c, a), (noite, srgb(n.clip(0, 1)), an)):
            cor, alfa = np.pad(cor, ((0, S), (0, 0), (0, 0))), np.pad(alfa, ((0, S), (0, 0)))
            tudo = alfa + somb * (1 - alfa)
            cor = (cor * alfa[..., None] + np.array([.05, .05, .09]) * (somb * (1 - alfa))[..., None]) / np.maximum(tudo[..., None], 1e-3)
            lista += [np.dstack([cor, tudo]), np.zeros((A + S, 4, 4), 'f4')]
        _, fx, fy, *_ = luzes[nome][0]
        fora.append(dict(jeito, L=L, A=A + S, y=round(jeito['y'] + S / K / F * .5, 1), facho=[(fx - x0) * esc, (fy - y0) * esc]))
    alto = max(f['A'] for f in fora)
    junta = lambda lista: np.concatenate([np.pad(q, ((0, alto - q.shape[0]), (0, 0), (0, 0))) for q in lista], 1).clip(0, 1)
    for nome, lista in (('roda-cars', dia), ('roda-cars-lit', noite)):
        im = Image.fromarray((junta(lista) * 255 + .5).astype('u1'))
        im.save(saida / f'{nome}.webp', quality=88, method=6, alpha_quality=95)
        print(nome, im.size, (saida / f'{nome}.webp').stat().st_size)
    v, u, carros = lambda q: round(float(q) / K / F, 2), 0, []
    for f in fora:
        carros.append(dict(folha=[v(junta(dia).shape[1]), v(alto)], corte=[v(u), 0, v(f['L']), v(f['A'])], facho=[v(q) for q in f['facho']], **{q: f[q] for q in ('y', 'lado', 'tempo', 'anda', 'atraso')}))
        u += f['L'] + 4
    (AQUI / 'carros.json').write_text(json.dumps(carros))


if __name__ == '__main__':
    main(sys.argv[1])
