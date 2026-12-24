# Slot: rolos, trinca, roleta, visor e diretor

O que o jogo é: [JOGO-ATUAL.md](../JOGO-ATUAL.md). Aqui ficam as regras de como mexer.

## Fitas

- Três fitas contínuas, três peças inteiras visíveis em cada uma. Papel plano e contínuo na coluna, sem painel atrás dos rolos.
- Fita lisa. Desfoque só na vertical e só no giro, até 9 px; o diamante fica nítido. Parou, a peça tem o mesmo tamanho e lugar da fita.
- Paradas da esquerda para a direita, uma a cada 305 ms, com recuo de 10 px para um passo de 128 px.
- Tamanho e centro de cada arte saem de `scripts/reel-symbols.py` (até 90% da largura e 82% da altura da caixa). Não corrigir peça por peça com `background-size`. Ver [SIMBOLOS-ROLOS.md](../SIMBOLOS-ROLOS.md).
- Só o diamante (0) e o Tony (12) têm a camada de detalhe de `ui/park/reel-tape.js`. As duas camadas usam o mesmo índice e o mesmo destino.
- `TRAVEL` só fornece peças de passagem; `ORDER` define os vizinhos das pontas.
- A câmera (zoom do giro) está em `spin-v7.css`, com `scale` e `translate` próprios, longe do `transform` de layout. Botões ficam fora dela.
- Trinca de escudo ou de joia: cada peça anima na própria casa e só a do centro voa ao contador, para mostrar que soma 1 (`tests/swap_browser.py`).
- A cada parada `KingRico.reelStop` toca junto com `reelLatch`, e o olhar do King segue a próxima coluna.
- `setRolling` abaixa a música no giro. Preservar os controles de música e efeitos separados.

Rejeitado: nove tambores independentes; cinco posições ou metades nas pontas; curva ou perspectiva nas peças; fita de ouro com brilho correndo; sombra em cima e embaixo dos rolos; escurecer quando a máquina para ou nas casas fora da trinca; fitas laterais mais largas que a do meio.

## Antecipação da terceira fita

A grade é numerada de 0 a 8 por linha. A peça 11 é a joia de troca. Ao parar a segunda fita, compare os pares (0,1), (3,4), (6,7), (0,4) e (6,4). Um par igual permite antecipação, exceto a joia 11. Se algum par igual for Tony 12, Tucker 13 ou Ray 14, mostre X vermelhos. Nos demais pares elegíveis, mostre estrelas douradas. O resultado da terceira fita não participa dessa escolha. Sem par elegível, não mostre o efeito.

Durante a antecipação, use somente a área da terceira fita. Sem movimento, os sinais continuam visíveis. Encerre ao parar a terceira fita. A referência é o estado antic em Fortune Circus.dc.html, a classe is-villain-antic em ui/park/circus-aaa-fx.js e a camada park-antic-fx em ui/park/spin-v7.css. Não alterar a carteira nem o sorteio.

Teste local com servidor na porta 4178 e python3 tests/reel_cue_browser.py. O teste cobre posição, símbolo e remoção da camada.

## Cascatas

Oito linhas: horizontais ×2, verticais ×1 e diagonais ×3. Cada linha paga separadamente e a união das casas desaparece uma vez. Uma casa repetida vale ×2, ×4, ×8 (teto); usar a maior marca da linha. As marcas duram um giro. No fim aplicar uma vez o fator da roleta, ×1, ×2, ×5 ou ×10. Só entram peças de dinheiro na reposição. Linhas e IDs vêm do motor. Não inferir prêmio pelo DOM. Destaque da trinca sem turbo cerca de 1215 ms (1485 ms com mais de uma linha), quebra 345 ms, queda 520 ms, pausa 320 ms. Preservar a leitura das trincas mesmo com movimento reduzido.

O Garantido custa cinco apostas e garante combinação de dinheiro, sem garantir lucro. Vilões e Good Luck têm apresentação própria, sem cascata. Eventos forçados pelo 🎯 ignoram o Garantido. Uma trinca de joias guarda uma, até cinco (ver "Troca de peças"). Testar com `node --test tests/cascade.test.mjs`. Sem mudança no Firestore, na oficial ou no Unity.

