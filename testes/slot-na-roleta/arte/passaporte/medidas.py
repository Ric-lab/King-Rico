"""Medidas da capa do passaporte, as mesmas para a pintura (capa.py) e para o acabamento (acaba.py). A meia altura da capa vale 1.
versao=capa: a capa inteira. versao=fita: a peça da slot, com globo e coroa maiores e sem palavra nenhuma."""
import sys
op = dict(a.split('=') for a in sys.argv if '=' in a); FITA = op.get('versao', 'capa') == 'fita'
A, B, E2 = .704, 1.0, .050                                       # proporção de passaporte de verdade (88 x 125 mm) e quanto as folhas aparecem
LOMBO, IN = .118, .105                                           # largura da lombada e distância do filete até a beira
fx, fa, bx = .042, A - IN - .040, B - IN                         # filete: centro, meia largura e meia altura
QA, QB = 2 * A + .26, 2.20                                       # quadro da imagem, com folga para o contorno
K, S, gy = (1.12, .58, -.262) if FITA else (1.06, .45, -.235)    # globo, coroa e a altura do centro do globo
PALAVRAS = () if FITA else (('KING RICO', .772, .76, .020),)     # texto, altura do centro, largura, espaço entre as letras
# O rastro da viagem, uma órbita de contas em volta do globo: metade do comprimento e da altura (em raios do globo), inclinação, de onde a onde vai (em meias voltas) e o raio da primeira e da última conta
OA, OB, OG, O0, O1, C0, C1 = [float(op.get(k, v)) for k, v in (('oa', 1.46), ('ob', .52), ('og', 36), ('o0', .775), ('o1', 1.885 if FITA else 1.94), ('c0', .016 if FITA else .012), ('c1', .042 if FITA else .034))]
