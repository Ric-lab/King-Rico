"""Os seis lugares que a prévia não tem: Rio de Janeiro, Mediterrâneo (Acrópole e Coliseu), Dubai, Sydney, Lua e Espaço.

Quem chama é fundos.py, que empresta as ferramentas (água, rua, piso, cola); as peças saem de novas/<lugar>.py. As regras são as mesmas:
chão do próprio lugar embaixo de cada peça, embaixo da roda só o piso do jogo, construção de traço simples e bicho pequeno e longe.
"""
import json

import cv2
import numpy as np
from PIL import Image, ImageDraw

import compose as c
import saturno
import terra
from compose import H, W, lay_clouds, orb, over, ramp, rgb, smooth, stars, xx, yy
from fundos import FUNDO, INTEIRA, agua, chao, coberta, cola, liso, monte, moved, piso, riscos, rua


def serra(img, crista, cor, bruma, ate):
    """Montanha lisa ao longe: a silhueta e a bruma que sobe do pé."""
    linha = cv2.GaussianBlur(np.interp(np.arange(W), *zip(*crista)).astype('float32')[None], (0, 0), 9, borderType=cv2.BORDER_REPLICATE)
    return over(img, ramp([(float(linha.min()), cor), (ate, bruma)], yy), np.clip(yy - linha + .5, 0, 1) * (yy <= ate))


def largo(img, y0, tons, junta, forca=.5, ate=1.):
    """Praça de pedra: beira clara e lajes que fogem para longe. ate: a parte do quadro que ela ocupa."""
    t = (yy - y0).clip(0)
    fuga = (xx - 431.5) / (t + 90)
    juntas = np.minimum(np.abs(fuga * 3 - np.round(fuga * 3)) / 3 * (t + 90) / np.hypot(1, fuga), np.abs(t - 12 - 30 * np.round((t - 12) / 30).clip(0)))
    pedra = over(ramp([(y0, tons[0]), (y0 + 90, tons[1]), (FUNDO, tons[2])], yy), rgb(junta), np.clip(1.2 - juntas, 0, 1) * forca)
    return over(img, pedra, np.clip(yy - y0 + .5, 0, 1) * ate)


def mastro(img, x, y, pe):
    """Mastro com a bola dourada na ponta; o pano balança em vida.mjs."""
    img = over(img, ramp([(y, '#fff6e0'), (pe, '#c9b49a')], yy), np.clip(1.5 - np.abs(xx - x), 0, 1) * (yy > y) * (yy < pe))
    return over(img, rgb('#f2b430'), np.clip(3.1 - np.hypot(xx - x, yy - y), 0, 1))


# Rio de Janeiro: de um lado o Pão de Açúcar com o bondinho e, na frente, os Arcos da Lapa com a rosa dos ventos no chão da praça; do outro a praia, com os guarda-sóis
# na areia e o Corcovado e o Cristo pequenos lá no fundo. Embaixo, o calçadão de Copacabana.
BAIA, LARGO = 338, 412                                                  # a linha da água e onde a praça começa
CRISTO, ARCOS = (648, 249, 60), (-22, 339, 527)                         # meio, pé e altura; canto e largura
BONDINHO = ((97, 272), (214, 206.5))                                  # as duas bocas por onde o cabo entra: Morro da Urca e Pão de Açúcar
ROSA, BRASIL = (125, 488, 55), (748, 294, 440)                          # meio e raio da rosa dos ventos; mastro da bandeira na areia: x, ponta e pé
FIM_DOS_ARCOS = 505, 449                                                # o pé do último pilar, atrás do King: dali para a direita é praia
ORLA = [(0, 480), (420, 480), (480, 408), (560, 398), (640, 391), (700, 386), (760, 382), (863, 379)]       # onde a água encontra a areia; à esquerda ela passa por trás dos Arcos
BARRACAS = (('verde', 716, 450), ('rosa', 777, 446), ('laranja', 631, 454), ('azul', 670, 478), ('vermelho', 754, 540))       # guarda-sóis, do mais longe para o mais perto: cor, x e pé
CADEIRAS = (('amarelo', 691, 480), ('azul', 779, 554))
ESPUMA = (505, 364, 302, 54)                                            # a faixa em que a espuma vai e vem, do fim dos Arcos até a coluna: x, y, largura e altura


def calcadao(raio=.15, longo=1.5, n=3):
    """O calçadão de Copacabana visto de frente: ele cruza a tela de um lado ao outro, com a praia atrás. Cada beira é uma fila de meias-luas, uma para
    cima e outra para baixo, e a faixa seguinte repete a mesma beira um raio adiante; por isso a preta e a branca se encaixam, largas na curva e
    finas na passagem (desenho conferido em Waintraub, PUC-Rio, 2012). longo: quanto a meia-lua se estica para o fundo, para não ficar achatada demais."""
    passos = (np.arange(n) + .5) / n - .5                                # várias amostras por ponto: a beira sai lisa
    def f(u, v):
        (uy, ux), (vy, vx) = np.gradient(u), np.gradient(v)
        tom = np.zeros_like(u)
        for a in passos:
            for b in passos:
                s, t = (u + a * uy + b * ux) / raio + 1, (v + a * vy + b * vx) / (raio * longo)
                meia = np.floor(s / 2)
                beira = np.sqrt((1 - (s - 2 * meia - 1) ** 2).clip(0)) * np.where(meia % 2 == 0, 1, -1)
                tom += np.floor(t - beira) % 2
        return np.zeros_like(u), tom / n ** 2
    return f


def rosa_dos_ventos(img, x, y, r):
    """Rosa dos ventos em pedra no chão da praça: oito pontas de duas cores dentro de um anel, deitada na mesma perspectiva das lajes."""
    S, m = 4, 14
    x0, y0, w, h = int(x - r * 1.2 - m), int(y - r * .6 - m), int(2.4 * r + 2 * m), int(1.2 * r + 2 * m)
    v, u = np.mgrid[y0 * S:(y0 + h) * S, x0 * S:(x0 + w) * S] / S
    longe, perto = y - LARGO + 90, v - LARGO + 90                          # quanto o ponto está abaixo do horizonte da praça
    foge = x + (431.5 - x) * .5                                          # foge para o meio da praça, mas menos que as lajes: a estrela não entorta
    a, b = ((u - foge) / perto - (x - foge) / longe) * longe / r, (longe / perto - 1) * longe / (.45 * r)
    q, ang = np.hypot(a, b), np.arctan2(a, b)                            # 0 = norte, para longe de quem olha
    cor = np.zeros((*q.shape, 3)) + rgb('#fff4dc')
    pinta = lambda onde, c: cor.__setitem__(onde, rgb(c))
    pinta(q > .86, '#22345f')
    pinta((q > .8) & (q < .86), '#f2b43a')
    for pontas, giro, comprido, largo_, (luz, sombra) in ((4, np.pi / 4, .66, .2, ('#ff8a3c', '#d2401f')), (4, 0, .8, .2, ('#4a8fe8', '#1b3a88'))):
        passo = 2 * np.pi / pontas
        d = (ang - giro + passo / 2) % passo - passo / 2
        px, py = q * np.sin(np.abs(d)), q * np.cos(d)                    # cada ponta é uma pipa: larga perto do meio, fina no fim
        dentro = np.where(py < largo_, px < py, px < largo_ * (comprido - py) / (comprido - largo_))
        pinta(dentro & (d >= 0), sombra)
        pinta(dentro & (d < 0), luz)
    pinta(q < .085, '#fff4dc')
    pinta(q < .055, '#d8392f')
    alfa = np.clip((1 - q) * r * S * .5 + .5, 0, 1)
    pedaco = np.dstack([cor * alfa[..., None], alfa]).reshape(h, S, w, S, 4).mean((1, 3))
    recorte = img[y0:y0 + h, x0:x0 + w]
    img[y0:y0 + h, x0:x0 + w] = recorte * (1 - pedaco[..., 3:]) + pedaco[..., :3] * .97
    return img


def bruma(img, arquivo, x, y, w, cor, quanto):
    """Cola um recorte que está ao longe, com a cor puxada para a da bruma."""
    alfa = 1 - (cola(np.ones((H, W, 3)), arquivo, x, y, w) - cola(np.zeros((H, W, 3)), arquivo, x, y, w)).mean(2)      # onde a peça está
    return over(cola(img, arquivo, x, y, w), rgb(cor), alfa * quanto)


def orla():
    """Altura da beira d'água em cada coluna do quadro, com a mesma suavidade que chao() dá à areia."""
    return cv2.GaussianBlur(np.interp(np.arange(W), *zip(*ORLA)).astype('float32')[None], (0, 0), 30, borderType=cv2.BORDER_REPLICATE)[0]


def praia(img):
    """A areia e o raso: a água clareia perto da beira, quebra em duas ondinhas e molha a areia. A espuma da frente se mexe em vida.mjs."""
    beira = orla()[None]
    mar = beira - yy
    img = over(img, rgb('#a4f0de'), np.exp(-(mar.clip(0) / 17) ** 1.4) * (mar > 0) * .8)
    for longe, grossa, forca in ((15, 1.5, .8), (29, 1.1, .55)):
        crista = longe + 1.6 * np.sin(xx / 23 + longe) + .8 * np.sin(xx / 9.5 + longe * 2)
        falha = np.clip(.62 + .8 * np.sin(xx / 31 + longe * 1.7), 0, 1)     # a onda não quebra inteira de uma vez
        img = over(img, rgb('#f4fffb'), np.clip(grossa - np.abs(mar - crista) + .3, 0, 1) * falha * forca)
        img = over(img, rgb('#1788ae'), np.clip(1 - np.abs(mar - crista + grossa + 1.2) / 2, 0, 1) * falha * forca * .35)
    img = chao(img, (ORLA, '#fff0c4', '#f3ca80', 250, 5))
    return over(img, rgb('#cf9c62'), np.exp(-((yy - beira - 2).clip(0) / 6.5) ** 2) * np.clip(yy - beira + .5, 0, 1) * .55)      # areia molhada


