# Por que alguns cenários funcionam

Engenharia reversa pedida pelo dono em 25/12/2026, para usar em todo cenário novo ou refeito. As notas são dele: **Paris, Monte Fuji e Muralha 10; Egito e Nova York 9**. O Circo, que "chegou em algum lugar, mas precisa melhorar", serviu de contraexemplo e foi refeito com o que está aqui.

Como foi feito: as seis artes sem King, placar e roda, lado a lado, e medidas nas duas janelas que o celular mostra (à esquerda e à direita do King). São só cinco cenários bons, e as amostras de cor foram escolhidas à mão: os números confirmam o que se vê, mas não substituem olhar a tela do celular.

## O que os cinco têm em comum

1. **Um lugar só.** O chão e a linha do horizonte são os mesmos de coluna a coluna e passam por trás do King. Na rua de Paris, no cais do Fuji, na areia do Egito e na água de Nova York, o chão da esquerda e o da direita são a mesma cor (diferença de 0 a 2). Na Muralha quem faz esse papel é a própria parede.
2. **Um herói de cada lado, de tamanhos diferentes.** O da direita é o maior e passa da cabeça do King (Torre Eiffel, Fuji, torre do panda, pirâmide, Estátua). O da esquerda tem de metade a dois terços da altura dele, enche a largura da janela e começa **abaixo do placar**, com céu livre em cima (Arco, gato e Skytree, torre menor, Esfinge e pirâmide pequena, prédios).
3. **O herói se solta do fundo pela cor.** Diferença de cor entre ele e o que está atrás: de 52 a 117 em quase todos (a treliça da Torre Eiffel, que deixa ver o céu, dá 36). Quase sempre é quente contra frio: laranja no violeta, ocre no azul, verde no roxo, neve no azul.
4. **O fundo distante é silhueta.** Os prédios de Paris e de Nova York e os morros da Muralha têm um tom só, perto da cor do céu, com janelinhas acesas ou nada. Dão profundidade sem disputar.
5. **Poucas massas grandes.** Apertando os olhos, cada lado vira duas ou três manchas. O detalhe mora **dentro** do herói (tijolo, treliça, janela) e nunca espalhado em cinco objetos do mesmo tamanho.
6. **O chão descansa.** É a parte mais lisa da cena (detalhe de 1 a 4; nos heróis, de 9 a 15), em faixas deitadas: calçada, rua, calçada; cais, água; duna atrás de duna. Linhas finas, sem padrão que grite.
7. **Uma faixa de outra temperatura corta a tela.** O asfalto roxo de Paris, a água azul do Fuji, a água violeta de Nova York. Separa o fundo da frente e refresca as cores quentes.
8. **Duas famílias de cor e um acento.** Laranja e violeta com a bandeira; azul e rosa com o vermelho do torii; ocre e azul com os nós vermelhos; laranja e violeta com o turquesa; violeta e laranja com o verde da Estátua. O acento é pequeno, vivo e típico do lugar.
9. **A moldura não se confunde com a cena.** Coluna e cena diferem de 21 a 88: vermelho liso no Fuji, prédio escuro em Nova York, pedra clara no Egito.
10. **O que se mexe é pequeno e tem motivo.** Farol da torre, bandeira no vão, aceno do gato, tsurus, caravana, barquinho. Um movimento principal por cena, nunca em cima do herói inteiro.
11. **O símbolo se reconhece em um segundo**, pela silhueta, sem ler detalhe.
12. **Uma câmera só, de frente.** Arco e Torre, Fuji e gatos, pirâmides e Esfinge são vistos da mesma altura, a de quem está em pé diante da máquina. Peça vista de cima ao lado de peça vista de frente denuncia a montagem. O dono pegou isso na primeira versão do Circo novo (25/12): o carrossel estava de frente, a tenda e o carrinho, de cima. Só o chão e a beira de baixo do que é redondo mostram um pouco de fundura.

## Os números

| | Paris | Fuji | Muralha | Egito | Nova York | Circo antes | Circo de 25/12 | Parque de 26/12 | Parque em 4K | Parque calmo |
|---|---|---|---|---|---|---|---|---|---|---|
| Nota do dono | 10 | 10 | 10 | 9 | 9 | "precisa melhorar" | "melhorou bastante" | sem nota | "legal, mas" muita informação | "ficou muito sem cor" |
| Chão da esquerda x da direita (0 = o mesmo) | 0 | 0 | 10 | 1 | 2 | **19** | 0 | 0 | 13 | 12 |
| Herói da esquerda x fundo (maior solta mais) | 61 | 52 | 58 | 62 | 55 | **32** | 59 | 70 | 54 | 49 |
| Cena x coluna | 21 | 88 | 28 | 27 | 39 | **8** | 18 | 32 | 31 | 33 |
| Detalhe no chão (menor descansa mais) | 4,1 | 2,4 | 7,5 | 1,1 | 2,8 | **6,8** | 1,5 | 1,4 | 0,8 | 0,3 |
| Contraste entre as massas, à esquerda | 25 | 22 | 21 | 20 | 15 | **12** | 26 | 24 | 30 | 42 |
| Cores quentes / frias (%) | 50 / 31 | 15 / 48 | 70 / 25 | 79 / 9 | 26 / 47 | 79 / 14 | 68 / 21 | 55 / 35 | 47 / 36 | 51 / 42 |

