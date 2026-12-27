"""Da luz linear para a tela."""
import numpy as np


def srgb(c):
    return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055).clip(0, 1)


def revela(cor):
    """Guarda a cor viva e só amacia o que passa do branco (Khronos PBR Neutral)."""
    c = np.maximum(np.asarray(cor, 'f4'), 0)
    menor = c.min(-1, keepdims=True)
    c = c - np.where(menor < .08, menor - 6.25 * menor * menor, .04)
    pico = c.max(-1, keepdims=True)
    comeca, tira = .8 - .04, .15
    d = 1 - comeca
    novo = 1 - d * d / (pico + d - comeca)
    alto = c * novo / np.maximum(pico, 1e-6)
    g = 1 - 1 / (tira * (pico - novo) + 1)
    c = np.where(pico < comeca, c, alto * (1 - g) + novo * g)
    return srgb(c)
