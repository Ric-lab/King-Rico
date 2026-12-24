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

HI = 1.5                                       # a paisagem cresce na composição: sai do Blender maior para não borrar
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


def flag(text):
    """Londres: a bandeira sobe para o vão entre o canto e a roda, que cortava ela no meio."""
    head, rest = text.split('    # estandarte com a cruz britânica\n')
    body, tail = rest.split('    # bandeirinhas\n')
    body = re.sub(r'\b(4[89]\d|62\d|75\d|77\d)\b', lambda m: str(int(m[1]) - 172), body)
    return head + body + '    # bandeirinhas\n' + tail


def minarete(text):
    """Taj Mahal: um dos minaretes do próprio palácio, sozinho e mais perto, para o lado esquerdo do King."""
    cut = lambda a, b: text[text.index(a):text.index(b)]
    return text + '\n\ndef minaret(path):\n    reset()\n    white, gold = Mesh(), Mesh()\n' + cut('    def pavilion(', '    for sx in (-1, 1):\n        for sy in (-1, 1):\n            pavilion(') \
        + '    white.box(-5.2, 5.2, -5.2, 5.2, -3, -.6)\n    white.box(-4.4, 4.4, -4.4, 4.4, -.6, .4)\n    for x in (0,):\n        for y in (0,):\n' + cut('            white.lathe([(3.3, 0)', '\n\n\ndef monument(') + '\n' \
        + cut("    white.make('marmore'", "    shade.make(") + cut("    gold.make('ouro'", '    shoot(path, (1200, 900)') + '    shoot(path, (300, 1000), (0, -430, 10), (0, 0, 21.5), ortho=15, samples=32)\n'


EDIT = {
    'london': flag,
    'taj-mahal': minarete,
    # Lampiões e lanternas ficam no vão entre o canto e a roda.
    'paris': lambda t: once(t, 'x, z, top = 79, 34, 268', 'x, z, top = 79, 34, 332'),
    'fuji': lambda t: once(once(t, 'lantern(f, 92, 262, 1.)', 'lantern(f, 92, 326, 1.)'), 'y - 60 * s, z), (x, y, z), 1.1', 'y - 112 * s, z), (x, y, z), 1.1'),
}
name, parts = sys.argv[1], sys.argv[2:]
code = (origin / f'{name.replace("-", "_")}.py').read_text()
place = types.ModuleType(name)
exec(compile(EDIT.get(name, str)(code), name, 'exec'), place.__dict__)
SPLIT = {'mountain': ('snow', 'rock'), 'pagoda': ('base', 'red', 'cream', 'tile', 'gold')}
for p in parts:
    start, root = time.time(), p.removesuffix('_off')
    only = SPLIT.get(root)
    getattr(place, p.replace(root, 'monument') if only else p)(out / f'{name}-{p}.png')
    print(name, p, f'{time.time() - start:.0f}s', flush=True)
