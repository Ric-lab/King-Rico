"""Do quadro em alta para o jogo: a pintura nítida e a leve, o que passa na frente dos fogos e dos cavalos, a folha dos cavalos, as flâmulas e as medidas.

python jogo.py pasta densidade pasta-dos-cavalos saída
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from quadro import CAIXA, CENA, W, H, abre, junta
from revela import revela

CASTELO = (486, 0, 824, 300)                                              # onde os fogos podem passar por trás das torres e da cortina
MIOLO = (160, 300, 226, 380)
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


def recorta(fim, alfa, caixa, q):
    x0, y0, x1, y1 = (round(v * q) for v in caixa)
    return Image.fromarray(np.dstack([olho(fim[y0:y1, x0:x1]), olho(alfa[y0:y1, x0:x1])]))


def encaixa(pequeno, caixa, tamanho, q):
    """Máscara fotografada só na caixa, posta no quadro inteiro."""
    cheio = np.zeros(tamanho, 'f4')
    x0, y0 = round(caixa[0] * q), round(caixa[1] * q)
    h, w = pequeno.shape
    cheio[y0:y0 + h, x0:x0 + w] = pequeno
    return cheio


def flamula(quadros=12, w=40, h=30, f=2.2, fino=4):
    """A flâmula das torres ao vento: cetim rosa com barra e estrela de ouro. A onda sai do mastro, à direita, e o último quadro emenda no primeiro."""
    z = round(f * fino)
    n, m = 90, 24
    u, v = np.linspace(0, 1, n), np.linspace(-1, 1, m)
    L, A = round(w * f), round(h * f)
    folha = np.zeros((A, L * quadros, 4), 'f4')
    yy, xx = np.mgrid[0:h * z, 0:w * z].astype('f4')
    for k in range(quadros):
        fase = lambda t: 6.4 * t - tau * k / quadros
        t = (w - 1.4 - (xx + .5) / z) / 36                                  # 0 no mastro, 1 na ponta
        meio = 10.5 + 5.5 * t + 3.6 * t * np.sin(fase(t))
        meia = 9.2 * (1 - .94 * t)
        d = ((yy + .5) / z - meio) / np.maximum(meia, .05)
        dentro = np.clip((1 - np.abs(d)) * meia * z + .5, 0, 1) * np.clip((t * 36) * z + .5, 0, 1) * (t < 1)
        luz = np.cos(fase(t) + .5)                                          # frente da onda clara, costas escuras
        lado = (.5 + .5 * luz)[..., None]
        base = np.array([.70, .03, .36]) * (1 - lado) + np.array([1., .25, .58]) * lado + np.array([0, .42, .28]) * (np.clip(luz, 0, 1) ** 6)[..., None]
        ouro = np.array([.86, .50, .10]) * (1 - lado) + np.array([1., .82, .36]) * lado
        barra = np.clip((np.abs(d) - .74) * meia * z * .8, 0, 1)
        r, a = np.hypot((t * 36 - 9.5), d * meia), np.arctan2(d * meia, t * 36 - 9.5)
        q = np.abs(((a * 5 / tau + .25) % 1) - .5) * 2
        estrela = np.clip((4.1 * (.46 + .54 * q ** 1.6) - r) * z + .5, 0, 1)
        o = np.maximum(barra, estrela)[..., None]
        cor = base * (1 - o) + ouro * o
        rgba = np.dstack([cor * dentro[..., None], dentro])
        folha[:, k * L:(k + 1) * L] = cv2.resize(rgba, (L, A), interpolation=cv2.INTER_AREA)
    alfa = folha[..., 3:]
    return Image.fromarray(olho(np.dstack([np.where(alfa > 1e-3, folha[..., :3] / np.maximum(alfa, 1e-3), 0), alfa])))


def cavalos(pasta):
    """48 rumos em duas filas de 24, com a cor revelada como a da cena."""
    fotos = [np.load(f'{pasta}/cavalo-{k:02d}.npy').astype('f4') for k in range(48)]
    h, w = fotos[0].shape[:2]
    folha = np.zeros((h * 2, w * 24, 4), 'uint8')
    for k, a in enumerate(fotos):
        alfa = a[..., 3:].clip(0, 1)
        cor = revela(np.where(alfa > 1e-3, a[..., :3] / np.maximum(alfa, 1e-3), 0))
        folha[h * (k // 24):h * (k // 24 + 1), w * (k % 24):w * (k % 24 + 1)] = np.dstack([olho(cor), olho(alfa)])
    return Image.fromarray(folha)


def volta():
    """Onde o cavalo aparece em cada passo da volta, no quadro: a mesma conta da câmera (oficina.projeta)."""
    import carrossel
    import cavalo
    from oficina import projeta
    p = [projeta(*carrossel.CASA(cavalo.RAIO * np.sin(tau * k / 24), -cavalo.RAIO * np.cos(tau * k / 24), cavalo.PE + 13 * cavalo.TAMANHO)) for k in range(24)]
    return [[round(float(v), 2) for v in q] for q in p], list(cavalo.QUADRO)


def main(pasta, q, manada, saida):
    pasta, saida = Path(pasta), Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    fim = junta(str(pasta), q)
    alto, largo = fim.shape[:2]
    Image.fromarray(olho(fim)).save(pasta / 'quadro.png')
    grava(saida / 'roda-circus-nitida.webp', Image.fromarray(olho(fim)), 1_200_000, (90, 86, 82, 78))
    leve = cv2.resize(fim, (W, H), interpolation=cv2.INTER_AREA)
    leve = np.clip(leve + (leve - cv2.GaussianBlur(leve, (0, 0), 1.)) * .35, 0, 1)
    grava(saida / 'roda-circus.webp', Image.fromarray(olho(leve)), 250_000, (88, 84, 80, 76, 72, 68))
    moldura = np.zeros((alto, largo), 'f4')
    m = abre(pasta, 'moldura')[..., 3]
    moldura[:len(m)] = m
    cena = np.zeros((alto, largo), 'f4')
    a = abre(pasta, 'cena')[..., 3]
    cena[:len(a)] = a
    cobre = 1 - (1 - cena.clip(0, 1)) * (1 - moldura.clip(0, 1))
    grava(saida / 'roda-cover-circus.webp', recorta(fim, cobre, CASTELO, q), 100_000, (88, 84, 80, 74), alpha_quality=90)
    frente, miolo = (encaixa(abre(pasta, f'mascara-{n}')[..., 3].clip(0, 1), CAIXA, (alto, largo), q) for n in ('frente', 'miolo'))
    a, b = recorta(fim, frente, CAIXA, q), recorta(fim, miolo, MIOLO, q)
    junto = Image.new('RGBA', (a.width + b.width, max(a.height, b.height)))
    junto.paste(a, (0, 0))
    junto.paste(b, (a.width, 0))
    grava(saida / 'roda-carousel.webp', junto, 100_000, (92, 88, 84), alpha_quality=95)
    grava(saida / 'roda-horse.webp', cavalos(manada), 98_000, (80, 74, 68, 62, 56, 50, 44), alpha_quality=70)
    grava(saida / 'roda-pennant.webp', flamula(), 100_000, (90,), alpha_quality=92)
    medidas = json.loads((pasta / 'medidas.json').read_text())
    livre = lambda p: moldura[min(alto - 1, round(p[1] * q)), min(largo - 1, max(0, round(p[0] * q)))] < .05       # lâmpada atrás da coluna ou da cortina não acende por cima dela
    passos, cavalo = volta()
    fora = dict(cobre=list(CASTELO), caixa=list(CAIXA), miolo=list(MIOLO), folha=[junto.width / q, junto.height / q], cavalo=cavalo, volta=passos,
                lampadas=[p for p in medidas['lampadas'] if livre(p)], roda=[p for p in medidas['roda'] if livre(p)], mastros=medidas['mastros'])
    (saida / 'parque.mjs').write_text('// Gerado por arte/parque/jogo.py: o que se mexe no Parque Real, em pontos do quadro (863 × 1823).\nexport const PARQUE=' + json.dumps(fora) + ';\n')
    print('lâmpadas', len(fora['lampadas']), 'no castelo e', len(fora['roda']), 'no carrossel; mastros', fora['mastros'])


if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4])