### Escudo contra vilão · 23/12/2026

- **Pedido do dono:** o escudo troca o vilão do meio, como sempre, e a peça nova dá uma trinca ao jogador. Na prévia ela sempre fecha: a grade do vilão já nasce com duas peças iguais na linha que cruza o meio, e a peça que entra é a terceira (`closes` em `cloud/villains.cjs`, ligado por `stock`). Na oficial a peça continua sorteada.
- **Depois dela é uma rodada comum:** `defended()` em `director.mjs` passa a grade pela cascata e escolhe o ×N da roleta que devolve pelo menos a aposta e fica abaixo de seis, quando a base permite. Os dois vilões que sobram caem com as outras peças e não fazem nada.
- **Mesma cena da esmeralda, em azul** (dono, 24/12: "o efeito do escudo tem que ser igual ao da esmeralda"): as duas usam `royal-power.mjs`. Acende 950 ms (medalhão da cor e ícone pulsando na divisa da casa), o ícone salta para a joia do King em 380, a joia estoura e o facho varre os rolos em 430, as peças cruzam em arco em 560 e assentam em 150. Mudar lá muda nas duas; não criar efeito só de uma cor. O que é próprio do escudo: o risco vermelho nos três vilões, 600 ms antes, que se apaga quando o azul acende; e a peça nova vem da coroa enquanto o vilão some nela. Já foi feito com o escudo voando até o vilão e o raio mirando nele, e o dono achou diferente. A posição das duas joias no desenho do King e o giro de cada facho estão em `JEWEL` (`royal-beam.mjs`); mudou a pose ou o tamanho da arte, medir de novo.
- **Tela:** `defense.js` cuida do giro, do contador e do risco vermelho, chama `royal-guard.mjs` (`fc._parkGuard`) e devolve o comando a `royal-ui.mjs`, que acende a trinca. O giro fica aberto até o fim; o contador de escudos baixa quando ele salta. Se restar uma troca possível, a esmeralda age depois, na mesma jogada.
- **Retorno:** não mudou de forma que dê para medir (134% nos dois casos, 28 jogadores de 250 giros, aposta 10): o diretor conta esse prêmio como os outros.
- No 🎯: "Barra o Tony" e "Barra o Tucker".

### SUPER ×2, MEGA ×5 e MAX ×10 · 23/12/2026