Para medir de novo: `so-a-arte.cjs` tira as fotos e `arte/medir.py` faz as contas.

## O que estava errado no Circo e o que mudou em 25/12

| Antes | Depois | Aprendido com |
|---|---|---|
| Praça distante à esquerda e, à direita, uma parede listrada até a roda: dois lugares colados | Uma praça só; a tenda e o carrossel pisam nela | Paris (regra 1) |
| Tenda, montanha-russa, carrinho, tapete e cordões, todos pequenos e do mesmo tamanho | Tenda grande como herói, da largura da janela, com poucos gomos largos | o Arco (2 e 5) |
| Montanha-russa de treliça branca, com o mesmo destaque da tenda | Silhueta violeta com lâmpadas, atrás; só o trem é colorido | os prédios de Paris (4) |
| Vermelho e rosa em cima de rosa | Céu do violeta ao pêssego, vermelho e creme na frente, azul e ouro de acento | Egito (3 e 8) |
| Ladrilho xadrez rosa | Chão liso de linhas finas e a mureta azul do picadeiro, com estrelas, de lado a lado | a rua de Paris e a água do Fuji (6 e 7) |
| Tenda e carrinho vistos de cima, carrossel visto de frente | Os três de frente, na mesma câmera (`cena` em `arte/novas/circus.py`) | todos (12) |
| Colunas da mesma cor da tenda | Colunas mais escuras que a cena | Nova York (9) |

O carrossel, que o dono já tinha aprovado, ficou como era; só ganhou uma beira redonda no lugar da parede listrada.

## O parque mais Disney (dono, 26/12)

O pedido foi "o parque tem que ficar mais disney". O que diz "Disney" em um segundo é castelo com fogos atrás, e não a quantidade de brinquedos. Três arrumações foram provadas na tela do celular antes de caprichar em qualquer peça:

| Arrumação | O que aconteceu |
|---|---|
| Castelo no centro, atrás do King | O King tapa o portão e o placar tapa as torres: sobram pedaços de parede |
| Castelo à esquerda, no lugar da tenda | Cabe só abaixo do placar e fica com metade do tamanho do carrossel |
| **Castelo à direita, carrossel à esquerda** | A torre sobe livre entre a orelha e a engrenagem, o portão aparece inteiro, e o carrossel, que passava por baixo da engrenagem, fica inteiro |

- **Monumento alto e estreito vai de um lado; largo e simétrico, no centro.** É a mesma conta do Taj Mahal, agora ao contrário.
- **Telhado azul em céu violeta some.** O céu escureceu no alto e os gomos do telhado clarearam. Diferença medida: telhado 41, muro 54, toldo do carrossel 70.
- **Quatro peças saíram** (tenda, pipoca, montanha-russa e balão). Nenhuma fazia falta ao lado do castelo, e as quatro disputavam com ele.
- **Beira com beira incomoda.** O toldo do carrossel parava rente à ponta da orelha do King. Ou a peça passa claramente por trás, ou fica longe: agora passa por trás.
- **O que se mexe é desenhado por cima da moldura.** Cavalo e lâmpada não podem cair em cima da coluna: o carrossel começa depois do capitel, e as lâmpadas que a coluna taparia ficam de fora.
- **15,4 MB de camadas** (eram 24,6 na primeira montagem). A mesma flor de fogo estoura em três lugares por volta, as lâmpadas das torres altas ficam em folha separada das de baixo, e a capa cobre só onde os fogos passam por trás de alguma coisa.

## O Parque Real em 4K (dono, 27/12)

O pedido foi "uma imagem 4k para acompanhar o restante da estética", que continuasse se mexendo. Ampliar a pintura antiga não resolvia: o King, os botões e as peças têm verniz, quina clara, sombra de contato e ouro que reflete, e o fundo era cor chapada. A cena passou a ser modelada inteira em três dimensões e fotografada de uma vez. Dessa versão ficou o jeito de fazer:

