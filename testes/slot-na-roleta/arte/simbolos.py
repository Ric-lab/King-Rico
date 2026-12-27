"""TESTE · as peças que caem na slot, prontas para a folha.
A capa parte da pintura aprovada em assets/symbols-v7.png e cresce só no tecido, entre o broche e a barra dourada, para encher o mesmo quadrado do baú (dono, 25/12).
A coroa é igual à do escudo, três pontas e de frente (dono, 26/12), desenhada em coroa/coroa.mjs.
A coroa de dentro do baú e a do medalhão do escudo ficam como estavam (dono, 26/12).
Depois, as dez peças que caem na slot passam pela mesma direção de arte (padrao.py).
uso: python -B testes/slot-na-roleta/arte/simbolos.py  ->  arte/symbols-v7.webp (folha da prévia com coroa, capa, moeda e diamante trocados) e arte/pecas/ (as outras seis)"""
import io
import re
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

AQUI = Path(__file__).resolve().parent
BASE = re.search(r"BASE='(\w+)'", (AQUI.parent / 'montar.mjs').read_text())[1]      # a mesma prévia fixa do teste
Q, K = 512, 3                                                    # quadro da folha e quantas vezes maior se trabalha


def da_previa(nome):
    return Image.open(io.BytesIO(subprocess.check_output(['git', 'show', f'{BASE}:assets/{nome}'], cwd=AQUI))).convert('RGBA')


def quadro(folha, n):
    a = np.asarray(folha.crop((n * Q, 0, n * Q + Q, Q)), float) / 255
    a = a.copy(); a[..., 3] = ((a[..., 3] - .1) / .9).clip(0, 1)  # some com a poeira quase transparente em volta
    a[..., :3] *= a[..., 3:]                                      # cor já multiplicada: a borda não pega franja escura
    return a


def curva(nos):
    """de altura velha para altura nova, sem quina: nos = [(y velho, inclinação)...]"""
    y = np.arange(-200, Q + 200, .25)
    s = gaussian_filter(np.interp(y, *zip(*nos)), 16)
    return y, np.concatenate([[0], np.cumsum((s[1:] + s[:-1]) / 2 * .25)])


def torce(a, fonte):
    """fonte(x, y novo) -> (x, y velho), em pontos do quadro; amostra K vezes mais fino e reduz"""
    n = Q * K; yy, xx = np.mgrid[0:n, 0:n]; x, y = (xx + .5) / K, (yy + .5) / K
    fx, fy = fonte(x, y)
    return np.stack([map_coordinates(a[..., c], [fy - .5, fx - .5], order=3, mode='constant').clip(0, 1) for c in range(4)], -1)


def fecha(a):
    n = a.reshape(Q, K, Q, K, 4).mean((1, 3)); al = n[..., 3:]
    n[..., :3] = np.where(al > 1e-4, n[..., :3] / np.maximum(al, 1e-4), 0)
    n[al[..., 0] < .012] = 0
    return Image.fromarray((n.clip(0, 1) * 255 + .5).astype('uint8'))


# ---- Capa ------------------------------------------------------------------------------------------------------------------
def capa(a, tecido=1.66, barra=1.0):
    vy, ny = curva([(-200, 1), (199, 1), (232, tecido), (300, tecido), (342, barra), (900, barra)])
    novo = lambda y: np.interp(y, vy, ny); topo, base = novo(47.5), novo(446.5); pe = (Q - (base - topo)) / 2 - topo
    return fecha(torce(a, lambda x, y: (x, np.interp(y - pe, ny, vy))))