- **Regra** (`blastOf` em `cascade.mjs`, nomes e valores do dono): trincas da mesma peça que se cruzam, com pelo menos uma casa em comum. 5 ou 6 peças: SUPER, as linhas pagam ×2. 7 ou 8: MEGA, ×5. As 9: MAX, ×10. Não conta: duas linhas ou colunas iguais que não se cruzam, vizinhas ou não (o dono corrigiu isso), escudo e joia. Multiplica uma vez só. Saem as nove peças e as nove casas ganham marca (`raise`): ×2, ×4, ×8 no SUPER; ×5 no MEGA, e dali ×10; ×10 no MAX.
- **Ritmo** (`director.mjs`): visita do SUPER a cada 20 a 30 giros, com prêmio de 1,5 a 9 apostas até a explosão; do MEGA a cada 130 a 190, com 5 a 20. O MEGA também sai com a onda descendo, senão quase não aparece. MAX é uma em cada quatro festas, de 45 a 80 apostas: a grade vem montada, de capas ou de moedas, porque sorteada sairia 1 vez em 15.000. Medido com aposta 10: SUPER 1 em 19, média de 6 apostas; MEGA 1 em 230 (250 giros) a 160 (2.500 giros), média de 14; MAX 1 em 1.300 e 1 em 10.000. Total devolvido contra a V-98: 250 giros, 117% para 127%; 2.500 giros, 102% para 110%. Quem mais pesa é o MEGA: com visita a cada 70 a 110 giros e teto de 45 apostas o total ia a 138% e 125%.
- **Bis** (`ENCORE` em `cascade.mjs`, dono, 24/12): em 70% das explosões as nove peças que caem fecham mais uma trinca; em 30% não fecham nada. Antes acontecia por acaso, em mais ou menos 15%. Vem uma vez por rodada, começa com uma trinca só, e tudo que paga depois da explosão vale no máximo o mesmo que ela: sem esse teto, as casas marcadas em ×5 e ×10 levavam rodadas a 200 e até 500 apostas. Vale no giro, na troca com a joia e no escudo. A faixa de prêmio da cena (`PRIZE`) mede só até a explosão (`untilBlast`), porque com o bis na conta o diretor descartava justo as rodadas com bis. Rodada com peças combinadas (`refill`) não sorteia bis. O teto do SUPER desceu de 12 para 9 apostas. Medido com aposta 10 em 16 mil giros: bis em 69% a 73%, total devolvido de 109% para 116%.
- **Tela do SUPER** (`explode` em `royal-trio.mjs`): medalhões 720 ms, juntar 300, inchar 300, estouro, e o letreiro. As letras entram uma a uma com uma nota cada, o ×2 aparece aos 460 ms, mergulha no visor aos 1.250 e o número dobra 340 ms depois, enquanto as peças novas caem (`SIGN` em `royal-sign.mjs`). O visor mostra o valor simples até o ×N bater.
- **Tela do MEGA:** peças em redemoinho 460 ms, inchar 640, estouro duplo com 250 ms entre um e outro, luzes e tremor duas vezes, raios de circo na tela toda (`.kr-sun`), fogos e 30 moedas (`royal-fest.mjs`, 2,7 s). O letreiro começa aos 380 ms, o ×5 entra a 960 e mergulha aos 2.150.
- **Tela do MAX:** a do MEGA com um terceiro estouro aos 550 ms, 13 fogos, 48 moedas e letreiro por 2,6 s.
- **Nos três:** tempo real também no turbo. O estouro é sempre no meio, para alcançar tudo por igual sem cobrir o King. A explosão é só CSS; os letreiros são imagem (`art-source/king-rico-letreiros`). O ×N tem a cor dele em todo o jogo: ×2 roxo, ×5 vermelho rosado, ×10 laranja. Movimento reduzido pula o clarão e mostra o letreiro parado. Som em `royal-coins.mjs` (`explosion`, `sign`, `dive`), vibração `winBig` junto do clarão.
- **Arte com `will-change` nunca começa em `scale(0)`:** o Chrome guarda a imagem em 1 ponto e mostra um quadrado esticado por alguns quadros. Começar em .25 com `opacity:0`.
- **Peças arremessadas** vão sem o brilho dourado (`bare`): desenhar várias silhuetas borradas de uma vez travava 400 ms num celular lento.
- Testar no 🎯, grupos SUPER, MEGA e MAX, e com `tests/blast_browser.py`.

## Diretor da prévia · 22/12/2026

Decisão do dono: não há meta de RTP. O diretor (`prototypes/circus-preview/director.mjs`) escolhe a cena e depois procura uma rodada verdadeira que a cumpra. Nunca trocar grade, prêmio ou saldo por fora das regras. O número da tela é sempre o creditado.

- Onda: o saldo sobe até o topo (35% do ponto de partida ou 40 apostas, o menor), desce até perto do começo e recomeça.
- Seca máxima de 3 giros na subida, 5 na descida e 6 sem rede. Se o saldo cair na subida, ajuda.
- Vilão a cada 18 a 30 giros, nunca colado em outro. Na subida o Tony só vem se houver escudo.
- Joia (`bala` no código), escudo e festa têm intervalo próprio (`EVERY`). Com cinco joias guardadas, a trinca de joias dá giro grátis e passa a vir no ritmo do escudo. Os prêmios de cada cena estão em `PRIZE` e os pesos em `MOOD`.
- Aposta maior que 1/12 do ponto de partida joga sem rede (`livre`). Sem isso, apostar alto virava ganho certo.
- Garantido não muda a seca e não chama vilão. O seletor 🎯 não passa pelo diretor.
- Memória em `park.director`. Recarga e saldo editado mudam o ponto de partida.

Testar com `node --test tests/director.test.mjs`. Ao mexer nos números, simular jogadores separados (saldo final, seca, vilões, quem zera), não uma média de milhões de giros. Somente moedas de teste.