- **Uma câmera, uma luz, uma foto.** Sombra de uma peça na outra e reflexo no chão saem certos sem pintar nada à mão, e nenhuma peça parece colada.
- **O ouro é o que ele reflete.** Com um céu claro inteiro em volta, ficou cor de pêssego. Passou a ouro quando entrou uma faixa escura entre a claridade do horizonte e a do piso.
- **Tinta clara debaixo de luz forte desbota.** O vermelho do carrossel virou salmão até a tinta escurecer; a luz é que o acende.
- **O cavalo é fotografado no lugar dele.** Os 48 rumos foram feitos dentro do carrossel, cada um com a sombra da lona e o tamanho daquela distância. Recortado no estúdio e encolhido depois, ele parece figurinha.
- **Beira com beira incomoda, também em cima.** A ponta da torre maior encostava no cordão da cortina: a cortina abriu.
- **O chão reflete o que está em cima dele.** Por isso a esquerda e a direita diferem em 12 ou 13, e não em 0: é a mesma pedra, com o carrossel de um lado e o castelo do outro.
- **O endereço do fundo não pode morar numa variável de CSS.** Cada passo de qualquer animação refazia a variável, e o navegador redesenhava o fundo inteiro umas doze vezes por segundo, com a tela parada (medido em Paris e em Moscou; a prévia, de onde a troca veio, usa a mesma variável). Agora ele fica numa regra de estilo (`pinta`, em `montar.mjs`) e o fundo só é desenhado quando muda.

## O Parque Real calmo (dono, no mesmo dia)

Ao ver o parque em 4K: "legal, mas pode ser um pouco menos colorida, tem muita informação na tela", "feito mais como uma imagem para que fique mais bonita, tipo algo super profissional AAA" e "o mais leve possível que abra em todo celular". A lição é que **mais resolução não é mais beleza**: cada telha, lâmpada, flâmula e estrela tinha saído nítida e com o mesmo destaque, e tudo gritava junto.

- **As cores se escolhem antes das peças.** Anil no céu, nos telhados e no piso; marfim no muro e na praça; vinho na cortina e na lona; o ouro só como fio. Estão num arquivo só (`arte/parque/paleta.py`), e cor fora dali é cor a mais. A parte de cima da cena foi de 118 para 81 na conta de colorido e de 6 para 4 famílias de cor (Paris: 95 e 6).
- **Uma claridade só, no meio.** O poente fica atrás do King, e a luz cai para as bordas. O contorno dele aparece, e coluna, cortina e piso viram moldura escura.
- **Cada peça tem uma face quieta.** O muro é liso, com três remendos de tijolo; a telha é larga; a lona tem gomos largos; a coluna não tem desenho; o losango do piso é quase do tom do fundo. O detalhe fino da tela caiu de 6,3 para 3,9.
- **Saiu o que ninguém procura:** flâmulas, estandartes, lâmpadas do castelo, grade do portão, brasão, mureta de estrelas, os dois andares de cima do carrossel, torção e capitel das colunas, ouro nas quinas do piso. Ficaram castelo, carrossel, cavalos, fogos e janelas acesas.
- **Uma pintura do tamanho da tela.** Ela é fotografada em dobro e reduzida, o que limpa o traço, e o jogo carrega 1080 × 2281. A de 4K ocupava 39 MB a mais de memória para uma nitidez que a tela do celular não mostra.
- **Nuvem com a base reta parece recorte.** O pé e as pontas dela precisam sumir no céu. A coluna sobe por trás da cortina até sair da tela: a ponta à vista parecia defeito.
- **Animação sem fim custa mesmo quando a placa de vídeo faz o trabalho.** Cada uma pesa em todo quadro do jogo. Só os seis cavalos andam sem parar; o rumo deles muda três vezes por segundo, num relógio só; janela e lâmpada mudam de brilho devagar, e o fogo só existe enquanto estoura. Desenhar tudo numa tela (`canvas`) foi provado e custou o triplo.

| | Parque em 4K | Parque calmo |
|---|---|---|
| Para baixar, com tudo o que se mexe | 1.227 KB | 248 KB |
| Pintura aberta na memória | 49 MB | 10 MB |
| Camadas do que se mexe | 9,9 MB em 30 | 7,2 MB em 22 |
| Trabalho a mais do processador, com o jogo parado | 60 ms por segundo | 20 a 30 ms por segundo |

## Onde fica a cor (dono, no mesmo dia)

Sobre o parque calmo: "ficou muito sem cor", "escolher onde ter cor e onde não ter, como deixar bonito". **Menos informação não é menos cor.** Na versão calma saíram os desenhos a mais, o que era certo, e junto saiu a cor do que ficou, o que não era. Medido na tela do celular (claridade e força da cor, de 0 a 100):

| Claridade / força da cor | Parque calmo | Parque recolorido | Paris | Fuji |
|---|---|---|---|---|
| Céu no alto | 12 / 69 | 34 / 87 | não medido | não medido |
| Telhado do castelo | 37 / 48 | 61 / 64 | não tem | não tem |
| Lona do carrossel | 41 / 46 | 45 / 76 | não tem | não tem |
| Muro do castelo | 69 / 22 | 86 / 17 | não tem | não tem |
| Coluna | 20 / 36 | 38 / 67 | não medido | 51 / 86 |
| Praça à esquerda | 79 / 25 | 65 / 33 | 49 / 16 | 83 / 9 |
| Piso | 15 / 62 | 20 / 53 | 30 / 43 | 30 / 55 |
| Colorido da parte de cima | 80 | 108 | 96 | 109 |

