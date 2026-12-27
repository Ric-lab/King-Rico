"""O Parque Real em alta: fotografa cada parte da cena, guarda em luz linear e junta tudo num quadro só, com o clarão das lâmpadas.

python quadro.py pasta densidade amostras cena|moldura|piso|nuvens|mascaras|junta ...
Densidade 2,1064 dá o quadro de 1818 x 3840 (4K em pé).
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
CAIXA = (82, 294, 304, 380)                                               # onde os cavalos andam: da saia da lona à beira do estrado
NUVENS = ((1, 110, 226, 210, .5, 0), (0, 400, 214, 170, .5, 1), (3, 600, 190, 260, .34, 0), (2, 350, 356, 200, .6, 0), (0, 470, 392, 240, .55, 1), (2, 806, 352, 200, .6, 1), (0, 52, 366, 210, .55, 0))      # forma, x e y do pé, largura, força e espelhada


def fatias(recorte, n):
    x0, y0, x1, y1 = recorte
    xs = np.linspace(x0, x1, n + 1)
    return [(a, y0, b, y1) for a, b in zip(xs[:-1], xs[1:])]


def fotografa(pasta, q, amostras, parte):
    import bpy
    from oficina import foto, limpa
    if parte == 'nuvens':
        import nuvens
        for k in range(len(nuvens.FORMAS)):
            nuvens.faz(k, pasta, round(300 * q), max(16, amostras // 2))
        return
    limpa()
    if parte == 'mascaras':                                                # o que passa na frente dos cavalos: a metade da frente da lona com o estrado, e o miolo
        import carrossel
        from oficina import LONGE, tinta
        for nome, partes, ate in (('frente', ('sanefa', 'estrado'), LONGE + carrossel.FUNDO), ('miolo', ('miolo',), 1e5)):
            limpa()
            c = carrossel.Carrossel()
            for p in partes:
                getattr(c, p)()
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
    h = min(len(foto), len(img) - y)
    img[y:y + h] = foto[:h, :, :3] + img[y:y + h] * (1 - foto[:h, :, 3:])
    return img


def clarao(img, q):
    """Só as lâmpadas e os vidros acesos vazam um pouco para o ar em volta: halo curto, para nada perder o fio."""
    pequeno = cv2.resize(img, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    sobra = np.clip(pequeno - 1.5, 0, 3)
    halo = sum(cv2.GaussianBlur(sobra, (0, 0), s * q / 2) * p for s, p in ((1.6, .07), (4.5, .09), (13., .05)))
    return img + cv2.resize(halo, img.shape[1::-1], interpolation=cv2.INTER_LINEAR)


def ceu(pasta, q):
    import ceu as c
    img = c.pinta(q, FUNDO)
    for forma, x, y, larga, forca, vira in NUVENS:
        a = abre(pasta, f'nuvem{forma}')
        if vira:
            a = a[:, ::-1]
        k = larga * q / a.shape[1]
        a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC).clip(0, None)
        h, w = a.shape[:2]
        X, Y = round((x - larga / 2) * q), round(y * q) - round(h * .68)
        a0, a1, b0, b1 = max(0, Y), min(len(img), Y + h), max(0, X), min(img.shape[1], X + w)
        r = a[a0 - Y:a1 - Y, b0 - X:b1 - X]
        baixo = np.clip((np.arange(a0, a1) - Y) / h, 0, 1)[:, None, None]
        m = forca * (1 - .45 * baixo ** 2)
        img[a0:a1, b0:b1] = img[a0:a1, b0:b1] * (1 - r[..., 3:] * m) + r[..., :3] * m
    return img


def junta(pasta, q, saida=None):
    from ceu import lin, macio
    from revela import revela
    w, h = round(W * q), round(H * q)
    img = np.zeros((h, w, 3), 'f4')
    alto = ceu(pasta, q)
    img[:len(alto)] = alto
    img = cobre(img, abre(pasta, 'cena'))
    chao, y0 = abre(pasta, 'piso'), round(PISO[1] * q)
    y = ((np.arange(len(chao)) + .5) / q + PISO[1])[:, None, None]
    longe = .8 * (1 - macio(FUNDO + 40, 1250, y)) * (y > FUNDO + 1)                               # lá no fundo o piso acalma num tom só
    chao = np.concatenate([chao[..., :3] * (1 - longe) + lin('#8a2a78') * longe * chao[..., 3:], chao[..., 3:]], -1)
    img = cobre(img, chao[:h - y0], y0)
    m = abre(pasta, 'moldura')
    pe = np.zeros((h, w), 'f4')                                             # sombra de contato no pé dos pedestais
    k = round(PE * q)
    pe[k - 2:] = m[k - round(3 * q), :, 3] * np.exp(-(np.arange(h - k + 2)[:, None] / (13 * q)) ** 1.4)
    img *= 1 - .7 * cv2.GaussianBlur(pe, (0, 0), 2.6 * q)[..., None]
    m[k:] = 0
    img = cobre(img, m)
    img = clarao(img, q)
    fim = revela(img)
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
