from kit import *


def cloud(path):
    """Banco de nuvens fofas em cinza: compose.py tinge com a luz de cada lugar."""
    reset()
    rnd = random.Random(11)
    m = Mesh()
    for i in range(150):
        x = rnd.uniform(-470, 470)
        hill = 52 + 34 * sin(x / 71 + 1) + 26 * sin(x / 33)
        z = rnd.uniform(-70, hill)
        r = rnd.uniform(16, 44) * (1.15 - .45 * max(0, z) / 110)
        m.ball((x, rnd.uniform(-30, 40) - z * .1, z), r, 20)
    ob = m.make('nuvem', material('nuvem', '#ffffff', 1))
    mod = ob.modifiers.new('r', 'REMESH')
    mod.mode, mod.voxel_size, mod.use_smooth_shade = 'VOXEL', 3.2, True
    for size, force in ((34, 15), (13, 6)):
        tex = bpy.data.textures.new(f't{size}', 'CLOUDS')
        tex.noise_scale = size
        d = ob.modifiers.new('d', 'DISPLACE')
        d.texture, d.strength, d.mid_level = tex, force, .45
    ambient('#808080', '#303030', .8)
    light('SUN', (200, -260, 420), (0, 0, 0), '#ffffff', 2.6, .5)
    shoot(path, (1000, 300), (0, -900, 20), (0, 0, 20), ortho=1000, samples=24)
