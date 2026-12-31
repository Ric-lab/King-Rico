"""As cores do Parque Real, todas num lugar só. A cor é escolhida: ela mora nos heróis e no clarão atrás do King; o resto fica liso, para o olho descansar.

Cor viva: telhado azul-real, lona vermelha e creme, cortina e colunas carmim, clarão do pôr do sol, o que está aceso e um fio de ouro.
Parte calma: muro de porcelana, praça de pedra clara, colinas de um tom só, piso ameixa escuro.
Cor nova entra no lugar de uma destas, nunca somada a elas.
"""
# o céu: (y do quadro, cor que chega à tela). Do azul-violeta ao dourado, com o clarão subindo em arco atrás do King
CEU = [(0, '#3426ac'), (110, '#4e36c6'), (200, '#7a42d0'), (285, '#b858cc'), (345, '#ec76b8'), (392, '#fc98a4'), (430, '#ffb692'), (468, '#ffd49c'), (540, '#ffe8c0')]
ARCO = 290, 140                                                          # largura e altura do arco do clarão
FIOS = ((140, 246, 170, 12, 5, .75), (330, 172, 150, 9, 5, .55), (560, 226, 130, 9, -5, .6), (836, 262, 110, 11, -6, .7), (70, 318, 100, 8, 3, .5))      # nuvens finas: meio (x, y), meia largura, meia altura, quanto sobe na ponta, força
BRUMA, BRUMA_FORCA = '#ffc8a0', .08
COLINAS = ('#a45cc8', '#f490a4'), ('#5830a8', '#c868b0')                # (dos lados, no clarão) da onda de trás e da onda da frente

# onde a cor é forte
TELHA, TELHA_FUNDO = '#1f62ff', '#1828b0'
CREME, GOMO, GOMO_FUNDO = '#fff4e0', '#d00c26', '#8a0c40'
RODAPE, RODAPE_FUNDO, TAMBOR, TAMBOR_FUNDO, FORRO = '#b80c26', '#600a30', '#5c061c', '#2c0620', '#ffe0c0'
COLUNA, COLUNA_FUNDO, VELUDO, VELUDO_FUNDO = '#b80e2a', '#560828', '#b80e28', '#48041e'
SELA, MANTA, CRINA = '#e01030', '#1f5cff', '#ffc048'
LUZ, LUZ_BEIRA = '#ffd672', '#ff7e1c'                                     # o meio e a beira de tudo o que está aceso
ESPELHO = '#ffb84e', '#a83c10', .55                                      # os vidros do tambor do carrossel
OURO_COR = '#f2be58'

# onde ela descansa
MURO, MURO_LONGE, GUARNICAO, SOMBRA = '#fff4e6', '#f8e4f4', '#fffdf6', '#9060f0'      # a sombra de coisa clara é violeta, nunca cinza
LAJE, REJUNTE, LAJE_PERTO = '#fbe9ea', '#e2c8d8', (.60, .46, .80)       # a pedra da praça e por quanto ela é multiplicada quando chega perto da roda
PISO_ESCURO, PISO_CLARO, PISO_JUNTA, PISO_LONGE = '#4c1050', '#621c64', '#2c0834', '#421254'

# as luzes: a da frente é quente e vem do meio, a de trás desenha a beira das peças, o céu enche a sombra de violeta
FRENTE, CHAVE, CONTRA, BEIRA, POENTE = '#ffecd2', 2.5, '#ff8a4c', 6., '#ffae80'
CEU_FORCA, AMB_SOMBRA = .36, [(-1, '#7a4aa0'), (-.1, '#a880e0'), (.1, '#a48cff'), (.5, '#6c66ff'), (1, '#4844f0')]
LUZ_TELHA = (-.62, -.5, .6), '#c4e0ff', 1.6                               # luz fria só para o telhado: com a quente, o azul vira cinza
LUZ_LAJE = (-.3, -.5, .8), '#ffe0cc', 1.7                                 # luz clara só para a praça: com o violeta do céu sozinho ela ficava da cor do fundo
MOLDURA_CLARAO, MOLDURA_ALTO = ('#ffc8a0', 1.8), ('#f0e0ff', .8)