A cor mais forte da cena estava no céu vazio e no piso, quase pretos, e o telhado e a lona, que são os heróis, tinham menos cor que os dois. O que ficou de regra:

- **A cor mora em quatro lugares:** no telhado azul-real, na lona vermelha e creme, na moldura carmim e no clarão dourado atrás do King. O ouro continua fio, e a sela e a manta dos cavalos repetem o vermelho e o azul em pequeno.
- **O resto descansa de propósito.** Muro de porcelana, praça de pedra clara, colinas de um tom só, piso ameixa escuro. É o liso do muro que faz o telhado parecer azul.
- **Claro contra escuro antes de cor contra cor.** O céu escurece para as pontas e a lona creme se solta dele; o muro claro se solta da coluna.
- **A cor da luz soma com a da tinta.** Pedra lilás debaixo de luz laranja virou salmão, e telha azul debaixo da mesma luz virou cinza. Telhado e praça ganharam cada um a sua luz (`luz.py`).
- **O que é pintado precisa chegar à tela na cor escolhida.** A revelação da foto escurece e satura; o céu passa antes pelo caminho de volta (`desrevela`, em `revela.py`). Sem isso, o violeta escolhido saía anil quase preto.
- **Nuvem é fio.** As de Paris são compridas, deitadas e só um pouco mais claras que o céu. As de volume pareciam borrão.

## O Parque Real pintado por gerador de imagem (dono, no mesmo dia; guardado, o do site é o da V-82)

Sobre o caminho: "você usa soluções muito complexas e custosas para coisas simples, tipo fazer uma imagem, você fez um castelo inteiro em 3D", e, quando recebeu um pedido pronto para colar no ChatGPT: "não né, quero que você faça a imagem". A cena passou a ser pintada aqui mesmo por um modelo aberto (`arte/parque/pinta.py`), em quatro minutos, e o resultado tem mais acabamento que a versão modelada. O que ficou de método:

- **A imagem de partida segura a composição.** Só com texto, o modelo pôs a câmera de lado, cavalos enormes e o castelo inclinado. Partindo da cena que já funcionava, devolveu castelo à direita, carrossel à esquerda, meio livre e tudo de frente.
- **Cor se pede com todas as letras.** "Mesma composição, mais rico" voltou desbotado, no tom da partida. "Vibrante, saturado", com a cor de cada herói escrita, trouxe telhado azul, lona vermelha e céu do violeta ao rosa.
- **Pintar no formato que aparece.** A roda tampa a metade de baixo; em 1280 × 960 os pontos vão para o que se vê. O fim da praça é esticado atrás da roda, cada vez mais, sem quebrar as linhas do chão.
- **Para animar, pedir a mesma imagem sem o que se mexe.** O modelo pintou o carrossel vazio no mesmo lugar (0,1 ponto de diferença), e os cavalos animados giram entre o tambor e a barra da lona.
- **O que continua à mão:** recortar o que passa na frente, marcar janelas e lâmpadas, vestir com a moldura do jogo e conferir na tela do celular.

| | Paris | Fuji | Parque recolorido (3D) | Parque pintado |
|---|---|---|---|---|
| Colorido da parte de cima | 96 | 109 | 108 | 93 |
| Cores quentes / frias (%) | 50 / 31 | 15 / 48 | não medido | 57 / 25 |
| Detalhe à esquerda / à direita | 14 / 14 | 9 / 10 | não medido | 9 / 11 |
| Chão da esquerda x da direita (0 = o mesmo) | 0 | 0 | não medido | 10 |
| Para baixar, com tudo o que se mexe | não medido | não medido | 237 KB | 268 KB |

## Taj Mahal e Moscou: quando o herói vai no centro

A regra é um herói de cada lado, porque o King tampa o meio. O Taj é a exceção (dono, 25/12: "talvez ele no centro fique melhor"), e funciona por três motivos:

- **Ele é simétrico e mais largo que o King.** Com o monumento a 1,37 de largura por 1 de altura, os quatro minaretes caem dentro das duas janelas laterais e a cúpula aparece acima da coroa. Quem olha só para um lado já sabe onde está.
- **O que se perde é repetição.** Atrás do King ficam a porta e os arcos do meio; os da ponta continuam à vista.
- **A cena vira um lugar só.** Antes, o rio de um lado e o jardim do outro se encontravam numa margem em diagonal, o mesmo defeito do Circo antigo. Visto do rio, há um muro e uma água só, de coluna a coluna.

Moscou seguiu o mesmo caminho no mesmo dia (dono: "deixa o Kremlin no centro da tela"). As duas cúpulas grandes da catedral foram abertas 15% para caberem inteiras entre o King e as torres do Kremlin, e o que ficou nas pontas é silhueta de fim de tarde: tijolo violeta atrás de tijolo vermelho, para as torres não se misturarem nem com a catedral nem com a coluna.