def espuma(f=2, S=4):
    """A beira da onda: um véu de água clara com a renda branca na ponta. Fica furada onde passa o mastro, que está na frente dela."""
    x0, y0, w, h = ESPUMA
    y, x = np.mgrid[:h * f * S, :w * f * S] / (f * S) + np.array([y0, x0])[:, None, None]
    renda = 1.5 * np.sin(x / 8.3) + 1.1 * np.sin(x / 3.7 + 1) + .5 * np.sin(x / 1.9 + 2)
    d = y - np.interp(x, np.arange(W), orla()) - renda                    # acima de zero já é areia
    grossa = 3.6 + 1.3 * np.sin(x / 11 + 2) + .8 * np.sin(x / 4.3)
    veu = np.exp(-(-d).clip(0) / 8) * (d < 1) * .55
    branca = np.clip(1.4 - np.abs(d + grossa / 2) / (grossa / 2), 0, 1)
    rastro = np.clip(1.1 - np.abs(d + 10.5 + .7 * renda) / .9, 0, 1) * np.clip(.5 + np.sin(x / 13), 0, 1) * .7
    sombra = np.exp(-((d - 1) / 2.2) ** 2) * (d > 0) * .4
    cor, a = np.zeros((*d.shape, 3)) + rgb('#9a6a3a'), sombra
    for tom, quanto in (('#c4f5e8', veu), ('#ffffff', np.maximum(branca, rastro))):
        total = quanto + a * (1 - quanto)
        cor = (rgb(tom) * quanto[..., None] + cor * (a * (1 - quanto))[..., None]) / np.maximum(total, 1e-6)[..., None]
        a = total
    a = a * np.clip(np.abs(x - BRASIL[0]) - 2, 0, 1) * np.clip((y - y0) / 6, 0, 1)
    pedaco = np.dstack([cor * a[..., None], a]).reshape(h * f, S, w * f, S, 4).mean((1, 3))
    pedaco[..., :3] /= np.maximum(pedaco[..., 3:], 1e-6)
    return Image.fromarray((pedaco.clip(0, 1) * 255 + .5).astype('uint8'))


def planta(img, arquivo, x, pe, k, largura=3., sobra=.16):
    """Finca uma peça da praia: x e pé no quadro, k = pontos por metro; o recorte tem 3 m de largura e 16 cm embaixo do pé."""
    alto = largura * 280 / 300
    return cola(img, arquivo, x - largura * k / 2, pe - (alto - sobra) * k, largura * k)


def rio(png, d, e):
    img = ramp([(0, '#0f8fdc'), (120, '#2fb0ee'), (220, '#7fd3f0'), (300, '#d2efe2'), (BAIA, '#ffe6b4'), (1300, '#ffd49a')], yy)
    img = lay_clouds(img, [(-60, -40, 980, 420, False, .85)], '#ffffff', '#ffd9b0')
    img = serra(img, [(0, 306), (60, 292), (130, 312), (250, 304), (330, 284), (400, 300), (470, 280), (560, 296), (863, 290)], '#86c0de', '#cfe8e4', BAIA)
    img = bruma(img, png('corcovado'), 440, 236, 424, '#a9d6e6', .38)
    img = c.place(img, png('cristo'), CRISTO[2], *CRISTO[:2])
    img = bruma(img, png('cidade'), 440, 300, 424, '#cfe8ee', .18)
    img = cola(img, png('pao'), 0, 190, 340)
    for atras in (1, 0):                                                 # os dois cabos do bondinho, com a barriga que o peso faz
        (x0, y0), (x1, y1) = BONDINHO
        q = ((xx - x0) / (x1 - x0)).clip(0, 1)
        fio = y0 + (y1 - y0) * q + 9 * q * (1 - q) - 7.5 * atras
        img = over(img, rgb('#33405f'), np.clip(1.5 - np.abs(yy - fio) * .85, 0, 1) * (xx > x0 - 6) * (xx < x1 + 6) * (.6 if atras else .95))
    img = agua(img, BAIA, [(BAIA, '#8fe0e0'), (366, '#33b9d6'), (LARGO, '#1d9ccb'), (900, '#1789bd')], '#f2fffb', '#0f7fb0', .55, 90)
    img = praia(img)
    x, y = FIM_DOS_ARCOS
    guia = x + (yy - y) * .4                                             # a praça acaba numa guia que fica atrás do King e da roda
    img = over(img, rgb('#a9743e'), np.exp(-((xx - guia - 7).clip(0) / 5) ** 1.5) * .5 * (yy > LARGO))
    img = largo(img, LARGO, ('#f3d8b6', '#e6c19a', '#d9ab80'), '#a97a5c', ate=np.clip(guia - xx + .5, 0, 1))
    img = over(img, ramp([(y, '#fff3dc'), (y + 90, '#f0dcbc')], yy), np.clip(4 - np.abs(xx - guia - 3.5), 0, 1) * (yy > LARGO))
    img = rosa_dos_ventos(img, *ROSA)
    pe = ARCOS[1] + 109
    img = over(img, rgb('#8a5a50'), np.exp(-((yy - pe + 5).clip(0) / 8) ** 1.3) * (yy > pe - 8) * (xx < FIM_DOS_ARCOS[0]) * .45)      # sombra no pé dos Arcos
    img = cola(img, png('arcos'), *ARCOS)
    metro = lambda pe: .19 * (pe - BAIA)                                 # tudo na areia tem o tamanho da distância
    x, _, pe = BRASIL
    img = monte(img, x + 9, pe - 1, 11, 2.4, ('#b5793f', '#b5793f'), .5, 1)
    img = mastro(img, *BRASIL)
    img = monte(img, x, pe, 5.5, 2.6, ('#fff0c4', '#e9bf78'))
    for cor, x, pe in BARRACAS:
        k = metro(pe)
        img = monte(img, x + .55 * k, pe - .06 * k, 1.05 * k, .22 * k, ('#b5793f', '#b5793f'), .5, .05 * k)
        img = planta(img, png(f'guardasol-{cor}'), x, pe, k)
    for cor, x, pe in CADEIRAS:
        k = metro(pe)
        img = monte(img, x + .1 * k, pe - .04 * k, .42 * k, .1 * k, ('#a56a36', '#a56a36'), .5, .04 * k)
        img = planta(img, png(f'cadeira-{cor}'), x, pe, k)
    return piso(img, c.layer(png, 'frame'), '#1d1f27', '#eee5d4', calcadao(), fundo=1000, glow='#fff2d8', shine=.06, vein=.03)


# Mediterrâneo: "acrópole e coliseu, sim, 2 países no mesmo" (dono). Os dois de pé no mesmo cais, que vai de coluna a coluna, com o mar na frente (POR-QUE-FUNCIONA.md):
# o Coliseu inteiro de um lado; do outro o Partenon no alto da escadaria, com as casas brancas no pé. Pedra quente contra céu azul; o acento é o azul e branco da Grécia.
BANDEIRAS, MASTROS = ((110, 226), (591, 168)), (292, 322)                # o alto de cada mastro (Itália e Grécia) e onde ele se apoia
COLISEU, CAIS = (174, 453), 474                                          # meio e pé; onde a praça acaba e começa a água


def meandro(casa=.044):
    """Faixas de mosaico grego: a chave de ângulos retos correndo entre dois filetes, em azul no mármore branco."""
    chave = ['111111', '000000', '111110', '100010', '101110', '100000', '111111', '000000', '111111'] + ['000000'] * 19
    d = 1 - np.array([[int(k) for k in fila] for fila in chave], 'float32')
    n, (h, w) = 12, d.shape
    alto = cv2.GaussianBlur(np.pad(np.kron(d, np.ones((n, n), 'float32')), n, mode='wrap'), (0, 0), 1.2)
    def f(u, v):
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        x, y = ((np.mod(k / casa, m) * n + n - .5).astype('float32') for k, m in ((u, w), (-v, h)))
        tom = cv2.remap(alto, x, y, cv2.INTER_LINEAR)
        perto = np.clip(1.6 - px / casa * 1.6, 0, 1)                     # longe demais para ler: vira a média
        return np.zeros_like(u), .04 + 1.18 * (d.mean() + (tom - d.mean()) * perto)       # passa de 1 de propósito: o piso escurece longe da luz, e a pedra clara virava cimento
    return f


def mediterranean(png, d, e):
    img = ramp([(0, '#0a49bd'), (110, '#1b74e2'), (230, '#3f9df2'), (340, '#74c0fa'), (430, '#a9defc'), (1300, '#a9defc')], yy)
    img = lay_clouds(img, [(-60, -30, 980, 400, True, .8), (-160, 70, 1100, 360, False, .35)], '#ffffff', '#cfe6fb')
    mar = 398
    img = serra(img, [(0, 372), (90, 366), (190, 352), (300, 326), (400, 316), (500, 336), (600, 362), (863, 372)], '#6fa9e4', '#a4d0f4', mar)      # uma ilha só, ao longe, num tom
    img = agua(img, mar, [(mar, '#7fd2ee'), (430, '#4cbde0'), (900, '#2f9ed4')], '#f4feff', '#1467b0', .3, 60)
    x, pe = COLISEU
    beira = 438                                                          # onde a praça começa, atrás dos monumentos
    praca = np.clip(yy - beira + .5, 0, 1) * np.clip(CAIS - yy + .5, 0, 1)
    longe = (yy - beira + 60).clip(1)
    fuga = (xx - 431.5) / longe
    juntas = np.clip(1.1 - np.minimum(np.abs(fuga * 3 - np.round(fuga * 3)) / 3 * longe, np.abs(yy - pe - 8)), 0, 1)
    img = over(img, over(ramp([(beira, '#f3cfa0'), (CAIS, '#ffeac6')], yy), rgb('#cf9f72'), juntas * .45), praca)
    img = over(img, *moved(png, 'pinheiros', INTEIRA))
    img = monte(img, x + 16, pe, 126, 9, ['#a0603c', '#a0603c'], .5, 4)
    img = cola(img, png('coliseu'), x - 145, pe - 220, 290)
    img = monte(img, 706, 454, 170, 7, ['#a0603c', '#a0603c'], .5, 3)
    img = over(img, *moved(png, 'acropole', INTEIRA))
    for (u, v), base in zip(BANDEIRAS, MASTROS):
        img = mastro(img, u, v, base)
    # A beira do cais, de lado a lado: pedra clara em cima, um friso azul e a parede na sombra. O mar começa nela.
    img = agua(img, CAIS + 13, [(CAIS + 13, '#35bfdc'), (540, '#23a3dc'), (650, '#1c80cf'), (900, '#1a62b6')], '#eefcff', '#1258a6', 0)
    img = over(img, ramp([(CAIS - 3, '#fffaf0'), (CAIS + 2, '#ffe9c8'), (CAIS + 2.5, '#2a6fdc'), (CAIS + 6, '#1f5cc4'), (CAIS + 6.5, '#e2ae7c'), (CAIS + 13, '#a86a50')], yy), np.clip(yy - CAIS + 3.5, 0, 1) * np.clip(CAIS + 13.5 - yy, 0, 1))
    img = over(img, rgb('#0d4488'), np.exp(-((yy - CAIS - 13).clip(0) / 9) ** 1.2) * (yy > CAIS + 13) * .45)
    return piso(img, c.layer(png, 'frame'), '#1c57b0', '#ffe9c6', meandro(), glow='#fff2d0', shine=.18, vein=.02)


