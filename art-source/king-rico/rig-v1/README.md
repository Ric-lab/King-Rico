# King Rico sem cetro • kit de animação

Abra King-Rico.blend no Blender 4.3.2. As três imagens estão incorporadas. Aperte Espaço na linha do tempo para ver o aceno de 48 quadros a 24 fps. F12 renderiza o quadro atual com transparência. Prova.png e Aceno.png mostram os quadros 1 e 14.

## Qual imagem manda

Frente.png é o PNG original aprovado, sem retoques. Vistas.png mostra perfil esquerdo da tela, costas e três quartos. A altura útil das vistas é cerca de 706 px contra 1200 px na frente. São desenhos de referência. Profundidade, costas e partes antes ocultas são interpretações. Use sempre a frente para decidir proporções, cor e identidade. Partes.png contém peças redesenhadas para o boneco frontal. Existem pequenas diferenças de forma e textura, sobretudo na gola, no rosto e na capa.

## Para o Claude trabalhar

1. Duplique o arquivo antes de editar. A coleção 01 contém King_2D com 24 ossos e 12 peças. Selecione King_2D em Pose Mode. Use rotação local Z, em graus. L e R são do personagem. Para começar outra ação, duplique a ação ou desvincule o aceno no Action Editor no quadro 1. O corpo está em repouso nos quadros 1 e 48.
2. Mova root para deslocar o conjunto. hips e chest controlam a postura. As cadeias arm → forearm → hand e thigh → shin → foot têm pesos graduais nos membros. Os ossos socket seguem as mãos vazias. Para incluir um acessório, vincule o objeto ao socket desejado e corrija o pivô do objeto, sem redesenhar a mão.
3. Cabeça, orelhas, coroa, tromba, gola e capa são recortes rígidos independentes. A coroa acompanha a cabeça. A pose frontal serve para movimentos curtos. Para piscadas, fala e emoções, criar variantes alinhadas da face ou separar olhos, sobrancelhas e boca. Para giros, usar modelo volumétrico. Não esticar o recorte lateralmente.
4. Para trocar um detalhe, mantenha o registro do atlas Partes.png ou edite as UVs do objeto. mapa.json registra polígonos UV em pixels a partir do topo esquerdo, caixa de destino 1254 × 1254 e pivôs do esqueleto 2D em coordenadas Blender. Para reconstruir a versão inicial, execute blender -b -t 3 -P montar.py numa cópia da pasta. O script grava novamente os arquivos derivados.
5. Para partir para 3D, desative a coleção 01 e ative 02 e 03 no Outliner. Use vistas ortográficas frontal, direita e traseira. King_3D é uma guia de 34 ossos, com quatro segmentos de tromba, olhos, sobrancelhas, mandíbula e laterais da capa. Ainda precisa de modelagem, topologia, controles faciais e pesos de pele 3D. Ajuste a profundidade dos pivôs depois de modelar o volume. Separe a coroa, o fecho e a capa. Valide a silhueta frontal antes de exportar. Não carregar este arquivo de autoria no jogo.