Monumento alto e estreito (Torre Eiffel, Big Ben) não serve para o centro: some inteiro atrás do King.

## O segundo teste da receita: Mediterrâneo

Refeito em 25/12 ("melhore o mediterrâneo"), mantendo o pedido original de dois países na mesma cena. Era o Circo antigo outra vez:

| Antes | Agora | Regra |
|---|---|---|
| Praça e água de um lado; do outro, um paredão com quatro fileiras de casinhas até o meio da tela | Um cais e um mar só, de coluna a coluna | 1 |
| Partenon virado e visto de cima, casas vistas de cima, Coliseu de frente | Tudo de frente, da altura de quem está no cais | 12 |
| Pedra creme em céu creme, com coluna creme na frente | Pedra laranja e mármore contra céu azul até o horizonte; coluna branca | 3 e 9 |
| Paredão bege liso ao lado do King | Muro, escadaria e casas: construção no lugar de pedra | 5 |
| Coliseu cortado pela coluna, com 40 vãos miúdos | Inteiro na janela, com 28 vãos largos | 2 e 11 |

Medido: herói da esquerda x fundo, de 37 para 101; chão da esquerda x da direita, de 15 para 1; cena x coluna, de 7 para 23 (Paris: 23). A nota do dono ainda falta.

## O terceiro teste: Dubai, a cena de noite

Refeita em 25/12 ("melhore dubai"), com o pedido original de volta à mesa: Burj Khalifa, outra coisa do Oriente Médio, "meio cassino, brilhante, noite, luzes, grandioso". O chão já era um só; o problema estava nos heróis e na moldura:

| Antes | Agora | Regra |
|---|---|---|
| À esquerda, um palácio inventado, que não tem nome | O Atlantis The Palm, com as duas torres e o arco aberto para o céu, enchendo a janela | 2 e 11 |
| Burj Khalifa listrado na horizontal, com cara de pilha de andares | Filetes de ouro em pé, recuos em espiral e poucas faixas escuras, como o prédio de verdade | 5 e 11 |
| Hotel em vela branco, liso e cortado pela coluna | Inteiro, com o mastro, o heliponto e o vidro que muda de cor | 2 |
| Prédios de fundo cheios de janela, disputando com o palácio | Silhueta de um tom, com poucas janelas, e nada atrás do arco | 4 |
| Coluna rosa com medalhões colados, mais viva que a cena | Azul-noite com estrelas espaçadas | 9 |
| Água com riscos em zigue-zague e piso com fio de ouro, que brigava com os botões | Reflexos deitados e macios; estrela árabe em azul sobre azul | 6 |

Medido: passeio da esquerda x da direita, de 4 para 1; detalhe no chão, de 4,2 para 1,7; hotel x céu, 106 (o Arco, em Paris: 70). As camadas que se mexem somam 9 MB (Paris: 16) e, com a memória de vídeo limitada, Dubai perde tanto quanto Paris, Fuji e Muralha. Coluna x cena dá 19, no limite de baixo: quem separa as duas é a fileira de lâmpadas. A nota do dono ainda falta.

O que a noite ensinou: cor com cor oposta em listra fina vira cinza na tela do celular (ouro sobre azul, no Burj), então a listra tem de ser larga e pouca; e a luz é o movimento principal, com uma onda que sobe o prédio, em vez de tudo piscando ao mesmo tempo.

## O quarto teste: Sydney, bicho e monumento no mesmo chão

Refeita em 25/12 ("melhore sydney"), com o pedido original de volta à mesa: "Opera de sydney e cangurus". A Ópera já era grande, mas a cena juntava dois lugares e os cangurus sumiam:

| Antes | Agora | Regra |
|---|---|---|
| Areia à esquerda, cais e água à direita: diferença de 93 | A mesma baía e a mesma margem de terra vermelha, de coluna a coluna: diferença de 0 | 1 |
| Ponte pequena e apagada, só do lado esquerdo | A Harbour Bridge inteira por trás do King, com o pilar de pedra enchendo a janela da esquerda | 2 e 11 |
| Ópera laranja, da cor da areia | Velas brancas contra o azul, com o vidro escuro por dentro, como ela é | 3 e 11 |
| Cangurus miúdos, da cor do chão, no meio de pedras e moitas | Uma mãe com o filhote na bolsa, contra a água, e três que atravessam a tela pulando | 3, 5 e 10 |
| Coluna de pedra bege, da cor da areia | Aço treliçado azul, como o da ponte | 9 |
| Piso em V, creme e marrom, brigando com os botões | O mesmo desenho em terracota escura, quase tom sobre tom | 6 |

Medido: cena x coluna, de 21 para 47; pilar x céu, de 45 para 64; vela x céu, 61 (o Arco, em Paris: 61). As camadas que se mexem somam 7 MB (Paris: 16) e, com a memória de vídeo limitada, Sydney perde tanto quanto Paris e Fuji. A nota do dono ainda falta.

