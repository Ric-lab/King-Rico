"""Peças do Blender para os fundos do teste: as mesmas da prévia, com os ajustes do formato redondo.

ORIGEM=.../art-source/scenes SAIDA=/tmp/pecas python pecas.py fuji mountain pagoda frame frame_off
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
    if size == (863, 1823) and 'frame' not in Path(path).name:
        size = tuple(round(v * HI) for v in size)
    return shoot(path, size, *a, **k)


def part(path, build, materials, *a, **k):
    """Só alguns materiais da peça: separa o pagode do Monte Fuji."""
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


MATA = """    mata = {n: Mesh() for n in ('tronco', 'verde', 'limao', 'laranja', 'vermelha', 'amarela', 'rosa')}      # árvores de outono no gramado de dentro
    cores = {'verde': '#3fae58', 'limao': '#a4d640', 'laranja': '#ff8a24', 'vermelha': '#e8482c', 'amarela': '#ffc62e', 'rosa': '#ff8fb8'}
    volta = p[:, :2]
    prox = np.roll(volta, -1, 0)
    sorte = random.Random(12)
    def dentro(u, v):
        corta = (volta[:, 1] > v) != (prox[:, 1] > v)
        with np.errstate(divide='ignore', invalid='ignore'):
            return bool((corta & (u < (prox[:, 0] - volta[:, 0]) * (v - volta[:, 1]) / (prox[:, 1] - volta[:, 1]) + volta[:, 0])).sum() % 2)
    postas = []
    for vez in range(52000):                                             # primeiro as árvores; depois arbustos floridos nos vãos e no pé do muro
        moita = vez > 26000
        j, i = sorte.randrange(n + 1), sorte.randrange(n + 1)
        u, v, h, longe = x[j, i], y[j, i], z[j, i], d[j, i]
        r = sorte.uniform(.9, 1.5) if moita else sorte.uniform(2.1, 3.9)
        if longe < (3.4 if moita else 4.2) + r or longe > 62 or v < 300 or not dentro(u, v) or any((u - a) ** 2 + (v - b) ** 2 < (r + q) ** 2 * 1.1 for a, b, q in postas):
            continue
        postas.append((u, v, r))
        if moita:
            cor = sorte.choice(('rosa', 'amarela', 'vermelha', 'laranja', 'rosa', 'limao'))
            for k in range(3):
                mata[cor].ball((u + r * .7 * cos(k * 2.1), v + r * .7 * sin(k * 2.1), h + r * .45), r * .8, 12)
            continue
        turma = noise.noise(Vector((u / 17, v / 17, 5))) + sorte.uniform(-.22, .22)          # cores vizinhas parecidas: manchas, e não confete
        cor = 'verde' if turma < -.2 else 'limao' if turma < -.04 else 'amarela' if turma < .08 else 'laranja' if turma < .24 else 'vermelha' if turma < .36 else 'rosa'
        mata['tronco'].beam((u, v, h - 1), (u, v, h + r * 1.1), r * .16, r * .12, 6)
        if cor == 'verde' and sorte.random() < .6:                       # pinheiro em três cones
            for k in range(3):
                mata[cor].lathe([(r * (1 - .24 * k), 0), (r * .1, r * 1.5)], u, v, 14, z=h + r * (.7 + .85 * k))
            continue
        mata[cor].ball((u, v, h + r * 1.75), r, 16)
        for k in range(3):
            a = sorte.random() * tau
            mata[cor].ball((u + r * .62 * cos(a), v + r * .62 * sin(a), h + r * (1.35 + .5 * sorte.random())), r * .68, 14)
    for nome, m in mata.items():
        if m.v:
            m.make(nome, material(nome, '#8a5a3a', .8) if nome == 'tronco' else material(nome, cores[nome], .75, glow=cores[nome], power=.12))
"""


def abraco(text):
    """Muralha: vem dos cantos de baixo, sobe pelos dois lados e passa atrás do King, em volta da roda; quase não sobra colina."""
    head, tail = text.split('PATH = [')[0], text.split('LOOKOUT = (19, 1, 66)\n')[1]
    tail = tail[tail.index('\n'):]
    tail = once(tail, '1.25 * np.maximum(0, d - 6) ** .92', '2.4 * np.maximum(0, d - 3) ** .92')      # encosta mais em pé: aparece mais tijolo e menos verde
    tail = once(once(tail, 'np.linspace(-190, 190, n + 1), np.linspace(-130, 130, n + 1)', 'np.linspace(-150, 150, n + 1), np.linspace(130, 740, n + 1)'),
                'shoot(path, (1400, 900), (4, -470, 120), (6, 0, 40), lens=62, samples=32)', 'shoot(path, (863, 1823), (0, 0, ALTO), (0, 900, ALTO), lens=FOCO * 36 / 1823, rise=(CEU - 911.5) / 1823, samples=24)')
    tail = once(tail, "    stone.make('pedra'", MATA + "    stone.make('pedra'")
    tail = once(tail, "material('colina', '#62b548', .95)", "material('colina', '#6fbc48', .95, glow='#5fb040', power=.12, mottle=.7, second='#a8d452', scale=.035)")      # verde vivo, em dois tons
    return head + '''FOCO, ALTO, CEU = 3000, 150, 200       # câmera: distância focal em pixels do quadro, altura em metros e linha do horizonte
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


EDIT = {
    'london': bandeira,
    'great-wall': abraco,
    # Os lampiões ficam no vão entre o canto e a roda.
    'paris': lambda t: once(t, 'x, z, top = 79, 34, 268', 'x, z, top = 79, 34, 332'),
    'fuji': lambda t: t.replace('def frame(path, on=True):', 'def _frame(path, on=True):'),
}
name, parts = sys.argv[1], sys.argv[2:]
code = (origin / f'{name.replace("-", "_")}.py').read_text()
place = types.ModuleType(name)
new = Path(__file__).with_name('novas') / f'{name.replace("-", "_")}.py'       # peças que só o teste tem, escritas com as ferramentas do próprio lugar
exec(compile(EDIT.get(name, str)(code) + ('\n\n' + new.read_text() if new.exists() else ''), name, 'exec'), place.__dict__)
SPLIT = {'mountain': ('snow', 'rock'), 'pagoda': ('base', 'red', 'cream', 'tile', 'gold')}
for p in parts:
    start, root = time.time(), p.removesuffix('_off')
    only = SPLIT.get(root)
    getattr(place, p.replace(root, 'monument') if only else p)(out / f'{name}-{p}.png')
    print(name, p, f'{time.time() - start:.0f}s', flush=True)
