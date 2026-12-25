"""A chuva de Londres: um banco de nuvem carregada, de gomos redondos, e o ladrilho dos riscos de água."""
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


def riscos_de_chuva(lado=320, quantos=40, s=3, semente=11):
    """Riscos de chuva na vertical, que emendam dos quatro lados: quem inclina é o tocador. A ponta de baixo é a gota, a de cima some."""
    r_ = np.random.default_rng(semente)
    L = lado * s
    a = np.zeros((L, L), 'float32')
    for k in range(quantos):
        x, y = (k + r_.uniform(.1, .9)) * L / quantos, r_.uniform(0, L)
        perto = r_.uniform(.45, 1)
        c, g, forca = int(66 * perto * s), 1.15 * perto * s, .35 + .6 * perto
        t = np.arange(c) / c
        faixa = np.arange(-int(3 * s), int(3 * s) + 1)
        for j, q in enumerate(t):
            linha = np.clip(g * (.35 + .65 * q) + .5 - np.abs(faixa - (x - int(x))), 0, 1) * forca * q ** 1.3
            col = (int(x) + faixa) % L
            a[int(y + j) % L, col] = np.maximum(a[int(y + j) % L, col], linha)
    a = cv2.resize(a, (lado, lado), interpolation=cv2.INTER_AREA)
    return Image.fromarray((np.dstack([np.broadcast_to(rgb('#eef5ff'), a.shape + (3,)), a]) * 255 + .5).astype('uint8'))