# Dubai à noite, "meio cassino, brilhante, luzes, grandioso" (dono): de um lado o Atlantis The Palm, o hotel do arco gigante aberto para o céu, todo aceso; do outro o Burj Khalifa
# e o Burj Al Arab, o hotel em vela. Ouro contra azul-violeta, com turquesa de acento; tudo de pé no mesmo passeio, de coluna a coluna, com o lago das fontes na frente (POR-QUE-FUNCIONA.md).
BEIRA = 502                                                              # onde o passeio acaba e começa o lago


def arabesco(size=.5):
    """Estrela de oito pontas e cruz no mármore azul-noite, tom sobre tom como nos pisos de Paris e do Fuji: em fio de ouro ela brigava com os botões."""
    def f(u, v):
        a, b = np.abs((u / size) % 1 - .5), np.abs((v / size) % 1 - .5)
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        estrela = np.minimum(np.maximum(a, b), (a + b) / 1.4142)
        fio = lambda r, meia: np.clip((meia - np.abs(estrela - r) * size) / px + .5, 0, 1)
        miolo = np.clip((.075 - estrela) * size / px + .5, 0, 1)
        perto = np.clip(1.6 - px * 330, 0, 1)                            # lá longe o fio some, em vez de virar chuvisco
        return np.zeros_like(u), np.clip(np.maximum(np.maximum(fio(.335, .0052), fio(.17, .0036)), miolo) * .62 * perto + np.where(estrela < .335, .0, .09), 0, 1)
    return f


def lago(img, y0, tons, longe=190):
    """Água parada de noite: as luzes da margem descem em riscos largos e macios, cortados por ondinhas deitadas."""
    sorte = np.random.default_rng(6)
    def ruido(sx, sy, w=W):
        n = cv2.GaussianBlur(sorte.normal(size=(H, w)).astype('float32'), (0, 0), sigmaX=sx, sigmaY=sy)
        return ((n - n.mean()) / n.std()).astype('float32')
    t = (yy - y0).clip(0)
    treme = ruido(.1, 3, 1) * (.8 + t * .012)
    y = (y0 - 1 - t * .95).clip(0, H - 1).astype('float32')
    luz = cv2.remap(cv2.GaussianBlur(img.astype('float32'), (0, 0), sigmaX=4, sigmaY=20), (xx + treme).clip(0, W - 1).astype('float32'), y, cv2.INTER_LINEAR)
    onda = smooth(-1.2, 1.2, ruido(52, 1.9))
    fundo = ramp(tons, yy)
    agua = fundo + (luz * 1.12 - fundo) * (np.exp(-t / longe) * (.66 + .34 * onda))[..., None]
    agua = over(agua.clip(0, 1), rgb('#0c0a3c'), (1 - onda) * np.exp(-t / 300) * .22)
    return np.where((t > 0)[..., None], agua, img)


def dubai(png, d, e):
    img = ramp([(0, '#060830'), (110, '#131668'), (220, '#2a1f98'), (320, '#5a2aac'), (400, '#a03fae'), (450, '#e2688f'), (472, '#ffb066'), (1300, '#ffb45a')], yy)
    img = stars(img, 250, 150, 9)
    for x, y, rx, ry, cor, forca in ((170, 470, 260, 190, '#ff9a3a', .4), (650, 470, 190, 300, '#7b8bff', .3)):       # o clarão dos dois lados
        img = over(img, rgb(cor), np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2) * 1.6) * forca)
    img = png.away(img)                                                  # os holofotes e os fogos passam aqui, atrás dos prédios
    img = over(img, *moved(png, 'predios', INTEIRA))
    img = over(img, rgb('#e0609a'), np.exp(-((yy - 470) / 46) ** 2) * .5)       # a luz da rua sobe no pé da cidade
    img = over(img, *moved(png, 'vela', INTEIRA))
    img = over(img, *moved(png, 'khalifa', INTEIRA))
    pe = 464
    t = (yy - pe).clip(0)                                                # o passeio de pedra clara, iluminado, em que tudo pisa
    longe = t + 60
    fuga = (xx - 431.5) / longe
    juntas = np.clip(1.1 - np.minimum(np.abs(fuga * 3 - np.round(fuga * 3)) / 3 * longe / np.sqrt(1 + fuga ** 2), np.minimum(np.abs(t - 9), np.abs(t - 22))), 0, 1)
    img = over(img, over(ramp([(pe, '#8a4a7c'), (pe + 14, '#c9825f'), (BEIRA, '#f0b56a')], yy), rgb('#6a2f6a'), juntas * .4), np.clip(yy - pe + .5, 0, 1) * np.clip(BEIRA - yy + .5, 0, 1))
    img = monte(img, 174, 468, 160, 7, ['#4a1a4a', '#4a1a4a'], .55, 3)
    img = over(img, *moved(png, 'atlantis', INTEIRA))
    img = over(img, *moved(png, 'palmeiras', INTEIRA))
    img = lago(img, BEIRA + 9, [(BEIRA, '#2c1c7c'), (590, '#1d1668'), (760, '#161257'), (900, '#120f4c')])
    for cor, jatos in zip(('#6fe9ee', '#ffd25a'), JATOS):                # o clarão das fontes na água
        for x in jatos:
            img = over(img, rgb(cor), np.exp(-(((xx - x) / 7) ** 2 + ((yy - LAGO) / np.where(yy < LAGO, 3, 34)) ** 2)) * .42)
    img = over(img, ramp([(BEIRA - 1, '#fff0b8'), (BEIRA + 2, '#ffc24a'), (BEIRA + 4, '#a8562e'), (BEIRA + 11, '#4a1f58')], yy), np.clip(yy - BEIRA + 2, 0, 1) * np.clip(BEIRA + 11 - yy, 0, 1))
    return piso(img, c.layer(png, 'frame'), '#1f1a70', '#7f6cff', arabesco(), glow='#8f7bff', shine=.24, vein=.02)


# Sydney, "Opera de sydney e cangurus" (dono): um lugar só, a baía vista da margem de terra vermelha. A Harbour Bridge passa atrás do King, de um lado ao outro, a Ópera fica à direita,
# branca contra o azul, e os cangurus estão do lado de cá, no mesmo chão que atravessa a tela inteira (POR-QUE-FUNCIONA.md).
BAIA, TERRA = 400, 488                                                   # onde a água encontra a margem de lá e onde começa a margem de cá
MAE, PLACA = (102, 530, 1.85), (752, 546, 1.04)                          # a mãe canguru e a placa: x, pé e tamanho
REMENDO = [36, 370, 158, 550]                                            # o chão e a água atrás da mãe: vai por baixo dela quando ela se mexe


def telhas(size=.42):
    """Telhas em V, como as que cobrem as velas da Ópera, quase tom sobre tom: o piso não disputa com os botões."""
    def f(u, v):
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        largo = size * 1.7
        t = np.abs((u / largo) % 1 - .5)
        k = v / size - t * 1.15
        d = np.abs(k * 2 - np.round(k * 2)) / 2 * size * .8
        dobra = np.minimum(t, .5 - t) * largo
        perto = np.clip(1.6 - px * 260, .25, 1)
        return np.clip((.0035 - np.minimum(d, dobra + .0012)) / px + .5, 0, 1) * .4 * perto, .5 + np.where(np.floor(k * 2) % 2 == 0, -.2, .2) * perto
    return f