O que os cangurus ensinaram: bicho se reconhece pela cabeça, e no celular ela ocupa cerca de 1/25 da largura da tela. Orelha comprida e em pé fez o canguru virar coelho; redonda, virou rato; com ponta, aberta para os lados e com o focinho comprido, virou canguru. Vale provar a cabeça no tamanho da tela antes de renderizar todos os quadros. E o pé que está no chão não pode escorregar: o quanto ele recua em cada quadro é o quanto o corpo avança na tela (`PULO`, em `vida.mjs`).

## O quinto e o sexto teste: Lua e Espaço, onde não há rua nem prédio

Feitas em 26/12 ("o penúltimo é na lua e o último é no espaço"). Sem monumento famoso no chão, o herói de cada lado saiu de máquina e astro de verdade, desenhados por medida:

| Regra | Lua | Espaço |
|---|---|---|
| 1. Um chão só | Solo cinza-lilás com crateras, de coluna a coluna e até o piso | Convés azul em perspectiva: no espaço não há chão, então ele foi construído |
| 2. Um herói de cada lado | Módulo da Apollo e Terra | Saturno no centro, com os anéis saindo dos dois lados; foguete e Estação Espacial nas pontas |
| 3. Cor oposta | Ouro e prata contra o céu quase preto; Terra azul-viva contra a areia clara | Ouro contra violeta |
| 4. Longe é silhueta | Morros em dois tons de lilás | Estrelas, e nada mais |
| 9. Coluna diferente da cena | Saturno V, branco com xadrez preto | Ouro liso com um tubo de luz |

Medido: na Lua, cena x coluna 32 e chão da esquerda x direita 3; no Espaço, 51 e 0 (Paris: 23 e 0). O que se mexe nas duas pesa menos que em Paris. A nota do dono ainda falta.

O que elas ensinaram:

- **Textura pequena e repetida numa coluna estreita vira material de casa.** As colunas do Espaço foram asa solar de cobre (parecia tijolo), espelho de telescópio em hexágono (favo de mel) e célula solar azul (azulejo de piscina). Ouro liso, com um tubo de luz e anéis brancos, resolveu.
- **Peça que passa rente à ponta de outra parece presa nela.** Titã passava por cima do bico do foguete e virava uma bolinha espetada. Conferir o caminho inteiro de tudo que anda, e não só a primeira foto.
- **O que sobe precisa voltar.** O dono não gosta de coisa que some: o foguete sai pelo alto, por trás do placar, e pousa de ré na mesma base.

## Londres pintada por gerador de imagem

Feita em 27/12 ("faça Londres com imagem"), com o método do Parque Real: uma imagem de partida segura a composição, o gerador pinta, e o que se mexe entra por cima. O que ela ensinou:

- **Uma pintura por hora vale por um dia inteiro.** O dono quis sol, pôr do sol, noite, chuva, amanhecer e sol em várias forças (27/12). Cada hora foi pedida ao gerador em cima da mesma cidade, mudando só a luz. Ele devolve a cena uns pontos mais aberta a cada vez, então as horas são alinhadas antes de entrar: sem isso as colunas andam quando uma vira a outra. A que chega entra por cima e a de baixo só sai depois de coberta, senão a tela escurece no meio da troca.
- **O sol muda de força com duas pinturas.** Manso, forte, uma nuvem que passa, dourado: é a pintura do meio-dia aparecendo mais ou menos por cima da outra.
- **Peça animada tem o acabamento da pintura.** A roda-gigante era um desenho chapado de linhas claras na frente de uma cidade pintada, e o dono notou na hora (27/12). Agora ela tem volume: aro em treliça, vidro nas cabines e pernas grossas. Contra céu claro, o aço tem beirada escura e brilho no meio.
- **Mais para trás é menor, com névoa e com alguma coisa na frente do pé.** Ao ganhar volume a roda também cresceu, veio parar na mureta e encostou no King, e o dono pediu "mais pra trás na cena" (27/12). Ela voltou para o vão entre a torre e o King, inteira, com o pé atrás de telhados que se veem de verdade. Atrás da torre de vidro ela parecia cortada ao meio, e sobre um telhado claro demais parecia solta no ar. Ele pediu mais para trás outra vez, e ela encolheu mais um quarto, desceu até encostar no telhado e perdeu brilho: luz distante é fraca, sem clarão em volta.
- **O que fica parado vai na pintura, o que gira vai solto.** As pernas da roda entraram no fundo, com a névoa da distância, e sobrou só uma peça girando de dia e duas na chuva.
- **Prédio aceso mostra o desenho dele.** O 30 St Mary Axe estava escuro no meio de vizinhos acesos. As luzes seguem os andares e param nos seis poços escuros que sobem em caracol: de noite ele se reconhece só por elas.
- **Rua molhada vira rio.** Reflexo comprido no asfalto lê como água; ele ficou só na calçada, e a rua guarda a faixa branca e a linha amarela.
- **A pintura de cima vai até uma linha que já existe.** A da chuva acabava no meio da calçada, com uma sombra lisa dali para baixo, e em tela larga aparecia a emenda. Agora ela vai até o degrau, onde a troca de luz não se nota.
- **Longe não é pequeno.** O prédio alto continua alto: o que o afasta é a névoa na frente, a cor perto da do céu e os vizinhos menores tapando o pé.

