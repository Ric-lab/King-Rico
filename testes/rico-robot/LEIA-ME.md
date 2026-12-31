# Rico Robot (TESTE, fora do jogo)

Personagem do dono: boneco rosa com o rosto dentro de uma bola de vidro. Em 31/12/2026, falando que o elefante está poluído, ele disse: "Por isso fui criar o nosso rico robot". Nada desta pasta está em jogo nenhum; só entra no teste da roleta com o sim dele.

| Arquivo | O que é |
| --- | --- |
| `pintura.png` | o boneco inteiro pintado no gerador (FLUX.2 klein 4B, nesta máquina), a partir da imagem que o dono mandou em 30/12, com o material do jogo: esmalte de rubi rosado, bola de safira, ouro |
| `robo.py` | recorta do fundo, iguala o dourado ao da roda, apaga o rosto pintado do vidro e desenha quatro expressões. `python robo.py <pasta de saída>` |
| `na-tela.webp` | a prova mandada ao dono em 31/12: na tela do teste, parado, quase, prêmio e vilão |

## O que muda em relação ao desenho dele

- Sem pelúcia: corpo liso e brilhante, como as casas da roleta. O rosa ficou mais forte.
- A barriga virou um oval com filete de ouro (a dele tem duas curvas em cima). A roda esconde essa parte.
- Olhos e boca cerca de 1,4 vez maiores dentro do vidro, porque no tamanho do desenho os olhos ficavam com uns 5 pontos no celular.
- Sem coroa e sem capa, como ele desenhou.

## Regras

- O vidro diz o momento, com as cores já usadas nos efeitos: azul parado e no quase, dourado no prêmio, vermelho no vilão. Rosa na trinca e verde na joia ainda não foram desenhados.
- O boneco sai inteiro do gerador. As versões montadas por código (30/12) foram recusadas.
- Lugar no jogo: mesmo quadrado do King (640 × 640), `left 5,6%; top 2,5%; width 86%`; a roda corta o corpo logo abaixo da gola.
