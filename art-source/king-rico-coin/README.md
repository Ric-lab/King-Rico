# Moeda do King Rico (Blender)

`coin.py` modela a moeda e renderiza meia volta em 24 quadros. Os dois lados são iguais, então meia volta fecha o giro. O jogo usa `assets/symbols/coin-spin-v1.webp`: 6 colunas por 4 linhas, 128 px por quadro, com saturação ×1,12 e brilho ×1,07 depois do render.

    pip install bpy==5.3.1
    python coin.py saida 256 40 all --blend king-rico-coin.blend

Leva cerca de 50 segundos em 4 núcleos.
