"""As músicas de fundo do teste, uma por lugar. Melodias feitas para o jogo; de fora só entram quatro coisas:
o tema do Circo, que já era a música do King Rico (ui/park/circus-music.js), o carrilhão do Big Ben, de 1793, em Londres,
o tema de "Clair de lune", de Claude Debussy (morto em 1918), na Lua, e a chamada que abre "Assim falou Zaratustra", de Richard Strauss (morto em 1949), no Espaço.
As duas últimas estão em domínio público no Brasil; os arranjos são daqui, e os temas foram escritos de memória, sem partitura à vista.

Todas ficam em tons que têm dó, ré, mi, sol e lá, as notas dos sinos e das moedas do jogo: prêmio nenhum desafina com a música.
"""
import tambores as T
from mesa import SR, Faixa, acorde, partitura, perto


def cifras(texto, tempos=4):
    """'C | Am F' vira [(tempo, duração, cifra)]: dentro do compasso os acordes dividem o tempo por igual."""
    saida = []
    for c, compasso in enumerate(texto.split('|')):
        nomes = compasso.split()
        for k, nome in enumerate(nomes):
            saida.append((c * tempos + k * tempos / len(nomes), tempos / len(nomes), nome))
    return saida


def junta(*partes):
    """Cola harmonias de partes seguidas numa linha só."""
    saida, onde = [], 0
    for h in partes:
        saida += [(t + onde, d, n) for t, d, n in h]
        onde += max(t + d for t, d, _ in h)
    return saida


def aqui(h, tempo):
    return next(n for t, d, n in reversed(h) if t <= tempo + 1e-6)


def grau(cifra, qual, chao):
    """Nota do baixo: 1 é a fundamental, 3 a terça, 5 a quinta, 8 a oitava; a primeira acima de chao."""
    raiz, inter = acorde(cifra)
    m = chao + (raiz - chao) % 12
    return m + {1: 0, 3: inter[1] if len(inter) > 2 else 7, 5: 7 if 7 in inter else 6 if 6 in inter else 7, 8: 12, -5: -5}[qual]


