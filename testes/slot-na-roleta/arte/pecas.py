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
    if size == (863, 1823) and 'frame' not in Path(path).name:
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


TERRACOS = """    import cv2                                                             # dentro da muralha, terraços de arroz: poucos degraus largos, que seguem a curva dela
    fino, alto, sorte = 900, 3.9, np.random.default_rng(4)
    X, Y, Z = (cv2.resize(k.astype('float32'), (fino, fino), interpolation=cv2.INTER_CUBIC) for k in (x, y, cv2.GaussianBlur(z.astype('float32'), (0, 0), 3)))
    V = Z + 1.5 * np.sin(X * .4 + 1.7 * np.sin(Y * .03)) + .9 * np.sin(X * .17 + Y * .05)      # curvas de nível onduladas
    k0 = int(np.floor(V.min() / alto))
    n = int(np.floor(V.max() / alto)) - k0 + 1
    larga, linhas = 1024, 48                                               # a pintura: uma faixa por degrau, com canteiros de cores diferentes
    t, u = np.mgrid[:linhas, :larga].astype(float)
    t = (t + .5) / linhas
    pinta = np.ones((n * linhas, larga, 4), 'float32')
    tom = lambda h: np.array(srgb(h)[:3])
    for q in range(n):
        corte, lado = np.cumsum(sorte.uniform(26, 52, 14)) - 60, (u + .5) / larga * 300 + t * 7
        qual = (lado[..., None] > corte).sum(-1)
        cores = np.array([tom(CANTEIROS[(q + k0) % len(CANTEIROS)]) * (1 - .1 * (i % 2)) for i in range(15)])      # um tom por degrau; de um canteiro para o outro, só um respiro
        faixa = cores[qual] * (1.08 - .2 * t)[..., None]
        beira = np.exp(-(np.abs(lado[..., None] - corte).min(-1) / .55) ** 2)[..., None] * .85
        faixa = faixa * (1 - beira) + tom(TAIPA) * beira
        faixa *= (1 - .25 * np.clip((t - .84) / .16, 0, 1))[..., None]
        muro = tom(MURO[0]) + (tom(MURO[1]) - tom(MURO[0])) * np.clip(t / .24, 0, 1)[..., None]
        faixa = np.where((t < .24)[..., None], muro, faixa)
        borda = np.clip(1.5 - np.abs(t - .27) / .03, 0, 1)[..., None]
        pinta[q * linhas:(q + 1) * linhas, :, :3] = faixa * (1 - borda) + tom(TAIPA) * borda
    foto = bpy.data.images.new('terracos', larga, n * linhas, float_buffer=True)
    foto.colorspace_settings.name = 'Non-Color'                            # a pintura já está em luz linear
    foto.pixels.foreach_set(pinta.ravel())
    quadro = np.arange(fino * fino).reshape(fino, fino)
    faces = np.stack([quadro[:-1, :-1], quadro[:-1, 1:], quadro[1:, 1:], quadro[1:, :-1]], -1).reshape(-1, 4)
    malha = bpy.data.meshes.new('terracos')
    malha.from_pydata(np.dstack([X, Y, Z]).reshape(-1, 3).tolist(), [], faces.tolist())
    malha.polygons.foreach_set('use_smooth', [True] * len(faces))
    uv = np.dstack([(X + 150) / 300, (V / alto - k0) / n]).reshape(-1, 2)
    malha.uv_layers.new(name='uv').data.foreach_set('uv', uv[faces.ravel()].astype('float32').ravel())
    tinta = bpy.data.materials.new('terracos')
    tinta.use_nodes = True
    no = tinta.node_tree.nodes.new('ShaderNodeTexImage')
    no.image, no.extension = foto, 'EXTEND'
    casca = tinta.node_tree.nodes['Principled BSDF']
    tinta.node_tree.links.new(no.outputs['Color'], casca.inputs['Base Color'])
    casca.inputs['Roughness'].default_value = .85
    malha.materials.append(tinta)
    malha.update()
    bpy.context.collection.objects.link(bpy.data.objects.new('terracos', malha))
"""