## Nova York pintada por gerador de imagem

Feita em 28/12 ("Faça nova york assim como fez Londres"). A cena já era nota 9, então a arrumação ficou: porto de coluna a coluna, a Estátua à direita, a cidade à esquerda, os dois barcos e as colunas art déco. O que mudou e o que ensinou:

- **Herói com nome.** A torre rosa da esquerda era inventada. Agora são o Empire State e, mais longe, o Chrysler; à direita, atrás da Estátua, o One World Trade Center. O resto da cidade é silhueta na névoa.
- **Conferir onde caem os botões.** O gerador fez a torre da direita enorme, com duas pontas e embaixo da engrenagem. Ela foi apagada, desenhada menor e repintada só naquele pedaço, sem mexer no resto da imagem.
- **Um pedaço ruim se conserta no pedaço.** Recorte de uns 450 pontos, pintado de novo e devolvido com a luz do céu em volta. É três vezes mais rápido que repetir a cena e não perde o que já estava bom.
- **A chuva se pinta em cima da noite, já alinhada.** Assim as janelas acesas são as mesmas nas duas, e a folha que acende e apaga serve para ambas.
- **A água não serve de marca.** Ela muda a cada pintura. Quem alinha uma hora com a outra são as colunas, os prédios, a Estátua e o pedestal.
- **Coluna que se repete dispensa pintura nova.** Da água até o pedestal ela desce copiando a própria faixa de janelas. Só o pedestal foi pedido ao gerador.
- **O que já acendia continua acendendo.** Janelas das colunas, fogos e barcos vieram da cena antiga. Os fogos agora esperam a noite.

A luz foi conferida no mesmo dia ("Confira a iluminacao dos prédios laterais e da cena como um todo"). O que estava errado e o que ensinou:

- **Véu de cor não é luz.** As colunas eram a pintura de dia com uma cor lisa por cima, e pareciam coladas na cena. Agora o tijolo é o mesmo em todas as horas e o que muda é a luz: a quina que olha para o sol baixo doura, a frente fica na sombra, o vidro reflete o céu daquela hora.
- **Uma pedra cinza mede a luz.** O pedestal da Estátua aparece nas seis pinturas. A cor dele em cada hora, dividida pela do sol, diz a cor e a força da luz que as outras peças têm de receber.
- **Quem é aceso é aceso inteiro.** À noite a Estátua brilhava sobre um pedestal apagado. Os holofotes agora pegam os dois, de baixo para cima, com um reflexo curto na água.
- **Janela acesa tem dentro.** Lâmpada em cima, sombra do caixilho, uma ou outra cortina, um pouco de luz no peitoril, e o dourado das janelas do Empire State. Quadrado creme liso parece adesivo, e janela a meia força fica cinza: ela fica acesa ou apagada.
- **Céu fechado não tem estrela.** Na pintura da chuva sobravam estrelas, pingos parados e uma nuvem rosada.

## Egito pintado por gerador de imagem

Feito em 29/12 ("refazer o egito aos moldes de londres e nova york que esta mt bons (no egito nao chove)"). A arrumação aprovada ficou: Esfinge à esquerda, pirâmide grande à direita, areia de coluna a coluna. São cinco horas do dia: sol manso, sol forte, pôr do sol, noite e amanhecer. O que ensinou:

- **"Longe" e "com névoa" são ordens, e não enfeite do pedido.** No primeiro pedido eles fizeram o gerador descer as pirâmides e deitar a cabeça da Esfinge. No segundo, "não mova, não aumente, não esconda" vem primeiro e a Esfinge é descrita inteira, da cabeça erguida às patas: voltou tudo no lugar.
- **Prova pequena primeiro.** Em 768 × 800 a prova sai em três minutos e mostra se a arrumação ficou. A boa serve de partida para a grande.
- **O gerador aumenta o que é bonito.** Na pintura grande a Esfinge saiu da altura da pirâmide pequena, e o dono já tinha pedido que ela fosse "menor que as 2 pirâmides". A saída foi pôr a Esfinge aprovada, no tamanho dela, por cima da pintura e pedir ao gerador só aquele pedaço de novo, para casar luz e areia. Antes de pintar as outras horas, medir as peças contra a cena antiga.
- **A areia vai até o piso.** Na cena antiga sobrava uma faixa lisa cor de salmão entre a duna e o degrau.
- **Tocha presa na coluna.** O pedestal comprido que descia pelo piso saiu. A taça fica num braço, e a chama é a de antes.
- **A peça mais importante tem um desenho só.** O gerador muda a Esfinge um pouco a cada hora, e no pôr do sol trocou a estátua por um monte de pedras. O contorno e o rosto são sempre os da cena de sol; de cada hora vem só a luz, borrada, e no pôr do sol ela foi medida na areia e na pirâmide. Quando uma hora vira a outra, nada se mexe.
- **Areia tem de continuar areia.** O sol forte veio com ela quase branca, e o amanhecer, lilás, parecendo neve. Misturar de volta um pouco da cena de sol, só no chão, resolveu sem pintar de novo.
- **Olhar de perto e sem o King.** Ampliada três vezes e com a caravana parada no meio, a cena mostrou o que a tela normal escondia: a luz colorida cortada em linha reta no pé da pirâmide pequena e um fio laranja em volta dos camelos de noite.

