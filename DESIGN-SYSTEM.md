# Direção visual do King Rico

O jogo de hoje está em [docs/JOGO-ATUAL.md](docs/JOGO-ATUAL.md); aqui fica só a aparência. Em dúvida, vale o que está na prévia.

## Sensação

Circo real, claro, festivo e brilhante, com cara de jogo de estúdio. Público da terceira idade: número grande, poucas decisões, resposta imediata, quase nenhum texto. Nunca escuro, agressivo ou com cara de cassino noturno.

## Cores e material

- Dourado é recompensa: moedas, molduras, valores.
- Rosa vivo é prêmio: medalhão da trinca e fundo do visor.
- Roxo é o King e o botão principal, sobre base dourada. Teclas − e + azuis.
- Verde e turquesa: Sure Win ligado. Roxo e rosa: desligado.
- Cada multiplicador tem sempre a mesma cor (prévia: `prototypes/circus-preview/royal-wheel.mjs`; oficial: `ui/park/oficial/wheel-palette.js`).
- Creme no papel das fitas. Texto escuro sobre ouro, creme sobre roxo, contraste mínimo de 4,5:1.
- Arte com volume e uma luz só. Peça importante é imagem, não caixa em CSS.

## Cenário

Volta ao mundo: cada nível abre um lugar, na ordem Circo Real, Egito, Paris, Nova York, Monte Fuji, Muralha, Taj Mahal, Londres e Moscou, e recomeça. Arte em `assets/scenes/royal-*.webp`, lista em `prototypes/circus-preview/places.mjs`, gerador e medidas em [art-source/scenes](art-source/scenes/README.md). O monumento aparece inteiro no alto, entre o saldo e a engrenagem, acima da roleta; os anéis dourados do piso ficam no mesmo lugar em todos. O cenário não escurece nem desfoca. O estilo é o de ilustração: um monumento de frente, céu com clima próprio, nuvens no pé, laterais de uma cor só. Cada lugar tem o seu movimento, lento e atrás da máquina (`place-life.mjs`): carrossel, archotes, farol da torre, fogos, fumaça, monge de kung fu (com os pássaros), lanternas, ponteiros e neve. Janela acesa nunca fica parada: no Fuji, no Taj Mahal, em Moscou e nos prédios laterais de Nova York uma luz por vez apaga ou acende, devagar, com pouco mais da metade acesa.

## Máquina

De cima para baixo: saldo com a meta do nível e a engrenagem, roleta com o King na frente, três fitas, barra única (escudo, prêmio, joia), botão com Sure Win na base e teclas − e + dos lados. Moldura fina, sem sombra dentro das fitas. As três áreas úteis têm a mesma largura em pixels físicos. Medidas e motivos em [rolos-slot](docs/skills/rolos-slot.md); tudo se ajusta em `prototypes/circus-preview/royal.css`.

## Texto e números

- Português do Brasil, frases curtas, falando com você.
- Valores inteiros por extenso, no formato `1.000` e `100.000.000,65`, com algarismos tabulares. Não abreviar nem arredondar valor confirmado.
- Baloo 2 nos números e controles; Rammetto One e Luckiest Guy nos letreiros. Não trazer fonte nova.

## Movimento

- A ordem ensina: o dedo recebe resposta do botão, as fitas marcam o tempo, a trinca explica o prêmio, o valor fica para ler.
- Efeitos sobrepostos no prêmio, com o multiplicador parado tempo suficiente para ser visto.
- Movimento reduzido mantém a informação e tira o deslocamento.
- Falha de animação nunca perde nem duplica moeda: o crédito é do recibo.

## Personagens

King Rico violeta v3, acolhedor. Tony, Tucker e Ray malandros. Não substituir arte de marca por emoji ou ícone genérico. Mestres em [assets](docs/skills/assets.md).
