"""O temporal de Londres: o banco de nuvem carregada, de gomos redondos, a cidade debaixo dele numa pintura só e as duas folhas de chuva.

    python testes/slot-na-roleta/arte/chuva.py testes/slot-na-roleta/arte/cenas      # depois de `enfeites`, `festa` e london
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

rgb = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], 'float32') / 255


def nuvem_carregada(w=1300, h=280, s=2, semente=8):
    """Três fileiras de gomos: a de trás é a mais baixa e clara, a da frente encosta no alto da tela. As pontas afinam, porque o banco entra e sai inteiro.

    A fileira inteira tem uma cor só, mais escura embaixo; cada gomo acrescenta apenas a luz de cima, que se desfaz na fileira. Assim ele parece nuvem, e não pedra.
    """
    r_ = np.random.default_rng(semente)
    W, H = w * s, h * s
    img, a = np.zeros((H, W, 3), 'float32'), np.zeros((H, W), 'float32')
    fileiras = (                                                         # quantos, altura do meio, raio, luz, corpo, sombra
        (30, 148, 46, '#d3dae6', '#a4afc3', '#8c98af'),
        (26, 100, 56, '#bcc6d7', '#8592aa', '#6f7c96'),
        (22, 44, 66, '#a2aec3', '#6b7893', '#56627e'))
    for quantos, cy, raio, *tons in fileiras:
        luz, corpo, sombra = map(rgb, tons)
        gomos = []
        for k in range(quantos):
            x, y, r = (k + .5 + r_.uniform(-.3, .3)) * w / quantos, cy + r_.uniform(-20, 20), raio * r_.uniform(.62, 1.22)
            ponta = min(1, min(x, w - x) / 230)
            gomos.append((x * s, (y - (1 - ponta) * 26) * s, r * (.42 + .58 * ponta) * s))
        for x, y, r in sorted(gomos, key=lambda g: g[1] - .4 * g[2]):
            q = int(r * 1.35)
            x0, y0 = max(0, int(x - q)), max(0, int(y - q))
            v, u = np.mgrid[y0:min(H, int(y + q)), x0:min(W, int(x + q))].astype('float32')
            if not u.size:
                continue
            dx, dy = (u - x) / r, (v - y) / (r * .84)
            ang = np.arctan2(dy, dx)
            d = np.hypot(dx, dy) / (1 + .035 * np.sin(6 * ang + r_.uniform(0, 6.28)) + .022 * np.sin(11 * ang + r_.uniform(0, 6.28)))
            m = np.clip((1 - d) * r / (3.2 * s), 0, 1)
            m = m * m * (3 - 2 * m)
            sl = np.s_[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
            fundo = corpo + (sombra - corpo) * np.clip((v / s - cy + raio * .3) / (raio * 1.1), 0, 1)[..., None]
            brilho = np.clip(-.34 * dx - .94 * dy - .02, 0, 1) ** 1.15 * np.clip(d * 1.25, .25, 1)
            cor = fundo + (luz - fundo) * brilho[..., None] * .95
            some = 1 - .55 * np.clip((dy - .1) / .8, 0, 1) * (a[sl] > .9)    # a barriga do gomo se mistura com o que já está atrás dela
            k = (m * some)[..., None]
            img[sl] = img[sl] * (1 - k) + cor * k
            a[sl] = a[sl] + (1 - a[sl]) * m * some
    img, a = (cv2.resize(cv2.GaussianBlur(k, (0, 0), .9 * s), (w, h), interpolation=cv2.INTER_AREA) for k in (img, a))
    cor = np.where(a[..., None] > .004, img / np.maximum(a, .004)[..., None], rgb('#8592aa'))
    return Image.fromarray((np.dstack([cor.clip(0, 1), a.clip(0, 1)]) * 255 + .5).astype('uint8'))


INCLINA = float(np.tan(np.radians(12)))                                  # a água cai para a direita; vida.mjs anda na mesma linha
CHUVA = 640                                                              # até onde a água desce no quadro


def cortina_de_chuva(periodo, quantos, forte, lado=431.5, s=1.5, q=3, semente=11):
    """Uma folha de chuva já inclinada: emenda dos lados e, andando (INCLINA * periodo, periodo), cai em cima dela mesma. O jogo só a empurra."""
    r_, z = np.random.default_rng(semente), s * q
    W, H = round(lado * s) * q, round((CHUVA + periodo) * s) * q
    a = np.zeros((H, W), 'float32')
    for k in range(quantos):
        x, y, perto = (k + r_.uniform(.1, .9)) * lado / quantos, r_.uniform(0, periodo), r_.uniform(.55, 1)
        c = 62 * perto * forte
        for n in range(-1, int((CHUVA + periodo) / periodo) + 2):
            for volta in (-lado, 0, lado):
                x0, y0 = x + n * periodo * INCLINA, y + n * periodo
                x0 = x0 % lado + volta
                passos = 7
                for j in range(passos):                                  # a ponta de baixo é a gota, a de cima some
                    (u0, v0), (u1, v1) = ((x0 + c * f * INCLINA, y0 + c * f) for f in (j / passos, (j + 1) / passos))
                    if max(u0, u1) < -4 or min(u0, u1) > lado + 4 or v1 < -4 or v0 > CHUVA + periodo + 4:
                        continue
                    tom = (.35 + .6 * perto * forte) * ((j + 1) / passos) ** 1.3
                    cv2.line(a, (round(u0 * z * 16), round(v0 * z * 16)), (round(u1 * z * 16), round(v1 * z * 16)), float(min(tom, 1)), max(1, round(1.9 * perto * forte * z)), cv2.LINE_AA, 4)
    a = cv2.resize(a, (W // q, H // q), interpolation=cv2.INTER_AREA).clip(0, 1)
    return Image.fromarray((np.dstack([np.broadcast_to(rgb('#eef5ff'), a.shape + (3,)), a]) * 255 + .5).astype('uint8'))


def londres_chovendo(cenas):
    """A Londres do temporal numa pintura só (863 x 900, sem buraco): céu cinza, dois bancos de nuvem, sombra, relógio, prédio e janelas acesas.

    Era tudo peça solta, entrando ao mesmo tempo, e o celular travava quando a chuva começava (dono, 25/12). Devolve a cena e a faixa de baixo, que desfaz a chuva na calçada.
    """
    abre = lambda n: Image.open(cenas / f'roda-{n}.webp').convert('RGBA')
    y = np.arange(900, dtype='float32')[:, None]
    cinza = lambda pts: np.dstack([np.interp(y[:, 0], [p[0] for p in pts], [c[k] for c in [rgb(p[1]) * 255 for p in pts]]) for k in range(3)]).reshape(900, 1, 3)
    base = abre('london').crop((0, 0, 863, 900))
    ceu = np.dstack([np.broadcast_to(cinza([(0, '#62718c'), (209, '#93a0b5'), (436, '#cdd2d9')]), (900, 863, 3)), np.where(y < 436, 247., 0) * np.ones((1, 863))])
    base.alpha_composite(Image.fromarray((ceu + .5).astype('uint8')))
    banco = abre('storm')
    for largo, topo, vira, forca in ((1090, 62, True, .75), (1300, -14, False, 1)):
        b = banco.resize((largo, round(largo * 280 / 1300)), Image.LANCZOS)
        b = b.transpose(Image.FLIP_LEFT_RIGHT) if vira else b
        b.putalpha(b.getchannel('A').point(lambda v, f=forca: round(v * f)))
        corte = (largo - 863) // 2
        b = b.crop((corte, max(0, -topo), corte + 863, b.height))
        base.alpha_composite(b, (0, max(0, topo)))
    base.alpha_composite(abre('cover-london'))
    sombra = np.dstack([np.broadcast_to(rgb('#1b2850') * 255, (900, 863, 3)), np.interp(y, [414, 900], [.36 * 255, 0]) * np.ones((1, 863))])
    base.alpha_composite(Image.fromarray((sombra + .5).astype('uint8')))
    for nome, (u, v, w, h) in (('clock', (648, 148, 132, 132)), ('gherkin-rain', (67, 178, 92, 266)), *((f'windows-{k}', (436, 344, 260, 112)) for k in 'abc')):
        base.alpha_composite(abre(nome).resize((w, h), Image.LANCZOS), (u, v))
    faixa = base.crop((0, CHUVA - 150, 863, CHUVA))
    q = np.linspace(0, 1, 150)
    faixa.putalpha(Image.fromarray(np.broadcast_to((q * q * (3 - 2 * q) * 255 + .5)[:, None], (150, 863)).astype('uint8')))
    return base.convert('RGB'), faixa


if __name__ == '__main__':
    cenas = Path(sys.argv[1])
    cena, faixa = londres_chovendo(cenas)
    for nome, im, q in (('london-storm', cena, 88), ('london-splash', faixa, 80), ('rain-far', cortina_de_chuva(236, 26, .62), 60), ('rain-near', cortina_de_chuva(320, 20, 1, semente=5), 60)):
        im.save(cenas / f'roda-{nome}.webp', quality=q, alpha_quality=82, method=6)
        print(nome, im.size, (cenas / f'roda-{nome}.webp').stat().st_size)