def baixo(f, nome, som, h, padrao, chao=36, em=0, v=.85, liga=.9):
    """padrao: [(tempo no compasso, duração, grau)], repetido em todos os compassos da harmonia."""
    for c in range(int(max(t + d for t, d, _ in h) // f.tempos)):
        for t, d, g in padrao:
            q = c * f.tempos + t
            f.nota(nome, som, em * f.tempos + q, grau(aqui(h, q), g, chao), (f.seg_em(q + d) - f.seg_em(q)) * liga, v if t == 0 else v * .85)


def batida(f, nome, som, h, padrao, centro=60, quantas=3, em=0, v=.7, rola=0., curto=.9):
    """Acordes no ritmo: padrao [(tempo no compasso, duração)]; rola: segundos entre uma corda e outra."""
    for c in range(int(max(t + d for t, d, _ in h) // f.tempos)):
        for k, (t, d) in enumerate(padrao):
            q = c * f.tempos + t
            raiz, inter = acorde(aqui(h, q))
            for j, m in enumerate(perto([raiz + i for i in inter], centro, quantas)):
                f.nota(nome, som, em * f.tempos + q + j * rola / f.seg, m, (f.seg_em(q + d) - f.seg_em(q)) * curto, v * (1 if k % 2 == 0 else .9), solto=.002)


def colchao(f, nome, som, h, centro=62, quantas=3, em=0, v=.6):
    for t, d, nome_ in h:
        raiz, inter = acorde(nome_)
        for m in perto([raiz + i for i in inter], centro, quantas):
            f.nota(nome, som, em * f.tempos + t, m, (f.seg_em(t + d) - f.seg_em(t)) * .98, v)


def corre(f, nome, som, tempo, notas, passo=.1, v=.5, dura=.5):
    """A mão corre pelas cordas."""
    for k, m in enumerate(notas):
        f.nota(nome, som, tempo + k * passo, m, dura, v * (.8 + .3 * k / len(notas)), solto=0)


# ================================================================ Circo Real: o tema do jogo, agora com banda de circo
def circo():
    f = Faixa(128, 32, suingue=.535, sala=(.9, .13), brilho=.5)
    h = cifras('C | G | Am | F | C | G | F | G7 | F | G | Em | Am | Dm | G | C | G7')
    baixos = [(48, 55, 52), (43, 50, 47), (45, 52, 48), (41, 48, 45), (48, 55, 52), (43, 50, 47), (41, 48, 43), (43, 50, 55), (41, 48, 45), (43, 50, 47), (40, 47, 43), (45, 52, 48), (50, 45, 48), (43, 50, 47), (48, 55, 52), (43, 50, 55)]
    tema = ('C5:.5 E5 G5:1 A5:.5 G5 E5:1 | D5:.5 G5 B5:1 G5:1 D5 | E5:.5 G5 A5:1 C6:.5 A5 G5:1 | F5:1 E5:.5 D5 C5:1 D5 | E5:.5 G5 C6:1 B5:.5 A5 G5:1 | D5:.5 F5 G5:1 B5 G5 | F5:.5 A5 C6:1 A5:.5 G5 F5:1 | G5:1.5 E5:.5 D5:1 G5 |'
            'A5:.5 C6 D6:1 C6:.5 A5 F5:1 | G5:.5 B5 D6:1 B5 G5 | G5:.5 B5 E6:1 D6:.5 B5 G5:1 | A5:1 G5:.5 E5 C5:1 E5 | D5:.5 F5 A5:1 G5:.5 F5 D5:1 | G5:.5 B5 D6:1 E6 D6 | C6:1 G5:.5 A5 C6:1 G5 | B5:1 G5:.5 D5 G5:1 G5')
    segunda = ('E4:.5 C5 E5:1 F5:.5 E5 C5:1 | B4:.5 D5 G5:1 D5 B4 | C5:.5 E5 E5:1 A5:.5 E5 E5:1 | C5:1 C5:.5 A4 A4:1 A4 | C5:.5 E5 G5:1 G5:.5 E5 E5:1 | B4:.5 D5 D5:1 G5 D5 | C5:.5 F5 A5:1 F5:.5 C5 C5:1 | D5:1.5 B4:.5 B4:1 D5 |'
               'F5:.5 A5 A5:1 A5:.5 F5 C5:1 | D5:.5 G5 B5:1 G5 D5 | E5:.5 G5 B5:1 B5:.5 G5 E5:1 | E5:1 E5:.5 C5 A4:1 C5 | A4:.5 D5 F5:1 D5:.5 D5 A4:1 | D5:.5 G5 B5:1 B5 B5 | G5:1 E5:.5 E5 G5:1 E5 | G5:1 D5:.5 B4 D5:1 B4')
    conversa = '-:4 | -:4 | -:2 G4:.5 A4 B4 C5 | A4:2 -:2 | -:4 | -:4 | -:2 C5:.5 B4 A4 C5 | B4:2 -:2 | F4:4 | G4:4 | B4:4 | C5:4 | A4:4 | B4:4 | C5:2 G4 | B4:2 G4'
    f.trilha('melodia', 0, -.08)
    f.trilha('dobra', -5, .25)
    f.trilha('segunda', -7, .2)
    f.trilha('clarinete', -8, -.3)
    f.trilha('tuba', -4, 0, .6)
    f.trilha('banda', -9, -.22)
    f.trilha('trombone', -9, .3)
    f.trilha('bumbo', -9, 0, .5)
    f.trilha('caixa', -13, .1)
    f.trilha('prato', -18, -.2)
    f.trilha('pandeirola', -19, .3)
    f.trilha('blocos', -14, .15)
    f.toca('melodia', 'clarinete', tema, .85, liga=.84)
    f.toca('melodia', 'calope', tema, .45, liga=.9)
    f.toca('dobra', 'xilofone', tema, .8)
    f.toca('dobra', 'flautim', tema, .5, oitava=1, liga=.8)
    f.toca('melodia', 'trompete', tema, .72, em=16, liga=.84)
    f.toca('dobra', 'carrilhao', tema, .7, em=16)
    f.toca('dobra', 'flautim', tema, .6, em=16, oitava=0, liga=.86)
    f.toca('segunda', 'clarinete', segunda, .8, em=16, liga=.84)
    f.toca('clarinete', 'clarinete', conversa, .7)
    for c in range(32):
        a, b, p = baixos[c % 16]
        for t, m, d, v in ((0, a, .8, .95), (2, b, .8, .85), (3.5, p, .42, .7)):
            f.nota('tuba', 'tuba', c * 4 + t, m, d * f.seg, v)
    batida(f, 'banda', 'sanfona', h, [(1, .5), (3, .5)], 62, 3, v=.7, curto=1.)
    batida(f, 'banda', 'trompas', h, [(1, .45), (3, .45)], 60, 3, em=16, v=.75, curto=1.)
    f.toca('trombone', 'trombone', '-:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4 | G3:1 A3~ B3:2~ | A3:4 | B3:4 | G3:4 | E3:4 | F3:4 | G3:4 | E3:2 G3:2 | F3:1 G3~ B3:2~', .75, vezes=2)
    f.bate('bumbo', 'bumbo_banda', 'X.......x.......' + 'X.......x.....o.', compassos=32, v=.9)
    f.bate('caixa', 'caixa_banda', '....X..o....X.oo' * 7 + '....X..oX.oxXoxX', compassos=32, v=.75)
    for c in (0, 8, 16, 24):
        f.golpe('prato', 'prato_choque', c * 4, .8)
    f.bate('pandeirola', 'pandeirola', '..x...x...x...x.', em=16, compassos=16, v=.7)
    f.bate('pandeirola', 'pandeirola', '..o...x...o...x.', em=8, compassos=8, v=.55)
    for c in (7, 15, 23, 31):
        for k, m in enumerate((60, 65, 70, 76)):
            f.golpe('blocos', (0, 115, m), c * 4 + 2 + k * .5, .8)
    return f, junta(h, h)


# ================================================================ Egito: alaúde, cordas em uníssono e darbuca, no modo hijaz de mi
def egito():
    f = Faixa(100, 24, sala=(1.6, .24))
    ha = cifras('E | E | Am | E | Am | Am E | E | E')
    hb = cifras('Am | G | F | E | Am | Dm | F | E')
    a = ('E4:.5 F4 G#4:1! A4:.5 G#4 F4:1 | G#4:.5 A4 B4:1! C5:.5 B4 A4:1 | A4:.5 B4 C5:1! B4:.5 A4 G#4:1 | F4:.5 G#4 A4 G#4 E4:2* |'
         'B4:.5 C5 D5:1! C5:.5 B4 A4:1 | A4:.5 B4 C5:1! B4:.5 A4 G#4:1 | G#4:.5 A4 B4 A4 G#4 F4 E4 D4 | F4:.5 G#4 F4:.25 E4 D4:.5 E4:2*')
    b = ('E5:1.5! D5:.5 C5 B4 A4:1 | D5:1.5! C5:.5 B4 A4 G4:1 | C5:1 B4:.5 A4 B4 C5 D5:1 | E5:.5 F5 E5 D5 C5 B4 B4:1 |'
         'E5:1.5! D5:.5 C5 B4 A4:1 | F5:1.5! E5:.5 D5 C5 B4:1 | A4:.5 B4 C5 B4 A4 G#4 F4:1 | G#4:.5 F4 E4:3')
    f.trilha('alaude', 0, -.12)
    f.trilha('ney', -3, .22, 1.5)
    f.trilha('cordas', -1, 0, 1.2)
    f.trilha('qanun', -8, .35)
    f.trilha('colchao', -14, 0, 1.4)
    f.trilha('baixo', -5, 0, .4)
    f.trilha('dum', -6, 0, .6)
    f.trilha('tek', -10, .12, .8)
    f.trilha('riq', -18, -.3)
    f.trilha('dedos', -20, .4, 1.6)
    for em in (0, 16):
        f.toca('alaude', 'alaude', a, .95, em=em, oitava=-1)              # o alaúde mora uma oitava abaixo; o banjo dá a palheta
        f.toca('alaude', 'banjo', a, .62, em=em)
    f.toca('cordas', 'cordas', b, .8, em=8, liga=.95)
    f.toca('cordas', 'cordas', b, .6, em=8, oitava=-1, liga=.95)
    f.toca('cordas', 'violino', b, .7, em=8, liga=.98)
    f.toca('ney', 'ney', '-:4 | -:4 | -:4 | -:2 E5:.5 F5~ E5~ B4 | -:4 | -:4 | -:4 | -:2 B4:.5 D5 E5:1~', .7)
    f.toca('ney', 'ney', a.replace('*', ''), .75, em=16, oitava=1)
    descida = 'E5:.25 F5 E5 D5 C5 B4 A4 G#4'
    f.toca('qanun', 'santur', f'-:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:2 {descida}', .6)
    onda = lambda *n: ' '.join(f'{k}:.25' for k in n * 4) + ' | '
    f.toca('qanun', 'santur', onda('A4', 'C5', 'E5', 'C5') + onda('G4', 'B4', 'D5', 'B4') + onda('F4', 'A4', 'C5', 'A4') + onda('E4', 'G#4', 'B4', 'G#4') + onda('A4', 'C5', 'E5', 'C5') + onda('D5', 'F5', 'A5', 'F5') + onda('F4', 'A4', 'C5', 'A4') + f'E4:.25 G#4 B4 G#4 E4 G#4 B4 G#4 {descida}', .5, em=8)
    f.toca('cordas', 'cordas', '-:4 | -:4 | -:4 | -:2 E5:.5 F5 E5 D5 | -:4 | -:4 | -:4 | -:2 E5:.5 D5 C5 B4', .55, em=16)
    for em, h in ((0, ha), (8, hb), (16, ha)):
        colchao(f, 'colchao', 'cordas_lentas', h, 57, 3, em, .5)
        baixo(f, 'baixo', 'baixo', h, [(0, 1.4, 1), (1.5, .45, 1), (2, 1, 5), (3, .9, 1)], 40, em)
    f.bate('dum', T.dum, 'X.......x.......', compassos=24, v=.95)
    f.bate('dum', T.dum, '..x.............', em=8, compassos=8, v=.8)
    f.bate('tek', T.tek, '..x...x.....x...' + '..x...x.....x.x.', compassos=24, v=.85)
    f.bate('tek', T.ka, '...oo..o.oo..o.o' + '...oo..o.ooo.o.o', compassos=24, v=.8)
    f.bate('riq', 'pandeirola', 'o.o.x.o.o.o.x.o.', compassos=24, v=.6)
    for c in range(8, 24, 2):
        for t in (0, 1, 1.5):
            f.golpe('dedos', T.dedos, c * 4 + t, .6)
    return f, junta(ha, hb, ha)


# ================================================================ Paris: valsa de sanfona
def paris():
    f = Faixa(168, 48, tempos=3, sala=(1.1, .16))
    ha = cifras('C | C | G7 | G7 | G7 | G7 | C | C | C | A7 | Dm | F | C | G7 | C | C', 3)
    hb = cifras('Am | Am | E7 | Am | Dm | Am | B7 | E7 | Am | Am | E7 | Am | F | C | G7 | C', 3)
    a = ('E5:1 D#5:.5 E5 G5:1 | E5:2 C5:1 | D5:1 C#5:.5 D5 F5:1 | D5:2 B4:1 | B4:.5 C5 D5 E5 F5 D5 | G5:1 F5 D5 | E5:.5 F5 E5 D5 C5 B4 | C5:2 G4:1 |'
         'E5:1 D#5:.5 E5 G5:1 | C#6:2 C6:.5 Bb5 | A5:1 G#5:.5 A5 F5:1 | D5:2 F5:1 | E5:1 G5 E5 | D5:.5 E5 F5 D5 B4:1 | C5:1 E5:.5 D5 C5 G4 | C5:2 -:1')
    b = ('A4:.5 C5 E5 A5 G#5 A5 | B5:.5 A5 E5:1 C5 | G#4:.5 B4 D5 E5 G#5 B5 | A5:2 E5:1 | D5:.5 F5 A5 D6 C#6 D6 | C6:.5 A5 E5:1 C5 | D#5:.5 F#5 A5 F#5 D#5:1 | E5:2 -:1 |'
         'A4:.5 C5 E5 A5 G#5 A5 | B5:.5 A5 E5:1 C5 | G#4:.5 B4 D5 E5 G#5 B5 | A5:1 G5 E5 | F5:.5 E5 D5 C5 A4:1 | G4:.5 C5 E5:1 G5 | F5:.5 D5 B4 G4 A4 B4 | C5:2 -:1')
    brilhos = '-:3 | -:1 G5:.5 C6 E6 G6 | -:3 | -:1 G5:.5 B5 D6 F6 | -:3 | -:3 | -:3 | -:1 E6:.5 D6 C6 G5 | -:3 | -:3 | -:3 | -:1 A5:.5 C6 F6 A6 | -:3 | -:3 | -:3 | -:1 G5:.5 C6 E6 G6'
    f.trilha('sanfona', 0, -.05)
    f.trilha('violino', -9, .28, 1.3)
    f.trilha('sininhos', -15, .35, 1.3)
    f.trilha('violao', -13, -.28)
    f.trilha('fole', -10, -.15)
    f.trilha('baixo', -8, 0, .4)
    f.trilha('escova', -18, .15)
    f.trilha('triangulo', -22, .4)
    f.toca('sanfona', 'sanfona', a, .8, em=0, liga=.97)
    f.toca('sanfona', 'sanfona', b, .85, em=16, liga=.93)
    f.toca('sanfona', 'sanfona', a, .85, em=32, liga=.97)
    f.toca('sanfona', 'sanfona', 'C5:1 B4:.5 C5 E5:1 | C5:2 G4:1 | B4:1 A#4:.5 B4 D5:1 | B4:2 G4:1 | G4:3 | B4:1 D5 B4 | C5:3 | E4:3 | C5:1 B4:.5 C5 E5:1 | E5:2 G5:1 | F5:1 E5:.5 F5 D5:1 | A4:2 D5:1 | C5:1 E5 C5 | B4:3 | E4:3 | E4:2 -:1', .55, em=32, liga=.95)
    f.toca('violino', 'cordas', 'G4:3 | G4 | F4 | F4 | F4 | F4 | E4 | E4 | G4 | G4 | A4 | A4 | G4 | F4 | E4 | E4', .55, em=0, liga=1.)
    f.toca('violino', 'cordas', 'C5:3 | C5 | B4 | C5 | D5 | C5 | B4 | B4:2 D5:1 | C5:3 | C5 | B4 | C5 | A4 | G4 | B4 | G4', .6, em=16, liga=1.)
    f.toca('violino', 'violino', 'G5:3 | E5:2 G5:1 | F5:3 | D5:2 F5:1 | D5:3 | F5:3 | G5:3 | E5:3 | G5:3 | E5:2 G5:1 | F5:3 | A5:2 F5:1 | G5:3 | F5:3 | E5:3 | E5:2 -:1', .55, em=32, liga=1.)
    for em in (0, 32):
        f.toca('sininhos', 'celesta', brilhos, .7, em=em)
    for em, h in ((0, ha), (16, hb), (32, ha)):
        for c in range(16):
            f.nota('baixo', 'baixo', (em + c) * 3, grau(aqui(h, c * 3), 1 if c % 2 == 0 or aqui(h, c * 3) != aqui(h, c * 3 - 3) else -5, 40), f.seg * 1.2, .9)
        batida(f, 'violao', 'violao', h, [(1, .7), (2, .6)], 59, 4, em, .75, rola=.009)
        batida(f, 'fole', 'bandoneon', h, [(1, .5), (2, .42)], 57, 3, em, .6, curto=1.)
    f.bate('escova', 'escova', '..x.x.', compassos=48, v=.55)
    f.bate('triangulo', 'triangulo', 'x.....', em=16, compassos=16, v=.5)
    return f, junta(ha, hb, ha)


# ================================================================ Nova York: suingue de Broadway com trompete de surdina
def nova_york():
    f = Faixa(144, 32, suingue=.64, sala=(.9, .13), brilho=.3)
    a1, a2 = 'C6 | A7 | Dm7 | G7 | Em7 A7 | Dm7 G7 | C6 A7 | Dm7 G7', 'C6 | A7 | Dm7 | G7 | Em7 A7 | Dm7 G7 | C6 F6 | C6'
    h = cifras(a1 + ' | ' + a2 + ' | E7 | E7 | A7 | A7 | D7 | D7 | G7 | G7 | ' + a2)
    corpo = 'G4:.5 A4 C5! E5:1 C5:.5 A4:1 | C#5:.5 E5 G5! E5:1 C#5:.5 A4:1 | D5:.5 F5 A5! F5:1 D5:.5 A4:1 | B4:1 D5:.5 F5:1 E5:.5 D5:1 | G5:1 E5:.5 G5:1 E5:.5 C#5:1 | F5:1 D5:.5 F5:1 D5:.5 B4:1 | '
    vira = 'C5:.5, -:.5 E5:.5 G5:1 A5:.5 G5:1 | C6:1!, -:3'
    f.trilha('saxes', 0, -.12)
    f.trilha('trompete', 0, .06)
    f.trilha('trombone', -.5, .12)
    f.trilha('metais', -5, .1)
    f.trilha('piano', -8, -.35)
    f.trilha('baixo', -4, 0, .35)
    f.trilha('conducao', -16, .3, .7)
    f.trilha('chimbal', -19, -.25, .6)
    f.trilha('caixa', -16, .05)
    f.trilha('bumbo', -14, 0, .4)
    fecha = 'C5:.5, -:.5 C5:.5 E5:1 D5:.5 C#5:1 | -:4'
    for som, v, oitava in (('clarinete', .85, 0), ('sax', .7, -1)):
        f.toca('saxes', som, corpo + fecha, v, em=0, oitava=oitava, liga=.9)
        f.toca('saxes', som, corpo + vira, v * .8, em=24, oitava=oitava, liga=.9)
    f.toca('trompete', 'trompete', corpo + vira, .75, em=8, liga=.84)
    f.toca('trompete', 'metais', corpo + vira, .8, em=24, liga=.84)
    f.toca('trompete', 'trompete', corpo + vira, .7, em=24, liga=.84)
    ponte = 'B4:1.5 G#4:.5 B4 D5:1.5 | E5:1 D5:.5 B4 G#4:1 -:1 | C#5:1.5 A4:.5 C#5 E5:1.5 | G5:1 E5:.5 C#5 A4:1 -:1 | D5:1.5 A4:.5 D5 F#5:1.5 | A5:1 F#5:.5 D5 C5:1 -:1 | B4:.5 D5 F5 A5 G5:2 | F5:.5 D5 B4 G4 A4 B4 C5 D5'
    f.toca('trombone', 'trombone', ponte, .8, em=16, oitava=-1, liga=.92)
    f.toca('trombone', 'clarinete', ponte, .5, em=16, liga=.92)
    # os metais respondem no fim de cada frase
    ataque = {7: 'D5+F5+A5:.5!, -:1 D5+F5+A5:.5, -:.5 F5+G5+B5:1.5!', 15: '-:1.5 E5+G5+A5:.5, -:1 G4+C5+E5:1!,', 23: '-:2 B4+D5+F5:.5, D5+F5+G5:.5, -:.5 F5+G5+B5:.5!,', 31: '-:1.5 E5+G5+A5:.5, -:.5 F5+G5+B5:.5, -:.5 F5+G5+B5:.5!,'}
    for c, frase in ataque.items():
        f.toca('metais', 'metais', frase, .85, em=c, liga=.9)
        f.toca('metais', 'trombone', frase, .75, em=c, oitava=-1, liga=.9)
    f.toca('metais', 'metais', 'B3+D4+G#4:.5, -:3.5 | -:1.5 B3+D4+G#4:.5, -:2 | C#4+G4:.5, -:3.5 | -:1.5 C#4+G4:.5, -:2 | C4+F#4+A4:.5, -:3.5 | -:1.5 C4+F#4+A4:.5, -:2 | B3+F4+G4:.5, -:3.5 | -:4', .55, em=16)
    f.toca('piano', 'piano', '-:4 | -:1.5 E5+G#5:.5 -:.5 G#5+B5:1.5 | -:4 | -:1.5 E5+G5:.5 -:.5 A5+C#6:1.5 | -:4 | -:1.5 F#5+A5:.5 -:.5 A5+C6:1.5 | -:4 | -:4', .65, em=16)
    for c in range(32):
        for t, d in ([(0, .9), (1.5, .4)] if c % 2 == 0 else [(.5, .4), (2.5, .9)]):
            raiz, inter = acorde(aqui(h, c * 4 + t))
            vozes = [raiz + i for i in inter if i not in (0, 7)] + [raiz + 14] + ([raiz + 9] if 9 not in inter and 10 not in inter[-1:] else [])
            for m in perto(vozes, 61, 3):
                f.nota('piano', 'piano', c * 4 + t, m, d * f.seg, .62)
    antes = 40                                                          # baixo que caminha: fundamental, terça ou quinta, e chega no próximo acorde por meio tom
    for q in range(128):
        este, outro = aqui(h, q), aqui(h, (q + 1) % 128)
        if any(abs(t - q) < 1e-6 for t, _, _ in h) or q % 4 == 0:
            alvo = [grau(este, 1, 28) + 12 * k for k in range(3)]
        elif outro != este:
            r = min((m for m in (grau(outro, 1, 28) + 12 * k for k in range(3)) if 34 <= m <= 52), key=lambda m: abs(m - antes))
            alvo = [r + 1, r - 1]
        else:
            alvo = [grau(este, g, 28) + 12 * k for g in ((3, 5) if q % 4 != 2 else (5, 8)) for k in range(2)]
        antes = min((m for m in alvo if 33 <= m <= 53 and m != antes), key=lambda m: abs(m - antes) + .2 * abs(m - 43))
        f.nota('baixo', 'baixo', q, antes, f.seg * .95, .9 if q % 2 == 0 else .82)
    f.bate('conducao', 'conducao', 'x...X.x.x...X.x.', compassos=32, v=.75)
    f.bate('chimbal', 'chimbal_pe', '....X.......X...', compassos=32, v=.8)
    f.bate('caixa', 'escova', 'o...X...o...X...', compassos=32, v=.6)
    f.bate('caixa', 'caixa_jazz', '..............o.' + '......o.......x.', compassos=32, v=.5)
    f.bate('bumbo', 'bumbo_jazz', 'x...o...x...o...', compassos=32, v=.65)
    for c in (7, 15, 23, 31):
        f.golpe('bumbo', 'bumbo_jazz', c * 4 + 1.5, .9)
        f.golpe('caixa', 'caixa_jazz', c * 4 + 3.5, .75)
    for c in (0, 16, 24):
        f.golpe('conducao', 'prato_fino', c * 4, .6)
    return f, h


# ================================================================ Monte Fuji: koto, shakuhachi e shamisen
def fuji():
    f = Faixa(96, 24, sala=(1.9, .28))
    ha = cifras('Am | F | F | E5 | Am | F | E5 | Am')
    hb = cifras('C | G | Am | Am | F | G | Am | Am')
    a = 'A4:1.5 B4:.5 C5:1 E5 | F5:1.5 E5:.5~ C5:1 B4 | C5:1 B4:.5 A4 F4:1 A4 | B4:3 -:1 | A4:1.5 B4:.5 C5:1 E5 | F5:1 A5 E5:2 | F5:.5 E5 C5:1 B4 E4:.5 B4 | A4:3 -:1'
    b = 'E5:.5 G5 A5 G5 E5 D5 C5:1 | D5:.5 E5 G5 E5 D5:2 | E5:.5 G5 A5 C6 A5 G5 E5:1 | D5:.5 E5 D5 C5 A4:2 | C5:.5 D5 E5 G5 A5:1 G5:.5 E5 | G5:.5 E5 D5 C5 D5:2 | E5:.5 D5 C5 A4 C5 D5 E5 G5 | A5:1 E5 A4:2'
    f.trilha('flauta', 0, .1, 1.4)
    f.trilha('koto', -4, -.25)
    f.trilha('koto2', -8, .35)
    f.trilha('shamisen', -.5, .12, .7)
    f.trilha('grave', -7, 0, .5)
    f.trilha('colchao', -17, 0, 1.5)
    f.trilha('taiko', -7, 0, .9)
    f.trilha('blocos', -18, .3)
    f.trilha('sinos', -17, .4, 1.6)
    f.toca('flauta', 'shakuhachi', a, .8, em=0)
    f.toca('flauta', 'shakuhachi', a, .85, em=16)
    f.toca('flauta', 'shakuhachi', '-:4 | -:2 D5:1 B4 | -:4 | -:2 A4:2 | -:4 | -:2 G4:1 B4 | -:4 | -:4', .45, em=8)
    f.toca('shamisen', 'koto', b, .95, em=8)
    f.toca('shamisen', 'shamisen', b, .7, em=8, oitava=-1)
    f.toca('shamisen', 'banjo', b, .35, em=8, oitava=-1)
    dedilha = lambda *ms: ' '.join(f'{m}:.5' for m in ms) + ' |'
    volta = (dedilha('A3', 'E4', 'A4', 'B4', 'C5', 'B4', 'A4', 'E4') + dedilha('F3', 'C4', 'F4', 'A4', 'C5', 'A4', 'F4', 'C4') + dedilha('F3', 'C4', 'A4', 'C5', 'E5', 'C5', 'A4', 'F4') + dedilha('E3', 'B3', 'E4', 'B4', 'E5', 'B4', 'F4', 'E4')
             + dedilha('A3', 'E4', 'A4', 'B4', 'C5', 'B4', 'A4', 'E4') + dedilha('F3', 'C4', 'F4', 'A4', 'C5', 'A4', 'F4', 'C4') + dedilha('E3', 'B3', 'E4', 'F4', 'B4', 'E5', 'F5', 'E5') + dedilha('A3', 'E4', 'A4', 'B4', 'E5', 'C5', 'B4', 'A4'))
    f.toca('koto', 'koto', volta, .75, em=0, liga=2.4)
    f.toca('koto', 'koto', volta, .75, em=16, liga=2.4)
    f.toca('koto', 'koto', dedilha('C4', 'G4', 'E4', 'G4', 'C4', 'G4', 'E4', 'G4') + dedilha('G3', 'D4', 'B3', 'D4', 'G3', 'D4', 'G4', 'D4') + dedilha('A3', 'E4', 'C4', 'E4', 'A3', 'E4', 'A4', 'E4') + dedilha('A3', 'E4', 'C4', 'E4', 'A3', 'E4', 'C4', 'E4')
           + dedilha('F3', 'C4', 'A3', 'C4', 'F3', 'C4', 'A4', 'C4') + dedilha('G3', 'D4', 'B3', 'D4', 'G3', 'D4', 'B4', 'D4') + dedilha('A3', 'E4', 'C4', 'E4', 'A3', 'E4', 'C4', 'E4') + dedilha('A3', 'E4', 'A4', 'C5', 'E5', 'C5', 'A4', 'E4'), .65, em=8, liga=2.)
    for c, notas in ((3, (76, 77, 81, 83, 84, 88)), (15, (69, 72, 76, 77, 81, 84)), (19, (76, 77, 81, 83, 84, 88)), (23, (88, 84, 83, 81, 77, 76))):
        corre(f, 'koto2', 'koto', c * 4 + 3, notas, .12, .6, 1.2)
    for em, h in ((0, ha), (8, hb), (16, ha)):
        baixo(f, 'grave', 'baixo', h, [(0, 2, 1), (2, 1.5, 5)], 40, em, .8)
        colchao(f, 'colchao', 'cordas_lentas', h, 57, 2, em, .5)
    f.bate('taiko', T.taiko, 'X.........o.....' + 'X.....x...x.....', em=0, compassos=8, v=.75)
    f.bate('taiko', T.taiko, 'X.....x.x.......' + 'X.....x.x...o.o.', em=8, compassos=8, v=.9)
    f.bate('taiko', T.taiko, 'X.......x.....o.' + 'X.....x...x.oxxX', em=16, compassos=8, v=.9)
    f.bate('taiko', T.taiko_agudo, '....o.......o.o.', em=8, compassos=16, v=.6)
    f.bate('blocos', 'madeira', '....x.......x...', compassos=24, v=.7)
    for c in range(0, 24, 4):
        f.golpe('sinos', T.rin, c * 4, .8 if c % 8 == 0 else .55)
    return f, junta(ha, hb, ha)


# ================================================================ Muralha: festa com dizi, guzheng, erhu e tambor
def muralha():
    f = Faixa(112, 24, sala=(1.3, .18), brilho=.2)
    ha = cifras('G | D5 | Em | C5 G | Em | G D5 | C5 Em | D5 G')
    hb = cifras('Em | G | D5 | Em | G | G D5 | C5 Em | D5')
    a = 'D5:1 E5:.5 G5 E5 D5 B4:1 | A4:.5 B4 D5 B4 A4:2 | B4:1 D5:.5 E5 G5 E5 D5:1 | E5:.5 D5 B4 A4 G4:2 | G5:1^ A5:.5 B5 A5 G5 E5:1 | D5:.5 E5 G5 E5 D5:2 | E5:.5 G5 A5 G5 E5 D5 B4 D5 | A4:1 B4:.5 A4 G4:2'
    b = 'E5:2 G5:1~ A5:1~ | B5:1.5 A5:.5~ G5:2 | A5:1 G5:.5 E5~ D5:1 E5~ | E5:4 | D5:1.5 E5:.5~ G5:1 A5~ | B5:1 D6~ A5:2~ | G5:.5 A5 G5 E5 D5:1 B4~ | A4:1 B4~ D5:2~'
    f.trilha('dizi', 0, .08)
    f.trilha('erhu', 0, -.1, 1.3)
    f.trilha('pipa', -6, -.35)
    f.trilha('guzheng', -6, .3)
    f.trilha('baixo', -6, 0, .4)
    f.trilha('colchao', -16, 0, 1.4)
    f.trilha('tambor', -7, 0, .8)
    f.trilha('pratinho', -19, .25)
    f.trilha('blocos', -14, -.2)
    f.trilha('gongo', -14, 0, 1.2)
    f.toca('dizi', 'dizi', a, .85, em=0, liga=.92, oitava=0)
    f.toca('dizi', 'dizi', a, .9, em=16, liga=.92, oitava=0)
    f.toca('dizi', 'flautim', a, .45, em=16, liga=.9, oitava=1)
    f.toca('erhu', 'erhu', b, .85, em=8, liga=1.)
    f.toca('pipa', 'santur', a.replace('^', ''), .7, em=16)
    f.toca('pipa', 'santur', '-:4 | -:2 A5:2* | -:4 | -:2 G5:2* | -:4 | -:2 D5:2* | -:4 | -:2 G5:2*', .55, em=0)
    f.toca('pipa', 'banjo', '-:4 | -:2 D5:.5 E5 D5 B4 | -:4 | -:1 B4:.5 D5 E5 G5 A5 B5 | -:4 | -:2 D5:.5 E5 G5 A5 | -:4 | -:2 D5:.25 E5 G5 A5 B5 A5 G5 E5', .6, em=8)
    onda = {'G': 'G3 D4 G4 A4 B4 A4 G4 D4', 'Em': 'E3 B3 E4 G4 B4 G4 E4 B3', 'D5': 'D3 A3 D4 E4 A4 E4 D4 A3', 'C5': 'C3 G3 C4 D4 G4 D4 C4 G3'}
    for em, h in ((0, ha), (8, hb), (16, ha)):
        for t, d, nome in h:
            for k, m in enumerate(partitura(' '.join(x + ':.5' for x in onda[nome].split()))[:int(d * 2)]):
                f.nota('guzheng', 'koto', em * 4 + t + k * .5, m[1][0], 1.1, .8 if k == 0 else .62)
        baixo(f, 'baixo', 'baixo', h, [(0, 1.8, 1), (2, 1, 1), (3, .9, 5)], 40, em)
        colchao(f, 'colchao', 'cordas_lentas', h, 57, 2, em, .5)
    escala = [m for m in range(62, 92) if m % 12 in (7, 9, 11, 2, 4)]
    for c, notas in ((7, escala), (15, escala), (23, escala[::-1])):
        corre(f, 'guzheng', 'koto', c * 4 + 2.6, notas, .105, .55, 1.)
    f.bate('tambor', T.taiko_agudo, 'X...x.x.X.......' + 'X...x.x.X.xxx.x.', em=0, compassos=8, v=.8)
    f.bate('tambor', T.taiko, 'X.......x.......' + 'X.......x.x.o.o.', em=8, compassos=8, v=.75)
    f.bate('tambor', T.taiko_agudo, 'X.xxx.x.X.x.x...' + 'X.xxx.x.XoxoXoxX', em=16, compassos=8, v=.9)
    f.bate('tambor', T.taiko, 'X.......X.......', em=16, compassos=8, v=.8)
    f.bate('pratinho', 'pratinho', 'X.......x.......', em=0, compassos=8, v=.55)
    f.bate('pratinho', 'pratinho', 'X...x...X...x.x.', em=16, compassos=8, v=.65)
    for tecla, padrao in ((58, '..x...x...x...x.'), (66, '...o...o...o..oo')):
        f.bate('blocos', (1, 115, tecla), padrao, compassos=24, v=.75)
    for c in (0, 8, 16):
        f.golpe('gongo', T.gongo, c * 4, .9)
    return f, junta(ha, hb, ha)


# ================================================================ Taj Mahal: cítara, bansuri, tanpura e tabla, em raga Yaman
def taj():
    f = Faixa(104, 24, sala=(1.8, .24))
    a = 'B3:.5 D4 E4:1.5 D4:.5 E4 F#4 | G4:1.5 F#4:.5 E4:1 D4 | E4:.5 F#4 A4:1 G4:.5 F#4 E4:1 | D4:.5 E4 D4 B3 C4:2 | E4:.5 G4 A4 B4 C5:1.5 B4:.5 | A4:.5 B4 A4 G4 F#4 G4 E4:1 | D4:.5 E4 F#4 A4 G4 F#4 E4 D4 | B3:.5 D4 C4:3'
    b = 'G4:1 A4:.5 B4~ C5:2~ | B4:.5 C5 D5:1~ C5:.5 B4 A4:1 | G4:.5 A4 B4:1~ A4:.5 G4 F#4:1 | G4:4~ | E5:1.5 D5:.5~ C5:1 B4 | D5:1 C5:.5 B4 A4:1 B4~ | C5:.5 B4 A4 G4 F#4 E4 D4 F#4 | E4:1 D4 C4:2~'
    h = cifras('C5 | G | C5 | C5 | C5 | D | D | C5 | C5 | G | G | G | C5 | D | D | C5 | C5 | G | C5 | C5 | C5 | D | D | C5')
    f.trilha('citara', 0, -.1)
    f.trilha('bansuri', -3.2, .14, 1.5)
    f.trilha('tanpura', -11, 0, 1.)
    f.trilha('harmonio', -15, .25)
    f.trilha('santur', -10, .4, 1.4)
    f.trilha('grave', -6, 0, .5)
    f.trilha('tabla', -6, .1, .7)
    f.trilha('manjira', -21, -.35, 1.5)

    def cita(em, texto, v, oitava):                                      # a cítara puxa a corda: nota longa chega de um tom abaixo ou é esticada no meio
        for k, (t, ms, d, s) in enumerate(partitura(texto)):
            m, dur = ms[0] + 12 * oitava, f.seg * d
            puxa = ((0, -2), (.07, 0), (.3, 0)) if d >= 1 and k % 2 == 0 else ((0, 0), (dur * .55, 0), (dur * .55 + .09, 1.9 if m % 12 in (0, 7, 4) else 0), (dur * .55 + .22, 0)) if d >= 1.5 else ()
            f.nota('citara', 'citara', em * 4 + t, m, max(dur, .5) * 1.1, v * (1 if t % 1 == 0 else .84), puxa=puxa)
            f.notas.append(('citara', em * 4 + t, m, d))
            for j in range(1, int(d * 2)) if d >= 1 else ():             # a corda de bordão responde
                f.nota('santur', 'santur', em * 4 + t + j * .5, 72 if j % 2 else 67, .5, .45)
    cita(0, a, .85, 0)
    cita(16, a, .9, 0)
    f.toca('bansuri', 'bansuri', b, .8, em=8, oitava=1, liga=.99)
    f.toca('bansuri', 'bansuri', '-:4 | -:4 | -:4 | -:2 G4:.5 A4 B4 C5~ | -:4 | -:4 | -:4 | -:1 E5:.5 D5 C5:2~', .7, em=0, oitava=1)
    f.toca('bansuri', 'bansuri', 'G4:4 | B4:2 A4 | C5:4 | G4:2 E4 | G4:4 | F#4:2 A4 | F#4:4 | E4:4', .58, em=16, oitava=1)
    onda = {'C5': 'C5 E5 G5 E5 C5 E5 G5 E5 C5 E5 G5 B5 G5 E5 C5 E5', 'G': 'B4 D5 G5 D5 B4 D5 G5 D5 B4 D5 G5 B5 G5 D5 B4 D5', 'D': 'A4 D5 F#5 D5 A4 D5 F#5 D5 A4 D5 F#5 A5 F#5 D5 A4 D5'}
    for t, d, nome in h[8:24]:
        for k, m in enumerate(partitura(' '.join(x + ':.25' for x in onda[nome].split()))):
            f.nota('santur', 'santur', t + k * .25, m[1][0], .5, .6 if k % 4 == 0 else .42)
    for c in range(24):                                                  # o bordão da tanpura: pa, sa, sa, sa grave
        for k, m in enumerate((55, 60, 60, 48)):
            f.nota('tanpura', 'citara', c * 4 + k, m, 2.6, .6 if k == 3 else .45, solto=.01)
    colchao(f, 'harmonio', 'harmonio', h, 62, 2, 0, .6)
    baixo(f, 'grave', 'baixo', h, [(0, 1.9, 1), (2, .9, 1), (3, .9, 5)], 40)
    for c in range(24):                                                  # keherwa: dha ge na ti | na ka dhi na
        for k, s in enumerate(('dha', 'ge', 'na', 'ti', 'na', 'ka', 'dhi', 'na')):
            t = c * 4 + k * .5
            if s in ('dha', 'ge', 'dhi'):
                f.golpe('tabla', T.tabla_ge, t, dict(dha=.95, ge=.6, dhi=.8)[s])
            if s in ('dha', 'na'):
                f.golpe('tabla', T.tabla_na, t, .85 if s == 'dha' else .7)
            if s in ('ti', 'dhi'):
                f.golpe('tabla', T.tabla_tin, t, .75)
            if s == 'ka':
                f.golpe('tabla', T.tabla_te, t, .7)
            if c >= 8 and k in (1, 3, 5, 7):
                f.golpe('tabla', T.tabla_te, t + .25, .5)
        if c % 8 == 7:
            for k in range(8):
                f.golpe('tabla', T.tabla_na if k % 3 == 0 else T.tabla_te, c * 4 + 2 + k * .25, .5 + k * .05)
        for t in (0, 2):
            f.golpe('manjira', T.dedos, c * 4 + t, .7 if t == 0 else .4)
    return f, h


# ================================================================ Londres: marcha da guarda, com o carrilhão do Big Ben no meio
def londres():
    f = Faixa(112, 24, sala=(1.5, .18), brilho=.3)
    ha = cifras('C | G | C F | G | C | F | C G | C')
    hb = cifras('C | G | C G | C Am | C F | G | G | C')
    a = 'C5:1! C5:.75 D5:.25 E5:1 C5 | D5:1! D5:.75 E5:.25 D5:1 G4 | E5:1! E5:.75 F5:.25 G5:1 F5 | D5:2 G4:.75 A4:.25 B4:.75 G4:.25 | C5:1! E5:.75 D5:.25 C5:1 G5 | A5:1! G5:.75 F5:.25 A5:1 F5 | G5:1! E5:.75 C5:.25 D5:1 B4 | C5:1! G4:.5 G4 C5:2'
    f.trilha('pifanos', 0, .1)
    f.trilha('metais', 0, -.08)
    f.trilha('sinos', 0, 0, 1.4)
    f.trilha('cordas', -4, .2, 1.3)
    f.trilha('sininhos', -12, .35)
    f.trilha('trompas', -9, -.25)
    f.trilha('tuba', -5, 0, .6)
    f.trilha('caixa', -8, .06)
    f.trilha('bumbo', -8, 0, .7)
    f.trilha('prato', -18, -.15)
    f.toca('pifanos', 'flautim', a, .85, em=0, oitava=1, liga=.8)
    f.toca('metais', 'trompete', 'E5:4 | -:4 | G5:2 A5 | B4:2 -:2 | -:4 | -:4 | E5:2 D5 | E4+G4:1 G4:.5, G4, E4+G4+C5:2', .4, em=0, liga=.8)
    f.toca('metais', 'trompete', a, .75, em=16, liga=.84)
    f.toca('metais', 'trombone', 'E4:1! E4:.75 F4:.25 G4:1 E4 | B3:1! B3:.75 C4:.25 B3:1 D4 | G4:1! G4:.75 A4:.25 C5:1 A4 | B4:2 D4:.75 E4:.25 F4:.75 D4:.25 | E4:1! G4:.75 F4:.25 E4:1 C5 | C5:1! C5:.75 A4:.25 C5:1 A4 | E4:1! G4:.75 E4:.25 F4:1 D4 | E4:1! D4:.5 D4 E4:2', .55, em=16, liga=.84)
    f.toca('pifanos', 'flautim', '-:4 | -:2 G5:.5 A5 B5 D6 | -:4 | B5:.5 D6 G6:1 -:2 | -:4 | -:2 C6:.5 A5 C6 F6 | -:4 | E6:1 D6:.5 D6 C6:2', .5, em=16, liga=.86)
    f.toca('sininhos', 'carrilhao', a, .7, em=16)
    hora = 'C5:2 E5 | D5 G4 | C5 D5 | E5 C5 | E5 C5 | D5 G4 | G4 D5 | E5 C5'                                               # o carrilhão de Westminster na hora cheia
    f.toca('sinos', 'sino', hora, .9, em=8, liga=1.8)
    f.toca('sinos', 'tubular', hora, .6, em=8, oitava=-1, liga=1.8)
    f.toca('cordas', 'cordas', 'E5:1.5 F5:.5 G5:2 | F5:1 E5:.5 D5 B4:2 | E5:1.5 F5:.5 G5:1 B4 | C5:1 D5:.5 E5 A4:2 | G5:1.5 A5:.5 A5:1 F5 | D5:1.5 E5:.5 F5:1 D5 | B4:1.5 C5:.5 D5:1 F5 | G5:1 E5 C5:2', .65, em=8, liga=.99)
    f.toca('cordas', 'cordas', 'C4+G4:4 | B3+G4:4 | C4+G4:2 C4+A4 | B3+G4:4 | C4+G4:4 | C4+A4:4 | C4+G4:2 B3+G4 | C4+G4:4', .4, em=16)
    for em, h in ((0, ha), (8, hb), (16, ha)):
        batida(f, 'trompas', 'trompas', h, [(1, .45), (3, .45)] if em != 8 else [(0, 1.9), (2, 1.9)], 58, 3, em, .65, curto=1.)
        baixo(f, 'tuba', 'tuba', h, [(0, .85, 1), (2, .85, 5)] if em != 8 else [(0, 1.8, 1), (2, 1.8, 1)], 36, em)
    marcha = 'X..xx.x.X.xxx.x.' + 'X..xx.x.XxxxX.x.'
    for em in (0, 16):
        f.bate('caixa', 'caixa_banda', marcha, em=em, compassos=8, v=.8)
    f.bate('caixa', 'caixa_banda', 'o...o...o...o.oo', em=8, compassos=8, v=.55)
    for c, t, d in ((3, 2, 2), (15, 0, 4), (19, 2, 2)):                  # rufo
        n = int(d * f.seg * 22)
        for k in range(n):
            f.golpe('caixa', 'caixa_banda', c * 4 + t + d * k / n, .2 + .4 * k / n, solto=.002)
    f.bate('bumbo', 'bumbo_banda', 'X.......x.......', em=0, compassos=24, v=.85)
    for c in (0, 4, 16, 20, 23):
        f.golpe('prato', 'prato_choque', c * 4 + (2 if c == 23 else 0), .8)
    return f, junta(ha, hb, ha)


# ================================================================ Moscou: dança de balalaica e bayan, com guizos de trenó
def moscou():
    f = Faixa(138, 32, sala=(1.2, .17), brilho=.2)
    ha = cifras('Em | Am B7 | Em | B7 Em | Am | Em | B7 | Em')
    hb = cifras('G | G | C | G D | Am | Em | B7 | B7')
    a = 'E5:1! B4:.5 B4 E5 F#5 G5:1 | A5:.5 G5 F#5 E5 F#5:1 B4 | G5:1! E5:.5 E5 G5 A5 B5:1 | A5:.5 G5 F#5 A5 G5:1 E5 | C6:1! B5:.5 A5 C6 B5 A5:1 | B5:1! A5:.5 G5 B5 A5 G5:1 | F#5:.5 G5 A5 F#5 D#5 F#5 B4:1 | E5:1 B4:.5 D#5 E5:2*'
    b = 'D5:1.5* E5:.5 D5:1 B4 | G5:1.5* A5:.5 G5:1 D5 | E5:1 G5:.5 E5 C5:1 E5 | D5:2* A4:1 D5 | C5:1 E5:.5 C5 A4:1 C5 | B4:1 E5:.5 B4 G4:1 B4 | F#5:1 E5:.5 D#5 F#5:1 A5 | B5:2* B4:1 -:1'
    terca = 'G4:1 G4:.5 G4 G4 A4 B4:1 | C5:.5 B4 A4 G4 D#5:1 F#4 | B4:1 B4:.5 B4 B4 C5 E5:1 | D#5:.5 B4 D#5 F#5 E5:1 B4 | A5:1 G5:.5 E5 A5 G5 E5:1 | G5:1 E5:.5 E5 G5 E5 E5:1 | D#5:.5 E5 F#5 D#5 B4 D#5 F#4:1 | G4:1 G4:.5 F#4 G4:2*'
    f.trilha('balalaica', 0, -.12)
    f.trilha('bayan', -1.5, .16)
    f.trilha('segunda', -7, -.35)
    f.trilha('acordes', -9, .3)
    f.trilha('baixo', -5, 0, .4)
    f.trilha('coro', -11, 0, 1.4)
    f.trilha('guizos', -15, .2)
    f.trilha('pe', -10, 0, .6)
    f.trilha('pandeirola', -19, -.3)
    f.trilha('sininhos', -13, .35, 1.3)
    for em in (0, 8, 24):
        f.toca('balalaica', 'santur', a, .9, em=em)
    for em in (8, 24):
        f.toca('segunda', 'santur', terca, .7, em=em)
        f.toca('bayan', 'bandoneon', a.replace('*', ''), .55 if em == 8 else .7, em=em, oitava=-1, liga=.88)
    f.toca('bayan', 'sanfona', b.replace('*', ''), .8, em=16, liga=.92)
    f.toca('bayan', 'bandoneon', b.replace('*', ''), .8, em=16, oitava=-1, liga=.92)
    f.toca('balalaica', 'santur', b, .55, em=16)
    f.toca('sininhos', 'carrilhao', b.replace('*', ''), .5, em=16)
    f.toca('sininhos', 'carrilhao', a.replace('*', ''), .5, em=24)
    for em, h in ((0, ha), (8, ha), (16, hb), (24, ha)):
        baixo(f, 'baixo', 'baixo', h, [(0, .9, 1), (2, .9, 5)], 40, em, .9)
        batida(f, 'acordes', 'bandoneon', h, [(1, .4), (3, .4)], 62, 3, em, .6, curto=1.)
        batida(f, 'acordes', 'violao', h, [(1, .5), (3, .5)], 60, 3, em, .7, rola=.006, curto=1.)
    colchao(f, 'coro', 'coro', hb, 62, 3, 16, .6)
    colchao(f, 'coro', 'coro', ha, 62, 3, 24, .6)
    colchao(f, 'coro', 'cordas_lentas', junta(hb, ha), 62, 3, 16, .45)
    f.bate('guizos', 'guizos', 'X...x...x...x...', compassos=32, v=.6)
    f.bate('pe', 'bumbo_banda', 'X.......x.......', compassos=32, v=.75)
    f.bate('pe', 'caixa', '....o.......o...', em=8, compassos=24, v=.4)
    f.bate('pe', 'caixa', '....x...x.x.xxxx', em=23, compassos=1, v=.5)
    f.bate('pandeirola', 'pandeirola', '....X.......X...', em=8, compassos=24, v=.75)
    return f, junta(ha, ha, hb, ha)


# ================================================================ Rio: samba. A bateria manda, os metais chamam e o coro responde "lá, laiá"
def cavaco(f, nome, h, toca, em=0, compassos=1, centro=72, v=.8):
    """Cavaquinho de samba: a mão não para nas semicolcheias, os acentos andam com o tamborim e o resto sai abafado. O acorde novo entra uma semicolcheia antes."""
    for q in range(em * 16, (em + compassos) * 16):
        t, forte = q / 4, toca[q % len(toca)] == 'x'
        raiz, inter = acorde(aqui(h, (t + (.25 if q % 8 == 7 else 0)) % (f.compassos * 4)))
        cordas = perto([raiz + i for i in inter], centro, 4)[::1 if q % 2 == 0 else -1]
        for j, m in enumerate(cordas):
            onde, forca = t + j * .006 / f.seg, v * (1.1 if q % 8 == 4 else 1) * (.95 if q % 2 else 1)
            if forte:
                f.nota(nome, 'cavaquinho', onde, m, .2, forca, solto=.002)
                f.nota(nome, 'bandolim', onde, m, .16, forca * .8, solto=.002)
            else:
                f.nota(nome, 'abafada', onde, m, .03, forca * .5, solto=.002)


def canta(f, nome, texto, silabas, v=.9, em=0, oitava=-1):
    """O coro canta a frase, uma letra por nota: l de 'lá', i de 'iá'. Nota colada na anterior chega escorregando."""
    frase, silabas, fim, antes = partitura(texto, f.tempos), silabas.replace(' ', ''), -1, 0
    assert len(frase) == len(silabas), f'{len(frase)} notas para {len(silabas)} sílabas'
    for (t, (m, *_), d, sinais), s in zip(frase, silabas):
        q, m = t + em * f.tempos, m + 12 * oitava
        de = max(-5, min(5, antes - m)) * .6 if abs(t - fim) < .01 else 0.
        f.poe(nome, q, T.canto(m, round(f.seg_em(q + d) - f.seg_em(q), 2), s, round(de, 1)), v * (1.15 if '!' in sinais else 1), antes=T.COMECO)
        f.notas.append((nome, q, m, d))
        fim, antes = t + d, m


def rio():
    f = Faixa(116, 28, sala=(.8, .1), brilho=1., ginga=(.25, .48, .715), kbps=112)     # a 3ª e a 4ª semicolcheia de cada tempo chegam antes: é a ginga
    quadrado = cifras('C A7 | Dm G7 | C A7 | Dm G7')
    ha = cifras('C Ebdim | Dm G7 | Dm G7 | C C7 | F F#dim | C A7 | Dm G7 | C G7')
    hb = cifras('Am Am | Dm E7 | Am A7 | Dm Dm | Dm G7 | C A7 | D7 D7 | G7 G7')
    h = junta(quadrado, ha, hb, ha)
    # as frases caem nos mesmos lugares do tamborim: por isso quase nada começa no tempo forte
    chama = ('G4:.5 C5 E5:.25 E5:.5! Eb5:1 C5:.5 A4:.25 C5:.5 | -:4 | A4:.5 D5 F5:.25 F5:.5! F5:1 E5:.5 D5:.25 F5:.5 | -:4 |'
             'A5:.5 A5 A5:.25 G5:.5 A5:1! F#5:.5 A5:.25 F#5:.5 | -:4 | F5:.5 F5 E5:.25 D5:.5 F5:1! E5:.5 D5:.25 B4:.5 | C5:1.25 -:2.75')
    responde = ('-:4 | D5:.75 D5:.25 F5:.5 E5:.25 D5:2! -:.25 | -:4 | E5:.75 E5:.25 G5:.5 F5:.25 E5:2! -:.25 |'
                '-:4 | G5:.75 G5:.25 A5:.5 G5:.25 E5:1! C#5:.5 E5:.25 G5:.5 | -:4 | C5:1.25 -:2.75')
    abre = '-:4 | -:.5 A4 D5:.25 F5:.5 E5:.25 D5:1.5! -:.5 | -:4 | -:.5 A4 D5:.25 F5:.5 E5:.25 D5:1! B4:.5 G4'
    embaixo = ('E4:.5 G4 C5:.25 C5:.5 C5:1 A4:.5 F#4:.25 A4:.5 | A4:.75 A4:.25 D5:.5 C5:.25 B4:2 -:.25 | F4:.5 A4 D5:.25 D5:.5 D5:1 C5:.5 B4:.25 D5:.5 | C5:.75 C5:.25 E5:.5 D5:.25 C5:2 -:.25 |'
               'F5:.5 F5 F5:.25 E5:.5 F#5:1 D#5:.5 F#5:.25 D#5:.5 | E5:.75 E5:.25 F5:.5 E5:.25 C#5:1 A4:.5 C#5:.25 E5:.5 | D5:.5 D5 C5:.25 A4:.5 D5:1 C5:.5 B4:.25 G4:.5 | G4:1.25 -:2.75')
    segunda_parte = ('-:.5 E5 E5:.25 D5:.5 C5:1! B4:.5 C5:.25 D5:.5 | D5:.75 F5:.25 E5:.5 D5:.25 B4:1.25! G#4:.5 B4 | C5:.5 C5 B4:.25 C5:.5 E5:1! G5:.5 E5:.25 C#5:.5 | D5:.75 F5:.25 A5:.5 G5:.25 F5:2! -:.25 |'
                     'A5:.5 A5 A5:.25 G5:.5 F5:1! E5:.5 D5:.25 B4:.5 | E5:.75 G5:.25 E5:.5 D5:.25 C#5:1.25! E5:.5 G5 | F#5:.5 F#5 F#5:.25 E5:.5 F#5:1! A5:.5 F#5:.25 D5:.5 | G5:.75! F5! D5:.5! -:2')
    baixaria = '-:4 | -:2 G3:.25 A3 B3 G3 F3 E3 D3 C#3 | -:4 | -:2 C3:.25 D3 E3 G3 Bb3 A3 G3 E3 | -:4 | -:2 A3:.25 G3 F3 E3 C#3 E3 G3 E3 | -:4 | '
    sobe, para = '-:1.5 A2:.25 B2 C3 B2 A2 G2 A2 B2 C3 G#2', '-:4'
    desce = '-:4 | -:2 E3:.25 D3 C3 B2 G#2 B2 D3 E3 | -:4 | -:2 D3:.25 F3 A3 C4 B3 A3 G3 F3 | -:4 | -:2 A2:.25 B2 C#3 E3 G3 E3 C#3 A2 | -:4 | -:4'
    f.trilha('metais', -1, -.12)
    f.trilha('sax', 0, .1)
    f.trilha('coro', 1, .1, 1.3)
    f.trilha('bandolim', -12, .3)
    f.trilha('cavaquinho', -7, -.3, .8)
    f.trilha('violao', -8, .32, .8)
    f.trilha('baixo', -8, 0, .4)
    f.trilha('surdo', 0, 0, .5)
    f.trilha('caixa', -4, .12, .8)
    f.trilha('tamborim', -3, -.35, .9)
    f.trilha('pandeiro', -5, .25, .7)
    f.trilha('platinelas', -10, .3, .6)
    f.trilha('ganza', -15, -.2, .5)
    f.trilha('agogo', -10, .4, .9)
    f.trilha('cuica', -3, -.3, 1.2)
    f.trilha('repique', -5, .2, .9)
    f.trilha('apito', -13, -.05, 1.2)
    # melodia
    canta(f, 'coro', abre, 'llili llilill')
    for em in (4, 20):
        f.toca('metais', 'trombone', chama, .9, em=em, oitava=-1, liga=.82)
        f.toca('metais', 'sax_tenor', chama, .75, em=em, oitava=-1, liga=.82)
        f.toca('metais', 'trompete', chama, .5, em=em, liga=.78)
        canta(f, 'coro', responde, 'llili llili llililli l', em=em)
    canta(f, 'coro', chama, 'lllillli lllillli lllillli lllillli l', em=20)
    f.toca('metais', 'trombone', responde, .7, em=20, oitava=-1, liga=.82)
    f.toca('metais', 'trompete', embaixo, .5, em=20, liga=.78)
    f.toca('sax', 'sax_tenor', segunda_parte, .95, em=12, oitava=-1, liga=.88)
    f.toca('bandolim', 'bandolim', segunda_parte, .75, em=12)
    # cordas
    for em, quantos in ((0, 19), (20, 7)):
        cavaco(f, 'cavaquinho', h, 'x.x.xx.x.x.x.xx.', em, quantos)
    for em, parte in ((0, quadrado), (4, ha), (12, hb[:-2]), (20, ha[:-2])):
        batida(f, 'violao', 'violao', parte, [(.75, .2), (1.25, .4), (1.75, .2), (2.75, .2), (3.25, .4), (3.75, .2)], 57, 3, em, .6, rola=.006)
        baixo(f, 'baixo', 'baixo', parte, [(0, .6, 1), (.75, .25, 5), (1, .9, 5), (2, .6, 1), (2.75, .25, 5), (3, .9, 1)], 36, em, .85)
    f.toca('violao', 'violao', '-:4 | -:2 G3:.25 F3 E3 D3 C3 B2 A2 B2 | -:4 | -:2 G2:.25 A2 B2 D3 F3 E3 D3 B2', .95, em=0, liga=1.1)
    f.toca('violao', 'violao', baixaria + sobe, .95, em=4, liga=1.1)
    f.toca('violao', 'violao', desce, .95, em=12, liga=1.1)
    f.toca('violao', 'violao', baixaria + para, .95, em=20, liga=1.1)
    # bateria: nos compassos 19 e 27 ela para com os metais, e o repique chama de volta
    roda = [c for c in range(28) if c not in (19, 27)]
    cheio = [c for c in roda if c < 4 or c > 19]

    def bate(nome, peca, *padroes, onde=roda, v=.85):
        for c in onde:
            f.bate(nome, peca, padroes[c % len(padroes)], em=c, v=v)
    bate('surdo', T.surdo_primeira, '....X.......X...', v=1.)
    bate('surdo', T.surdo_segunda, 'x.......x.......', v=.95)
    bate('surdo', T.surdo_corte, '..x..x.x.x......', '..x..x.x.x.x..x.', v=.6)
    bate('caixa', T.caixa, 'x..xx..xx..xx..x', v=.9)
    bate('caixa', T.caixa_leve, '.oo..oo..oo..oo.', v=.9)
    bate('tamborim', T.tamborim, 'x.X.Xx.X.x.X.Xx.', onde=[c for c in roda if c < 20])
    bate('tamborim', T.tamborim, 'XooXXooXXooXXooX', onde=[c for c in roda if c > 19])
    bate('pandeiro', T.pandeiro_polegar, 'o...X..oo...X...')
    bate('pandeiro', T.pandeiro_tapa, '..x...X...x...X.', '..x...X...x..xX.')
    bate('platinelas', T.platinela, 'xooXxooXxooXxooX')
    bate('ganza', T.ganza, 'XooXXooXXooXXooX')
    bate('agogo', T.agogo, 'x.x....x.x.x....', onde=cheio)
    bate('agogo', T.agogo_grave, '....xx.......xx.', onde=cheio)
    bate('repique', T.repique, 'x.oox.oox.oox.oo', onde=cheio, v=.7)
    bate('repique', T.repique_aro, '...x...x...x..x.', onde=cheio, v=.7)
    for c in (0, 1, 2, 3, 5, 7, 11, 15, 21, 23, 25):                      # a cuíca conversa na entrada e depois responde no fim das frases
        a, b, l = ('x..x..x.x.......', '..x..x......x.x.', '..........x.....') if c in (0, 2) else ('........x.xx....', '.........x...x..', '..............x.') if c % 4 == 3 else ('........x..x.x..', '..........x...x.', '................')
        bate('cuica', T.cuica_fina, a, onde=[c])
        bate('cuica', T.cuica_grossa, b, onde=[c])
        bate('cuica', T.cuica_longa, l, onde=[c])
    for c in (19, 27):
        bate('surdo', T.surdo_primeira, 'X..X..X.........', onde=[c], v=1.)
        bate('caixa', T.caixa, 'X..X..X.........', onde=[c])
        bate('repique', T.repique_aro, 'X..X..X.X..X..X.', onde=[c], v=.9)
        bate('repique', T.repique, '.........xx.xx.x', onde=[c], v=.9)
        batida(f, 'cavaquinho', 'cavaquinho', [(0, 4, 'G7' if c == 19 else 'C')], [(0, .3), (.75, .3), (1.5, .3)], 72, 4, c, .9, rola=.005)
        baixo(f, 'baixo', 'baixo', [(0, 4, 'G7' if c == 19 else 'C')], [(0, .5, 1), (.75, .5, 1), (1.5, .5, 1)], 36, c, .95)
    for k in range(8):                                                   # a subida do tamborim, que leva ao refrão
        f.golpe('tamborim', T.tamborim, 78 + k / 4, .3 + .08 * k)
    for t, peca in ((14, 'apito_curto'), (14.5, 'apito_curto'), (15, 'apito'), (108, 'apito'), (110, 'apito_curto'), (110.5, 'apito_curto'), (111, 'apito_curto')):
        f.golpe('apito', peca, t, .8)
    return f, h


# ================================================================ Mediterrâneo: tarantela de bandolim, canção com trêmulo e dança grega de bouzouki
def mediterraneo():
    f = Faixa(138, 32, sala=(1.1, .15), brilho=.2)
    ha = cifras('Am | Dm Am | E7 | Am | Am | Dm | Am E7 | Am')
    hb = cifras('C | G7 | G7 | C | C7 | F | C G7 | C E7')
    hc = cifras('Am | E7 | Dm | Am E7 | C | Dm | E7 | Am')

    def giro(texto):
        """Compasso de tarantela: três colcheias por tempo. Nota sozinha vale uma, com - duas, com = o tempo inteiro."""
        vale = {'-': 2 / 3, '=': 1.}
        return ' '.join(n if n == '|' else f"{n[:-1] if n[-1] in vale else n}:{vale.get(n[-1], 1 / 3):.12f}" for n in texto.split())
    a = giro('E5- E5 A5 G#5 A5 B5- A5 E5= | D5- D5 F5 E5 D5 C5- B4 A4= | B4- B4 E5 D5 E5 F5- E5 D5= | C5 B4 A4 B4 G#4 B4 A4- E4 A4= |'
             'E5- E5 A5 G#5 A5 B5- C6 A5= | A5- A5 F5 E5 F5 A5- G5 F5= | E5 F5 E5 D5 C5 D5 C5 B4 A4 G#4= | A4 C5 E5 A5 G#5 A5 A5= A4=')
    terca = giro('C5- C5 E5 D5 E5 G#5- E5 C5= | A4- A4 D5 C5 A4 A4- G#4 E4= | G#4- G#4 B4 B4 B4 D5- B4 B4= | A4 G#4 E4 G#4 E4 G#4 E4- E4 E4= |'
                 'C5- C5 E5 D5 E5 G#5- A5 E5= | F5- F5 D5 C5 D5 F5- E5 D5= | C5 D5 C5 B4 A4 B4 A4 G#4 E4 E4= | E4 A4 C5 E5 D5 E5 E5= E4=')
    b = 'G5:1.5* E5:.5 C5:1* E5 | F5:1.5* D5:.5 B4:2* | F5:1.5* D5:.5 B4:1* D5 | E5:1.5* C5:.5 G4:2* | G5:1.5* E5:.5 C5:1* E5 | A5:2* F5:1* A5 | G5:1* E5 F5* D5 | C5:2* -:.5 B4 C5 D5'
    canto = 'E4:2 G4 | D4:2 G4 | D4:2 F4 | G4:2 E4 | E4:2 Bb4 | A4:3 C5:1 | E4:2 B4 | E4:2 G#4'
    c = ('E5:.5! E5 E5:.25 F5 E5 D#5 E5:.5 C5 A4:1 | B4:.5! C5 D5:.25 E5 D5 C5 B4:.5 G#4 E4:1 | D5:.5! D5 F5:.25 G5 F5 E5 D5:.5 E5 F5:1 | E5:.5! C5 B4:.25 C5 B4 A4 G#4:.5 B4 E5:1 |'
         'G5:.5! G5 G5:.25 A5 G5 F5 G5:.5 E5 C5:1 | F5:.5! F5 F5:.25 G5 F5 E5 F5:.5 D5 A4:1 | G#4:.5! B4 D5:.25 E5 D5 C5 B4:.5 C5 D5 B4 | A4:.5! C5 E5:.25 F5 E5 D#5 E5:.5 A5 A5:1')
    cc = ('C5:.5! C5 C5:.25 D5 C5 B4 C5:.5 A4 E4:1 | G#4:.5! A4 B4:.25 C5 B4 A4 G#4:.5 E4 B3:1 | A4:.5! A4 D5:.25 E5 D5 C5 A4:.5 C5 D5:1 | C5:.5! A4 G#4:.25 A4 G#4 F#4 E4:.5 G#4 B4:1 |'
          'E5:.5! E5 E5:.25 F5 E5 D5 E5:.5 C5 G4:1 | D5:.5! D5 D5:.25 E5 D5 C5 D5:.5 A4 F4:1 | E4:.5! G#4 B4:.25 C5 B4 A4 G#4:.5 A4 B4 G#4 | E4:.5! A4 C5:.25 D5 C5 B4 C5:.5 E5 E5:1')
    f.trilha('bandolim', 0, -.1)
    f.trilha('sanfona', -3, .15)
    f.trilha('segunda', -7, .3)
    f.trilha('bouzouki', 0, .08)
    f.trilha('violao', -8, -.3)
    f.trilha('fole', -11, .3)
    f.trilha('baixo', -5, 0, .4)
    f.trilha('cordas', -13, 0, 1.4)
    f.trilha('pandeiro', -13, .2, .8)
    f.trilha('bumbo', -11, 0, .5)
    f.trilha('dum', -8, -.1, .6)
    f.trilha('palmas', -17, .3)
    for em in (0, 24):
        f.toca('bandolim', 'bandolim', a, .9, em=em, liga=.95)
    f.toca('sanfona', 'sanfona', a, .75, em=0, liga=.8)
    f.toca('sanfona', 'sanfona', a, .85, em=24, liga=.82)
    f.toca('segunda', 'sanfona', terca, .6, em=0, liga=.8)
    f.toca('segunda', 'clarinete', terca, .75, em=24, liga=.82)
    f.toca('segunda', 'flautim', a, .4, em=24, liga=.8)
    f.toca('bandolim', 'bandolim', b, .85, em=8, liga=1.)
    f.toca('segunda', 'cordas', canto, .6, em=8, liga=1.)
    f.toca('bouzouki', 'bouzouki', c, .9, em=16, liga=.95)
    f.toca('bouzouki', 'bouzouki', cc, .62, em=16, liga=.95)
    f.toca('bouzouki', 'santur', c, .6, em=16, liga=.95)               # a segunda corda de cada par, mais metálica
    danca = [(q + k / 3, .3) for q in range(4) for k in (1, 2)]
    for em, h in ((0, ha), (24, ha)):
        batida(f, 'violao', 'violao', h, danca, 59, 3, em, .7, rola=.005)
        batida(f, 'fole', 'bandoneon', h, danca, 60, 3, em, .55, curto=.9)
        baixo(f, 'baixo', 'baixo', h, [(0, .85, 1), (1, .85, 5), (2, .85, 1), (3, .85, 5)], 40, em, .85)
    batida(f, 'violao', 'violao', hb, [(.5, .45), (1, .45), (1.5, .45), (2.5, .45), (3, .45), (3.5, .45)], 60, 3, 8, .6, rola=.008)
    baixo(f, 'baixo', 'baixo', hb, [(0, 1.8, 1), (2, 1.8, 5)], 40, 8, .8)
    colchao(f, 'cordas', 'cordas_lentas', hb, 62, 3, 8, .6)
    batida(f, 'violao', 'violao', hc, [(.5, .4), (1.5, .4), (2.5, .4), (3.5, .4)], 59, 4, 16, .8, rola=.006)
    baixo(f, 'baixo', 'baixo', hc, [(0, .85, 1), (1, .85, 5), (2, .85, 1), (3, .85, 5)], 40, 16, .9)
    f.bate('pandeiro', 'pandeirola', 'XooxooXooxoo', em=0, compassos=8, v=.8)
    f.bate('pandeiro', 'pandeirola', 'XooxooXooxoo', em=24, compassos=8, v=.9)
    f.bate('pandeiro', 'pandeirola', 'x...x...x...x...', em=8, compassos=8, v=.45)
    f.bate('pandeiro', 'pandeirola', '..x...x...x...x.', em=16, compassos=8, v=.7)
    for c0 in (7, 31):                                                   # o pandeiro treme no fim da frase
        for k in range(16):
            f.golpe('pandeiro', 'pandeirola', c0 * 4 + 2 + k / 8, .3 + .03 * k, solto=.002)
    f.bate('bumbo', 'bumbo_banda', 'X...x...X...x...', em=0, compassos=8, v=.7)
    f.bate('bumbo', 'bumbo_banda', 'X...x...X...x...', em=24, compassos=8, v=.8)
    f.bate('dum', T.dum, 'X.....x.X.......', em=16, compassos=8, v=.9)
    f.bate('dum', T.tek, '...x..x....xx...' + '...x..x....xx.xx', em=16, compassos=8, v=.65)
    f.bate('palmas', 'palmas', '....x.......x...', em=20, compassos=4, v=.8)
    return f, junta(ha, hb, hc, ha)


# ================================================================ Dubai: noite de cassino, com naipe de cordas árabe, alaúde, metais abertos e o compasso do Golfo
def dubai():
    f = Faixa(108, 24, sala=(1.6, .2), brilho=.5)
    ha = cifras('Dm | Bbmaj7 | Gm9 | A7 | Dm | Bbmaj7 | Gm9 A7 | Dm')
    hb = cifras('Gm9 | C9 | Fmaj7 | Bbmaj7 | Gm9 | A7 | Dm | A7')
    a = ('D5:.75! E5:.25 F5:.5 E5 D5 A4 D5:1 | F5:.75! G5:.25 A5:.5 G5 F5 E5 D5:1 | G5:.5! F5:.25 E5 D5:.5 F5 E5:.25 D5 C5 Bb4 A4:1 | A4:.25 Bb4 C#5 D5 E5:1! D5:.25 C#5 Bb4 C#5 A4:1 |'
         'D5:.75! E5:.25 F5:.5 E5 D5 F5 A5:1 | Bb5:.75! A5:.25 G5:.5 F5 D5 F5 A5:1 | G5:.5! Bb5 A5:.25 G5 F5 E5 C#5:.5 E5 G5:.25 F5 E5 C#5 | D5:1.5! A4:.5 D5:1 -:1')
    b = ('D5:.5! G5 Bb5:1 A5:.25 Bb5 A5 G5 F5:1 | E5:.5! G5 A5:1 G5:.25 A5 G5 F5 E5:1 | C5:.5! F5 A5:1 G5:.25 A5 G5 F5 E5:1 | D5:.5! F5 A5:1 G5:.25 A5 G5 F5 D5:1 |'
         'Bb4:.5! D5 G5:1 F5:.25 G5 F5 E5 D5:1 | C#5:.5! E5 G5:1 F5:.25 G5 F5 E5 C#5:1 | D5:.5! F5 A5:1 D6:1 C6:.5 A5 | Bb5:.25 A5 G5 F5 E5 F5 E5 D5 C#5 D5 E5 G5 E5:1')
    f.trilha('cordas', 0, 0, 1.2)
    f.trilha('alaude', -2, -.2)
    f.trilha('ney', -6, .25, 1.5)
    f.trilha('teclas', -12, .3)
    f.trilha('qanun', -8, .3, 1.2)
    f.trilha('metais', -5, .1)
    f.trilha('harpa', -13, -.3, 1.4)
    f.trilha('veu', -18, 0, 1.3)
    f.trilha('baixo', -5, 0, .3)
    f.trilha('bumbo', -8, 0, .3)
    f.trilha('palmas', -14, .05)
    f.trilha('chimbal', -20, .25, .6)
    f.trilha('dum', -5, -.1, .6)
    f.trilha('tek', -9, .15, .8)
    f.trilha('riq', -17, -.3)
    for em in (0, 16):
        f.toca('cordas', 'cordas', a, .8, em=em, liga=.96)
        f.toca('cordas', 'violinos', a, .6, em=em, oitava=1, liga=.96)
        f.toca('alaude', 'alaude', a, .95, em=em, oitava=-1)
        f.toca('alaude', 'banjo', a, .6, em=em)
    f.toca('alaude', 'alaude', b, .95, em=8)
    f.toca('alaude', 'banjo', b, .6, em=8)
    f.toca('cordas', 'cordas', 'D4+F4:4 | E4+G4 | A4+C5 | D4+F4 | D4+F4 | E4+G4 | F4+A4 | E4+G4', .5, em=8, liga=1.)
    f.toca('ney', 'ney', '-:3 A5:.5 D6~ | -:3 D6:.5 F6~ | -:3 A5:.5 D6~ | -:3 E6:.5 C#6~ | -:3 A5:.5 F6~ | -:3 D6:.5 F6~ | -:4 | -:3 F6:.5 E6~', .6, em=16)
    luzes = {'Dm': (62, 65, 69, 74), 'Bbmaj7': (62, 65, 69, 70), 'Gm9': (62, 65, 67, 70), 'A7': (61, 64, 67, 69), 'C9': (60, 64, 67, 70), 'Fmaj7': (60, 64, 65, 69)}
    for em, h in ((0, ha), (8, hb), (16, ha)):
        batida(f, 'teclas', 'piano_eletrico', h, [(.5, .45), (1.5, .9), (3, .9)], 64, 4, em, .7)
        baixo(f, 'baixo', 'baixo_eletrico', h, [(0, .7, 1), (.75, .25, 8), (1.5, .45, 1), (2, .7, 1), (2.75, .25, 8), (3.5, .45, 5)], 36, em, .9)
        colchao(f, 'veu', 'veu', h, 62, 4, em, .6)
        for t0, d, nome in h:                                             # luzes de letreiro: o qanun corre o acorde em fila
            for k in range(int(d * 4)):
                f.nota('qanun', 'santur', em * 4 + t0 + k / 4, luzes[nome][(0, 1, 2, 3, 2, 1, 2, 3)[k % 8]] + 12, .3, .6 if k % 4 == 0 else .42)
    la, re, si = 'A3 E4 G4 C#5', 'A3 D4 F4 D5', 'Bb3 D4 F4 D5'
    ataque = {3: (la, 2), 7: (re, 3), 11: (si, 2), 15: (la, 2), 19: (la, 2), 23: (re, 3)}
    for c0, (acorde_aberto, t0) in ataque.items():                         # metais bem espalhados: fechados, eles viram buzina
        d = acorde_aberto.replace(' ', '+')
        for instrumento, v in (('trompete', .8), ('trombone', .7), ('cordas', .7)):
            f.toca('metais', instrumento, f'-:{t0} {d}:.4! -:.1 {d}:.4! -:.1' + (f' {d}:1!' if t0 == 2 else ''), v, em=c0)
    for c0, notas in ((7, (62, 65, 69, 74, 77, 81, 86)), (15, (61, 64, 67, 69, 73, 76, 81, 85)), (23, (62, 65, 69, 74, 77, 81, 86))):
        corre(f, 'harpa', 'harpa', c0 * 4 + 3, notas, .1, .75, 1.6)
    f.bate('bumbo', 'bumbo_synth', 'X...x...X...x...', compassos=24, v=.85)
    f.bate('palmas', 'palmas', '....x.......x...', em=4, compassos=20, v=.8)
    f.bate('chimbal', 'chimbal', 'o.x.o.x.o.x.o.xo', compassos=24, v=.6)
    f.bate('dum', T.dum, 'X..x....X..x....', compassos=24, v=.95)
    f.bate('tek', T.tek, '......X...x...X.' + '......X...x.x.X.', compassos=24, v=.85)
    f.bate('tek', T.ka, '.oo.oo.o.oo.oo.o', compassos=24, v=.75)
    f.bate('riq', 'pandeirola', 'o.x.o.xoo.x.o.xo', compassos=24, v=.6)
    return f, junta(ha, hb, ha)


# ================================================================ Sydney: festa de campo australiana, com didjeridu, varas de madeira, rabeca, sanfona e banjo
def sydney():
    f = Faixa(112, 24, sala=(1., .13), brilho=.3)
    ha = cifras('G | C | G | D | G | C | G D | G')
    hb = cifras('Em | C | G | D | Em | C | G D | G')
    a = ('D5:.5! B4 G4:1 A4:.5 B4 D5:1 | E5:.5! D5 C5:1 E5:.5 G5 E5:1 | D5:.5! B4 G4:1 B4:.5 D5 G5:1 | F#5:.5! E5 D5:1 A4:2 |'
         'D5:.5! B4 G4:1 A4:.5 B4 D5:1 | E5:.5! G5 A5:1 G5:.5 E5 C5:1 | B4:.5! D5 G5 D5 C5 A4 F#4 A4 | G4:1! B4:.5 A4 G4:2')
    terca = ('B4:.5! G4 D4:1 F#4:.5 G4 B4:1 | C5:.5! B4 G4:1 C5:.5 E5 C5:1 | B4:.5! G4 D4:1 G4:.5 B4 D5:1 | D5:.5! C5 A4:1 F#4:2 |'
             'B4:.5! G4 D4:1 F#4:.5 G4 B4:1 | C5:.5! E5 E5:1 E5:.5 C5 G4:1 | G4:.5! B4 D5 B4 A4 F#4 D4 F#4 | D4:1! G4:.5 F#4 D4:2')
    b = ('G5:.5! F#5 E5:1 B4:.5 E5 G5:1 | E5:.5! D5 C5:1 G4:.5 C5 E5:1 | D5:.5! E5 G5:1 B5:.5 A5 G5:1 | A5:1! F#5:.5 A5 D5:2 |'
         'G5:.5! F#5 E5:1 B5:.5 A5 G5:1 | A5:.5! G5 E5:1 C5:.5 E5 G5:1 | B5:.5! A5 G5 D5 E5 F#5 A5 F#5 | G5:2! D5:1 B4')
    bb = 'E4:2 G4 | G4:2 E4 | B4:2 D5 | F#4:2 A4 | E4:2 B4 | C5:2 E4 | D5:2 A4 | B4:2 G4'
    f.trilha('flauta', 0, .12, 1.2)
    f.trilha('rabeca', 0, -.1)
    f.trilha('sanfona', -5, .28)
    f.trilha('banjo', -8, -.35)
    f.trilha('violao', -7, .3)
    f.trilha('baixo', -6, 0, .4)
    f.trilha('didjeridu', -5, 0, .6)
    f.trilha('varas', -13, -.2)
    f.trilha('lagerphone', -18, .25)
    f.trilha('bumbo', -9, 0, .5)
    f.toca('flauta', 'flautim', a, .8, em=0, oitava=0, liga=.88)
    f.toca('flauta', 'gaita', a, .5, em=0, oitava=0, liga=.92)
    f.toca('rabeca', 'rabeca', b, .85, em=8, liga=.94)
    f.toca('sanfona', 'sanfona', bb, .65, em=8, liga=.98)
    f.toca('rabeca', 'rabeca', a, .8, em=16, liga=.92)
    f.toca('sanfona', 'sanfona', terca, .75, em=16, liga=.9)
    f.toca('flauta', 'flautim', a, .55, em=16, oitava=1, liga=.86)
    rolo = {'G': 'G3 B3 D4 G4 B3 D4 G4 D4', 'C': 'G3 C4 E4 G4 C4 E4 G4 E4', 'D': 'A3 D4 F#4 A4 D4 F#4 A4 F#4', 'Em': 'G3 B3 E4 G4 B3 E4 G4 E4'}
    for em, h in ((8, hb), (16, ha)):
        for t0, d, nome in h:
            for k in range(int(d * 4)):
                f.nota('banjo', 'banjo', em * 4 + t0 + k / 4, partitura(' '.join(x + ':.5' for x in rolo[nome].split()))[k % 8][1][0], .32, .75 if k % 4 == 0 else .55)
    for em, h in ((0, ha), (8, hb), (16, ha)):
        batida(f, 'violao', 'violao_aco', h, [(0, .9), (1, .4), (1.5, .4), (2.5, .4), (3, .4), (3.5, .4)], 59, 4, em, .75, rola=.01)
        baixo(f, 'baixo', 'baixo', h, [(0, .9, 1), (2, .9, 5)], 40, em, .85)
    f.poe('didjeridu', 0, T.didjeridu(f.L / SR, 'UiUaUiaoUiUaIuAu', f.seg / 2), 1., solto=0)
    f.bate('varas', T.varas, 'x...x...x...x...', compassos=24, v=.8)
    f.bate('varas', T.varas, '..............x.' + '..........x...x.', em=8, compassos=16, v=.6)
    f.bate('lagerphone', 'pandeirola', '..x...x...x...x.', em=8, compassos=8, v=.6)
    f.bate('lagerphone', 'pandeirola', 'o.X.o.X.o.X.o.Xo', em=16, compassos=8, v=.8)
    f.bate('bumbo', 'bumbo_banda', 'X.......X.......', em=4, compassos=20, v=.8)
    f.bate('bumbo', 'caixa_banda', '....o.......o...', em=16, compassos=8, v=.5)
    return f, junta(ha, hb, ha)


# ================================================================ Lua: "Clair de lune" em compasso de 9 por 8, com celesta, harpa, flauta e cordas, e uma batida leve de quem anda sem peso
def lua():
    f = Faixa(207, 24, 9, sala=(2.1, .24), brilho=.8)                    # cada tempo é uma colcheia: nove por compasso
    ha = cifras('C | G#dim | Am7 | Em7 | Fmaj7 | C | Dm7 | G7', 9)
    hb = cifras('F | G | Em7 | Am7 | F | G | C | G7', 9)
    tema = ('-:1 E5+G5:3! C5+E5:5 | B4+D5:1 C5+E5:1 B4+D5:7 | A4+C5:1 B4+D5:1 A4+C5:2 C5+E5:2! A4+C5:3 | G4+B4:1 A4+C5:1 G4+B4:7 |'
            'F4+A4:1 G4+B4:1 F4+A4:2 A4+D5:2! F4+A4:3 | E4+G4:1 F4+A4:1 E4+G4:7 | D4+F4:1 E4+G4:1 D4+F4:2 F4+A4:2! D4+F4:3 | F4+B4:3 B4+D5:3 D5+F5:3')
    voz = ('-:1 G5:3! E5:5 | D5:1 E5:1 D5:7 | C5:1 D5:1 C5:2 E5:2! C5:3 | B4:1 C5:1 B4:7 |'
           'A4:1 B4:1 A4:2 D5:2! A4:3 | G4:1 A4:1 G4:7 | F4:1 G4:1 F4:2 A4:2! F4:3 | B4:3 D5:3 F5:3')
    b = 'A4:3 C5:3 F5:3! | G5:6! F5:1 E5 D5 | E5:6 D5:3 | C5:6 B4:3 | A4:3 C5:3 F5:3! | A5:6! G5:3 | G5:4! E5:5 | D5:3 F5:3 B5:3'
    f.trilha('celesta', 0, .12, 1.2)
    f.trilha('flauta', -2, -.15, 1.3)
    f.trilha('violinos', -3, -.05, 1.3)
    f.trilha('harpa', -3, -.35, 1.1)
    f.trilha('cordas', -8, .1, 1.2)
    f.trilha('veu', -10, 0, 1.)
    f.trilha('vibrafone', -9, .4, 1.2)
    f.trilha('baixo', -7, 0, .3)
    f.trilha('batida', -12, .1, .7)
    f.trilha('bumbo', -13, 0, .3)
    f.trilha('brilhos', -17, .45, 1.5)
    # O tema: primeiro na celesta, em terças; depois na flauta, com a celesta uma oitava acima; no meio, os violinos cantam a parte feita para o jogo.
    f.toca('celesta', 'celesta', tema, .9, liga=1.15)
    f.toca('celesta', 'caixinha', voz, .5, oitava=1, liga=1.1)
    f.toca('flauta', 'flauta', voz, .8, em=8, liga=.98)
    f.toca('celesta', 'celesta', voz, .7, em=8, oitava=1, liga=1.15)
    f.toca('violinos', 'violinos', b, .85, em=16, liga=1.02)
    f.toca('celesta', 'celesta', b, .55, em=16, oitava=1, liga=1.1)
    # A harpa: solta uma nota por tempo no começo e depois corre em colcheias.
    for em, h, cheio in ((0, ha, False), (8, ha, True), (16, hb, True)):
        for t, d, nome in h:
            raiz, inter = acorde(nome)
            sobe = sorted(m for i in inter[:4] for m in (raiz + i + 48, raiz + i + 60) if 50 <= m <= 74)
            grave = 43 + (raiz - 43) % 12
            f.nota('baixo', 'baixo', em * 9 + t, grave, 5.4 * f.seg, .85)
            f.nota('baixo', 'baixo', em * 9 + t + 6, grau(nome, 5, 43), 2.6 * f.seg, .62)
            if cheio:
                volta = [0, 2, 4, 1, 3, 5, 4, 3, 2]
                for k in range(9):
                    f.nota('harpa', 'harpa', em * 9 + t + k, sobe[volta[k] % len(sobe)], 1.6, .72 if k % 3 == 0 else .5)
            else:
                for k, q in ((3, 1), (4, 2), (5, 3), (7, 2), (8, 4)):
                    f.nota('harpa', 'harpa', em * 9 + t + k, sobe[q % len(sobe)], 1.8, .55)
        colchao(f, 'cordas', 'cordas_lentas', h, 64, 3, em, .6)
        colchao(f, 'veu', 'veu', h, 60, 3, em, .6)
    for em, h in ((8, ha), (16, hb)):                                    # acordes de vibrafone no contratempo: é o passo leve de quem pula na Lua
        batida(f, 'vibrafone', 'vibrafone', h, [(2, 1.6), (5, 1.6), (8, .9)], 67, 3, em, .6, rola=.012, curto=1.)
    f.bate('bumbo', 'bumbo_synth', 'x.....o..', em=8, compassos=16, v=.8)
    f.bate('batida', 'escova_leve', 'o.xo.xo.x', em=4, compassos=20, v=.7)
    f.bate('batida', 'aro', '...x.....', em=8, compassos=16, v=.5)
    f.bate('brilhos', 'triangulo', 'x........', em=0, compassos=1, v=.8)
    f.bate('brilhos', 'triangulo', 'x........', em=8, compassos=1, v=.8)
    f.bate('brilhos', 'triangulo', 'x........', em=16, compassos=1, v=.8)
    for em in (7, 15, 23):                                               # três notas que sobem como poeira de estrela antes de o tema voltar
        corre(f, 'brilhos', 'carrilhao', em * 9 + 6, (79, 83, 86, 91, 95, 98), .5, .5, 1.2)
    return f, junta(ha, ha, hb)


# ================================================================ Espaço: a fanfarra de "Assim falou Zaratustra", a do filme 2001, que vira disco espacial
def espaco():
    f = Faixa(118, 30, sala=(1.9, .22), brilho=.7)
    h1, h2, h3 = cifras('C | C | Cm C5 | C5'), cifras('C | C | C | C'), cifras('C | C | F G | C')
    ha, hb, hc = cifras('Am | F | C | G | Am | F | Dm7 | G'), cifras('F | G | Em7 | Am | F | G | C | C'), cifras('G | G7')
    f.trilha('metais', 0, .05, 1.2)
    f.trilha('trompas', -5, -.25, 1.3)
    f.trilha('orgao', -8, 0, 1.2)
    f.trilha('timpano', -1, .1, 1.)
    f.trilha('onda', -2, -.1, .9)
    f.trilha('violinos', -3, .15, 1.3)
    f.trilha('cordas', -6, 0, 1.2)
    f.trilha('arpejo', -7, .4, 1.)
    f.trilha('cristal', -13, -.4, 1.5)
    f.trilha('baixo', -3, 0, .2)
    f.trilha('bumbo', -6, 0, .2)
    f.trilha('palmas', -8, .05, .8)
    f.trilha('chimbal', -11, .25, .5)
    f.trilha('pratos', -11, -.15, 1.4)
    # As três chamadas: dó, sol, dó. Na primeira o acorde cai de maior para menor, na segunda sobe de menor para maior e na terceira abre no dó maior.
    # O dó menor dura só dois tempos: o mi bemol dele não combina com os sinos do jogo.
    chamada = 'C4:2 G4 | C5:3.5! '
    for em, topo, resto in ((0, chamada + 'E5:.5! | Eb5:2! -:2 | -:4', 'E4+G4:.5! | Eb4+G4:2! -:2 | -:4'), (4, chamada + 'Eb5:.5! | E5:3.5! -:.5 | -:4', 'Eb4+G4:.5! | E4+G4:3.5! -:.5 | -:4'),
                            (8, chamada + 'E5:.5! | A5:1.5! B5:.5 C6:1 D6 | C6:3.5! -:.5', 'E4+G4:.5! | C5+F5:1.5! D5+G5:.5 E5+G5:1 G5+B5 | E5+G5:3.5! -:.5')):
        k = .8 if em == 8 else 1.                                        # a terceira já é aguda e cheia: com a mesma força ela saltaria por cima do resto da música
        f.toca('metais', 'trompete', topo, .95 * k, em=em, liga=.98)
        f.toca('metais', 'metais', topo, .6 * k, em=em, liga=.98)
        f.toca('metais', 'trombone', '-:4 | -:3.5 ' + resto, .75 * k, em=em, liga=.98)
        f.toca('trompas', 'trompas', topo, .9, em=em, oitava=-1, liga=.98)
        f.toca('cristal', 'cristal', topo, .6, em=em, oitava=1, liga=1.2)
    for em, fim in ((0, 15), (4, 31)):                                   # os tímpanos respondem em tercinas, dó e sol, e fecham no dó
        for k in range(10):
            q, v = (em * 4 + 9 + k * 2 / 3, .8 + .02 * k) if k < 9 else (fim, 1.)
            f.nota('timpano', 'timpano', q, (48, 43)[k % 2] if k < 9 else 48, .5 if k < 9 else 1.2, v)
            f.golpe('timpano', 'taiko_agudo', q, v * .7)                 # a baqueta é o que se ouve no celular: o corpo do tímpano fica abaixo do alto-falante
    for q, m in ((40, 41), (42, 43), (43, 43), (44, 48)):
        f.nota('timpano', 'timpano', q, m, 1., 1.)
    colchao(f, 'orgao', 'orgao', junta(h1, h2, h3), 57, 4, 0, .7)
    # Daqui em diante a mesma ideia, a nota, a quinta e a oitava, dança sobre cada acorde.
    a = ('A4:1! E5 A5:1.5 G5:.5 | F4:1! C5 F5:1.5 E5:.5 | C5:1! G5 C6:1.5 B5:.5 | G5:.5! A5 B5:1 A5:.5 G5 D5:1 |'
         'A4:1! E5 A5:1.5 B5:.5 | C6:1! A5 F5:1.5 G5:.5 | A5:1! F5 D5:1.5 E5:.5 | G5:.5! A5 B5:1 D6:1! B5')
    b = ('C6:2! A5:1 C6 | B5:1.5! A5:.5 G5:1 B5 | E6:2! D6:1 B5 | C6:2.5 A5:.5 B5 C6 |'
         'F6:2! E6:1 C6 | D6:1.5! C6:.5 B5:1 D6 | C5:1! G5 C6:2 | C5:1! G5 C6:2')
    f.toca('onda', 'onda', a, .8, em=12, liga=.92)
    f.toca('onda', 'metais', a, .5, em=12, liga=.9)
    f.toca('cristal', 'cristal', a, .55, em=12, oitava=1, liga=1.1)
    f.toca('violinos', 'violinos', b, .85, em=20, liga=1.)
    f.toca('onda', 'onda', b, .55, em=20, oitava=-1, liga=.95)
    f.toca('metais', 'trompete', '-:4 | -:4 | -:4 | -:4 | -:4 | -:4 | C4:1! G4 C5:2 | C4:1! G4 C5:2', .75, em=20, liga=.95)
    tudo = junta(h1, h2, h3, ha, hb, hc)
    for c in range(30):                                                  # o arpejo de sintetizador corre em semicolcheias desde o começo, como luz de painel
        for k in range(16):
            raiz, inter = acorde(aqui(tudo, c * 4 + k / 4))
            notas_ = sorted(m for i in inter[:3] for m in (raiz + i + 60, raiz + i + 72) if 62 <= m <= 86)
            f.nota('arpejo', 'quadrada', c * 4 + k / 4, notas_[(0, 2, 1, 3, 2, 4, 3, 1)[k % 8] % len(notas_)], .085, (.75 if k % 4 == 0 else .5) * (.65 if c < 8 else 1.), solto=0)
    for em, h in ((12, ha), (20, hb), (28, hc)):
        baixo(f, 'baixo', 'baixo_synth', h, [(k / 2, .42, 1 if k % 2 == 0 else 8) for k in range(8)], 36, em, .9)
        colchao(f, 'cordas', 'cordas_synth', h, 64, 3, em, .6)
    f.nota('baixo', 'baixo_synth', 0, 36, 7.8 * f.seg, .6)
    f.nota('baixo', 'baixo_synth', 16, 36, 7.8 * f.seg, .6)
    baixo(f, 'baixo', 'baixo_synth', h3, [(k / 2, .42, 1 if k % 2 == 0 else 8) for k in range(8)], 36, 8, .8)
    f.bate('bumbo', 'bumbo_synth', 'X...X...X...X...', em=8, compassos=20, v=.9)
    f.bate('chimbal', 'chimbal', 'x.o.x.o.x.o.x.o.', em=4, compassos=4, v=.6)
    f.bate('chimbal', 'chimbal', 'o.Xoo.Xoo.Xoo.Xo', em=8, compassos=21, v=.65)
    f.bate('palmas', 'palmas', '....X.......X...', em=12, compassos=16, v=.85)
    f.bate('palmas', 'caixa', 'o.o.x.x.xxxxXXXX', em=11, v=.42)
    f.bate('palmas', 'caixa', 'x.x.x.x.xxxxXXXX', em=29, v=.6)
    for em in (0, 4, 8, 12, 20):
        f.bate('pratos', 'prato', 'X...............', em=em, v=.75)
    f.bate('pratos', 'prato_choque', '........X.......', em=2, v=.6)
    corre(f, 'cristal', 'cristal', 28 * 4, (103, 98, 95, 91, 86, 83, 79, 74, 79, 83, 86, 91, 95, 98, 103, 107), .5, .6, .8)      # a volta: a luz desce e sobe antes de a fanfarra recomeçar
    return f, tudo


MUSICAS = {'circus': circo, 'egypt': egito, 'paris': paris, 'new-york': nova_york, 'fuji': fuji, 'great-wall': muralha, 'taj-mahal': taj, 'london': londres, 'moscow': moscou,
           'rio': rio, 'mediterranean': mediterraneo, 'dubai': dubai, 'sydney': sydney, 'moon': lua, 'space': espaco}
