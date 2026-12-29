"""TESTE · a luz da vitória (dono, 27/12: "a iluminação amarela e vermelha na hora que ganha precisa melhorar").
Antes eram faixas chapadas de amarelo e rosa, de beira dura, por cima do cenário inteiro. Agora são feixes de luz: larguras diferentes, beira macia, ouro perto da roda, rubi longe dela, e somem antes da borda da tela.
Duas folhas que giram em sentidos opostos (festa.css). Nada é desenhado em cima da roda nem do visor: a luz fica atrás da máquina.
uso: python -B luz.py  ->  roda-luz-ouro.webp, roda-luz-rubi.webp e roda-luz-numero.webp (atrás do ×N que salta da roda)"""
from pathlib import Path
import numpy as np
from PIL import Image
N, K = 840, 2; AQUI = Path(__file__).resolve().parent
RODA = .315                                                      # raio da roda aberta, em parte da folha: a luz nasce atrás dela


def suave(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def feixes(angulo, r, quantos, semente, fino, forte=(.6, 1), solto=.30):
    """cada feixe tem largura, força e alcance próprios e abre com a distância como luz de verdade. Devolve a força e quanto de cada ponto é miolo do feixe."""
    g = np.random.default_rng(semente); passo = 2 * np.pi / quantos; s, m = np.zeros_like(r), np.zeros_like(r)
    for i in range(quantos):
        c = i * passo + g.uniform(-solto, solto) * passo; w = passo * g.uniform(*fino); f = g.uniform(*forte); ate = g.uniform(.78, 1)
        d = np.abs((angulo - c + np.pi) % (2 * np.pi) - np.pi); some = 1 - suave(r, ate * .55, ate)
        s = np.maximum(s, f * some * (.80 * np.exp(-(d / w) ** 4) + .20 * np.exp(-(d / (w * 1.7)) ** 2))); m = np.maximum(m, f * some * np.exp(-(d / (w * .42)) ** 2))
    return s, m


def rampa(r, l):
    p = [q[0] for q in l]; return np.stack([np.interp(r, p, [q[1][c] for q in l]) for c in range(3)], -1)


def grava(nome, cor, alfa, n=N, q=88):
    a = np.dstack([cor, (alfa * 255).clip(0, 255)]); im = Image.fromarray((a + .5).astype('uint8'), 'RGBA').convert('RGBa').resize((n, n), Image.LANCZOS).convert('RGBA')
    im.save(AQUI / nome, quality=q, alpha_quality=90, method=6); print(nome, (AQUI / nome).stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    yy, xx = np.mgrid[:N * K, :N * K]; x, y = (xx + .5) / (N * K / 2) - 1, (yy + .5) / (N * K / 2) - 1; r, a = np.hypot(x, y), np.arctan2(x, -y)
    nasce = suave(r, RODA - .06, RODA + .03)
    s, m = feixes(a, r, 14, 7, (.17, .30))
    borda = rampa(r, [(0, (255, 214, 90)), (.36, (255, 206, 62)), (.55, (255, 176, 34)), (.80, (255, 128, 30)), (1, (244, 84, 46))]); centro = rampa(r, [(0, (255, 252, 222)), (.40, (255, 249, 200)), (.62, (255, 232, 134)), (1, (255, 186, 84))])
    grava('roda-luz-ouro.webp', borda + (centro - borda) * m[..., None], s * nasce)
    s, m = feixes(a, r, 9, 21, (.26, .40), (.75, 1), .22)
    borda = rampa(r, [(0, (232, 24, 66)), (.40, (232, 24, 66)), (.70, (196, 10, 62)), (1, (140, 4, 60))]); centro = rampa(r, [(0, (255, 96, 92)), (.45, (255, 72, 92)), (1, (222, 30, 84))])
    fundo = (1 - suave(r, .45, .95)) * .42                       # o ar em volta da roda fica rubi, e é sobre ele que o ouro acende
    grava('roda-luz-rubi.webp', borda + (centro - borda) * m[..., None], np.maximum(s * .82, fundo) * nasce)
    # atrás do número: miolo claro e feixes curtos, dentro da slot
    num = feixes(a, r, 16, 5, (.14, .24), (.6, 1), .22)[0]; miolo = 1 - suave(r, .10, .62)
    grava('roda-luz-numero.webp', rampa(r, [(0, (255, 253, 236)), (.30, (255, 240, 176)), (.55, (255, 208, 80)), (.80, (255, 150, 48)), (1, (244, 84, 52))]), np.maximum(miolo * .97, num * .85 * (1 - suave(r, .62, 1))), n=420)
