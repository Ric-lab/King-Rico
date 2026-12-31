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


def desrevela(cor):
    """O caminho de volta: a luz linear que sai da revelação com esta cor. Serve para o que é pintado, como o céu, chegar à tela na cor da paleta."""
    t = np.asarray(cor, 'f4')
    comeca = .8 - .04
    d = 1 - comeca
    pico = t.max(-1, keepdims=True)
    cheio = np.minimum(pico, .93)
    antes = np.where(pico < comeca, pico, d * d / (1 - cheio) - d + comeca)
    g = 1 - 1 / (.15 * (antes - cheio) + 1)                                  # o quanto a revelação clareia para o branco: devolve antes
    c = np.where(pico < comeca, t, ((t - cheio * g) / np.maximum(1 - g, 1e-6)).clip(0) * antes / cheio)
    menor = c.min(-1, keepdims=True)
    return c + np.where(menor < .04, np.sqrt(menor.clip(0) / 6.25) - menor, .04)
