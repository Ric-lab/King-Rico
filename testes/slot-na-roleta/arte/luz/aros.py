"""Os círculos do piso viram luz (dono, 29/12: "os cenários têm círculos no chão, faça esses círculos serem luz que iluminam um pouco").

python aros.py [lugar ...]      sem lugar, todos menos Paris. Grava em ../cenas; precisa de `montar.mjs` rodado uma vez (o piso da Lua e o do Mediterrâneo saem de compose.py).

A luz entra na própria pintura, então não pesa nada no celular: a fita acesa no lugar do aro de ouro, o clarão curto em volta dela e o piso, que clareia perto e escurece longe com a cor dele.
Não é véu por cima (dono, 28/12): a luz multiplica a pedra, e o desenho do piso continua inteiro. O lugar dos aros é o de sempre (floor, em compose.py): é a régua dos botões, do SPIN e do visor.
A pintura sem luz é a do commit ANTES. Refez uma cena? Passe a pintura nova, ainda sem luz: python aros.py lugar=caminho.webp
"""
import inspect
import io
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent
RAIZ, CENAS = AQUI.parents[3], AQUI.parent / 'cenas'
ANTES = '61dc286'
W, H, TOPO, PE = 863, 1823, 900, 1322                                       # o quadro, onde o piso começa e onde as colunas pisam
AROS = ((.655, .0138, 1.), (.90, .0118, .88), (1.12, .0108, .74))     # raio e meia largura da fita no plano do piso, e quanta luz sai de cada uma: a mais forte é a dos botões
LUZ, BEIRA, MIOLO = '#ffab2b', '#ffc23c', '#fff8df'                         # o clarão, a beira e o meio da fita
FORCA = 1.4                                                                 # quanta luz sai dos aros: na V-118 era 1, com fita mais fina e sem quase clarão (dono, 29/12: "deixa a luz dos círculos um pouco mais forte")
CLARAO = .5                                                                 # o quanto o dourado se espalha em volta da fita
NOITE = 1300                                                                # Londres, Nova York e Egito: de que altura começa a folha que acende com a cidade
# O piso pintado já tinha um holofote no meio: (cor, força) de cada lugar. A luz agora sai dos aros, e ele quase some.
HOLOFOTE = {'egypt': ('#ffe0a0', .3), 'paris': ('#ffb8a8', .3), 'fuji': ('#ffb0a0', .3), 'great-wall': ('#ffe6a0', .3), 'taj-mahal': ('#ffe0b0', .3), 'moscow': ('#fff0c0', .3), 'rio': ('#fff2d8', .06),
            'dubai': ('#8f7bff', .24), 'sydney': ('#ffb070', .2), 'london': ('#ffffff', .3), 'new-york': ('#c8d0ff', .3), 'space': ('#ff9ae6', 0)}
JEITO = {n: dict(holofote=v) for n, v in HOLOFOTE.items()} | {
    'circus': {},
    'mediterranean': dict(sombra=.40, ganho=1.2, tinge=.5, frio=1., gelo=(.52, .64, 1.5), halo=1.3),
    'moon': dict(sombra=.40, ganho=1.9, tinge=.45, frio=.8, gelo=(.62, .70, 1.2), halo=1.3)}
# Até onde vai cada coluna, da beira da tela para dentro: (altura em que o degrau acaba, largura). A coluna não escurece com o piso; só o pé dela pega um pouco de luz. A direita é a esquerda espelhada.
COLUNA = {'circus': ((1316, 49), (PE, 52)), 'egypt': ((1243, 64), (1275, 69), (PE, 75)), 'paris': ((1262, 49), (PE, 62)), 'new-york': ((1262, 55), (1269, 70), (PE, 67)), 'fuji': ((1282, 58), (1300, 66), (PE, 76)),
          'great-wall': ((1290, 58), (PE, 66)), 'taj-mahal': ((1236, 57), (1276, 69), (PE, 75)), 'london': ((1256, 57), (1264, 63), (PE, 70)), 'moscow': ((1242, 50), (1266, 64), (PE, 67)), 'rio': ((1252, 57), (1262, 70), (PE, 66)),
          'mediterranean': ((1252, 62), (1268, 66), (1280, 78), (PE, 74)), 'dubai': ((1252, 62), (1262, 74), (PE, 71)), 'sydney': ((1258, 47), (1272, 54), (PE, 60)), 'moon': ((1262, 82), *((1262 + 6 * i, 30.5 + 2.5 * i) for i in range(1, 9)), (PE, 75)), 'space': ((1300, 61), (PE, 67))}

lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255


