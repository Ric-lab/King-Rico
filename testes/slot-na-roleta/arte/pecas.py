"""Peças do Blender para os fundos do teste: as mesmas da prévia, com os ajustes do formato redondo.

ORIGEM=.../art-source/scenes SAIDA=/tmp/pecas python pecas.py fuji mountain pagoda frame frame_off
A origem é a cópia da base que o montar.mjs cria em work/slot-na-roleta/jogo; nada nela é alterado.
"""
import os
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


def abraco(text):
    """Muralha: vem dos cantos de baixo, sobe pelos dois lados e passa atrás do King, em volta da roda; quase não sobra colina."""
    head, tail = text.split('PATH = [')[0], text.split('LOOKOUT = (19, 1, 66)\n')[1]
    tail = tail[tail.index('\n'):]
    tail = once(tail, '1.25 * np.maximum(0, d - 6) ** .92', '2.4 * np.maximum(0, d - 3) ** .92')      # encosta mais em pé: aparece mais tijolo e menos verde
    tail = once(once(tail, 'np.linspace(-190, 190, n + 1), np.linspace(-130, 130, n + 1)', 'np.linspace(-150, 150, n + 1), np.linspace(130, 740, n + 1)'),
                'shoot(path, (1400, 900), (4, -470, 120), (6, 0, 40), lens=62, samples=32)', 'shoot(path, (863, 1823), (0, 0, ALTO), (0, 900, ALTO), lens=FOCO * 36 / 1823, rise=(CEU - 911.5) / 1823, samples=24)')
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


EDIT = {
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
