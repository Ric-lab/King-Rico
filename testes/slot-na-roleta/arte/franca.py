"""A bandeira da França pendurada no vão do Arco do Triunfo, como nos dias de festa: três faixas em pé, presa em cima e solta embaixo.

francesa() devolve a folha com os quadros do vento lado a lado. O pano é uma malha: cada quadro é uma fase da mesma onda, e a última emenda na primeira.
"""
import numpy as np
from PIL import Image, ImageDraw

LARGA, ALTA, QUADROS = 60, 104, 24                                      # recorte no quadro da arte e passos do vento
PANO, COMPRIDO, TOPO = 36, 82, 8                                        # o pano dentro do recorte: largura, comprimento e onde fica a vara
CORES = ((22, 62, 196), (255, 252, 244), (238, 28, 48))


def malha(t, nu=48, nv=60):
    """Pontos do pano na tela e a luz de cada um. u vai de um lado ao outro, v da vara até a barra."""
    u, v = np.meshgrid(np.linspace(-.5, .5, nu + 1), np.linspace(0, 1, nv + 1))
    solto, giro = v ** 1.15, 2 * np.pi
    # Dobras que descem pelo pano, mais fundas embaixo, onde ele está solto, e uma onda larga que empurra a barra para o lado do vento.
    fundo = solto * (4.4 * np.sin(giro * (1.15 * v + .5 * u - t)) + .8 * np.sin(giro * (1.7 * v - .7 * u - 2 * t) + 1.1))
    lado = solto * (3.4 + 3.2 * np.sin(giro * (.62 * v - t) + .5))
    x = LARGA / 2 - 1.5 + u * PANO * (1 - .05 * solto) + lado + fundo * .34
    y = TOPO + v * COMPRIDO - .055 * lado ** 2 * v + fundo * .3
    fy, fx = np.gradient(fundo, COMPRIDO / nv, PANO / nu)
    luz = 1.04 - .8 * fx - .75 * fy                                      # quem sobe para a esquerda e para cima pega o sol
    return x, y, np.clip(luz, .5, 1.2)


def francesa(escala=2, fino=4):
    k, folha = escala * fino, Image.new('RGBA', (LARGA * escala * QUADROS, ALTA * escala))
    for n in range(QUADROS):
        im = Image.new('RGBA', (LARGA * k, ALTA * k))
        d = ImageDraw.Draw(im)
        x, y, luz = malha(n / QUADROS)
        for j in range(x.shape[0] - 1):
            for i in range(x.shape[1] - 1):
                cor = np.array(CORES[min(2, i * 3 // (x.shape[1] - 1))], float)
                l = luz[j:j + 2, i:i + 2].mean()
                sombra = np.array((74, 44, 120), float)                  # sombra roxa do entardecer, nunca preto
                cor = cor * min(l, 1) + sombra * (1 - min(l, 1)) * .45 if l < 1 else cor + (255 - cor) * (l - 1) * .9
                q = [(x[a, b] * k, y[a, b] * k) for a, b in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))]
                d.polygon(q, fill=tuple(int(c) for c in cor.clip(0, 255)) + (255,), outline=tuple(int(c) for c in cor.clip(0, 255)) + (255,))
        # Vara dourada com uma bola em cada ponta e os dois cabos que a prendem no arco.
        meio, r = LARGA / 2 - 1.5, PANO / 2 + 3
        for s in (-1, 1):
            d.line([((meio + s * PANO * .36) * k, TOPO * k), ((meio + s * PANO * .3) * k, 0)], fill=(150, 92, 40, 255), width=round(1.1 * k))
        for h, cor in ((1.9, (156, 88, 14)), (1.2, (245, 178, 44)), (.45, (255, 238, 168))):
            d.rounded_rectangle([(meio - r) * k, (TOPO - h) * k, (meio + r) * k, (TOPO + h * .8) * k], h * k, fill=cor + (255,))
        for s in (-1, 1):
            for h, cor, m in ((2.7, (156, 88, 14), 0), (2.1, (250, 186, 48), 0), (.8, (255, 242, 184), .7)):
                d.ellipse([(meio + s * r - h - m) * k, (TOPO - h - m) * k, (meio + s * r + h - m) * k, (TOPO + h - m) * k], fill=cor + (255,))
        folha.paste(im.resize((LARGA * escala, ALTA * escala), Image.LANCZOS), (LARGA * escala * n, 0))
    return folha