def sobe(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def plano(w, h):
    """Onde cada ponto da pintura cai no piso: a mesma perspectiva de floor, em compose.py."""
    k = w / W
    y0 = round(TOPO * k)
    y, x = np.mgrid[y0:h, 0:w].astype('f8')
    x, y = (x + .5) / k - .25, (y + .5) / k - .25
    v = 1000 / (y - 760)
    r = np.hypot((x - W / 2) / W * v, (v - 1.2425) * 2.87)
    return y0, k, x, y, r, np.hypot(np.gradient(r, axis=0), np.gradient(r, axis=1)) + 1e-9


def mascara(lugar, w, h):
    """1 onde é coluna, 0 onde é piso."""
    k, degraus = w / W, COLUNA[lugar]
    y, x = (np.arange(h) + .5) / k - .25, (np.arange(w) + .5) / k - .25
    ate = np.array([larga for _, larga in degraus] + [0])[np.searchsorted([acaba for acaba, _ in degraus], y, side='right')]
    return np.clip(ate[:, None] - np.minimum(x, W - x) + .5, 0, 1)


def acende(img, coluna, sombra=None, ganho=None, tinge=.30, halo=1., verniz=1., holofote=None, frio=None, gelo=(.74, .84, 1.12)):
    """img de 0 a 1. Devolve a pintura com os aros acesos e, para a folha da noite, até onde vai a luz deles."""
    h, w = img.shape[:2]
    y0, k, x, y, r, px = plano(w, h)
    chao, coluna, luz, beira, miolo = lin(img[y0:]), coluna[y0:], *(lin(rgb(c)) for c in (LUZ, BEIRA, MIOLO))
    # Piso claro escurece mais e ganha menos, senão a luz não aparece nele; e nele a sombra esfria, para o dourado aparecer.
    clareza = float((img[y0:][y > 1330] @ np.array([.299, .587, .114])).mean())
    sombra = np.interp(clareza, (.22, .45, .75), (.66, .58, .47)) if sombra is None else sombra
    ganho = np.interp(clareza, (.18, .30, .45, .75), (3.4, 2.7, 1.9, .95)) if ganho is None else ganho
    frio = np.interp(clareza, (.40, .70), (0, 1)) if frio is None else frio
    if holofote:
        cor, forca, sai = rgb(holofote[0]), holofote[1], .85
        foco = np.exp(-(((x - W / 2) / 330) ** 2 + ((y - 1560) / 200) ** 2))[..., None]
        base = (img[y0:] - cor * forca * .5 * foco ** 2 * sai) / (.72 + .5 * (foco * sai + .42 * (1 - sai))) * .93
        chao = lin((img[y0:] * coluna[..., None] + base * (1 - coluna[..., None])).clip(.002, 1))
    claridade, fita, meio = np.zeros_like(r), np.zeros_like(r), np.zeros_like(r)
    for raio, meia, quanta in AROS:
        d = np.abs(r - raio)
        claridade += quanta * (.66 / (1 + (d / .034) ** 2) + .29 * np.exp(-d / .15))
        largo = np.maximum(meia, px)                                          # no aro da frente sobra um friso de ouro de cada lado; lá longe a fita nunca fica mais fina que dois pontos
        a = np.clip((largo - d) / px + .5, 0, 1) * min(1, (.6 + .4 * quanta) * FORCA ** .5)
        fita, meio = np.maximum(fita, a), np.maximum(meio, np.clip(1.25 - 1.25 * (d / largo) ** 2, 0, 1) * a)
    entra = sobe(y, 1258, 1345) * (1 - coluna)                                # atrás da roda o piso fica como era
    claridade, fita, meio = claridade * entra, fita * entra, meio * entra
    n, e, escuro = fita[..., None], claridade[..., None], sobe(y, 1200, 1335)[..., None]
    tom = 1 - tinge + tinge * luz / luz.max() - frio * np.array([0, .05, .22])
    piso = chao * (1 - frio * (1 - np.array(gelo)) * escuro * np.clip(1 - 1.1 * e, 0, 1)) * (1 - (1 - sombra) * escuro + FORCA * ganho * e) * (1 + (tom - 1) * np.clip(e, 0, 1)) + .01 * luz * e
    pe = chao * (1 + .8 * np.exp(-np.clip(PE - y, 0, None) / 40)[..., None] * (1 - tinge + tinge * luz / luz.max()))      # a luz sobe um pouco pelos pés das colunas
    novo = piso * (1 - coluna[..., None]) + pe * coluna[..., None]
    borra = lambda sx, sy: cv2.GaussianBlur(fita.astype('f4'), (0, 0), sigmaX=sx * k, sigmaY=sy * k)[..., None]
    novo = novo + FORCA * halo * luz * (borra(1.7, 1.5) * .55 + borra(4.5, 3.6) * .5 + borra(12, 9) * CLARAO) + verniz * (chao * 1.76 + .04 * luz) * borra(5, 22)
    q = meio[..., None] / np.maximum(n, 1e-6)
    novo = novo * (1 - n) + (beira * (1 - q) + miolo * q) * n
    m = novo.max(2, keepdims=True)                                            # o que passa do branco clareia devagar, sem estourar a cor
    novo = novo / np.maximum(m, 1e-6) * np.where(m > .85, .85 + .15 * (1 - np.exp(-(m - .85) / .4)), m)
    fim = img.copy()
    fim[y0:] = srgb(novo.clip(0, 1))
    return fim.clip(0, 1), y0, 1 - (1 - fita) * (1 - np.clip(1.15 * FORCA * claridade, 0, .93))


def sem_holofote(nome, img, coluna):
    """Mediterrâneo e Lua: o holofote pintado estourava no branco e não dava para descontar. O piso é desenhado de novo sem ele, e o que veio depois (pés das colunas, acabamento) volta por cima."""
    fonte = RAIZ / 'work/slot-na-roleta/jogo/art-source/scenes'
    os.environ['ORIGEM'] = str(fonte)
    sys.path[:0] = [str(fonte), str(AQUI.parent)]
    import compose as c
    import fundos_novos as novos
    cores, desenho, jeito = {'mediterranean': (('#1c57b0', '#ffe9c6'), novos.meandro, dict(glow='#fff2d0', shine=.18, vein=.02)),
                             'moon': (('#8c86c8', '#f4f1ff'), novos.solo_lunar, dict(glow='#ffffff', shine=.16, vein=0))}[nome]
    codigo = inspect.getsource(c.floor)
    for de, para in (('lit = np.exp(-(((x - W / 2) / 330) ** 2 + ((y - 1560) / 200) ** 2))', 'lit = np.full_like(x, .16)'), ('(.8 + .4 * n[..., None])', '(.92 + .14 * n[..., None])')):
        assert de in codigo                                                  # as manchas do mármore também ficam mais fracas: na sombra elas viravam sujeira
        codigo = codigo.replace(de, para)
    liso = dict(vars(c))
    exec(codigo, liso)
    com = c.floor(np.zeros((H, W, 3)), TOPO, *cores, desenho(), mirror=0, **jeito)
    sem = liso['floor'](np.zeros((H, W, 3)), TOPO, *cores, desenho(), mirror=0, **{**jeito, 'shine': 0})
    novo = (sem + (img - com) * (1 - sobe(com.max(2, keepdims=True), .93, .985))).clip(0, 1)
    quanto = sobe(np.arange(H)[:, None, None], 1180, 1260) * (1 - coluna[..., None])
    return img * (1 - quanto) + novo * quanto


def pinta(lugar, de=None):
    if de is None:
        de = io.BytesIO(subprocess.run(['git', '-C', str(RAIZ), 'show', f'{ANTES}:testes/slot-na-roleta/arte/cenas/roda-{lugar}.webp'], capture_output=True, check=True).stdout)
    img = np.asarray(Image.open(de).convert('RGB')) / 255.
    coluna = mascara(lugar, *img.shape[1::-1])
    if lugar in ('mediterranean', 'moon'):
        img = sem_holofote(lugar, img, coluna)
    fim, y0, alcance = acende(img, coluna, **JEITO[lugar])
    folha = CENAS / f'roda-{lugar}.webp'
    peso = len(de.getvalue()) if isinstance(de, io.BytesIO) else Path(de).stat().st_size
    for q in range(88, 78, -2):                                               # a pintura acesa pesa o mesmo que a apagada
        Image.fromarray((fim * 255 + .5).astype('u1')).save(folha, quality=q, method=6)
        if folha.stat().st_size <= peso * 1.04:
            break
    print(f'{lugar}: {peso / 1024:.0f} KB antes, {folha.stat().st_size / 1024:.0f} KB com a luz (qualidade {q})')
    # De noite a cor da hora passa por cima do piso inteiro (cidade, em vida.mjs) e apagava os aros. Esta folha é o mesmo piso aceso, só até onde a luz chega: ela entra por cima da cor da hora.
    if lugar in ('london', 'new-york', 'egypt'):
        k = img.shape[1] / W
        y = round(NOITE * k)
        a = np.clip((alcance[y - y0:] - .04) / .96, 0, 1) * sobe(np.arange(img.shape[0] - y), 0, 24 * k)[:, None]
        folha = CENAS / f'roda-aros-{lugar}.webp'
        Image.fromarray((np.dstack([fim[y:], a]) * 255 + .5).astype('u1'), 'RGBA').save(folha, quality=76, alpha_quality=70, method=6)
        print(f'{lugar}, de noite: {img.shape[1]} x {img.shape[0] - y}, {folha.stat().st_size / 1024:.0f} KB')


if __name__ == '__main__':
    for pedido in sys.argv[1:] or [lugar for lugar in JEITO if lugar != 'paris']:      # Paris já sai acesa de arte/paris/gerada.py
        pinta(*pedido.split('='))