## Troca de peças com a joia · 23/12/2026

Pedido do dono em 22/12: a joia verde entrou no lugar da bola e do cofrinho; guarda até 5 e o King troca duas peças para fazer a trinca, uma por giro.

- **É tudo uma jogada só** (dono, 24/12): trinca, cascata, esmeralda e o que cair depois somam num TOTAL, e o saldo recebe as moedas uma vez, no fim. Já foi feito com a troca depois do pagamento, e o dono chamou de bug. O selo ×N das casas acesas fica à vista e continua valendo na troca (`marksAfter` em `cascade.mjs`, `offer.marks` em `swap.mjs`).
- **Regra** (`swap.mjs`): vale quando as cascatas do giro terminam, com prêmio ou sem, também depois de escudo ou joia (dono, 23/12), sobre a última grade (`cascade.grid`). Uma joia por giro: a troca não abre outra. Vale também depois de o escudo barrar um vilão e no giro que ganhou outro grátis (dono, 24/12: "não tem por que não poder"): a troca fecha este giro e só então o grátis sai. Fica de fora com vilão que ataca e Good Luck. Vale a regra de swipe (dono, 23/12): só os 12 pares vizinhos (`PAIRS`), na horizontal ou na vertical, nunca na diagonal nem pulando casa. A trinca formada pode ser em qualquer das oito linhas. `bestSwap` pula os pares que alinhariam joia ou vilão sem efeito e escolhe o que vale mais. Usa a cascata e o SUPER normais.
- **Se dá para trocar, ele troca** (dono, 24/12: "tem horas que você tem esmeralda e não faz a troca que poderia"). Antes a troca só saía se a trinca pagasse a aposta, e 1 em cada 4 trocas possíveis ficava parada, quase sempre de capas. Agora sai com qualquer trinca de dinheiro, ou de escudo com lugar. Para a jogada continuar devolvendo pelo menos a aposta, a oferta leva `floor` (quanto falta, já contando o que o giro pagou) e `playSwap` sorteia as peças que caem até completar. O teto de 20 apostas, antes do número da roleta, é preferência: só passa dele se nenhuma outra troca existir. Medido em 55 mil giros: nenhuma troca possível parada, nenhuma jogada abaixo da aposta, uma troca a cada 14 giros como antes (o limite é a joia) e retorno igual, 135% a 147% contra 137% a 152%.
- **Escudo pela troca** (dono, 23/12): fechar três escudos soma um no contador, com o mesmo voo de sempre. Na escolha ele vale 2 apostas (`SHIELD_WORTH`), então prêmio melhor que isso ganha. Com cinco guardados não é oferecido.
- **Joias cheias** (dono, 23/12): com cinco guardadas, a trinca de joias dá um giro grátis com a mesma aposta, igual ao escudo cheio, e o resto da cascata segue normal. A joia pousa no contador e, depois da troca deste giro se houver, salta dele para o SPIN (`fc._parkFreeFrom` guarda de onde o grátis veio, porque a troca põe outro recibo em `_cloudSpin`). Em `firestore.rules`, `royalPark` exige que a troca deixe o giro grátis guardado como estava. A regra está em `cloud/park.cjs`, só com `stock`, então a oficial não muda.
- **Carteira** (`model.mjs`, ação `swap`): vale só para o último giro, uma vez, e gasta uma joia. Repetir o pedido devolve o mesmo recibo. O número da tela é sempre o creditado.
- **Tela** (`royal-swap.mjs`): `play` em `royal-ui.mjs` mostra as cascatas, chama a troca e só então o TOTAL e as moedas (`payout`, uma vez). As duas peças ganham o medalhão verde e a joia aparece entre elas com as setas viradas para a troca. O botão são as nove casas, para acertar sem mira, e arrastar o dedo também vale. Cetro, King e contador não trocam nem brilham (dono, 23/12). A camada `.kr-trio` é bem maior que os rolos: botão dentro dela precisa de medida própria. Sem texto.
- **Tempos:** joia voa até o cetro 380 ms, feixe verde varre os rolos 430, peças cruzam em arco 560, assentam 150; depois entra a trinca de sempre. O visor guarda o prêmio anterior até a trinca da troca acender, mostra o dela e fecha no TOTAL. Tempo real também no turbo. Movimento reduzido: sem voo nem feixe, as peças trocam em .3 s.
- **Age sozinha** (dono, 24/12, no lugar de esperar o toque): as duas peças brilham 950 ms (`GLOW`) e a joia troca. Tocar nos rolos adianta. O pedido à carteira sai assim que as peças acendem, então a resposta já está na mão quando o brilho acaba, e recarregar no meio encontra o prêmio na conta. O giro segue aberto (`spinning`), por isso o SPIN não interrompe. Com o jogo em segundo plano a joia espera. Se o pedido falhar, as peças apagam, a joia fica guardada, a rodada fecha com o que já pagou e o automático para.
- **Começo cheio e aulas** (`aula.mjs`; dono, 24/12): a carteira da prévia abre com 5 escudos e 5 joias uma vez (`park.comecoCheio`) e monta os dois primeiros giros (`park.aula`), marcando `outcome.aula`. Sem essa marca a tela não mostra nada: é por isso que a oficial, cuja carteira não as tem, fica igual. A frase (`.kr-aula`) cobre a barra do visor por 2,3 s a mais, com a peça do lado do contador dela. São as únicas frases de tutorial do jogo, aprovadas pelo dono. No meio da aula um toque nos rolos adianta a troca. Levar à oficial pede `cloud/rodada.mjs`, `cloud/store.mjs` e `firestore.rules` (a conta nova nasce com zero joias, e a regra confere). Testar com `node --test tests/aula.test.mjs` e `tests/aula_browser.py`.
- **Números (aposta 10, usando toda troca oferecida, que agora é o caso de todo mundo):** uma troca a cada 14 giros, porque o limite é a joia; cada uma vale em média 4 apostas, e 1 em cada 4 vem depois de um prêmio. Total: 133% em 250 giros e 117% em 2.500, contra 129% e 113% quando só valia em giro seco. `MOOD` não mudou. Quem nunca usa a joia fica com 119% e 103%, porque com as cinco cheias a trinca dela vira giro grátis.
- **Com as casas acesas valendo (24/12):** 3 em cada 10 trocas pegam alguma casa ×N; a troca passou de 3,8 para 5,4 apostas em média e o retorno total subiu uns 10 pontos (128% para 138% em 2.500 giros, no mesmo simulador).
- Quem tinha um cofrinho aberto recebe o prêmio dele uma vez, ao abrir o jogo (`closeCoffer`).
- Testar no 🎯, grupo "Troca de peças com a joia", com `node --test tests/swap.test.mjs` e `tests/swap_browser.py`.