# ---- Moeda -----------------------------------------------------------------------------------------------------------------
def moedas(q, disco=.56):
    """três moedas de frente, uma atrás e duas na frente (dono, 26/12: "a moeda não funciona bem porque, por ser redonda, encobre os efeitos azuis, verdes e rosa").
    Um disco só tapava o medalhão inteiro; entre as três sobram vãos por onde a cor aparece. A arte é a da moeda aprovada, reduzida, e o conjunto ocupa o mesmo lugar e o mesmo lado maior."""
    a = np.asarray(q, float) / 255; y, x = np.where(a[..., 3] > .5); lado = max(np.ptp(x), np.ptp(y)) + 1; cx, cy = (x.min() + x.max() + 1) / 2, (y.min() + y.max() + 1) / 2
    a = a.copy(); a[..., :3] *= a[..., 3:]; r = lado; lado *= 1.018; d = lado * disco; s = lado - d; alto = s * .866 + d; topo = cy - alto / 2 + d / 2; r /= d
    n = Q * K; yy, xx = np.mgrid[0:n, 0:n]; X, Y = (xx + .5) / K, (yy + .5) / K; tudo = np.zeros((n, n, 4))
    suave = np.stack([gaussian_filter(a[..., c], .42 * r) for c in range(4)], -1)      # reduzir sem serrilhar
    for px, py in ((cx, topo), (cx + s / 2, topo + s * .866), (cx - s / 2, topo + s * .866)):
        m = np.stack([map_coordinates(suave[..., c], [(Y - py) * r + cy - .5, (X - px) * r + cx - .5], order=3, mode='constant').clip(0, 1) for c in range(4)], -1)
        # contorno e sombra curta: separam uma moeda da outra, no mesmo marrom do contorno das peças
        disc = np.hypot(X - px, Y - py); borda = np.clip(d / 2 + lado * .010 - disc + .5, 0, 1); sombra = np.clip((d / 2 + lado * .045 - np.hypot(X - px, Y - py - lado * .012)) / (lado * .05), 0, 1) * .55
        k = np.maximum(borda, sombra)[..., None] * tudo[..., 3:]; tudo[..., :3] = tudo[..., :3] * (1 - k) + np.array([.24, .09, .02]) * k
        tudo = m + tudo * (1 - m[..., 3:])
    return fecha(tudo)


# ---- Coroa -----------------------------------------------------------------------------------------------------------------
def coroa(largura, *abraco):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['node', AQUI / 'coroa' / 'coroa.mjs', f'{d}/c.png', str(largura), *map(str, abraco)], check=True); return Image.open(f'{d}/c.png').convert('RGBA')


def enquadra(q, lado=474):
    """o quadro das peças da slot: 512 x 512, com o lado maior da parte pintada em 474"""
    x0, y0, x1, y1 = q.getchannel('A').point(lambda v: 255 * (v > 128)).getbbox(); k = lado / max(y1 - y0, x1 - x0); m = 8
    q = q.crop((x0 - m, y0 - m, x1 + m, y1 + m)).convert('RGBa'); q = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS).convert('RGBA')
    peca = Image.new('RGBA', (Q, Q)); peca.paste(q, ((Q - q.width) // 2, (Q - q.height) // 2)); return peca


# ---- As dez peças, com a receita de padrao.py ------------------------------------------------------------------------------
PECAS = {'coroa': (7, dict(ouro=True, media=70)), 'capa': (0, dict(ouro=True, vermelho=True)), 'moeda': (6, dict(ouro=True)), 'diamante': (8, {}),
         'bau': ('symbols/treasure-chest-red-v4.webp', dict(ouro=True, vermelho=True)), 'escudo': ('symbols/shield-defense-blue-cross-v1.png', dict(ouro=True)),
         'joia': ('symbols/gem-swap-emerald-v1.png', dict(ouro=True, aro=True)), 'tony': ('tony/head.webp', dict(vilao=True)),
         'tucker': ('tucker/head.webp', dict(vilao=True)), 'ray': ('ray/head-v1.webp', dict(vilao=True, frio=True))}


def faz(nome):
    from padrao import padrao
    onde, ajuste = PECAS[nome]
    if nome == 'coroa': q = enquadra(coroa(1536))
    elif nome == 'capa': q = capa(quadro(da_previa('symbols-v7.png'), onde))      # pintura sem perda
    elif isinstance(onde, int): q = da_previa('symbols-v7.webp').crop((onde * Q, 0, onde * Q + Q, Q)); q = moedas(q) if nome == 'moeda' else q
    else:
        lado = 640 if ajuste.get('vilao') else Q; q = da_previa(onde)
        if q.width != lado: q = q.convert('RGBa').resize((lado, lado), Image.LANCZOS).convert('RGBA')
    return nome, padrao(q, **ajuste)


if __name__ == '__main__':
    from multiprocessing import Pool
    folha = da_previa('symbols-v7.webp'); pasta = AQUI / 'pecas'; pasta.mkdir(exist_ok=True)      # os outros quadros da folha ficam como estão
    with Pool(4) as p:
        for nome, q in p.imap(faz, PECAS):
            onde = PECAS[nome][0]
            if isinstance(onde, int): folha.paste(q, (onde * Q, 0))
            else: q.save(pasta / f'roda-{nome}.webp', quality=94, method=6)
    folha.save(AQUI / 'symbols-v7.webp', quality=95, method=6)
