"""Peças do Blender para os fundos do teste: as mesmas da prévia, com os ajustes do formato redondo.

ORIGEM=.../art-source/scenes SAIDA=/tmp/pecas python pecas.py fuji mountain frame skytree
A origem é a cópia da base que o montar.mjs cria em work/slot-na-roleta/jogo; nada nela é alterado.
"""
import os
import re
import sys
import time
import types
from pathlib import Path

origin, out = Path(os.environ['ORIGEM']), Path(os.environ['SAIDA'])
sys.path.insert(0, str(origin))
import kit

HI = float(os.environ.get('HI', 1.5))                                       # a paisagem cresce na composição: sai do Blender maior para não borrar
shoot, flat, only = kit.shoot, kit.flat, None


def big(path, size, *a, **k):
    if HI < 1 or size == (863, 1823) and 'frame' not in Path(path).name:      # HI menor que 1 é rascunho: tudo encolhe
        size = tuple(round(v * HI) for v in size)
    return shoot(path, size, *a, **k)


def part(path, build, materials, *a, **k):
    """Só alguns materiais da peça: separa o Monte Fuji do pagode, que aqui não entra."""
    def some(m):
        build(m)
        for name in m:
            if only and name not in only:
                m[name] = kit.Mesh()
    return flat(path, some, materials, *a, **k)


kit.shoot, kit.flat = big, part


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def abraco(text):
    """Muralha: vem dos cantos de baixo, sobe pelos dois lados e passa atrás do King, em volta da roda. Do lado de dentro só há parede: ela desce até sumir atrás da roda."""
    head, tail = text.split('PATH = [')[0], text.split('LOOKOUT = (19, 1, 66)\n')[1]
    tail = tail[tail.index('\n'):]
    um, dois = tail.index('    n, p = 220, np.array('), tail.index("    stone.make('pedra'")      # sai a colina inteira
    tail = tail[:um] + '    caminhos(stone, walk, red, gold)\n    for i, w, h in TOWERS:\n        cunhais(walk, (*PATH[i], w, h))\n' + tail[dois:]
    tail = once(tail, '    def slab(m, a, b, w0, w1, z0, z1):\n', '''    def slab(m, a, b, w0, w1, z0, z1):
        if LOOKOUT[0] < a.x < PATH[13][0] and a.y > PATH[13][1]:     # entre a torre dos monges e a do panda fica a ponte de novas/great_wall.py
            return
''')
    tail = once(tail, "    hill.make('colina', material('colina', '#62b548', .95))\n", '')
    tail = once(tail, "ambient('#a8dcff', '#ffe6bc', .62)", "ambient('#a8dcff', '#dcf2a0', .62)")      # o reflexo que a colina dava na sombra: o tijolo fica no tom de antes
    tail = once(tail, 'slab(stone, a, b, -half, half, -14, tall)', 'slab(stone, a, b, -half, half, -FUNDO, tall)')
    tail = once(tail, 'stone.box(x - 9.5, x + 9.5, y - 8.5, y + 8.5, z - 34, z - 1)', 'stone.box(x - 9.5, x + 9.5, y - 8.5, y + 8.5, z - FUNDO, z - 1)')
    tail = once(tail, 'stone.box(x - w, x + w, y - w, y + w, z - 30, z + h, .92)',
                'larga = 1 + .08 * (FUNDO - 30) / (h + 30)                      # desce com a mesma inclinação de sempre\n        stone.box(x - w * larga, x + w * larga, y - w * larga, y + w * larga, z - FUNDO, z + h, .92 / larga)')
    um, dois = tail.index('            for k in (-1, 0, 1):\n'), tail.index('            for a, b in ((-.6, -.6), (0, -.6)):')      # sem janela: os enfeites estão em novas/great_wall.py
    tail = tail[:um] + tail[dois:]
    tail = once(tail, "    dark.make('vao', material('vao', '#6b3a3a', .9))\n", '    enfeites([(*PATH[i], w, h) for i, w, h in TOWERS], path)\n')
    tail = once(tail, 'for k in range(-2, 3):', 'for k in (k for k in range(-2, 3) if (s, k) not in ((0, -2), (0, 2), (1, -2), (3, 2)) and (i, s, k) != (13, 0, 0)):      # nos cantos da frente ficam os leões e, no meio da torre da direita, o panda')
    tail = once(tail, 'shoot(path, (1400, 900), (4, -470, 120), (6, 0, 40), lens=62, samples=32)', 'shoot(path, (863, 1823), (0, 0, ALTO), (0, 900, ALTO), lens=FOCO * 36 / 1823, rise=(CEU - 911.5) / 1823, samples=24)')
    return head + '''FOCO, ALTO, CEU = 3000, 150, 200       # câmera: distância focal em pixels do quadro, altura em metros e linha do horizonte
FUNDO = 160                            # quanto a parede desce, em metros
def onde(x, y, longe, sobe=0.):
    """Ponto do quadro (x, y), a tantos metros de distância, em metros."""
    return ((x - 431.5) * longe / FOCO, longe, ALTO - (y - CEU) * longe / FOCO + sobe)
VOLTA = [onde(*q, -11) for q in ((431, 1300, 188), (250, 1285, 192), (120, 1200, 212), (72, 1040, 255), (62, 850, 315), (84, 640, 395), (120, 508, 455), (170, 420, 500), (300, 330, 540), (430, 255, 560),
                                 (530, 212, 565), (612, 222, 560), (695, 300, 545), (766, 398, 505), (806, 512, 452), (822, 680, 385), (800, 880, 310), (790, 1040, 255), (742, 1200, 212), (612, 1285, 192))]
PATH = VOLTA[-1:] + VOLTA + VOLTA[:3]
LOOKOUT = onde(530, 176, 562)
TOWERS = ((13, 13.8, 38), (8, 11, 25))
''' + tail