## Fileiras inclinadas no giro · 22/12/2026

Pedido do dono com print da referência: durante o giro as artes das três fitas não podem ficar na mesma altura. Cada fita roda 42% de casa acima da anterior (inclinação de uns 22°), no giro normal, no turbo e no Good Luck. O atraso de largada sai da distância (`128 × 2,42 / velocidade`), nunca de um tempo fixo: os 85 ms antigos davam 0,2 casa no normal e 3 casas exatas no turbo, ou seja, tudo alinhado. A parada continua reta e nos mesmos horários. `reel_motion_browser.py` mede a diferença.

## Roleta do multiplicador · 22/12/2026

Pedido do dono: a roleta que já existia fica atrás do King, com a parte de baixo escondida pela slot, com um ponteiro preso na borda, e é ela o multiplicador do giro. `prototypes/circus-preview/royal-wheel.mjs` desenha o disco. Doze vãos largos: ×1 (6), ×2 (3), ×5 (2) e ×10 (1).

- **Inteiriça (dono, 23/12):** as fatias vão até o centro, atrás do King, e escurecem para dentro para ele se destacar. O miolo vazado foi testado e recusado no mesmo dia.
- **Ponteiro (dono, 23/12):** losango de ouro lapidado, da mesma liga da borda e da coroa, engastado na borda e com a ponta no vão (`assets/circus/wheel-gold-v1.svg`, 38 × 23 com os ombros). Comprimento aprovado; largo e todo dourado a pedido dele. Recusados: o de ouro com rubi do Blender, grande; o triângulo creme chapado; a safira estreita.
- **Cores hipnóticas (dono, 23/12):** azul, violeta, rosa e laranja elétricos em anéis de claro e escuro (`TONES`), com braços em espiral por cima, que puxam o olho quando gira. Cada valor continua com a mesma cor em todo o jogo.
- O disco é uma imagem SVG só, montada em `disc()`: gira sem máscara.
- A coroa fica no meio do vão do topo, com folga do número. Quem manda nisso é `--kr-hub` (altura do cubo) e os 1.9px do King em `royal.css`. As divisórias abrem para os dois lados da coroa.
- **Tamanho (dono, 23/12):** a roleta cresce para os lados sem subir. `--kr-rim` é o raio até o lado de fora da borda; ao aumentar o raio, descer `--kr-hub` na mesma medida, e o topo não sai do lugar.
- **Lugar (dono, 23/12):** a mão do King com o cetro aparece inteira acima da slot, e nada da roleta entra na faixa do saldo e do menu. `--kr-rise` afasta a slot do SPIN; `--kr-peek` sobe só o King com a roleta. Se faltar altura, `royal-head.mjs` mede a faixa e encolhe os dois juntos a partir da borda da slot (`--kr-hero`), sem desalinhar a coroa. `tests/circus_layout_browser.py` reprova se a mão sumir, se a roleta invadir a faixa ou se a slot encostar no SPIN.
- **Número sorteado (dono, 23/12):** quando a roleta para, ele salta, vira ouro com raios atrás e pisca enquanto a rodada conta (`.is-drawn`). Quando a última moeda entra no saldo, os raios e o brilho saem e ele fica dourado e parado até o próximo giro (`.is-calm`, chamado por `wheel.calm()`). Num giro sem prêmio o brilho dura 0,9 s (`GLOW`).
- Gira em todo giro comum, também com vilão. Parada, ela entregaria a surpresa. No Good Luck fica quieta.
- Para no `spinX` já confirmado pela carteira. O vão é só apresentação e não sorteia prêmio.
- Começa a frear quando só falta a última fita. Com trinca, a contagem espera a roleta parar. Sem trinca, ela freia sozinha e não segura o próximo giro.
- Acima de ×1, o vão pulsa e o número salta para o visor antes do total. O visor não repete mais o fator.
- A coroa não pode cobrir o número. Ao mexer nele, conferir o número no topo da roleta.
- **Números (dono, 23/12):** 44 px, perto da borda, entre a ponta do ponteiro e a coroa. `circus_layout_browser.py` cobra as duas folgas.
- As luzes do aro ficam acesas sem animação, para não pesar no celular.

