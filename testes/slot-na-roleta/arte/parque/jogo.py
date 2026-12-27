"""Da pintura em dobro para o jogo: a cena numa imagem só, o que passa na frente dos fogos e dos cavalos, a folha dos cavalos, os fogos e as medidas.

python jogo.py pasta densidade pasta-dos-cavalos saída
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from quadro import CAIXA, W, H, abre, junta
from revela import revela

TELA = (1080, 2281)                                                       # a largura de tela mais comum em celular: lá ela sai ponto por ponto, e abre em 10 MB de memória
CASTELO = (430, 0, 800, 210)                                              # até onde os fogos chegam por trás das torres e da cortina
MIOLO = (164, 352, 222, 451)
tau = 2 * np.pi


def olho(cor):
    return (cor * 255 + .5).clip(0, 255).astype('uint8')


def grava(caminho, imagem, limite, qualidades, **mais):
    """Salva na melhor qualidade que cabe no limite de peso."""
    for q in qualidades:
        imagem.save(caminho, quality=q, method=6, **mais)
        if caminho.stat().st_size < limite:
            break
    print(caminho.name, imagem.size, caminho.stat().st_size, 'qualidade', q, flush=True)


def justa(caixa):
    """A caixa em pontos inteiros da pintura, para o recorte cair em cima dela sem borrar."""
    kx, ky = TELA[0] / W, TELA[1] / H
    x0, y0, x1, y1 = caixa
    return tuple(int(v) for v in (np.floor(x0 * kx), np.floor(y0 * ky), np.ceil(x1 * kx), np.ceil(y1 * ky)))


def no_quadro(px):
    """Pontos da pintura para pontos do quadro, que é como o jogo mede."""
    return [round(v * W / TELA[0] if k % 2 == 0 else v * H / TELA[1], 3) for k, v in enumerate(px)]


def recorta(fim, alfa, px):
    x0, y0, x1, y1 = px
    return Image.fromarray(np.dstack([olho(fim[y0:y1, x0:x1]), olho(alfa[y0:y1, x0:x1])]))


def cheia(foto, tamanho, x0=0, y0=0):
    """A transparência de uma foto, posta no quadro inteiro e reduzida para a pintura do jogo."""
    a = np.zeros(tamanho, 'f4')
    h, w = min(foto.shape[0], tamanho[0] - y0), min(foto.shape[1], tamanho[1] - x0)
    a[y0:y0 + h, x0:x0 + w] = foto[:h, :w, 3].clip(0, 1)
    return cv2.resize(a, TELA, interpolation=cv2.INTER_AREA)


def fogos(n=200, f=4):
    """Dois estouros, ouro e rosa: fios de comprimentos soltos, que nascem apagados perto do meio, caem um nada e acabam em brasa, com um clarão macio atrás. Luz de pintura, sem contorno."""
    cores = (('#fffaf0', '#ffd691', '#f08f4e'), ('#fff4f8', '#f7b3cc', '#b77ae0'))
    tom = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], 'f4') / 255
    folha = np.zeros((n, n * 2, 4), 'f4')
    v, u = np.mgrid[0:n, 0:n].astype('f4') / (n - 1) * 2 - 1
    for k, tons in enumerate(cores):
        s, N = np.random.default_rng(40 + k), n * f
        luz, brasa = np.zeros((N, N), 'f4'), np.zeros((N, N), 'f4')
        for raios, alcance, forte in ((34, .88, 1.), (26, .66, .85), (16, .42, .7)):
            for i in range(raios):
                a = tau * (i + s.uniform(-.42, .42)) / raios
                l = alcance * s.uniform(.72, 1.) * N / 2
                p = [(N / 2 + np.cos(a) * l * t, N * .47 + np.sin(a) * l * t + .085 * N * t ** 2.2 * alcance) for t in np.linspace(.12, 1, 30)]
                for j, (g, h) in enumerate(zip(p, p[1:])):
                    cv2.line(luz, tuple(int(c * 8) for c in g), tuple(int(c * 8) for c in h), float(forte * (.04 + .8 * (j / 28) ** 1.5)), max(1, round(f * (.35 + .95 * j / 28))), cv2.LINE_AA, 3)
                cv2.circle(brasa, tuple(int(c * 8) for c in p[-1]), int(s.uniform(.8, 1.5) * f * 8), float(forte), -1, cv2.LINE_AA, 3)
        menor = lambda m: cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA)
        junto = np.maximum(luz, brasa)
        perto, longe = (menor(cv2.GaussianBlur(junto, (0, 0), r * f)) for r in (1.8, 9.))
        luz, brasa = menor(luz), menor(brasa)
        clarao = .30 * np.exp(-((u ** 2 + v ** 2) / .30))                        # o meio aceso, para o estouro não virar um anel
        alfa = 1 - (1 - np.maximum(luz * .85, brasa)) * (1 - np.clip(perto * .8, 0, .7)) * (1 - np.clip(longe * 1.1, 0, .3)) * (1 - clarao)
        alfa *= np.clip((1 - np.maximum(np.abs(u), np.abs(v))) * 9, 0, 1)      # o brilho acaba antes da beira da imagem
        t = np.clip(brasa * 1.1 + luz * .6 + perto * .25 + clarao * .5, 0, 1)[..., None]
        claro, meio, fundo = (tom(c) for c in tons)
        folha[:, k * n:(k + 1) * n] = np.dstack([fundo * (1 - t) ** 2 + meio * 2 * t * (1 - t) + claro * t ** 2, alfa])
    return Image.fromarray(olho(folha))


def cavalos(pasta, tom=(1, 1, 1)):
    """48 rumos em quatro filas de 12, para a folha caber na placa de vídeo de celular antigo, com a cor revelada como a da cena e reduzidos junto com ela. O tom acerta a cor com a de outra pintura."""
    fotos = [np.load(f'{pasta}/cavalo-{k:02d}.npy').astype('f4') for k in range(48)]
    w, h = 93, 130
    folha = np.zeros((h * 4, w * 12, 4), 'uint8')
    for k, a in enumerate(fotos):
        alfa = a[..., 3:].clip(0, 1)
        cor = (revela(np.where(alfa > 1e-3, a[..., :3] / np.maximum(alfa, 1e-3), 0)) * np.array(tom, 'f4')).clip(0, 1) * alfa
        p = cv2.resize(np.dstack([cor, alfa]).astype('f4'), (w, h), interpolation=cv2.INTER_AREA)
        i, j = divmod(k, 12)
        folha[h * i:h * (i + 1), w * j:w * (j + 1)] = olho(np.dstack([p[..., :3] / np.maximum(p[..., 3:], 1e-3), p[..., 3:]]))
    return Image.fromarray(folha)


def volta():
    """O meio de cada foto do cavalo na volta, no quadro: a mesma conta da câmera (oficina.projeta). Na volta ele anda ao contrário da ordem das fotos."""
    import carrossel
    import cavalo
    from oficina import projeta
    p = [projeta(*carrossel.CASA(cavalo.RAIO * np.sin(tau * k / 48), -cavalo.RAIO * np.cos(tau * k / 48), cavalo.PE + cavalo.MEIO)) for k in range(48)]
    return [[round(float(v), 2) for v in q] for q in p]


def main(pasta, q, manada, saida):
    pasta, saida = Path(pasta), Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    grande = junta(str(pasta), q, pasta / 'quadro.png')
    alto = grande.shape[:2]
    fim = cv2.resize(grande.astype('f4'), TELA, interpolation=cv2.INTER_AREA)
    fim = np.clip(fim + (fim - cv2.GaussianBlur(fim, (0, 0), .9)) * .3, 0, 1)      # devolve o fio que a redução tira
    Image.fromarray(olho(fim)).save(pasta / 'jogo.png')
    grava(saida / 'roda-circus.webp', Image.fromarray(olho(fim)), 130_000, (88, 86, 84, 82, 80, 76))
    moldura, cena = cheia(abre(pasta, 'moldura'), alto), cheia(abre(pasta, 'cena'), alto)
    castelo, caixa, miolo = justa(CASTELO), justa(CAIXA), justa(MIOLO)
    grava(saida / 'roda-cover-circus.webp', recorta(fim, 1 - (1 - cena) * (1 - moldura), castelo), 40_000, (86, 84, 80, 76), alpha_quality=90)
    canto = round(CAIXA[0] * q), round(CAIXA[1] * q)
    barra, tambor = (cheia(abre(pasta, f'mascara-{n}'), alto, *canto) for n in ('saia', 'miolo'))
    pe = caixa[1] + int(np.nonzero(barra[caixa[1]:caixa[3], caixa[0]:caixa[2]].max(1) > .02)[0].max()) + 1      # onde a barra da lona acaba
    frente = (caixa[0], caixa[1], caixa[2], pe)
    a, b = recorta(fim, barra, frente), recorta(fim, tambor, miolo)
    junto = Image.new('RGBA', (a.width + b.width, max(a.height, b.height)))
    junto.paste(a, (0, 0))
    junto.paste(b, (a.width, 0))
    grava(saida / 'roda-carousel.webp', junto, 30_000, (92, 88, 84), alpha_quality=95)
    grava(saida / 'roda-horse.webp', cavalos(manada), 70_000, (72, 66, 60, 54), alpha_quality=50)
    grava(saida / 'roda-sparks.webp', fogos(), 30_000, (84, 80, 76), alpha_quality=80)
    medidas = json.loads((pasta / 'medidas.json').read_text())
    livre = lambda p: moldura[min(TELA[1] - 1, round(p[1] * TELA[1] / H)), min(TELA[0] - 1, max(0, round(p[0] * TELA[0] / W)))] < .05       # luz atrás da coluna ou da cortina não acende por cima dela
    fora = dict(cobre=no_quadro(castelo), caixa=no_quadro(caixa), barra=no_quadro(frente), miolo=no_quadro(miolo), volta=volta(),
                roda=[p for p in medidas['roda'] if livre(p)], janelas=[p for p in medidas['janelas'] if livre(p)])
    (saida / 'parque.mjs').write_text('// Gerado por arte/parque/jogo.py: o que se mexe no Parque Real, em pontos do quadro (863 × 1823).\nexport const PARQUE=' + json.dumps(fora) + ';\n')
    print(len(fora['roda']), 'lâmpadas no carrossel e', len(fora['janelas']), 'janelas no castelo')


if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4])
