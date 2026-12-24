def matrioscas(path):
    """Três matrioscas na neve, da menor para a maior: lenço, rosto, avental florido e barra de ouro, pintados na própria peça."""
    import numpy as np
    from clay import curve, painted
    reset()
    U = lambda y: 1823 - y
    tinta = lambda h: np.array(srgb(h)[:3])
    prof = np.array([p for p in curve([(.001, 0, 0), (.17, .0, 0), (.212, .022, 0), (.262, .14, 0), (.288, .29, 0), (.268, .43, 0), (.214, .55, 0), (.19, .605, 0), (.2, .68, 0), (.206, .77, 0), (.182, .87, 0), (.126, .95, 0), (.05, .992, 0), (.001, 1., 0)], 26)])[:, :2]
    n = 420
    a = np.arange(n) / n * tau
    for x, foot, h, vestido, lenco, ponto, flor in ((655, 442, 74, '#1f9d6a', '#ff5fa0', '#fff0d0', '#ffb21f'), (702, 484, 102, '#2458d8', '#ffb21f', '#e0202e', '#ff5f8a'), (764, 540, 146, '#e01f34', '#ffc32e', '#d8182e', '#ff4f7a')):
        r, z = prof[:, :1], prof[:, 1:2]
        X, Z = r * np.cos(a)[None] / .288, z + 0 * a[None]
        frente = (np.sin(a) < .15)[None] * np.ones_like(X)
        cor = np.ones((*X.shape, 3)) * tinta(vestido)
        def pinta(d, c):                                             # d é a distância com sinal: positiva dentro da forma
            nonlocal cor
            k = np.clip(d / .012 + .5, 0, 1)[..., None] * frente[..., None]
            cor = cor * (1 - k) + tinta(c) * k
        oval = lambda cx, cz, rx, rz: (1 - np.hypot((X - cx) / rx, (Z - cz) / rz)) * min(rx, rz)
        k = np.clip((Z - (.5 + .07 * np.abs(X))) / .008 + .5, 0, 1)[..., None]            # lenço: cabeça e ombros
        cor = cor * (1 - k) + tinta(lenco) * k
        for i in range(-6, 7):                                       # bolinhas do lenço
            for j in range(9):
                pinta(oval(i * .19 + (j % 2) * .095, .545 + j * .055, .036, .0135), ponto)
        pinta(oval(0, .772, .545, .138), '#ffd23e')                  # rosto
        pinta(oval(0, .772, .505, .126), '#7a3f1c')
        pinta(oval(0, .756, .47, .112), '#ffe2c8')
        pinta(oval(-.2, .866, .27, .055), '#7a3f1c'); pinta(oval(.2, .866, .27, .055), '#7a3f1c')
        for s in (-1, 1):
            pinta(oval(s * .29, .727, .1, .03), '#ff9a94')
            pinta(oval(s * .175, .775, .068, .027), '#fffaf2'); pinta(oval(s * .17, .774, .05, .0245), '#3a2a6a'); pinta(oval(s * .155, .784, .018, .008), '#ffffff')
            pinta(.0065 - np.abs(Z - (.822 - .55 * (np.abs(X) - .19) ** 2)) - np.clip(np.abs(np.abs(X) - .185) - .07, 0, 1) - (X * s < 0), '#7a3f1c')
            pinta(oval(s * .06, .709, .034, .0095), '#e0283c')
        pinta(oval(0, .741, .03, .011), '#f2b795'); pinta(oval(0, .705, .085, .0125), '#e0283c')
        for s in (-1, 1):                                            # nó do lenço
            pinta(oval(s * .13, .53, .15, .03), lenco); pinta(oval(s * .16, .53, .09, .014), ponto)
        pinta(oval(0, .53, .055, .024), ponto)
        pinta(oval(0, .27, .73, .2), '#ffd23e'); pinta(oval(0, .27, .68, .186), '#fff3dc')                      # avental
        for cx, cz, q in ((0, .3, 1.), (-.34, .235, .72), (.34, .235, .72), (-.24, .37, .5), (.24, .37, .5)):
            for t in (-.9, .9, 2.4, -2.4):
                pinta(oval(cx + .2 * q * np.sin(t), cz + .055 * q * np.cos(t), .085 * q, .026 * q), '#2f9d58')
            for i in range(5):
                pinta(oval(cx + .085 * q * np.sin(tau * i / 5), cz + .0245 * q * np.cos(tau * i / 5), .085 * q, .0245 * q), flor)
            pinta(oval(cx, cz, .062 * q, .018 * q), '#ffe066')
        k = np.clip((.062 - Z) / .004 + .5, 0, 1)[..., None]
        cor = cor * (1 - k) + tinta('#3a1a5a') * k
        k = np.clip((.008 - np.abs(Z - .068)) / .004 + .5, 0, 1)[..., None]
        cor = cor * (1 - k) + tinta('#ffc638') * k
        v = np.stack([x + h * r * np.cos(a)[None], 40 + h * r * np.sin(a)[None], U(foot) + h * Z], -1).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(len(prof) - 1), np.arange(n), indexing='ij')
        f = np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], -1).reshape(-1, 4)
        painted(f'boneca{x}', v, f, cor.reshape(-1, 3), rough=.22, coat=.6)
    ambient('#b9c4ff', '#ffc6d0', .75)
    light('SUN', (-420, -460, 420), (0, 0, 0), '#fff0dc', 2.3, .08)
    light('SUN', (420, -200, 160), (0, 0, 0), '#ff9fc8', .7, .08)
    shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=24)