## Proporções com roleta na prévia

Em royal-ui.mjs, reduzir o gabinete em ambos os eixos pelo mesmo fator relativo à base de spin-v7.css. Limitar --park-reel-x em telas baixas para preservar as casas. Mover o botão inteiro para manter toque e arte juntos. Conferir o ×10 com a coroa na comemoração.

O prêmio numérico fica abaixo do giro. Na chave do Garantido, preservar aria-label dinâmico e preço de 5× no giro ativo. Reservar altura para a coroa nas cascatas.

### Web · Good Luck por trincas (desligado em 23/12)
Pedido do dono, por enquanto. `LUCK_ON=false` em cascade.mjs: conta as trincas da rodada, mas não enche nem dispara. O texto abaixo vale quando for religado.
Na prévia de cascata, chargeLuck em cascade.mjs conta as linhas da rodada aceita, inclusive cruzamentos, cascatas e linhas especiais de escudo, controle e bala. Meta 50. A interface usa 0 a 10 internamente, com 0,2 por trinca. O excedente mantém o valor da aposta em luckCarry. Se houver cofre simultâneo, reservar a última carga até a próxima trinca disponível. O seletor de demonstrações forçadas mantém sua simulação. Não aplicar a mudança à Web oficial sem autorização. Testar com node --test tests/cascade.test.mjs tests/director.test.mjs tests/circus-trigger-prize.test.cjs.

