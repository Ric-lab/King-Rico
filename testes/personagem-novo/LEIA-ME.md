# Personagem novo (TESTE, fora do jogo)

Em 31/12/2026 o dono pediu ideias para trocar o personagem principal. O que ele disse: tem que ter jeito de malandro e ser fácil de animar com IA; felino lembra o Fortune Tiger; a tromba do elefante atrapalha; rei humano e robô não agradam. Ele citou capivara, marmota, macaco, cachorro e panda.

Nada desta pasta está em jogo nenhum. Só entra no teste da roleta com o sim dele.

| Arquivo | O que é |
| --- | --- |
| `capivara.webp`, `macaco.webp`, `marmota.webp`, `cachorro.webp` | as quatro pinturas, 720 x 768, semente 2, feitas no FLUX.2 klein 4B nesta máquina |
| `pedidos.json` | o texto pedido em cada uma; só a descrição do bicho muda |
| `coroa-do-jogo.webp` | a coroa da slot, dada ao gerador como modelo |
| `na-tela.webp` | os quatro na tela do teste, no lugar do King |
| `recorta.py` | tira o fundo branco e corta o corpo na altura da mesa. Os dedos que passam por cima do aro foram contornados à mão |
| `cena.cjs` | monta a prova: corpo atrás da roda, patas na frente |

## O que falta acertar

- Capivara: a coroa saiu com quatro pontas (a do jogo tem três) e são dois dentes de ouro malfeitos; o certo é um só.
- Cachorro: saiu pidão, sem malandragem, e a coroa ficou reta.
- Nenhum foi testado em movimento nem com outras expressões.

## Quem já está ocupado

Tigre, tucano e guaxinim são os vilões (Tony, Tucker e Ray).
