"""O Parque Real numa pintura só: fotografa cada parte da cena, guarda em luz linear e junta tudo, com a bruma no horizonte e o clarão do que está aceso.

python quadro.py pasta densidade amostras cena|moldura|piso|mascaras|junta ...
A densidade 2,5029 é o dobro da pintura do jogo (1080 x 2281): cada ponto dela nasce de quatro.
"""
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

W, H = 863, 1823
FUNDO, PE = 900, 1322                                                     # onde o piso do jogo começa e o pé dos pedestais
CENA, MOLDURA, PISO = (0, 0, W, FUNDO + 4), (0, 0, W, PE + 8), (0, FUNDO - 12, W, H)
CAIXA = (76, 352, 310, 451)                                               # onde os cavalos andam: da barra da lona ao piso do carrossel


def fotografa(pasta, q, amostras, parte):
    from oficina import foto, limpa
    limpa()
    if parte == 'mascaras':                                                # o que passa na frente dos cavalos: a metade da frente da barra da lona e o tambor do meio
        import carrossel
        from oficina import LONGE, tinta
        for nome, ate in (('saia', LONGE + carrossel.FUNDO), ('miolo', 1e5)):
            limpa()
            c = carrossel.Carrossel()
            getattr(c, nome)()
            liso = tinta('liso', '#ffffff', quina=0)
            for k, malha in c.m.items():
                ob = malha.poe(k, liso)
                ob.location, ob.scale = carrossel.CASA(0, 0, 0), (carrossel.S,) * 3
            foto(f'{pasta}/mascara-{nome}', CAIXA, q, 16, ate=ate)
        return
    if parte == 'cena':
        import cena
        import luz
        Path(f'{pasta}/medidas.json').write_text(json.dumps(cena.ergue()))
        luz.fim_de_tarde()
        foto(f'{pasta}/cena', CENA, q, amostras)
    elif parte == 'moldura':
        import moldura
        moldura.ergue()
        moldura.luz()
        foto(f'{pasta}/moldura', MOLDURA, q, amostras, reta=True)
    elif parte == 'piso':
        import piso
        piso.ergue(f'{pasta}/moldura.npy', q)
        piso.fotografa(f'{pasta}/piso', q, amostras, PISO)


def abre(pasta, nome):
    return np.load(f'{pasta}/{nome}.npy').astype('f4')


def cobre(img, foto, y=0):
    """Foto já multiplicada pela transparência, por cima do quadro a partir da linha y."""
    h, w = min(len(foto), len(img) - y), min(foto.shape[1], img.shape[1])
    img[y:y + h, :w] = foto[:h, :w, :3] + img[y:y + h, :w] * (1 - foto[:h, :w, 3:])


def clarao(img, q):
    """O que está aceso derrama um pouco de luz no ar em volta."""
    pequeno = cv2.resize(img, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    sobra = np.clip(pequeno - .95, 0, 2.5)
    halo = sum(cv2.GaussianBlur(sobra, (0, 0), s * q / 2) * p for s, p in ((2., .10), (7., .16), (24., .16), (60., .10)))
    return img + cv2.resize(halo, img.shape[1::-1], interpolation=cv2.INTER_LINEAR)


def junta(pasta, q, saida=None):
    import paleta
    from ceu import lin, macio, pinta
    from revela import revela
    w, h = round(W * q), round(H * q)
    img = np.zeros((h, w, 3), 'f4')
    cobre(img, np.dstack([pinta(q, FUNDO + 4), np.ones((round((FUNDO + 4) * q), w), 'f4')]))
    cobre(img, abre(pasta, 'cena'))
    y, x = ((np.arange(h, dtype='f4') + .5) / q)[:, None], ((np.arange(w, dtype='f4') + .5) / q)[None]
    veu = (paleta.BRUMA_FORCA * np.exp(-((y - 452) / 46) ** 2) * (.55 + .45 * np.exp(-((x - 431) / 300) ** 2)))[..., None]      # a bruma quente no pé das peças
    img = img * (1 - veu) + lin(paleta.BRUMA) * veu
    chao, y0 = abre(pasta, 'piso'), round(PISO[1] * q)
    yp = ((np.arange(len(chao)) + .5) / q + PISO[1])[:, None, None]
    longe = .85 * (1 - macio(FUNDO + 30, 1230, yp)) * (yp > FUNDO + 1.5)                           # lá no fundo o piso acalma num tom só
    cobre(img, np.concatenate([chao[..., :3] * (1 - longe) + lin(paleta.PISO_LONGE) * longe * chao[..., 3:], chao[..., 3:]], -1), y0)
    m = abre(pasta, 'moldura')
    k = round(PE * q)
    pe = np.zeros((h, w), 'f4')                                             # sombra de contato no pé dos pedestais
    pe[k - 2:] = m[k - round(3 * q), :w, 3] * np.exp(-(np.arange(h - k + 2)[:, None] / (13 * q)) ** 1.4)
    img *= 1 - .6 * cv2.GaussianBlur(pe, (0, 0), 2.6 * q)[..., None]
    m[k:] = 0
    cobre(img, m)
    fim = revela(clarao(img, q))
    if saida:
        from PIL import Image
        Image.fromarray((fim * 255 + .5).astype('uint8')).save(saida)
    return fim


if __name__ == '__main__':
    pasta, q, amostras = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    Path(pasta).mkdir(parents=True, exist_ok=True)
    for parte in sys.argv[4:]:
        t = time.time()
        junta(pasta, q, f'{pasta}/quadro.png') if parte == 'junta' else fotografa(pasta, q, amostras, parte)
        print(parte, round(time.time() - t, 1), 's', flush=True)