Refeito em 30/12. O dono não gostou da primeira versão: "tem um monte de luz na pirâmides que é nada vê os cara no camelo tao ruim a esfinge nao ta bem encaixada na e vc fez tipo a pirâmide e esfinge de 5000 mil anos atrás kkk perfeitas e nao a atual". O que mudou e o que ensinou:

- **Monumento antigo entra como está hoje.** Quem conhece Gizé conhece pela foto: pedra comida, nariz quebrado, revestimento só no alto da pirâmide de Quéfren. Pedra nova, toucado pintado e ponta de ouro contam outra história.
- **Foto primeiro, pedido depois.** A Esfinge de frente saiu de olhar fotos dela de frente: rosto largo, cicatriz plana no lugar do nariz, peito em camadas, patas com blocos pequenos. As fotos com licença que obriga a repassar serviram só para olhar: nada delas entrou na pintura.
- **Não remendar: pintar inteiro.** A primeira tentativa de 30/12 juntou por conta a Esfinge de uma pintura, as pirâmides de outra e as fiadas feitas no código. O dono viu na hora: "a areia esta estranha a piramide ta torta kk [...] Veja londres e nova york onde fez certinho". Naquelas duas a partida é um rascunho reto e chapado, e o gerador pinta tudo de uma vez, com uma luz só. O Egito refeito assim saiu certo na primeira prova.
- **Pirâmide de frente é um triângulo em pé.** De quina, com um lado maior que o outro, ela parece torta. Os dois lados descem iguais e as fiadas correm na horizontal.
- **Chão plano.** Duna em onda embaixo de monumento reto parece erro. A areia é plana, de coluna a coluna, com ondinhas de vento deitadas, e os camelos andam em linha reta.
- **Peça fora do lugar se muda no rascunho.** O gerador levou a Esfinge para o primeiro plano, onde a roleta tapa. Ela foi recortada da própria pintura, posta no canto, e a cena inteira passou de novo por ele.
- **Luz que não existe no lugar atrapalha.** O holofote colorido era de verdade em Gizé, e mesmo assim o dono viu "um monte de luz nada a ver". À noite bastam lua, estrelas e tocha.
- **Gente pequena precisa do mesmo acabamento.** Os camelos eram modelo em três dimensões reduzido, liso e sem rosto. Agora são duas pinturas de perfil, com as pernas separadas e postas para andar.

## Lista para passar antes de mostrar um cenário

- [ ] Tampando o King, os dois lados parecem o mesmo lugar?
- [ ] Todas as peças são vistas de frente, da mesma altura? (Procure tampo, telhado ou degrau aparecendo por cima em uma e na outra não.)
- [ ] Dá para dizer o nome do herói de cada lado em um segundo, no celular?
- [ ] O herói da esquerda enche a janela e tem céu livre entre ele e o placar?
- [ ] Apertando os olhos, ele ainda se separa do fundo?
- [ ] O que está longe é silhueta de um tom só?
- [ ] O chão é a parte mais calma, e toda peça pisa nele?
- [ ] Cada base aparece inteira, com um pedaço de chão entre ela e o degrau ou a mureta da frente? (No Circo, a faixa reta cortava a base redonda do carrossel e parecia um piso torto; dono, 25/12.)
- [ ] Existe uma faixa de outra temperatura atravessando a tela?
- [ ] São duas famílias de cor e um acento, ou virou arco-íris (ou uma cor só)?
- [ ] A coluna se separa da cena?
- [ ] De onde vem a luz nesta hora? Coluna, herói, base do herói e vidro contam a mesma história?
- [ ] Os quatro círculos do piso estão acesos em todas as horas da cena, e os botões continuam sendo o mais forte ali embaixo?
- [ ] Se tirar uma peça, a cena piora? Se não piora, ela sai.
- [ ] O que se mexe cabe na memória do celular? Camada grande e transparente pesa igual a uma cheia. Paris soma 16 MB numa tela de 1170 × 2532 e vai bem; Londres somava 35 e a tela piscava (dono, 25/12).