def placa(png):
    """A placa amarela já com o canguru preto no meio."""
    im, bicho = (Image.open(png(n)).convert('RGBA') for n in ('placa', 'vulto-00'))
    bicho = bicho.crop(bicho.getbbox())
    w = round(im.width * .4)
    a = bicho.resize((w, round(w * bicho.height / bicho.width)), Image.LANCZOS).getchannel('A')
    im.paste((42, 36, 48, 255), (im.width // 2 - a.width // 2, round(im.height * 40 / 134) - a.height // 2), a)
    im.save(png('placa-pronta'))
    return im


def sydney(png, d, e):
    img = ramp([(0, '#0b5fd0'), (120, '#1e86ec'), (230, '#46a9f8'), (310, '#93d3fa'), (355, '#ffe6bd'), (BAIA, '#ffcf96'), (1300, '#ffcf96')], yy)
    img = lay_clouds(img, [(-60, -50, 980, 400, False, .75), (-200, 90, 1100, 340, True, .3)], '#ffffff', '#cfe4fb')
    img = serra(img, [(0, 380), (80, 374), (160, 382), (260, 376), (360, 368), (470, 378), (560, 374), (863, 364)], '#5f8fc9', '#c9c3d6', BAIA)
    img = agua(img, BAIA, [(BAIA, '#a8ecdf'), (430, '#3cc6da'), (490, '#1aa6cf'), (900, '#0f7fb8')], '#f4fffb', '#0b6fa6', .3, 60)      # antes da ponte: o reflexo do aço suja a água
    img = monte(img, 101, BAIA + 4, 36, 4, ['#0b6fa6', '#0b6fa6'], .5, 1.6)
    img = over(img, *moved(png, 'ponte', INTEIRA))
    cais = 438                                                           # a sombra do cais da Ópera na água
    img = over(img, rgb('#0a5f92'), np.exp(-((yy - cais).clip(0) / 8) ** 1.2) * (yy > cais - 2) * np.clip(xx - 431, 0, 1) * .5)
    img = over(img, *moved(png, 'opera', INTEIRA))
    # A margem de cá, de coluna a coluna: duas ondas de terra vermelha, como as dunas do Egito.
    img = chao(img, ([(0, TERRA - 2), (90, TERRA + 3), (200, TERRA - 2), (330, TERRA + 2), (520, TERRA - 2), (660, TERRA + 3), (780, TERRA - 3), (863, TERRA)], '#ffc06a', '#e07a3c', 120, 4),
               ([(0, 512), (60, 519), (130, 534), (220, 548), (431, 552), (640, 546), (730, 532), (800, 516), (863, 508)], '#f39a4c', '#bf5328', 170, 9))
    x, y, k = PLACA
    placa(png)
    img = monte(img, x - 2, y, 16, 3.5, ['#8a3a22', '#8a3a22'], .55, 2)
    img = cola(img, png('placa-pronta'), x - 42 * k, y - 130 * k, 84 * k)
    x, y, k = MAE
    img = monte(img, x - 4, y - 2, 52, 8, ['#8a3a22', '#8a3a22'], .55, 3)
    if getattr(png, 'mae', True):
        img = cola(img, png('mae-00'), x - 50 * k, y - 84 * k, 84 * k)
    return piso(img, c.layer(png, 'frame'), '#a23a1e', '#cc6434', telhas(), glow='#ffb070', shine=.2, vein=.03)


# México, "Chichén Itzá" (rascunho fora do jogo; a cena 14 é a Lua): a pirâmide de Kukulkán à direita, dourada, e a igreja rosa de San Miguel de Allende à esquerda, contra o céu turquesa. As duas pisam na mesma
# praça de pedra; na frente passa um canal como os de Xochimilco, com as trajineras, e do lado de cá a praça continua (POR-QUE-FUNCIONA.md).
PRACA, MARGEM, AGUA, BEIRINHA = 432, 470, 483, 566                       # onde a praça de lá começa e acaba, onde a água encosta no muro e onde começa a praça de cá


def mata(img, y0, cor, bruma, ate, semente=3, alto=(12, 30)):
    """A selva ao longe, num tom só: copas redondas em fila, sem uma árvore que se destaque."""
    sorte = np.random.default_rng(semente)
    topo = np.full(W, float(ate))
    x, linha = -20., np.arange(W)
    while x < W + 20:
        r = sorte.uniform(11, 21)
        sobe = y0 - sorte.uniform(*alto)
        topo = np.minimum(topo, np.where(np.abs(linha - x) < r, sobe - np.sqrt((r * r - (linha - x) ** 2).clip(0)) * .62 + r * .62, ate))
        x += r * sorte.uniform(.55, .95)
    topo = cv2.GaussianBlur(topo.astype('float32')[None], (0, 0), 1.1)
    return over(img, ramp([(y0 - alto[1] - 8, cor), (ate, bruma)], yy), np.clip(yy - topo + .5, 0, 1) * (yy <= ate))


def losangos(casa=.082, n=3):
    """Losangos em degraus, um dentro do outro, como nos tapetes zapotecas de Oaxaca; o menor fica embaixo do SPIN."""
    passos = (np.arange(n) + .5) / n - .5
    def f(u, v):
        (uy, ux), (vy, vx) = np.gradient(u), np.gradient(v)
        tom = np.zeros_like(u)
        for a in passos:
            for b in passos:
                s, t = (u + a * uy + b * ux) / casa, (v + a * vy + b * vx) / casa
                d = np.abs(np.floor(s + .5)) + np.abs(np.floor(t + .5))
                tom += np.array([.56, .1, .32, .1])[(d // 2 % 4).astype(int)]      # cada degrau tem duas casas: com uma só virava xadrez
        return np.zeros_like(u), tom / n ** 2
    return f


def mexico(png, d, e):
    img = ramp([(0, '#0787ad'), (110, '#12aec4'), (220, '#5bd3d0'), (310, '#bdeed2'), (375, '#ffeec0'), (PRACA, '#ffcf9c'), (1300, '#ffcf9c')], yy)
    img = lay_clouds(img, [(-60, -10, 980, 400, False, .9), (-200, 120, 1100, 330, True, .5)], '#ffe9ec', '#ff9cc4')
    img = mata(img, 404, '#5cc4b8', '#a9e2cc', PRACA + 2, 5, (10, 26))
    img = mata(img, 424, '#2f9f92', '#6cc7ae', PRACA + 2, 8, (8, 22))
    t = (yy - PRACA).clip(0)
    longe = t + 60
    fuga = (xx - 431.5) / longe
    juntas = np.clip(1.1 - np.minimum(np.abs(fuga * 3 - np.round(fuga * 3)) / 3 * longe / np.sqrt(1 + fuga ** 2), np.minimum(np.abs(t - 9), np.abs(t - 24))), 0, 1)
    img = over(img, over(ramp([(PRACA, '#f7cf9a'), (PRACA + 14, '#ffe2b2'), (MARGEM, '#ffeecb')], yy), rgb('#c98f62'), juntas * .4), np.clip(yy - PRACA + .5, 0, 1) * np.clip(MARGEM - yy + .5, 0, 1))
    img = monte(img, 170 - 14, 446, 122, 7, ['#a0583c', '#a0583c'], .5, 3)
    img = over(img, *moved(png, 'igreja', INTEIRA))
    img = monte(img, 674 - 20, 451, 232, 8, ['#a0583c', '#a0583c'], .5, 3)
    img = over(img, *moved(png, 'piramide', INTEIRA))
    img = agua(img, AGUA, [(AGUA, '#6fe0d2'), (510, '#2fc0c4'), (BEIRINHA, '#1599b0'), (900, '#1599b0')], '#f4fffb', '#0c7f99', .34, 70)
    img = over(img, ramp([(MARGEM - 2, '#fff8e4'), (MARGEM + 2.5, '#ffdf9f'), (MARGEM + 3, '#e2437e'), (MARGEM + 6, '#c42e6c'), (MARGEM + 6.5, '#e0a06c'), (AGUA, '#a0603c')], yy), np.clip(yy - MARGEM + 2.5, 0, 1) * np.clip(AGUA - yy + .5, 0, 1))
    img = over(img, rgb('#0a6a80'), np.exp(-((yy - AGUA).clip(0) / 8) ** 1.2) * (yy > AGUA) * .45)
    img = largo(img, BEIRINHA, ('#ffe9c6', '#f8d2a4', '#f0bd8a'), '#b97f58', .45)
    img = over(img, ramp([(BEIRINHA - 9, '#a86a48'), (BEIRINHA - 5, '#fff8e4'), (BEIRINHA + 3, '#ffedc8')], yy), np.clip(yy - BEIRINHA + 9, 0, 1) * np.clip(BEIRINHA + 3 - yy, 0, 1))
    return piso(img, c.layer(png, 'frame'), '#8c0d4c', '#ee4c98', losangos(), glow='#ffb0d2', shine=.22, vein=.03)


# Lua, a penúltima parada ("O penúltimo é na lua", dono, 26/12): o módulo da Apollo à esquerda, dourado contra o céu escuro, e a Terra girando à direita, por cima da bandeira. Os dois lados
# são o mesmo chão prateado, com crateras, e por ele passa a trilha do jipe, de coluna a coluna. As colunas são o foguete Saturno V (POR-QUE-FUNCIONA.md).
MODULO = (168, 454, 21.4, 1.14)                                          # como em novas/moon.py: meio, chão, pontos por metro e quanto a altura cresce
SOLO, TRILHA_DO_JIPE = 430, 511                                          # onde o chão encontra os montes e por onde o jipe passa
GLOBO, MERIDIANO = (690, 292, 99), -30                                   # meio e raio da Terra, e o meridiano que fica de frente quando a cena abre: o Brasil está chegando ao meio
JIPE = (513, 23.)                                                        # linha do chão e pontos por metro
MASTRO_LUA, PULADOR = (738, 447, 22.), (694, 449, 20.)                   # a bandeira e o astronauta: x, pé e pontos por metro


def recorte(x0, x1, y0, y1):
    """Só o pedaço do quadro em que a peça pequena aparece: pintar o quadro inteiro para cada estrela custa caro."""
    return np.s_[max(0, int(y0)):min(H, int(y1) + 1), max(0, int(x0)):min(W, int(x1) + 1)]


def cratera(img, x, y, rx, ry, escuro='#5b54a0', claro='#ffffff', forca=1.):
    """Cratera vista de quem está em pé: o Sol vem da esquerda, por isso a parede da esquerda fica na sombra e a da direita acende; a beira faz o contrário."""
    k = recorte(x - rx * 1.4, x + rx * 1.4, y - ry * 1.4 - 2, y + ry * 1.4 + 2)
    a, b = (xx[k] - x) / rx, (yy[k] - y) / ry
    r = np.hypot(a, b)
    lado = (a * .9 - b * .35)
    parede = smooth(.15, .85, r) * np.clip((1 - r) * rx * .5 + .5, 0, 1)
    fora = np.clip((r - 1) * rx * .5 + .5, 0, 1) * np.clip(1 - (r - 1) / .24, 0, 1)
    q = over(img[k], rgb(escuro), np.clip(np.clip(-lado * 1.5, 0, 1) * parede + np.clip(lado, 0, 1) * fora * .5 + (r < 1) * .16, 0, 1) * .85 * forca)
    img[k] = over(q, rgb(claro), np.clip(np.clip(lado, 0, 1) * parede * .75 + np.clip(-lado * 1.3, 0, 1) * fora, 0, 1) * forca)
    return img


def brilho(img, x, y, r, cor='#ffffff'):
    """Estrela grande: miolo redondo e quatro pontas finas."""
    k = recorte(x - 5 * r, x + 5 * r, y - 5 * r, y + 5 * r)
    dx, dy = np.abs(xx[k] - x), np.abs(yy[k] - y)
    pontas = np.maximum(np.clip(1 - dx / (r * 4), 0, 1) ** 2 * np.exp(-(dy / .8) ** 2), np.clip(1 - dy / (r * 4), 0, 1) ** 2 * np.exp(-(dx / .8) ** 2))
    img[k] = over(img[k], rgb(cor), np.clip(np.exp(-(dx ** 2 + dy ** 2) / r ** 2) + pontas * .8, 0, 1))
    return img


def estrelas(img, ate, quantas, semente, cor='#fff4d8'):
    """Céu estrelado, com as estrelas mais juntas no alto (o mesmo desenho de compose.stars, pintado só onde cada uma cai)."""
    sorte = np.random.default_rng(semente)
    for x, y, r in zip(sorte.uniform(0, W, quantas), sorte.uniform(0, 1, quantas) ** 1.3 * ate, sorte.uniform(.5, 1.6, quantas)):
        k = recorte(x - 5, x + 5, y - 5, y + 5)
        if r > 1.1:
            img[k] = over(img[k], rgb(cor), np.exp(-((xx[k] - x) ** 2 + (yy[k] - y) ** 2) / r ** 2) * .9)
        img[int(y), int(x)] = img[int(y), int(x)] * .3 + rgb(cor) * .7
    return img


def solo_lunar(semente=6):
    """O chão da Lua embaixo da máquina: crateras rasas de vários tamanhos, quase no mesmo tom, que somem ao longe."""
    sorte = np.random.default_rng(semente)
    furos = [(-.43, .02, .12), (.47, -.16, .1), (.4, .3, .075), (-.33, .36, .06), (-.62, -.5, .17), (.7, -.44, .13), (.05, -.62, .11), (-.98, .3, .2), (.92, .42, .17), (-.55, .78, .08), (.62, .84, .1), (.02, 1.02, .07)]
    for r in (.24, .2, .18, .16, .15) + (.12,) * 8 + (.085,) * 20 + (.06,) * 30:
        for _ in range(60):
            u, v = sorte.uniform(-2.2, 2.2), sorte.uniform(1.2, 6)
            if all(np.hypot(u - a, v - b) > (r + q) * 1.3 for a, b, q in furos):
                furos.append((u, v, r))
                break
    def f(u, v):
        tom = np.full_like(u, .36)
        for a, b, r in furos:
            x, y = (u - a) / r, (v - b) / r
            perto = (np.abs(x) < 1.4) & (np.abs(y) < 1.4)
            x, y = x[perto], y[perto]
            d = np.hypot(x, y)
            lado, some = x * .9 + y * .35, np.exp(-max(b, 0) / 4)
            parede, fora = smooth(.2, .9, d) * (d < 1), (d >= 1) * np.clip(1 - (d - 1) / .26, 0, 1)
            tom[perto] += (lado * parede * .4 - lado * fora * .34 - (d < 1) * .06) * some
        return np.zeros_like(u), tom.clip(0, 1)
    return f


def moon(png, d, e):
    img = ramp([(0, '#04051c'), (130, '#0a0c36'), (260, '#161452'), (370, '#2a2378'), (SOLO, '#4a3c9c'), (1300, '#4a3c9c')], yy)
    img = estrelas(img, 400, 300, 23)
    for x, y, r in ((98, 236, 1.5), (258, 196, 1.9), (300, 60, 1.6), (452, 62, 2.), (560, 130, 1.5), (610, 44, 1.8), (232, 262, 1.3), (776, 214, 1.4)):
        img = brilho(img, x, y, r)
    x, y, r = GLOBO
    longe = np.hypot(xx - x, yy - y)
    img = over(img, rgb('#3f9bff'), np.exp(-((longe - r).clip(0) / 17) ** 1.1) * .62 * (1 + .35 * (x - xx) / 200).clip(.4, 1.3))      # o ar em volta do planeta
    planeta = terra.janela(r, MERIDIANO, 3)
    cor, a = terra.sombra(r, 3)
    planeta = cv2.resize((planeta * (1 - a[..., None]) + cor * a[..., None]).astype('float32'), (2 * r, 2 * r), interpolation=cv2.INTER_AREA)
    img[y - r:y + r, x - r:x + r] = over(img[y - r:y + r, x - r:x + r], planeta, np.clip(r - longe[y - r:y + r, x - r:x + r], 0, 1))
    img = serra(img, [(0, 366), (60, 356), (120, 372), (190, 392), (270, 380), (340, 396), (440, 402), (540, 398), (620, 408), (720, 404), (800, 398), (863, 402)], '#44399a', '#6156b4', SOLO + 6)
    img = serra(img, [(0, 398), (70, 404), (150, 414), (240, 404), (330, 414), (460, 420), (600, 418), (700, 416), (790, 410), (863, 414)], '#6a5fb8', '#8d83d2', SOLO + 6)
    img = chao(img, ([(0, SOLO), (200, SOLO + 2), (431, SOLO - 2), (640, SOLO + 1), (863, SOLO - 1)], '#dfdaf8', '#aba4dc', 120, 5),
               ([(0, 566), (120, 556), (260, 566), (431, 574), (600, 566), (740, 555), (863, 562)], '#cdc7f0', '#8f88c6', 300, 12))
    for q in ((112, 470, 26, 4.2), (300, 466, 40, 5), (438, 480, 60, 8), (610, 474, 34, 5), (716, 480, 22, 3.6), (792, 470, 20, 3.2)):
        img = cratera(img, *q)
    # O vale por onde passa o jipe, como o de Hadley, onde a Apollo 15 andou: uma faixa mais funda e azulada de coluna a coluna, que solta o jipe branco do chão claro.
    cima, baixo = (np.interp(np.arange(W), *zip(*q))[None] for q in ([(0, 486), (150, 491), (330, 484), (560, 488), (720, 493), (863, 487)], [(0, 531), (130, 527), (330, 536), (560, 530), (735, 526), (863, 532)]))
    fundo = np.clip((yy - cima) / 7, 0, 1) * np.clip((baixo - yy) / 5, 0, 1)
    img = over(img, ramp([(486, '#6f69c4'), (505, '#8a86d8'), (534, '#a09be2')], yy), smooth(0, 1, fundo) * .92)
    img = over(img, rgb('#ffffff'), np.exp(-((yy - cima + 1) / 1.6) ** 2) * .55 + np.exp(-((yy - baixo - 2) / 2.2) ** 2) * .8)
    for y0, k in ((TRILHA_DO_JIPE - 4, .5), (TRILHA_DO_JIPE + 4, .7)):      # os dois sulcos das rodas, com as marcas da tela de arame
        linha = y0 + 1.6 * np.sin(xx / 67) + .8 * np.sin(xx / 23 + 1)
        img = over(img, rgb('#5b55ac'), np.exp(-((yy - linha) / 2.1) ** 2) * k * (.72 + .28 * np.sign(np.sin(xx * 1.3 + yy))))
    for q in ((96, 549, 30, 7), (178, 592, 58, 15), (60, 640, 70, 20), (330, 640, 90, 25), (520, 700, 120, 36), (700, 600, 52, 14), (784, 547, 34, 8), (800, 650, 80, 23), (250, 780, 130, 42), (660, 800, 150, 50)):
        img = cratera(img, *q)
    x, chao_ = MODULO[:2]
    img = monte(img, x + 34, chao_ - 1, 128, 6, ['#5d56a0', '#5d56a0'], .6, 2.5)
    for dx in (-92, 0, 92):
        img = monte(img, x + dx + 8, chao_ + (3 if dx == 0 else 0), 20, 3, ['#4a438c', '#4a438c'], .6, 1.2)
    img = over(img, *moved(png, 'modulo', INTEIRA))
    x, pe, k = MASTRO_LUA
    img = monte(img, x + 9, pe, 12, 2, ['#5d56a0', '#5d56a0'], .6, 1)
    img = cola(img, png('bandeira'), x - .12 * k, pe - 2.75 * k, 1.98 * k)
    return piso(img, c.layer(png, 'frame'), '#8c86c8', '#f4f1ff', solo_lunar(), glow='#ffffff', shine=.16, vein=0)


def poeira(n=8, w=52, h=30, s=2):
    """A poeira que a roda de trás levanta, em n quadros que se repetem: sem ar, cada grão sobe e cai em arco, sem virar nuvem."""
    sorte = np.random.default_rng(3)
    grao = np.stack([sorte.random(170), sorte.uniform(8, 40, 170), sorte.uniform(8, 24, 170), sorte.uniform(.5, 1.15, 170)], 1)
    v, u = np.mgrid[:h * s, :w * s].astype(float) / s
    quadros = []
    for k in range(n):
        claro, escuro = np.zeros((h * s, w * s)), np.zeros((h * s, w * s))
        for fase, longe, alto, r in grao:
            t = (fase + k / n) % 1
            x, y = w - 6 - longe * t, h - 4 - alto * 4 * t * (1 - t)
            forca = min(1, t * 6) * (1 - t) ** .6
            claro += np.exp(-((u - x) ** 2 + (v - y) ** 2) / (r * 1.1) ** 2) * forca
            escuro += np.exp(-((u - x - .7) ** 2 + (v - y - .8) ** 2) / (r * 1.5) ** 2) * forca
        a, b = np.clip(claro, 0, 1) * .95, np.clip(escuro, 0, 1) * .5
        soma = a + b * (1 - a)
        quadros.append(np.array(solta((rgb('#ffffff') * a[..., None] + rgb('#7d76bb') * (b * (1 - a))[..., None]) / np.maximum(soma, 1e-4)[..., None], soma)))
    return Image.fromarray(np.concatenate(quadros, 1))


def enfeites_da_lua(folder, grava, recorte):
    """O que se mexe na Lua: o planeta que gira, o jipe com as rodas soltas e a poeira, e o astronauta que pula."""
    r = GLOBO[2]
    grava(Image.fromarray((terra.fita(r, 2) * 255 + .5).clip(0, 255).astype('uint8')), 'earth', 84)
    grava(solta(*terra.sombra(r, 2)), 'earth-shade', 90)
    grava(recorte('moon-jipe', 236), 'rover', 90)
    grava(recorte('moon-roda', 60), 'rover-wheel', 92)
    grava(poeira(), 'moondust', 88)
    grava(recorte('moon-astronauta', 96), 'astronaut', 92)


# O Espaço, a última parada: a plataforma de uma estação, com Saturno gigante atrás do King e os anéis indo de coluna a coluna. À esquerda, o foguete na base de lançamento, com o céu
# livre por cima para subir; à direita, a Estação Espacial ao longe. Embaixo da máquina, uma galáxia no chão.
CONVES = 456                                                            # onde a plataforma começa
SATURNO = dict(centro=(433, 290), r=200, longe=1.86, torto=12, abre=16)
BASE, ALTURA_DO_FOGUETE = (136, 482), 168                               # o meio da base de lançamento e a altura do foguete
ESTACAO = (722, 224, 148)                                               # meio e largura da Estação Espacial


VAGA = (BASE[0] - 72, BASE[1] - ALTURA_DO_FOGUETE - 8, BASE[0] + 72, BASE[1] + 12)      # o pedaço da cena atrás do foguete: entra sem ele quando o foguete sobe


def nebulosa(img, x, y, rx, ry, cor, forca, semente):
    """Mancha de gás colorido no céu: macia, sem beirada."""
    onde = np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2))
    return over(img, rgb(cor), smooth(.25, .85, c.noise((H, W), 190, semente, 4) * .8 + onde * .35) * onde * forca)


def galaxia(voltas=2.1, semente=11):
    """O piso da última parada: uma galáxia de dois braços vista de cima, com o miolo embaixo do SPIN e estrelas em volta."""
    sorte = np.random.default_rng(semente)
    pontos = [(sorte.uniform(-2.6, 2.6), sorte.uniform(-1.5, 7) , sorte.uniform(.006, .012), sorte.uniform(.6, 1.2)) for _ in range(420)]
    def f(u, v):
        r, a = np.hypot(u, v), np.arctan2(v, u)
        fase = 2 * (a - voltas * np.log(r + .12))
        braco = (.5 + .5 * np.cos(fase)) ** 2.2
        tom = .06 + (.74 * braco + .1) * np.exp(-(r / 1.75) ** 2.4) + .5 * np.exp(-(r / .3) ** 2)
        for x, y, q, k in pontos:
            perto = (np.abs(u - x) < q * 3) & (np.abs(v - y) < q * 3)
            tom[perto] += 1.5 * k * np.exp(-((u[perto] - x) ** 2 + (v[perto] - y) ** 2) / q ** 2) * np.exp(-max(y, 0) / 5)
        return np.zeros_like(u), tom
    return f


def space(png, d, e, foguete=True):
    img = ramp([(0, '#0a0630'), (120, '#190b52'), (260, '#32148a'), (380, '#5424ae'), (CONVES, '#7a35c4'), (1300, '#7a35c4')], yy)
    img = nebulosa(img, 760, 330, 330, 190, '#ff4fb4', .62, 3)
    img = nebulosa(img, 150, 200, 260, 150, '#2f8dff', .5, 9)
    img = estrelas(img, 440, 260, 31)
    for x, y, r in ((92, 196, 1.9), (214, 214, 1.4), (300, 52, 1.7), (560, 60, 2.), (628, 128, 1.4), (788, 208, 1.6), (676, 134, 1.3), (96, 402, 1.3), (216, 432, 1.5), (780, 442, 1.4)):
        img = brilho(img, x, y, r)
    cor, a = saturno.pinta(W, CONVES + 20, **SATURNO)
    longe = np.hypot(xx - SATURNO['centro'][0], (yy - SATURNO['centro'][1]) / .93)
    img = over(img, rgb('#ffb36a'), np.exp(-((longe - SATURNO['r']).clip(0) / 30) ** 1.1) * .34)
    img[:CONVES + 20] = over(img[:CONVES + 20], cor, a)
    x, y, w = ESTACAO
    img = cola(img, png('estacao'), x - w / 2, y - w * 78 / 116 / 2, w)
    img = largo(img, CONVES, ('#6a86f2', '#4350cc', '#241c78'), '#a8e4ff', .34)
    img = over(img, ramp([(CONVES - 4, '#eafcff'), (CONVES, '#6fe6ff'), (CONVES + 6, '#2b7fe0')], yy), np.clip(5.5 - np.abs(yy - CONVES - 1), 0, 1))
    img = over(img, rgb('#5fdcff'), np.exp(-np.abs(yy - CONVES) / 9.) * .4)
    x, y = BASE
    d_ = np.hypot((xx - x) / 78, (yy - y) / 13.5)
    img = over(img, rgb('#1d1666'), np.clip((1.12 - d_) * 26, 0, 1) * .5)
    img = over(img, ramp([(y - 14, '#c7d2ff'), (y + 14, '#8f9cf0')], yy), np.clip((1 - d_) * 26, 0, 1))
    img = over(img, rgb('#ffc53a'), np.clip((.055 - np.abs(d_ - .86)) * 40, 0, 1))
    img = over(img, rgb('#3a2f9c'), np.clip((.7 - d_) * 26, 0, 1) * .85)
    for a, b in LUZES_DA_BASE:
        img = over(img, rgb('#ff6a80'), np.clip(2.9 - np.hypot(xx - a, (yy - b) * 1.15), 0, 1))
    if foguete:
        img = no_foguete(img, png)
    cor, a = c.layer(png, 'frame')                                       # o brilho do ouro nas colunas: um fio de luz de um lado e a beira de dentro mais escura
    lado = np.minimum(xx, W - 1 - xx)
    ouro = np.clip((cor[..., 0] - cor[..., 2] - .3) / .2, 0, 1) * (yy < 1186)
    cor = cor * (1 - ouro * smooth(40, 54, lado) * .3)[..., None] * (1 + ouro * .1)[..., None] + rgb('#ffe9a8') * (ouro * .62 * np.exp(-((lado - 14) / 3.4) ** 2))[..., None]
    return piso(img, (cor.clip(0, 1), a), '#211a78', '#a56cff', galaxia(), glow='#ff9ae6', shine=.3, vein=0)


def no_foguete(img, png):
    """O foguete em pé na base, com a sombra de contato das três aletas."""
    k = ALTURA_DO_FOGUETE / 10
    x, y = BASE
    for dx in (-3.1, 0, 3.1):
        img = monte(img, x + dx * k + 2, y + (4 if dx == 0 else 0) + .5, 9, 2.2, ['#120a50', '#120a50'], .7, 1)
    return cola(img, png('foguete'), x - 3.7 * k, y + 1 - 10.3 * k, 7.4 * k)


def chama(w=44, h=104, s=3):
    """O fogo do motor, de cima para baixo: miolo quase branco, corpo dourado e beira vermelha. No jogo ele treme esticando e encolhendo."""
    v, u = (np.mgrid[:h * s, :w * s] + .5) / s
    t, x = v / h, (u - w / 2) / (w / 2)
    larga = lambda a, ponta: a * np.clip(1 - (t / ponta).clip(0, 1) ** 1.7, 0, 1) ** .8 * (.8 + .2 * np.clip(t / .18, 0, 1))
    dentro = lambda a, ponta, macio: np.clip((larga(a, ponta) - np.abs(x)) / macio + .5, 0, 1) * (t < ponta)
    cor, soma = np.zeros((*t.shape, 3)), np.zeros_like(t)
    for a, ponta, macio, tom, k in ((.92, .97, .34, '#ff4a3a', .8), (.72, .8, .2, '#ffa21f', 1.), (.5, .62, .18, '#ffe25a', 1.), (.32, .42, .2, '#fffdf0', 1.)):
        f = dentro(a, ponta, macio) * k
        cor, soma = rgb(tom) * f[..., None] + cor * (1 - f)[..., None], f + soma * (1 - f)
    return solta(cor / np.maximum(soma, 1e-4)[..., None], soma * np.clip(v / 3, 0, 1)).resize((w * 2, h * 2), Image.LANCZOS)


def fumaca(w=120, h=60, s=3):
    """Bafo de vapor que o motor solta para o lado, em bolas redondas com a barriga lilás."""
    v, u = (np.mgrid[:h * s, :w * s] + .5) / s
    cor, soma = np.zeros((*u.shape, 3)), np.zeros_like(u)
    for x, y, r in ((96, 40, 13), (22, 41, 14), (74, 33, 19), (44, 32, 22), (60, 43, 15)):
        d = np.hypot(u - x, v - y) / r
        f = np.clip((1 - d) * 5, 0, 1)
        luz = np.clip(.62 - ((u - x) * .35 + (v - y) * .8) / r * .55, 0, 1)[..., None]
        cor, soma = (rgb('#b6a2ec') * (1 - luz) + rgb('#ffffff') * luz) * f[..., None] + cor * (1 - f)[..., None], f + soma * (1 - f)
    return solta(cor / np.maximum(soma, 1e-4)[..., None], soma * .94).resize((w * 2, h * 2), Image.LANCZOS)


def titan(r=9, s=8):
    """Titã, a maior lua de Saturno, na proporção de verdade com o planeta (raio de 2.575 km contra 60.268): alaranjada, com a névoa em volta."""
    n = (r + 3) * 2 * s
    v, u = ((np.mgrid[:n, :n] + .5) / s - r - 3) / r
    d = np.hypot(u, v)
    z = np.sqrt((1 - d * d).clip(0))
    luz = np.clip((-.52 * u - .34 * v + .78 * z + .12) / .95, 0, 1)[..., None]
    cor = rgb('#a8406a') * (1 - luz) + rgb('#ffcf7a') * luz
    disco_, nevoa = np.clip((1 - d) * r * 1.4 + .5, 0, 1), np.exp(-((d - 1).clip(0) / .13) ** 1.3) * .5
    a = disco_ + (1 - disco_) * nevoa
    return solta(cor * disco_[..., None] + rgb('#ffb56a') * (1 - disco_)[..., None], a).resize(((r + 3) * 6, (r + 3) * 6), Image.LANCZOS)


LUZES_DA_BASE = [(BASE[0] + 67 * np.cos(a), BASE[1] + 11.6 * np.sin(a)) for a in np.arange(12) / 12 * 2 * np.pi + .26]


def base_acesa():
    """As luzes em volta da base de lançamento, acesas: piscam quando o foguete vai subir ou pousar."""
    w, h, s = 168, 48, 3
    v, u = (np.mgrid[:h * s, :w * s] + .5) / s
    forca, miolo = np.zeros_like(u), np.zeros_like(u)
    for x, y in LUZES_DA_BASE:
        d = np.hypot(u - (x - BASE[0] + w / 2), (v - (y - BASE[1] + h / 2)) * 1.15)
        forca, miolo = np.maximum(forca, np.exp(-(d / 6.4) ** 1.5) * .8), np.maximum(miolo, np.clip(3.4 - d, 0, 1))
    return solta(rgb('#ff3d5c') * (1 - miolo)[..., None] + rgb('#fff2d8') * miolo[..., None], np.maximum(forca, miolo)).resize((w * 2, h * 2), Image.LANCZOS)


def enfeites_do_espaco(folder, out, grava, recorte):
    """O que se mexe no Espaço: o foguete, o fogo e a fumaça dele, as luzes da base, a lua Titã e o Sol batendo nos painéis da estação."""
    grava(recorte('space-foguete', 220), 'rocket', 90)
    grava(chama(), 'rocket-fire', 88)
    grava(fumaca(), 'rocket-smoke', 86)
    grava(base_acesa(), 'pad-lights', 84)
    grava(titan(), 'titan', 92)
    estacao = np.array(recorte('space-estacao', ESTACAO[2] * 2)).astype('float32') / 255
    painel = np.clip((estacao[..., 0] - estacao[..., 2] - .28) / .25, 0, 1) * estacao[..., 3]
    halo = cv2.GaussianBlur(painel, (0, 0), 5)
    grava(solta(np.broadcast_to(rgb('#fff3b0'), estacao[..., :3].shape), np.clip(painel * .9 + halo * .5, 0, 1)), 'station-glint', 84)
    c.finish(space(lambda n: folder / f'space-{n}.png', None, None, foguete=False), folder / 'space-sem-foguete.png')
    Image.open(folder / 'space-sem-foguete.png').convert('RGB').crop(VAGA).save(out / 'roda-rocket-patch.webp', quality=92, method=6)


def remendo(folder, out):
    """O pedaço da cena que fica atrás da mãe, sem ela: a mãe pintada some embaixo dele e a animada entra no lugar, sem orelha dobrada."""
    png = lambda n: folder / f'sydney-{n}.png'
    png.mae = False
    c.finish(sydney(png, None, None), folder / 'sydney-sem-mae.png')
    Image.open(folder / 'sydney-sem-mae.png').convert('RGB').crop(REMENDO).save(out / 'roda-roo-patch.webp', quality=90, method=6)


GRUPOS = {lugar: dict(d=INTEIRA, e=INTEIRA) for lugar in ('rio', 'mediterranean', 'dubai', 'sydney', 'moon', 'space')}


def solta(cor, alfa):
    """Imagem transparente a partir de cor (h, w, 3) e alfa de 0 a 1."""
    return Image.fromarray((np.dstack([np.broadcast_to(cor, (*alfa.shape, 3)), alfa]).clip(0, 1) * 255 + .5).astype('uint8'))


def gaivota(quadros=12, w=80, h=68, fino=6):
    """Gaivota branca vista de lado: as asas batem do quadro 0 (no alto) ao baixo e de volta."""
    folha = Image.new('RGBA', (w * quadros, h))
    for k in range(quadros):
        bate = np.cos(2 * np.pi * k / quadros)
        im = Image.new('RGBA', (w * fino, h * fino))
        lapis = ImageDraw.Draw(im)
        q = lambda x, y: ((w / 2 + x) * fino, (h * .53 + y + 2.2 * bate) * fino)
        def asa(lado, cor, ponta):
            s = 1 if lado > 0 else .82
            cot, fim = (5 + 3 * s, -14 * bate - 3), (-13 - 5 * (1 - bate), -(31 * bate) - 2 + 3 * (1 - abs(bate)))
            base = [(8, -1.5), (cot[0] + 4, cot[1] - 1.5 * bate), (fim[0], fim[1] * s), (cot[0] - 11, cot[1] + 4.4), (-8, 0)]
            lapis.polygon([q(*p) for p in base], fill=cor)
            a, b = base[2], ((base[1][0] + base[2][0]) / 2, (base[1][1] + base[2][1]) / 2)
            d = ((base[3][0] + base[2][0]) / 2, (base[3][1] + base[2][1]) / 2)
            lapis.polygon([q(*a), q(a[0] + (b[0] - a[0]) * .5, a[1] + (b[1] - a[1]) * .5), q(a[0] + (d[0] - a[0]) * .5, a[1] + (d[1] - a[1]) * .5)], fill=ponta)
        asa(-1, (206, 220, 238, 255), (120, 134, 160, 255))
        corpo = [q(15 * np.cos(a) * (1 if np.cos(a) > 0 else 1.15), 4.6 * np.sin(a) * (1 - .35 * (np.cos(a) < 0) * -np.cos(a))) for a in np.linspace(0, 2 * np.pi, 40)]
        lapis.polygon([q(-14, -1.4), q(-22, -3), q(-22, 2.6), q(-13, 2)], fill=(232, 240, 250, 255))
        lapis.polygon(corpo, fill=(255, 255, 255, 255))
        x, y = q(15, -2.6)
        lapis.ellipse([x - 4.6 * fino, y - 4.2 * fino, x + 4.6 * fino, y + 4.2 * fino], fill=(255, 255, 255, 255))
        lapis.polygon([q(18.6, -3.6), q(25, -1.6), q(18.4, -.6)], fill=(255, 172, 40, 255))
        x, y = q(16.4, -3.6)
        lapis.ellipse([x - .9 * fino, y - .9 * fino, x + .9 * fino, y + .9 * fino], fill=(70, 60, 80, 255))
        asa(1, (248, 252, 255, 255), (140, 154, 178, 255))
        folha.paste(im.resize((w, h), Image.LANCZOS), (w * k, 0))
    return folha


def bandeirola(qual, quadros=12, w=72, h=52):
    """Bandeira pequena ao vento, presa pela esquerda: a onda corre do mastro para a ponta. qual: 'italia', 'grecia' ou 'brasil'."""
    m, n = 220, 146                                                      # o pano, esticado
    v, u = np.mgrid[:n, :m] / np.array([n, m])[:, None, None]
    if qual == 'italia':
        pano = np.where((u < 1 / 3)[..., None], rgb('#12a05a'), np.where((u < 2 / 3)[..., None], rgb('#fffaf0'), rgb('#e8303c')))
    elif qual == 'brasil':
        x, y = (u - .5) * m / n, v - .5                                  # em alturas do pano
        disco, faixa = np.hypot(x, y) < .235, np.abs(np.hypot(x + .13, y - .62) - .62) < .032
        pano = np.where((np.abs(x) / .64 + np.abs(y) / .42 < 1)[..., None], rgb('#ffd21f'), rgb('#0f9f4e'))
        pano = np.where(disco[..., None], np.where(faixa[..., None], rgb('#ffffff'), rgb('#1f3fa8')), pano)
    else:
        azul = (np.floor(v * 9) % 2 == 0)
        canto = (u < .37) & (v < 5 / 9)
        cruz = canto & ((np.abs(u - .185) < .037) | (np.abs(v - 2.5 / 9) < .5 / 9))
        pano = np.where((np.where(canto, ~cruz, azul))[..., None], rgb('#1c62d0'), rgb('#ffffff'))
    folha = Image.new('RGBA', (w * quadros, h))
    y, x = np.mgrid[:h * 4, :w * 4] / 4.
    for k in range(quadros):
        t = ((x - 2) / (w - 8)).clip(-1, 2)
        fase = 2 * np.pi * (t * 1.25 - k / quadros)
        solto = np.clip(t, 0, 1) ** .7
        topo = 6 + 3.4 * solto * np.sin(fase) + 3 * t.clip(0) ** 2
        alto = 37 + .8 * solto * np.cos(fase)
        r = (y - topo) / alto
        cor = cv2.remap(pano.astype('float32'), (t * m - .5).clip(0, m - 1).astype('float32'), (r * n - .5).clip(0, n - 1).astype('float32'), cv2.INTER_LINEAR)
        luz = 1 + .2 * solto * np.cos(fase + .5)
        a = ((t > 0) & (t < 1) & (r > 0) & (r < 1)).astype('float32')
        im = solta((cor * luz[..., None]).clip(0, 1), a)
        a4 = np.array(im).astype('float32')
        a4[..., :3] *= a4[..., 3:] / 255
        a4 = cv2.resize(a4, (w, h), interpolation=cv2.INTER_AREA)
        a4[..., :3] /= np.maximum(a4[..., 3:] / 255, 1e-3)
        folha.paste(Image.fromarray((a4.clip(0, 255) + .5).astype('uint8')), (w * k, 0))
    return folha


LUZES = (('#fffdf0', '#ffd25a', '#ff9a1e'), ('#f4fffd', '#6fe9ee', '#1fa6d8'))      # ouro e turquesa: miolo, corpo e clarão
FESTA = LUZES[:1] + (('#fff0fb', '#ff6ac8', '#c81fc0'),) + LUZES[1:]


def jato(w=48, h=168, f=5):
    """Um jato da fonte do lago, em pé: coluna de água que sobe, abre em copa no alto e cai em volta. Ouro e turquesa, lado a lado."""
    folha = Image.new('RGBA', (w * 2, h))
    for k, (claro, meio, fundo) in enumerate(LUZES):
        sorte, agua = np.random.default_rng(5), np.zeros((h * f, w * f), 'float32')
        q = lambda x, y: (int((w / 2 + x) * f * 8), int((h - 5 - y) * f * 8))
        for i in range(90):                                              # fios de água: sobem quase juntos e se abrem na queda; onde se cruzam, clareiam
            abre, alto, fio = float(np.clip(sorte.normal(0, .5), -1.1, 1.1)), (h - 12) * (1 - .42 * sorte.random() ** 1.5), np.zeros_like(agua)
            p = [(abre * (2.4 + 11 * t ** 2.6), alto * t * (2 - t)) for t in np.linspace(0, sorte.uniform(1.25, 1.62), 36)]
            for n, (a, b) in enumerate(zip(p, p[1:])):
                cv2.line(fio, q(*a), q(*b), float(np.interp(n / 35, [0, .55, 1], [1, .9, 0])), max(1, round(f * (.8 + .7 * n / 35))), cv2.LINE_AA, 3)
            agua += fio
        agua = 1 - np.exp(-agua * .34)
        cv2.ellipse(agua, (w * f // 2, (h - 5) * f), (int(10 * f), int(2.4 * f)), 0, 0, 360, 1., -1, cv2.LINE_AA)      # a espuma no pé
        menor = lambda m: cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
        halo, agua = menor(cv2.GaussianBlur(agua, (0, 0), 3.4 * f)), menor(agua)
        beira = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 6, 0, 1)
        a = np.clip(1 - (1 - agua) * (1 - np.clip(halo * .8, 0, .6) * beira), 0, 1)
        t = np.clip(agua * 1.25, 0, 1)[..., None]
        folha.paste(solta(rgb(fundo) * (1 - t) ** 2 + rgb(meio) * 2 * t * (1 - t) + rgb(claro) * t ** 2, a), (w * k, 0))
    return folha


def fogo(n=220, f=3):
    """Um estouro de fogos aberto, em três cores: coroas de raios que engrossam para fora, curvam um pouco com o peso e acabam em faísca."""
    folha = Image.new('RGBA', (n * 3, n))
    for k, (claro, meio, fundo) in enumerate(FESTA):
        sorte = np.random.default_rng(20 + k)
        luz, ponta = np.zeros((n * f, n * f), 'float32'), np.zeros((n * f, n * f), 'float32')
        for anel, (raios, alcance) in enumerate(((30, .95), (24, .72), (16, .46))):
            for i in range(raios):
                a = 2 * np.pi * (i + .5 * (anel % 2)) / raios + sorte.uniform(-.05, .05)
                l = alcance * sorte.uniform(.9, 1.) * n * f / 2 * .93
                p = [(n * f / 2 + np.cos(a) * l * s, n * f / 2 - 4 * f + np.sin(a) * l * s + 13 * f * s ** 2.4 * alcance) for s in np.linspace(.2, 1, 20)]
                for j, (u, v) in enumerate(zip(p, p[1:])):
                    cv2.line(luz, tuple(int(c * 8) for c in u), tuple(int(c * 8) for c in v), float(.12 + .88 * (j / 18) ** 1.3), max(1, round(f * (.9 + 1.9 * j / 18))), cv2.LINE_AA, 3)
                cv2.circle(ponta, tuple(int(c * 8) for c in p[-1]), int((3. - .5 * anel) * f * 8), 1., -1, cv2.LINE_AA, 3)
                if anel == 0 and i % 2:                                  # faísca solta além da coroa
                    cv2.circle(ponta, (int((n * f / 2 + np.cos(a + .1) * l * .86) * 8), int((n * f / 2 + np.sin(a + .1) * l * .86 + 8 * f) * 8)), int(1.3 * f * 8), .9, -1, cv2.LINE_AA, 3)
        menor = lambda m: cv2.resize(m.astype('float32'), (n, n), interpolation=cv2.INTER_AREA)
        halo = menor(cv2.GaussianBlur(np.maximum(luz, ponta), (0, 0), 4.5 * f))
        luz, ponta = menor(luz), menor(ponta)
        a = np.clip(1 - (1 - np.maximum(luz, ponta)) * (1 - np.clip(halo * 1.1, 0, .7)), 0, 1)
        t = np.clip(ponta + luz * .6, 0, 1)[..., None]
        folha.paste(solta(rgb(fundo) * (1 - t) ** 2 + rgb(meio) * 2 * t * (1 - t) + rgb(claro) * t ** 2, a), (n * k, 0))
    return folha


def asa_delta(w=112, h=64, f=6):
    """Asa-delta amarela, verde e azul, com o piloto deitado embaixo."""
    im = Image.new('RGBA', (w * f, h * f))
    d = ImageDraw.Draw(im)
    q = lambda *p: [(x * f, y * f) for x, y in p]
    d.line(q((60, 20), (50, 47)), fill=(90, 96, 130, 255), width=f)
    d.line(q((60, 20), (74, 47)), fill=(90, 96, 130, 255), width=f)
    d.line(q((50, 47), (74, 47)), fill=(90, 96, 130, 255), width=f)
    d.polygon(q((104, 16), (60, 8), (2, 21), (30, 24), (52, 22), (78, 27)), fill=(255, 206, 40, 255))      # a vela, em gomos
    d.polygon(q((60, 8), (2, 21), (30, 24), (52, 22)), fill=(20, 168, 92, 255))
    d.polygon(q((60, 8), (52, 22), (68, 24.4), (80, 11.4)), fill=(255, 206, 40, 255))
    d.polygon(q((104, 16), (80, 11.4), (68, 24.4), (78, 27)), fill=(34, 104, 214, 255))
    d.line(q((104, 16), (60, 8), (2, 21)), fill=(255, 250, 236, 255), width=round(1.3 * f))
    d.polygon(q((36, 42), (66, 40), (67, 45), (38, 46)), fill=(232, 74, 60, 255))
    x, y = 71 * f, 42 * f
    d.ellipse([x - 4.4 * f, y - 4.2 * f, x + 4.4 * f, y + 4.2 * f], fill=(255, 250, 236, 255))
    return im.resize((w, h), Image.LANCZOS)


TORRE, VELA = (578, 0, 112, 474), (708, 278, 72, 186)                    # o Burj e a vela no quadro: x, y, largura e altura dos recortes que acendem
JATOS, LAGO = ((78, 95, 112, 129, 146, 163), (700, 717, 734, 751, 768, 785)), 536      # as fontes: onde nasce cada jato, dos dois lados da roda, e a altura da água no pé deles
FEIXE = (90, 420)


def feixe():
    """Facho de holofote: nasce estreito embaixo e se abre e some lá em cima."""
    w, h = FEIXE
    y, x = np.mgrid[:h, :w].astype(float)
    t = (h - y) / h
    d = np.abs(x - w / 2 + .5) / (2 + 40 * t)
    return solta(rgb('#fff0c8') * (1 - t[..., None]) + rgb('#d9b8ff') * t[..., None], np.clip(1.2 - d * 1.2, 0, 1) ** 1.4 * (1 - t) ** 1.1 * .75)


def tiras(folder, nome, quadros, w, h):
    """Junta os quadros de uma animação numa folha só."""
    folha = Image.new('RGBA', (w * quadros, h))
    for k in range(quadros):
        folha.paste(Image.open(folder / f'{nome}-{k:02d}.png').convert('RGBA').resize((w, h), Image.LANCZOS), (w * k, 0))
    return folha


PULOS, MAES = 18, 11


def enfeites(folder, out, so=()):
    """O que se mexe nos lugares novos: em todos, ou só nos que vierem em so."""
    def grava(im, nome, q=86):
        im.save(out / f'roda-{nome}.webp', quality=q, alpha_quality=88, method=6)
        print(nome, im.size, (out / f'roda-{nome}.webp').stat().st_size)
    def recorte(peca, w):
        im = Image.open(folder / f'{peca}.png').convert('RGBA')
        return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    if not so or 'moon' in so:
        enfeites_da_lua(folder, grava, recorte)
    if not so or 'space' in so:
        enfeites_do_espaco(folder, out, grava, recorte)
    if so:
        return
    grava(recorte('rio-bonde', 220), 'tram')
    grava(recorte('rio-bondinho', 110), 'cablecar')
    grava(asa_delta(), 'glider')
    grava(espuma(), 'foam')
    grava(recorte('mediterranean-veleiro', 168), 'sail')
    grava(gaivota(), 'gull')
    grava(bandeirola('brasil'), 'flag-brazil')
    grava(bandeirola('italia'), 'flag-italy')
    grava(bandeirola('grecia'), 'flag-greece')
    grava(jato(), 'fountain')
    grava(fogo(), 'fireworks', 80)
    grava(feixe(), 'beam')
    # O Burj todo aceso, inteiro e opaco: brilham os filetes, e o vidro fica azul. Véu dourado por cima do azul vira cinza.
    x, y, w, h = TORRE
    ligado, normal, palmeiras = (np.array(Image.open(folder / f'dubai-{n}.png').convert('RGBA').resize((W, H), Image.LANCZOS)).astype('float32')[y:y + h, x:x + w] / 255 for n in ('khalifa_on', 'khalifa', 'palmeiras'))
    predio, ouro = ligado[..., 3], rgb('#ffa928')
    fios = np.clip((ligado[..., :3] - normal[..., :3]).max(2) * 4, 0, 1) * predio
    borra = lambda m, r: cv2.GaussianBlur(m, (0, 0), r)[..., None]
    cor = 1 - (1 - ligado[..., :3]) * (1 - ouro * borra(fios, 1.6) * .2)
    fora = np.clip(borra(fios, 6)[..., 0] * .9, 0, .5)                    # o clarão em volta do prédio
    a = (predio + (1 - predio) * fora) * (1 - palmeiras[..., 3])          # as palmeiras ficam na frente
    cor = np.where(predio[..., None] > .02, cor * predio[..., None] + ouro * (1 - predio[..., None]), ouro)
    grava(solta(cor, a), 'tower')
    x, y, w, h = VELA                                                    # o vidro da vela em mais duas cores, lado a lado: rosa e turquesa
    vela, palmeiras = (np.array(Image.open(folder / f'dubai-{n}.png').convert('RGBA').resize((W, H), Image.LANCZOS)).astype('float32')[y:y + h, x:x + w] / 255 for n in ('vela', 'palmeiras'))
    vidro = np.clip((vela[..., 2] - vela[..., 0] - .14) / .2, 0, 1) * vela[..., 3] * (1 - palmeiras[..., 3])
    sobe = (np.mgrid[:h, :w][0] / h)
    grava(Image.fromarray(np.concatenate([np.array(solta(ramp(tons, sobe), vidro * .88)) for tons in ([(0, '#c02ad8'), (1, '#ff5a8c')], [(0, '#0fa7c8'), (1, '#16d8b0')])], 1)), 'glass')
    grava(recorte('sydney-balsa', 248), 'greenferry')
    grava(tiras(folder, 'sydney-pulo', PULOS, 163, 136), 'roo-hop', 82)
    grava(tiras(folder, 'sydney-mae', MAES, 210, 215), 'roo-mum', 82)
    grava(placa(lambda n: folder / f'sydney-{n}.png').resize((126, 201), Image.LANCZOS), 'roo-sign', 90)


def anota(folder, out):
    """Onde cada coisa se mexe, no quadro: novos.mjs, ao lado do grupos.mjs dos outros nove."""
    espelha = lambda pontos: [(round(x, 1), round(y, 1), k % 3) for k, (x, y) in enumerate(pontos)]
    moldura = json.loads((folder / 'dubai-frame.json').read_text())
    peca = lambda onde, x0, z1, w, h: [round(v, 1) for v in (onde[0] - x0 * onde[2], onde[1] - z1 * onde[2], w * onde[2], h * onde[2])]
    pano = [[x + .4, y - .5] for x, y in BANDEIRAS]
    medidas = {'mediterranean': dict(italia=pano[0], grecia=pano[1]), 'rio': dict(cabo=BONDINHO, trilho=[[57, 349.6], [431, 353.7]], mastro=[BRASIL[0] + .4, BRASIL[1] - .5], espuma=ESPUMA),
               'dubai': dict(cobre=coberta('dubai'), torre=TORRE, vela=VELA, jatos=JATOS, lago=LAGO, colunas=[espelha(moldura), espelha([(W - x, y) for x, y in moldura])], hotel=espelha(json.loads((folder / 'dubai-atlantis.json').read_text()))),
               'sydney': dict(mae=peca(MAE, 50, 84, 84, 86), placa=peca(PLACA, 42, 130, 84, 134), remendo=REMENDO),
               'moon': dict(globo=GLOBO, volta=round(2 * np.pi * GLOBO[2]), meridiano=MERIDIANO, jipe=JIPE, farol=[MODULO[0] - 1.75 * MODULO[2], round(MODULO[1] - 6.98 * MODULO[2] * MODULO[3], 1)], pulador=PULADOR),
               'space': dict(base=BASE, altura=ALTURA_DO_FOGUETE, vaga=VAGA, estacao=ESTACAO, saturno=SATURNO)}
    (out / 'novos.mjs').write_text('// Gerado por fundos_novos.py: medidas do que se mexe nos seis lugares que só o teste tem.\nexport const NOVOS=' + json.dumps(medidas) + ';\n')
