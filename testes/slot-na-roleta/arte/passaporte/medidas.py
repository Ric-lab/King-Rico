"""Medidas da capa do passaporte, as mesmas para a pintura (capa.py) e para o acabamento (acaba.py). A meia altura da capa vale 1.
versao=capa: a capa inteira. versao=fita: a peça da slot, com globo e coroa maiores e sem palavra nenhuma. versao=coroa: só a coroa, que é a peça da slot."""
import sys
op = dict(a.split('=') for a in sys.argv if '=' in a); FITA, COROA = (op.get('versao', 'capa') == v for v in ('fita', 'coroa'))
A, B = .704, 1.0                                                 # proporção de passaporte de verdade (88 x 125 mm), de frente: as folhas não aparecem (dono, 26/12)
LOMBO, IN = .118, .105                                           # largura da lombada e distância do filete até a beira
fx, fa, bx = .042, A - IN - .040, B - IN                         # filete: centro, meia largura e meia altura
QA, QB = (1.16, 1.16) if COROA else (2 * A + .26, 2.20)                                       # quadro da imagem, com folga para o contorno
K, S, gy = (1.12, .58, -.262) if FITA else (1.06, .45, -.235)    # globo, coroa e a altura do centro do globo
PALAVRAS = () if FITA or COROA else (('KING RICO', .772, .76, .020),)     # texto, altura do centro, largura, espaço entre as letras
# O rastro da viagem, uma órbita em volta do globo: metade do comprimento e da altura (em raios do globo), inclinação, de onde a onde vai (em meias voltas) e a meia largura no meio, que afina até zero nas duas pontas.
# As viradas ficam em 1 (à esquerda) e em 2 (à direita). O fim passa da virada o mesmo tanto que o começo, e as duas pontas entram atrás do aro (dono, 26/12: "não faz a curva certo do lado direito").
OA, OB, OG, O0, OL = [float(op.get(k, v)) for k, v in (('oa', 1.38 if FITA else 1.46), ('ob', .52), ('og', 36), ('o0', .775), ('ol', .062 if FITA else .052))]; O1 = 3 - O0