## Trinca, moeda e salvamento da prévia · 22/12/2026

- Trinca (`royal-trio.mjs`, estudo em `docs/ESTUDO-VFX-TRINCA.md`): as três peças acendem no mesmo instante, com clarão, anel que abre, contorno de luz, confete e um pulso correndo na linha. O contraste vem do medalhão de lona de circo rosa vivo, com lâmpadas no aro, atrás de cada peça premiada; as outras casas nunca escurecem. O dono achou o medalhão roxo escuro demais: manter festivo e claro. A ignição corre em tempo real, sem o fator do turbo. Som em `trio()` de `royal-coins.mjs`: sinos e pancada grave 120 ms depois. Destaque de 900 ms no turbo (1100 ms com mais de uma linha). Não voltar aos raios girando nem ao salto em sequência: o dono não gostou.
- Multiplicador (`fly` em `royal-wheel.mjs`): salta da roleta, para enorme no meio dos rolos na cor da casa e mergulha no visor. Cerca de 1 s no ×2, 1,2 s no ×5 e 1,5 s no ×10 (`HOLD`), sempre em tempo real, sem o fator do turbo. O dono reclamou de 0,3 s: rápido, mas dá para ver. Depois que bate no visor, luz, som e moedas continuam imediatos.
- Prêmio, em um só instante: o multiplicador bate no visor e, junto, aparecem o total, uma única batida de todas as luzes com clarão atrás da máquina, o impacto grave e as moedas saindo do visor. Pedido do dono: rápido e sobreposto, sem espera entre um efeito e outro. Tudo parte de `strike` em `royal-ui.mjs`. Medido: moeda 16 a 29 ms depois da luz, última moeda em 0,8 s, giro livre em 0,95 s. O Good Luck mantém as piscadas antigas.
- Moeda: arte 3D em `art-source/king-rico-coin`, voo e som em `royal-coins.mjs`. O som é metal sintetizado em escala pentatônica subindo, no máximo uma batida a cada 42 ms, com acorde e impacto na última. Não voltar com o contador antigo por cima.
- Salvamento: a carteira local guarda só os 40 recibos mais recentes (`KEEP` em `model.mjs`). Guardar todos custava 0,8 KB por giro e travava o jogo ao encher o celular. Qualquer lista nova no salvamento precisa de limite.
- Camada da frente (`.kr-front`): os rolos têm recorte e a moldura passa por cima deles, por isso qualquer luz desenhada lá dentro é cortada nas casas de canto. A trinca desenha a luz e uma cópia da peça depois da moldura, sem recorte, e esconde a peça da casa com `kr-out` até a próxima chegar. Todo efeito novo que ultrapasse a casa vai nessa camada.
- Visor do prêmio: barra única em `royal.css`, em quartos (escudo, prêmio no dobro, joia). Parado é roxo escuro neutro e fica rosa só enquanto há prêmio em jogo (dono, 23/12): é o atributo `data-win`, posto por `display()` e tirado quando a rodada acaba. Os algarismos são imagem do Blender (`royal-digits.webp`, fonte em `art-source/king-rico-visor`). O dono aprovou o fundo rosa e o tamanho; rejeitou borda larga com safiras, visor com cara de código e brilho desfocado em volta. O texto continua no `output` para leitor de tela.
- Tamanho do medalhão: 124 px, grande (o dono achou 108 px pequeno demais). Quem abre espaço para a borda dourada é a máquina: `--kr-room` em `royal.css` cresce moldura, papel e recorte em volta dos rolos, sem mudar peças, casas ou fitas. Se a borda voltar a encostar na moldura, aumentar a folga, nunca encolher o medalhão. Há teste para isso.
- Rolos sem sombra em cima e embaixo (pedido do dono).
- Pico da trinca: medalhão, anel e clarão usam 124 px e nunca passam de 102%. As casas distam 128 na vertical, e os vizinhos de uma linha acendem juntos; acima disso um aro cobre o outro (achado do GPT na V-68). O salto fica na peça, que vai a 112%, e no clarão. Quem quiser mais impacto mexe em luz ou som, não no tamanho.
- Sure Win: trilho e letras fazem parte da arte da base (`spin-base-sure.svg` apagado e `spin-base-sure-on.svg` aceso, de `scripts/spin-base-sure.py`); por cima só anda o botãozinho. A área de toque tem no mínimo 48 px reais em qualquer tela (`.kr-sure:before`). Cresce para baixo e para os lados, nunca por cima do SPIN.
- O espaço vertical entre casas é uns 9% menor que o horizontal (no Fortune Tiger, uns 5%). Avaliado e mantido: abrir as linhas cobre mais a roleta e aperta os celulares baixos. Só mudar com pedido do dono.
- Tamanho das artes: `--kr-big` por símbolo, em `royal.css`, multiplica só a arte. Peça leve cresce mais: diamante, escudo, coroa, tucano e guaxinim 1,08; baú e demais 1,07; moeda, capa, tigre e controle 1,06; joia de troca 1,05. A mesma regra vale na casa parada, na fita e na cascata, e o medalhão lê a escala da peça. Para mudar o tamanho, mexer só nesses números, nunca nas casas, fitas, `--kr-room` ou `reel-symbols.css`. Medido a 390 px: largura média da peça em relação à coluna foi de 70% para 75%. No Fortune Tiger é cerca de 78%, então ainda cabe crescer um pouco se o dono pedir.
- `tests/royal_lines_browser.py` acende as oito linhas em quatro telas e reprova se medalhão, anel, clarão ou peça sair da janela, se algo cortar a luz ou se a peça mudar de tamanho ao girar. Também acende os nove medalhões juntos e reprova se dois se encostarem, e mede o toque do Sure Win. `KING_RICO_LINE_SHOTS=1` salva as fotos em `work/`.
- Padrão único das trincas: moeda, escudo e joia acendem o mesmo medalhão, com confete, linha e som iguais. No estouro, escudo e joia voam para o contador com o mesmo voo (`flyToCounter` em `ui/park/motion.js`). Todas saem da casa e dão lugar às próximas, também o escudo (dono, 23/12): ele é o primeiro passo da cascata (`armor`), caem peças novas e outra trinca paga. A casa dele não ganha marca de ×2.
- Escudo ativo: `shield-defense-blue-cross-v1.webp`. Ao trocar a arte de um símbolo, mudar o caminho em `scripts/reel-symbols.py` e rodar o script para recalcular tamanho e recorte na fita. O script também acrescenta o preload do controle, que não existe nos rolos da prévia: retirar essa linha.

