# Personagem novo (TESTE, fora do jogo)

Em 31/12/2026 o dono pediu ideias para trocar o personagem principal. O que ele disse: tem que ter jeito de malandro e ser fácil de animar com IA; felino lembra o Fortune Tiger; a tromba do elefante atrapalha; rei humano e robô não agradam. Ele citou capivara, marmota, macaco, cachorro e panda.

Nada desta pasta está em jogo nenhum. Só entra no teste da roleta com o sim dele.

| Arquivo | O que é |
| --- | --- |
| `capivara.webp`, `macaco.webp`, `marmota.webp`, `cachorro.webp` | as quatro pinturas, 720 x 768, semente 2, feitas no FLUX.2 klein 4B nesta máquina |
| `gorila-roxo.webp`, `urso-forte.webp` | 832 x 768, semente 2. Sobre o gorila o dono disse: "é muito forte e amedrontador" |
| `urso-gordo.webp`, `urso-roxo.webp` | 832 x 768, semente 2, depois de ele dizer que o tigre é grande sem precisar ser forte e amedrontador |
| `na-tela-ursos.webp` | os dois ursos gordos na tela do teste |
| `hipopotamo.webp`, `na-tela-tres.webp` | hipopótamo gordo (832 x 768, semente 2) e os três finalistas na tela: Rico Robot, urso e hipopótamo |
| `rico-robot/` | as duas imagens oficiais que o dono mandou em 31/12/2026, a pose apoiada na roda, os três rostos e a montagem |
| `pedidos.json` | o texto pedido em cada uma; só a descrição do bicho muda |
| `coroa-do-jogo.webp` | a coroa da slot, dada ao gerador como modelo |
| `na-tela.webp` | os quatro na tela do teste, no lugar do King |
| `recorta.py` | tira o fundo branco e corta o corpo na altura da mesa. Os dedos que passam por cima do aro foram contornados à mão |
| `cena.cjs` | monta a prova: corpo atrás da roda, patas na frente |

## O que ele já descartou

Capivara, touro e gorila musculoso. O que ele quer: grande, imponente e malandro como o tigre, sem ser forte nem amedrontador. Gordo e redondo, sem músculo nem testa franzida.

## O que falta acertar

- Ursos: coroa mais caída de lado; no roxo, as unhas saíram diferentes em cada pata.

- Capivara: a coroa saiu com quatro pontas (a do jogo tem três) e são dois dentes de ouro malfeitos; o certo é um só.
- Cachorro: saiu pidão, sem malandragem, e a coroa ficou reta.
- Nenhum foi testado em movimento nem com outras expressões.

## Quem já está ocupado

Tigre, tucano e guaxinim são os vilões (Tony, Tucker e Ray).

## Rico Robot

Ele mandou a frente e as costas oficiais e disse: "sinto que falta algo nele também". O que mudei: só o rosto dentro do vidro (olho com pálpebra, sobrancelha, sorriso torto) e a pose, com os braços em cima da roda, porque de frente eles somem atrás dela. Cabeça e anel são os do desenho dele, colados por cima da pose (`rico-robot/monta.py`), numa camada só dela, que pode inclinar sozinha. O corpo da pose veio do gerador (`rico-robot/pedidos.json`, pedido `mesa`, semente 2, 832 x 768) e saiu mais magro que o oficial. Os caminhos dos scripts apontam para a pasta de rascunho da sessão.

### No material do jogo

Ele disse: "2 materiais no mesmo Rico acho ruim, faça um com esses materiais do jogo". A referência de forma e medida é a frontal aprovada em `art-source/rico-robot/` (commit `4991b24d` da `preview`), idêntica à que ele mandou aqui. Em `rico-robot/material/`:

- `gema-2.webp`: a pintura escolhida, na pedra dos botões (832 x 720, semente 2, pedido `gema`). A silhueta coincide 98,5% com a aprovada; `veste.py` corta na silhueta aprovada e devolve o vidro dela, com o rosto novo.
- `pedra-barriga-roxa.webp` e `pedra-barriga-lilas.webp`: o boneco pronto, recortado, nas duas cores de barriga. `lilas.py` faz a segunda.
- `na-tela.webp`: as duas e a pelúcia na roda. Quadro de 255 px de largura, deslocado 4 px para a direita e a 61,5 px do topo: as mãos ficam no aro sem tapar número.

### Cabeça de cristal

Ele pediu "a cabeça de vidro tipo bola de cristal, sem borda", viu e respondeu: "sem borda nenhuma eu não gostei". Em `rico-robot/cristal/` está o cristal novo (`cristal-2.webp`, 768 x 768, semente 2, pedido `cristal`) dentro da borda rosa em três espessuras. A cabeça tem sempre raio 220, como na frontal aprovada; o raio do vidro é 203 (fina), 188 (média) e 156 (original). `borda.py` afina o anel, `prova.py` escurece o cristal e `final.py` gera as cinco imagens.

### Rosto

Borda **média** escolhida por ele. Do primeiro rosto (olho branco com pálpebra, boca com dentes) ele disse que não gostou dos olhos nem da boca, e que "nem precisa ter nariz". Em `rico-robot/rostos/` estão quatro no estilo do desenho dele, sem nariz: `rosto2.cjs` desenha e `rostos.py` põe no cristal.

Ele respondeu: "Eu faria maior e de luz, tipo um híbrido de 1 e 4". Em `rico-robot/luz/` está o híbrido em quatro expressões (parado, malandro, suspense e prêmio, este com o cristal dourado): `rosto3.cjs` desenha, `luz.py` põe no cristal, que passou para o azul dos botões de menos e mais.

### Pelúcia de volta e luz que segue o jogo

Ele voltou para a pelúcia ("melhor que plástico, parece algo mais real"), manteve as expressões grandes e de luz, e pediu que a luz do cristal acompanhe o jogo: esmeralda verde, escudo azul, vilões vermelho, prêmios dourado, normal branco ou rosa claro. Não é cor chapada: é bola de cristal que se move um pouco.

Em `rico-robot/vivo/` está o vídeo de prova, fora do jogo. `camadas.py` separa o corpo, as mãos, a borda média de pelúcia, a textura do cristal (tirada da pintura dele) e o reflexo; `rico.js` tem as cores, o cristal que se mexe e o rosto por parâmetros; `filme.html` e `filma.cjs` gravam.

Em 01/01/2027 ele fechou: "rosa pro normal, branco pro carimbo/passaporte", olho redondo com a boca mais marcada e mais longe, óculos de sol dentro do cristal, cor só depois do resultado, luzes saindo do rosto, empurrar a roleta e levantar as mãos, e "ponha ele no jogo". Depois: a imagem dele "tem luz aplicada e isso precisa ser ajustado em cada cidade do jogo". Entrou no teste na V-139: `testes/slot-na-roleta/rico-robot.mjs`, `rico-luz.mjs` e `arte/rico/` (ver "Rico Robot" no LEIA-ME de lá).