def bandeira(text):
    """Londres é a da prévia. A bandeira sobe para o vão entre o canto e a roda, que cortava ela no meio, e as quinas do
    Big Ben deixam de ter duas faces no mesmo lugar, que viravam risco preto (aqui a torre aparece até o pé)."""
    text = once(once(text, "u + (.75 if k in (0, 8) else .28), 0, 57,", "u + (.75 if k == 0 else 0 if k == 8 else .28), 0, 57,"), 'bar(stone, -w - 1, w + 1, 57, 75, 0, 1)', 'bar(stone, -w - 1, w, 57, 75, 0, 1)')
    head, rest = text.split('    # estandarte com a cruz britânica\n')
    body, tail = rest.split('    # bandeirinhas\n')
    body = re.sub(r'\b(4[89]\d|62\d|75\d|77\d)\b', lambda m: str(int(m[1]) - 172), body)
    return head + body + '    # bandeirinhas\n' + tail


def separa(text):
    """Egito: as duas pirâmides viram uma peça e a Esfinge outra (novas/egypt.py). Dela saem os olhos brancos e pretos, a sobrancelha grossa e a boca laranja."""
    fora = [k for k in text.split('\n') if any(c in k for c in ("'#1b1430'", "'#ffffff', .2 * s", "'#d9784e'"))]
    assert len(fora) == 5, fora
    text = text.replace('\n'.join(fora) + '\n', '')
    text = once(once(text, 'P(0, -17, 59), (12.6 * s, 11 * s, 15.6 * s)', 'P(0, -18, 59.3), (13.4 * s, 12 * s, 15.6 * s)'), 'P(0, -22, 49.5), (8.4 * s, 7 * s, 6 * s)', 'P(0, -22, 49.5), (9.2 * s, 7.4 * s, 6.2 * s)')
    linhas = text[text.index('def monument(path):'):text.index('\n\n\nWALK')].split('\n')
    def so(nome, *fora):
        return '\n\n\n' + '\n'.join(k for k in linhas if not any(f in k for f in fora)).replace('def monument', f'def {nome}').replace('m[n].make(', 'm[n].v and m[n].make(')
    piramides = so('piramides', "m['base'].box", '604 - 66.6', 'Clay()', 'sphinx(c', 'c.mesh(', "painted('esfinge'")
    return text + once(piramides, "pyramid('far', 436, 1000, 232, 128, 96, 20, .85)", "pyramid('far', *LONGE, 20, .85)")


