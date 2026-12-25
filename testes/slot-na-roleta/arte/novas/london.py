# 30 St Mary Axe, o prédio redondo de vidro da City, para o canto esquerdo (pedido do dono, 25/12). Medidas em pontos do quadro.
ALTURA, RAIO = 240, 38.5


def perfil(t):
    """Raio do prédio na altura t (0 no chão, 1 na ponta): estreito embaixo, mais largo em um terço e fechado em ogiva."""
    return RAIO * (1 - .17 * ((.36 - t) / .36) ** 2 if t < .36 else max(0, 1 - ((t - .36) / .64) ** 2.5) ** .74)


def gherkin(path, noite=False):
    """Losangos de vidro entre fios claros, com seis faixas escuras que sobem em espiral, e a cúpula na ponta."""
    reset()
    m = {n: Mesh() for n in ('claro', 'medio', 'escuro', 'fio', 'pedra', 'aceso')}
    lados, andares, topo = 18, 20, .93
    alto = lambda j: topo * (j / andares) ** .97
    def P(i, j, fora=0.):
        r, a = perfil(alto(j)) + fora, tau * (i + j / 2) / lados
        return r * cos(a), r * sin(a), 6 + ALTURA * alto(j)
    sorte = random.Random(4)
    for i in range(lados):
        for j in range(-1, andares):
            base, topo_ = max(j, 0), min(j + 2, andares)
            cantos = [P(i + (j - base) / 2, base), P(i, j + 1), P(i - 1 + (j + 2 - topo_) / 2, topo_), P(i - 1, j + 1)]
            tom = 'escuro' if i % 3 == 0 else 'aceso' if noite and sorte.random() < .24 else sorte.choice(('claro', 'claro', 'medio'))
            m[tom].add(cantos, [(0, 1, 2), (0, 2, 3)])
        for j in range(andares):
            for k in (0, -1):
                m['fio'].beam(P(i, j, .25), P(i + k, j + 1, .25), .8, .8, 6)
    z = lambda t: 6 + ALTURA * t
    m['fio'].lathe([(perfil(topo) + .2, z(topo) - 1.2), (perfil(topo) + 1.3, z(topo) - .6), (perfil(topo) + 1.3, z(topo) + .9), (perfil(topo) - .4, z(topo) + 1.4)], sides=64)
    m['escuro'].lathe([(perfil(t) * .97 + .01, z(t)) for t in [topo + (1 - topo) * k / 14 for k in range(15)]], sides=64)
    m['pedra'].lathe([(RAIO * .9, 0), (RAIO * .9, 4), (RAIO * .86, 6.4), (.01, 6.4)], sides=64)
    vidro = lambda c, g, p=.12: dict(color=c, rough=.16, glow=g, power=p)
    for n, mat in dict(claro=vidro('#5aa2dc', '#5aa2dc'), medio=vidro('#4188c6', '#4188c6'), escuro=vidro('#1c3a80', '#1c3a80'), aceso=vidro('#d99a3a', '#ffb444', .62),
                       fio=dict(color='#f4f8ff', rough=.4), pedra=dict(color='#f0d3a0', rough=.8)).items():
        if m[n].v:
            m[n].make(n, material(n, **mat))
    ambient(*SKY[0])
    light('SUN', (-400, -420, 330), (0, 0, 0), '#fff0d0', 2.3, .06)
    shoot(path, (360, 1040), (0, -900, 125), (0, 0, 125), ortho=86.5, samples=32)


def gherkin_noite(path):
    """O mesmo prédio com algumas salas acesas, para quando o céu fecha."""
    gherkin(path, True)
