"""Medidas da capa do passaporte, as mesmas para a pintura (capa.py) e para o acabamento (acaba.py). A meia altura da capa vale 1.
versao=capa: a capa inteira. versao=fita: a peça da slot, com globo e coroa maiores e só a palavra PASSAPORTE."""
import sys
op = dict(a.split('=') for a in sys.argv if '=' in a); FITA = op.get('versao', 'capa') == 'fita'
A, B, E2 = .704, 1.0, .050                                       # proporção de passaporte de verdade (88 x 125 mm) e quanto as folhas aparecem
LOMBO, IN = .118, .105                                           # largura da lombada e distância do filete até a beira
fx, fa, bx = .042, A - IN - .040, B - IN                         # filete: centro, meia largura e meia altura
QA, QB = 2 * A + .26, 2.20                                       # quadro da imagem, com folga para o contorno
K, S, gy = (1.10, .56, -.125) if FITA else (1.04, .44, -.155)    # globo, coroa e a altura do centro do globo
PALAVRAS = (('PASSAPORTE', -.741, 1.00, .010),) if FITA else (('KING RICO', .772, .76, .020), ('PASSAPORTE', -.7175, .94, .015))      # texto, altura do centro, largura, espaço entre as letras