- Grade em pixels físicos (`royal-grid.mjs`): três áreas úteis com a mesma largura inteira, duas divisórias iguais, sobra só na lateral da moldura, máquina no eixo da tela. A conta usa devicePixelRatio e todas as escalas (palco, gabinete, rolos e zoom da câmera). Não posicionar casa, fita, divisória ou moldura por `left`/`margin` fracionário: o Chrome arredonda para o pixel local antes da escala e as colunas saem desiguais. Peça da coluna usa `left` inteiro + `translate:var(--kr-x0|1|2)`; efeito novo da trinca usa a mesma variável (ver `piece` em `royal-trio.mjs`).
- A sombra da moldura fica atrás do papel (`.kr-grid-back`): dentro da janela ela sujava só as colunas de fora e roubava largura delas. O brilho do prêmio também sai só para fora.
- Validar largura pelos pixels de screenshot, com papel puro e com régua frouxa (`tests/royal_grid_browser.py`, 6 telas × DPR 1, 2 e 3). CSS e getBoundingClientRect não mostram o arredondamento. Rejeitado: comparar só a largura nominal (V-71) e distribuir folga por margem (c33f157, ainda sobrava 1 a 4 px).

- Barra de prêmio do Circus: medir o centro dos dois textos e dos ícones com o prêmio. Em royal.css manter a barra em quartos e mover todo o grupo de comandos por --kr-spin-top. A chapa antiga avançava abaixo dos contadores. Rejeitado (23/12): brilho desfocado (`box-shadow`/`drop-shadow` amarelo borrado) nas bordas do mostrador de win na hora do prêmio (`[data-paid]`) — deixa as bordas embaçadas; manter o contorno nítido.
