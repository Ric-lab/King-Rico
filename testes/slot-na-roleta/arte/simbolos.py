"""TESTE · as peças que caem na slot, prontas para a folha.
A coroa é igual à do escudo, três pontas e de frente (dono, 26/12), desenhada em coroa/coroa.mjs.
Capa, baú, moedas, escudo e esmeralda são desenhados no mesmo traço da coroa e do passaporte (dono, 27/12), em traco/pecas.mjs. Diamante e vilões continuam pintura.
No baú a coroa segue tombada e meio enterrada nas moedas, e no escudo segue sem joia, com a sombra leve embaixo (dono, 26/12).
Depois, as dez peças que caem na slot passam pela mesma direção de arte (padrao.py).
uso: python -B testes/slot-na-roleta/arte/simbolos.py  ->  arte/symbols-v7.webp (folha da prévia com coroa, capa, moeda e diamante trocados) e arte/pecas/ (as outras seis)"""
import io
import re
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

AQUI = Path(__file__).resolve().parent
BASE = re.search(r"BASE='(\w+)'", (AQUI.parent / 'montar.mjs').read_text())[1]      # a mesma prévia fixa do teste
Q = 512                                                          # quadro da folha


def da_previa(nome):
    return Image.open(io.BytesIO(subprocess.check_output(['git', 'show', f'{BASE}:assets/{nome}'], cwd=AQUI))).convert('RGBA')


# ---- Coroa -----------------------------------------------------------------------------------------------------------------
def coroa(largura, *abraco):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['node', AQUI / 'coroa' / 'coroa.mjs', f'{d}/c.png', str(largura), *map(str, abraco)], check=True); return Image.open(f'{d}/c.png').convert('RGBA')


def traco(nome):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['node', AQUI / 'traco' / 'pecas.mjs', d, '1536', nome], check=True); return Image.open(f'{d}/{nome}.png').convert('RGBA')


def enquadra(q, lado=474):
    """o quadro das peças da slot: 512 x 512, com o lado maior da parte pintada em 474"""
    x0, y0, x1, y1 = q.getchannel('A').point(lambda v: 255 * (v > 128)).getbbox(); k = lado / max(y1 - y0, x1 - x0); m = 8
    q = q.crop((x0 - m, y0 - m, x1 + m, y1 + m)).convert('RGBa'); q = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS).convert('RGBA')
    peca = Image.new('RGBA', (Q, Q)); peca.paste(q, ((Q - q.width) // 2, (Q - q.height) // 2)); return peca


# ---- As dez peças, com a receita de padrao.py ------------------------------------------------------------------------------
PECAS = {'coroa': (7, dict(ouro=True, media=70)), 'capa': (0, dict(ouro=True, vermelho=True)), 'moeda': (6, dict(ouro=True, media=66)), 'diamante': (8, {}),
         'bau': ('symbols/treasure-chest-red-v4.webp', dict(ouro=True, vermelho=True)), 'escudo': ('symbols/shield-defense-blue-cross-v1.png', dict(ouro=True)),
         'joia': ('symbols/gem-swap-emerald-v1.png', dict(ouro=True, aro=True)), 'tony': ('tony/head.webp', dict(vilao=True)),
         'tucker': ('tucker/head.webp', dict(vilao=True)), 'ray': ('ray/head-v1.webp', dict(vilao=True, frio=True))}
DESENHO = ('capa', 'moeda', 'bau', 'escudo', 'joia')             # saem de traco/pecas.mjs


def faz(nome):
    from padrao import padrao
    onde, ajuste = PECAS[nome]
    if nome == 'coroa': q = enquadra(coroa(1536))
    elif nome in DESENHO: q = enquadra(traco(nome))
    elif isinstance(onde, int): q = da_previa('symbols-v7.webp').crop((onde * Q, 0, onde * Q + Q, Q))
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