def torii(text):
    """Fuji: as colunas ficam sem a travessa que saía delas (pedido do dono)."""
    for barra in ("    f.box('red', -40, 128, 196, 218, -26, 26)                        # travessa do torii\n", "    f.box('dark', -40, 134, 190, 197, -28, 28)\n", "    f.box('gold', 126, 135, 192, 220, -29, 29)\n"):
        text = once(text, barra, '')
    return once(text, 'def frame(path, on=True):', 'def _frame(path, on=True):')


def catedral(text):
    """Moscou: a catedral vai para o meio da tela, atrás do King (dono, 25/12). As cúpulas grandes abrem um pouco, para aparecerem inteiras dos dois lados dele, e o render sai de perto, porque ela cresceu."""
    for lado in '-+':
        text = once(text, f'(cx {lado} 84, cy + 20, 17.5, 200, 124, 23.5,', f'(cx {lado} 97, cy + 20, 17.5, 200, 133, 23.5,')
        text = once(text, f'(cx {lado} 47, cy + 34, 14, 190, 104, 18.5,', f'(cx {lado} 57, cy + 34, 14, 196, 108, 18.5,')
    for a, b in (('cx - 116, cx + 116', 'cx - 128, cx + 128'), ('cx - 119, cx + 119', 'cx - 131, cx + 131'), ('cx - 118, cx + 118', 'cx - 130, cx + 130'),
                 ('for k in range(11):\n            x = cx - 105 + 21 * k', 'for k in range(12):\n            x = cx - 115.5 + 21 * k'), ('x = cx + s * 106', 'x = cx + s * 119')):
        text = once(text, a, b)
    text = once(text, 'shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=32)\n\n\ndef monument_off',
                'foto(path, (1160, 1000), (cx_, -3000, U(123)), (cx_, 0, U(123)), ortho=290, samples=32)\n\n\ndef monument_off')
    text = once(text, "    painted('cupula', v, f,", "    return painted('cupula', v, f,")                  # quem gira as cúpulas é giro, em novas/moscow.py
    text = once(text, '    for d in domes:\n        onion(*d)\n', '    CUPULAS[:] = [(d[0], d[1], onion(*d)) for d in domes]\n')
    return 'foto, CUPULAS = shoot, []\n'.join(once(text, 'U = lambda y: 1823 - y\n', 'U = lambda y: 1823 - y\n@@').split('@@')).replace('cx_', '590')


EDIT = {
    'moscow': catedral,
    'egypt': separa,
    'london': bandeira,
    'great-wall': abraco,
    # Os lampiões ficam no vão entre o canto e a roda.
    'paris': lambda t: once(t, 'x, z, top = 79, 34, 268', 'x, z, top = 79, 34, 332'),
    'fuji': torii,
}
name, parts = sys.argv[1], sys.argv[2:]
base = origin / f'{name.replace("-", "_")}.py'
code = base.read_text() if base.exists() else 'from kit import *'      # lugar que a prévia não tem: a receita inteira está em novas/
place = types.ModuleType(name)
new = Path(__file__).with_name('novas') / f'{name.replace("-", "_")}.py'       # peças que só o teste tem, escritas com as ferramentas do próprio lugar
exec(compile(EDIT.get(name, str)(code) + ('\n\n' + new.read_text() if new.exists() else ''), name, 'exec'), place.__dict__)
SPLIT = {'mountain': ('snow', 'rock')}
for p in parts:
    start, root = time.time(), p.removesuffix('_off')
    only = SPLIT.get(root)
    getattr(place, p.replace(root, 'monument') if only else p)(out / f'{name}-{p}.png')
    print(name, p, f'{time.time() - start:.0f}s', flush=True)