def abraco(text):
    """Muralha: vem dos cantos de baixo, sobe pelos dois lados e passa atrás do King, em volta da roda; quase não sobra colina."""
    head, tail = text.split('PATH = [')[0], text.split('LOOKOUT = (19, 1, 66)\n')[1]
    tail = tail[tail.index('\n'):]
    tail = once(tail, '1.25 * np.maximum(0, d - 6) ** .92', '2.4 * np.maximum(0, d - 3) ** .92')      # encosta mais em pé: aparece mais tijolo e menos verde
    tail = once(once(tail, 'np.linspace(-190, 190, n + 1), np.linspace(-130, 130, n + 1)', 'np.linspace(-150, 150, n + 1), np.linspace(130, 740, n + 1)'),
                'shoot(path, (1400, 900), (4, -470, 120), (6, 0, 40), lens=62, samples=32)', 'shoot(path, (863, 1823), (0, 0, ALTO), (0, 900, ALTO), lens=FOCO * 36 / 1823, rise=(CEU - 911.5) / 1823, samples=24)')
    um, dois = tail.index('    hill.add('), tail.index("    stone.make('pedra'")
    tail = tail[:um] + TERRACOS + tail[dois:]
    tail = once(tail, "    hill.make('colina', material('colina', '#62b548', .95))\n", '')
    return head + '''FOCO, ALTO, CEU = 3000, 150, 200       # câmera: distância focal em pixels do quadro, altura em metros e linha do horizonte
def onde(x, y, longe, sobe=0.):
    """Ponto do quadro (x, y), a tantos metros de distância, em metros."""
    return ((x - 431.5) * longe / FOCO, longe, ALTO - (y - CEU) * longe / FOCO + sobe)
VOLTA = [onde(*q, -11) for q in ((431, 1300, 188), (250, 1285, 192), (120, 1200, 212), (72, 1040, 255), (62, 850, 315), (84, 640, 395), (120, 508, 455), (170, 420, 500), (300, 330, 540), (430, 255, 560),
                                 (530, 212, 565), (612, 222, 560), (695, 300, 545), (766, 398, 505), (806, 512, 452), (822, 680, 385), (800, 880, 310), (790, 1040, 255), (742, 1200, 212), (612, 1285, 192))]
PATH = VOLTA[-1:] + VOLTA + VOLTA[:3]
LOOKOUT = onde(530, 176, 562)
CANTEIROS = ('#5cc26a', '#a8e052', '#ffd552', '#7cd45a', '#d6ec5c', '#4fb868', '#92da50')      # um tom por degrau, do arroz novo ao maduro
TAIPA, MURO = '#fff3c4', ('#2f8a50', '#56ab52')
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


EDIT = {
    'egypt': separa,
    'london': bandeira,
    'great-wall': abraco,
    # Os lampiões ficam no vão entre o canto e a roda.
    'paris': lambda t: once(t, 'x, z, top = 79, 34, 268', 'x, z, top = 79, 34, 332'),
    'fuji': torii,
}
name, parts = sys.argv[1], sys.argv[2:]
code = (origin / f'{name.replace("-", "_")}.py').read_text()
place = types.ModuleType(name)
new = Path(__file__).with_name('novas') / f'{name.replace("-", "_")}.py'       # peças que só o teste tem, escritas com as ferramentas do próprio lugar
exec(compile(EDIT.get(name, str)(code) + ('\n\n' + new.read_text() if new.exists() else ''), name, 'exec'), place.__dict__)
SPLIT = {'mountain': ('snow', 'rock')}
for p in parts:
    start, root = time.time(), p.removesuffix('_off')
    only = SPLIT.get(root)
    getattr(place, p.replace(root, 'monument') if only else p)(out / f'{name}-{p}.png')
    print(name, p, f'{time.time() - start:.0f}s', flush=True)
