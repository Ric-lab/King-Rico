# Passagem de trabalho

Diário do mais novo para o mais antigo. O jogo de hoje está em [JOGO-ATUAL.md](JOGO-ATUAL.md); se uma nota daqui disser diferente, vale aquele. Notas de antes de 21/12 saíram para `HISTORICO-NAO-USAR/`, que não é referência.

## Rico Robot · frontal aprovada · 31/12/2026 · Codex

- **Feito.** [Arte e ficha técnica](../art-source/rico-robot/README.md) disponíveis com o gerador da frontal e os dados de medição. Os dois PNGs foram reproduzidos com SHA-256 idêntico. Sem alteração do jogo ou publicação.
- **Próximo passo.** Se o estudo for retomado, comparar com a frontal de 1448 × 1264. Perfil, costas e 3D seguem sem aprovação.

## Contagem de versões desde o primeiro dia · 27/12/2026 · Claude

- **Pedido do dono:** a V-127 passa a ser a V-820, e a contagem segue daí. Eram 693 versões antes de existir número.
- **Como converter:** número antigo + 693. A V-129, última na contagem antiga, é a V-822. As anotações antigas ficam como estão.
- **Onde:** `versionsBefore` em `scripts/build-preview.mjs`. Nada muda no jogo.

## Travamentos e memória: quatro correções · 26/12/2026 · Claude

- **Pedido do dono:** "verifique travamentos, erros etc." e, sobre os quatro defeitos achados, "arrume os erros".
- **Primeira trinca:** a folha das peças era aberta na hora de desenhar a luz e a tela parava. Agora abre na entrada, fora da linha principal (`royal-trio.mjs`). No mesmo computador, com o processador pela metade, a parada caiu de 0,29 s para 0,14 s.
- **Memória:** animação sem fim continua viva fora da página e segura a cena inteira. Trinca, esmeralda, escudo e troca de cenário saem agora por `solta` (`royal-trio.mjs`), que encerra a animação antes. Em 65 trocas de lugar os elementos iam de 3.758 para 4.836; agora ficam em 3.440.
- **Lâmpadas do palco antigo:** estavam escondidas pelo estilo e mesmo assim acendiam a cada giro, cem animações por vez. Desligadas em `royal-ui.mjs`.
- **Nada muda** no visual, no tempo dos efeitos, no sorteio ou nos prêmios.
- **Cena nova com animação sem fim:** tirar da tela com `solta`, nunca com `remove`. `royal-trio.test.mjs` cobra.
- **Próximo passo:** o dono conferir no celular; a oficial tem os mesmos quatro defeitos e recebe quando ele aprovar.

## Aba Escolhas: tela cheia e fundo junto dos próximos giros · 26/12/2026 · Claude

- **Pedido do dono:** "coloca o botão de tela cheia na prévia também, mas coloca essas funções na parte onde eu já escolho os resultados. Vamos chamar de Escolhas essa aba".
- **Só na prévia:** ⚙ → 🎯 Escolhas abre, de cima para baixo, Tela cheia, Fundo e os próximos giros. A engrenagem fecha sozinha ao abrir a aba.
- **Tela cheia:** entra e sai por `KingRicoApp.toggleFullscreen`. No iPhone, que não deixa a página abrir assim, aparece o caminho para instalar.
- **Fundo:** é a mesma escolha do botão ao lado da engrenagem (`fc._fundos`, em `place-button.mjs`). Aquele botão continua, porque é o que a oficial tem.
- **Próximo passo:** o dono testar no celular. A oficial não muda.

## Botão de fundo ao lado da engrenagem, e a versão atual na oficial · 25/12/2026 · Claude

- **Pedido do dono:** levar a versão atual ao jogo e pôr, ao lado da configuração, um botão que só escolhe o fundo, sem mais nada.
- **Botão:** `place-button.mjs`. Abre nove imagens, sem texto; um toque troca e fecha. Vale nas duas versões. A escolha fica no aparelho (`kingRico.fundo.v1`), sem mexer em conta nem em `firestore.rules`.
- **Nível:** quem escolheu fica no lugar escolhido, mesmo subindo de nível. Tocar no lugar do próprio nível volta a seguir a viagem.
- **Seletor 🎯:** perdeu o grupo Fundo, porque o botão faz o mesmo.
- **Miniaturas:** `art-source/scenes/minis.py` fotografa o cenário do jogo. Cenário novo pede miniatura nova, e `places.test.mjs` cobra.
- **Oficial:** recebe daqui tudo da V-118 em diante, com o `firestore.rules` da esmeralda no giro grátis. O começo cheio e as duas aulas continuam só na prévia.
- **Teste:** `special_feedback_browser.py` apagava o salvo com o jogo aberto e falhava 1 vez em 20. Limpar salvo é sempre numa página sem o jogo (`/version.json`).

## King atual no ícone e na capa que aparece antes de o jogo abrir · 24/12/2026 · Claude

- **Pedido do dono:** "a hora que vai abrir e aparecer capa ainda tem o King Rico antigo".
- **Eram dois lugares:** quem abre pelo ícone instalado vê uma capa montada pelo celular com o ícone do aplicativo, que ainda era o King azul; e a oficial, na V-117, ainda tem o carregamento azul, trocado na prévia desde a V-118.
- **Ícone:** `art-source/app/icone.py` recorta o rosto do King do jogo e termina o fundo na cor da capa (`background_color`), para não aparecer um quadrado. O recorte redondo do Android tem arquivo próprio (`icon-recorte-v3-512.png`).
- **Quem já instalou:** o Chrome só troca o ícone quando o endereço do arquivo muda, por isso o nome novo. Ele pode pedir confirmação; se não trocar, apagar o ícone da tela inicial e instalar de novo.

## Esmeralda também no giro que ganha outro grátis · 24/12/2026 · Claude

- **Pedido do dono:** "Quando deu giro grátis pode usar esmeralda, não tem por que não poder".
- **Jogo:** saiu a trava em `offerFor` (`swap.mjs`). A troca fecha o giro que ganhou, com TOTAL e moedas, e o grátis sai em seguida, com a mesma aposta. No próprio giro grátis a troca já valia.
- **Banco:** `royalPark` recusava qualquer troca com giro grátis guardado. Agora a troca só não pode criar, apagar nem mexer nele. **Muda `firestore.rules`**, então quando for à oficial as regras vão junto (a `main` publica as duas coisas). Só acrescenta: tudo o que era aceito continua.
- **Continua sem troca:** vilão que ataca. Uma joia por giro.
- **Conferir no celular:** 🎯 → "Joias cheias" e "Escudos cheios", que agora sempre deixam uma troca possível.
- **Achado, sem mexer:** no jogo comum o giro grátis quase não sai mais, 4 em 48 mil giros. Ele depende do contador cheio, e a joia que se gasta sozinha não deixa encher; quando ela ficava guardada, era 1 a cada 42. Proposta esperando o dono: SUPER, MEGA e MAX também darem um giro grátis (pede `royalPark`, que hoje só aceita contador cheio).

## Escudo igual à esmeralda, e a esmeralda não fica mais parada · 24/12/2026 · Claude

- **Pedido do dono:** o efeito do escudo tem de ser igual ao da esmeralda; e havia giros com joia guardada e troca possível em que nada acontecia.
- **Efeito:** `royal-power.mjs` é novo e tem a cena inteira. `royal-swap.mjs` (verde) e `royal-guard.mjs` (azul) só dizem quais peças e qual ícone. Saíram o escudo voando até o vilão, o anel do impacto e a mira do raio azul.
- **Troca parada:** a causa era a regra antiga de só trocar quando a trinca pagasse a aposta. Em 12 mil giros foram 858 trocas feitas e 271 possíveis ignoradas. Agora são zero. A trinca pequena é completada pela cascata (`floor` em `swap.mjs`), então a jogada nunca paga menos que a aposta.
- **Vale nas duas versões** quando for à oficial: `offer.floor` não muda `firestore.rules`.
- **Próximo passo:** o dono sentir no celular. No 🎯: "Barra o Tony", "Barra o Tucker" e o grupo da joia.

## Tudo uma jogada só, e raio azul da coroa · 24/12/2026 · Claude

- **Pedido do dono:** a trinca pagava o saldo e só depois a esmeralda entrava; ele leu como bug. Agora trinca, cascata, esmeralda e o resto somam num TOTAL, e as moedas voam uma vez, no fim. E a joia da coroa solta um raio azul quando o escudo age.
- **Casas ×N acesas contam na troca**, porque é a mesma jogada. Consequência: a troca paga em média 5,4 apostas, contra 3,8, e o retorno sobe uns 10 pontos. Teto de 20 apostas por troca, antes da roleta.
- **`royal-beam.mjs` é novo:** os dois raios do King saem dali.
- **SPIN não interrompe mais a joia**, porque o giro ainda está aberto. Tocar nos rolos adianta.
- **Vale nas duas versões** quando for à oficial: a tela é a mesma e `offer.marks` não muda `firestore.rules`.

## A joia troca sozinha, começo cheio e duas aulas · 24/12/2026 · Claude

- **Pedido do dono:** trazer do teste da roleta (outro repositório) as três ideias que deram vantagem na simulação, mantendo o visual de hoje.
- **Troca sozinha:** as duas peças brilham 950 ms e a joia age, também no automático. Tocar adianta; o SPIN antes disso guarda a joia. Substitui o "nunca se gasta sozinha". Vale na tela das duas versões, então chega à oficial quando ele mandar publicar lá.
- **Começo cheio e aulas:** `aula.mjs`, só na carteira da prévia. Uma vez por jogador; quem já jogava a prévia também recebe uma vez.
- **Falta para a oficial:** conta nova nasce com zero joias em `firestore.rules`, e `park` só aceita chaves conhecidas. Levar as aulas pede `cloud/rodada.mjs`, `cloud/store.mjs`, regras e `npm run test:rules`.
- **Testes:** quem precisa de contadores em zero ou de giros só do sorteio começa como `veterano` (`tests/helpers/`).

## Torre grande da Muralha sobre o verde, e colunas novas no Egito · 24/12/2026 · Claude

- **Muralha, colina:** um verde só, liso, a pedido do dono. Foram recusados grama de folhinhas, flores, árvores e enfeites pequenos (lanterna, pagode, bambu). Não voltar a texturizar nem enfeitar.
- **Muralha, torre:** a torre grande ficou maior e foi para a direita, ocupando o verde entre a roleta e os botões. A terceira torre, que ficava escondida atrás da engrenagem, saiu. O traçado está em `PATH` e `TOWERS` (`great_wall.py`).
- **Monge:** 40 × 48 no quadro (era 60 × 72), com os pés no mirante. Mesma folha de quadros.
- **Egito, laterais:** colunas de alabastro canelado, anéis de ouro e turquesa, capitel de folhas e buganvília em espiral (`frame` em `egypt.py`). **Sem hieróglifo, ankh, olho ou outro símbolo egípcio**, a pedido do dono. A Esfinge, as pirâmides, a caravana e as palmeiras ficam.
- **Mudou a coluna, muda a capa:** `life-cover-egypt-v2.webp` é recortada do cenário pronto; rodar `life.py ... covers` depois do `compose.py`.

## Carregamento com o King atual, luzes calmas e uma peça à esquerda em cada lugar · 24/12/2026 · Claude

- **Pedido do dono:** trocar o King azul do carregamento; em Circo, Egito, Paris e Moscou, algo discreto e com movimento sutil à esquerda, como em Londres; luzes mais naturais em todos; Muralha com monge menor e lateral nova; a roda de Londres girando.
- **Carregamento:** `art-source/loading/` tem o palco vazio e o script que põe o King do jogo em cima. Mudou o King ou o cajado, é só rodar de novo.
- **À esquerda:** balão (Circo), caravana na duna (Egito), moinho de pás lentas (Paris), campanário com três sinos (Moscou). A London Eye gira em um minuto.
- **Peça atrás de nuvem ou parede:** `life-cover-<lugar>.webp` é o próprio cenário recortado, posto por cima da peça que se mexe. O `compose.py` mede o recorte (`png.away`) e o `life.py` grava.
- **Luzes:** de 4 a 5 vezes mais devagar que na V-117, em intervalo irregular, cada janela leva 1,6 s para acender ou apagar. As lanternas do Fuji só respiram e as lâmpadas do carrossel trocam em onda suave. Paris ganhou janelas nos prédios.
- **Muralha:** o dragão esculpido saiu das torres (recusado de novo). No lugar, um estandarte de seda vermelha com o dragão bordado a ouro (`banner.py`), chapado, como os de Londres. O monge ficou com pouco mais da metade do tamanho e um pouco de névoa.

## O jogo da prévia na conta Google: oficial igual à prévia · 24/12/2026 · Claude

- **Pedido do dono:** publicar na prévia e na oficial. Copiar a `preview` na `main` não bastava: a tela nova era ligada só pela carteira de teste, e a oficial sairia com o fundo antigo, sem a tecla − e com a roleta velha.
- **Rodada única:** `prototypes/circus-preview/round.mjs` faz o giro e a troca para as duas. Mudou a regra, muda nas duas.
- **Conta Google:** `cloud/rodada.mjs` (versão 10) e `cloud/store.mjs`. Garantido, troca de peças, cascata, roleta do King, lugares por nível e diretor valem no saldo do Firestore.
- **Regras do banco:** `royalSpin`, `royalSwap` e `royalPark` em `firestore.rules`. Só acrescentam; tudo o que era aceito continua.
- **Conta que já existia:** saldo, escudos e presente do dia iguais. Roletas guardadas (0 a 4) viram joias de troca. Roleta aberta ainda paga. A barra do Good Luck some da tela e o número fica guardado.
- **Saem do site oficial, como já tinham saído da prévia:** a Factory e o Penalty. O progresso das contas continua no banco.
- **Voltar atrás:** só o site, nunca as regras. Ver [Firebase](FIREBASE.md).
- **Testes:** `integration-royal.mjs` (regras reais: doze cenas, giro grátis em dois aparelhos, 14 rodadas forjadas recusadas, conta antiga), `circus_live_browser.py` (oficial no navegador com conta fictícia) e `store.test.mjs`.

## Moscou, circo e Egito novos, dragões esculpidos e luzes uma a uma · 24/12/2026 · Claude

- **Paris e Londres:** sem mudança. O dono chamou Londres de perfeito.
- **Moscou no lugar de Machu Picchu:** Catedral de São Basílio, torres de tijolo com neve, pinheiros. Movimento: neve mansa e janelas.
- **Circo Real do zero:** carrossel com coroa sobre as nuvens, lonas ao longe, mastros torcidos, veludo nos cantos. Seis cavalos dão a volta (folha de 48 rumos) e as lâmpadas correm em três levas.
- **Egito do zero:** Esfinge na frente da grande pirâmide de blocos, fim de tarde violeta e laranja, colunas de arenito com hieróglifos, archotes acesos.
- **Muralha:** dragões de jade enrolados nas torres e monge novo, maior, com socos, garça e voadora. Feitos com `clay.py` (argila digital); tubos e bolinhas foram recusados.
- **Luzes:** a V-114 deixou tudo aceso, e não era isso. Agora uma janela por vez apaga ou acende: pagode e lanternas do Fuji, Taj Mahal, prédios laterais de Nova York e Moscou. A cena sai apagada do `compose.py`; as luzes são recortes (`place-lights.mjs`, gerado).
- **Taj Mahal:** voltaram as laterais de mármore claro com flores, e o arco recortado. Noite, lua e piso ficaram.
- **Testes:** `places.test.mjs` (cada luz cabe na folha e no quadro) e `scenery_browser.py` (no Fuji muda uma por vez, nunca todas acesas).
- **Oficial:** ver a nota acima.

## Circo por dentro, Machu Picchu e retoques nos aprovados · 24/12/2026 · Claude

- **O dono aprovou** Paris, Nova York, Fuji, Muralha, Taj e Londres. Paris e Nova York não mudaram; nos outros quatro só entrou o que ele pediu, e o resto da imagem saiu igual do mesmo código.
- **Circo Real, agora por dentro:** boca de cena de ouro com a coroa, lona do anil ao pêssego com lâmpadas nas costuras, camarotes com plateia, mastros torcidos. Movimento: trapezista.
- **Egito:** o Nilo entra no lugar da areia lisa, com papiros e lótus, e as colunas viraram calcário pintado de lápis e turquesa. Camelos e pirâmides ficaram.
- **Machu Picchu no lugar da Holanda:** Huayna Picchu, terraços, casas incas, muros com o sol de ouro e pano andino. Movimento: lhama que mastiga e olha para o jogador.
- **Muralha:** um dragão chinês em cada torre, no lugar das lanternas, e um monge treinando kung fu num mirante plano. Os pássaros ficaram.
- **Fuji:** pagode e lanternas acesos. **Taj:** algumas janelas e a porta acesas. **Londres:** London Eye clarinha no céu da esquerda.
- **Como o personagem se mexe:** folha de quadros com roteiro `[quadro, milissegundos]` (`acted`, em `place-life.mjs`).
- **Oficial:** sem mudança.

## Cenários no estilo aprovado, Holanda no lugar do Rio e um movimento por lugar · 24/12/2026 · Claude

- **Por que mudou:** o dono recusou circo, Egito, Taj e Rio da V-112 (paisagem 3D em perspectiva, cheia de coisinhas). A leitura de que faltava "paisagem inteira" estava errada. O que ele aprova parece ilustração: um monumento de frente, céu com clima, nuvens no pé, laterais de uma cor só. A receita está em [art-source/scenes](../art-source/scenes/README.md).
- **Refeitos:** Taj Mahal na noite de lua cheia, Egito com o sol entre duas pirâmides, Circo Real com a lona sob céu roxo e cortinas de veludo. **Holanda** (moinho e campo de tulipas) entra no lugar do Rio.
- **Movimento:** um por lugar, em `prototypes/circus-preview/place-life.mjs`. Circo: roda-gigante. Egito: caravana de camelos. Paris: farol na ponta da torre. Nova York: fogos que sobem e estouram, um de cada vez. Fuji: fumaça. Muralha: bando de pássaros. Taj: lanternas. Londres: ponteiros do Big Ben. Holanda: pás do moinho.
- **Como funciona:** camada de 863 × 1823 dentro do fundo, esticada junto com a arte. Só `transform` e `opacity`; canvas apenas nos fogos, que só pinta quando há fogo no ar. Com "menos movimento" ligado no celular, a cena fica parada.
- **Testes:** `places.test.mjs` (todo lugar tem movimento, peças leves, fogo longe da estátua) e `scenery_browser.py` (só o movimento do lugar na tela, parado com menos movimento).
- **Oficial:** sem mudança.

## Circo e Egito do zero, Rio no lugar de Roma, número do SPIN e bis · 24/12/2026 · Claude

- **Cenários:** o dono aprovou só a Muralha. O que ela tinha e os outros não: uma paisagem inteira. Agora circo, Egito, Taj Mahal e Rio são assim, cada um numa cena só do Blender (`Land` em `art-source/scenes/kit.py`).
  - **Circo Real:** parque ao ar livre, lona gigante com coroa, roda-gigante, balões; laterais de letreiro com estrelas e lâmpadas; piso cor de mel com estrela.
  - **Egito:** pirâmides com ponta de ouro, esfinge, oásis com obelisco; colunas com ankh e escaravelho; piso turquesa.
  - **Taj Mahal:** jardim, espelho d'água, ciprestes, portal vermelho e rio. Laterais e piso ficaram.
  - **Rio:** Cristo no Corcovado, Pão de Açúcar com bondinho, praia; laterais de azulejo da Escadaria Selarón; calçadão de Copacabana no piso.
- **Número do SPIN:** mesma receita dos símbolos − e + (creme cheio, corte escuro em cima, fio de luz embaixo) e maior, com tamanho pelo número de algarismos, também no preço do SURE WIN. `ui/park/spin-v7.css`.
- **Bis:** 70% dos SUPER, MEGA e MAX são seguidos de mais uma trinca. Regra, teto e medidas em [rolos-slot](skills/rolos-slot.md).
- **Troca com a joia:** o dono perguntou se deve ser automática. Nada mudou; a recomendação é manter na mão do jogador.
- **Testes:** `cascade.test.mjs` (frequência e teto do bis), `director.test.mjs` (faixa até a explosão), `scenery_browser.py` (Rio).
- **Oficial:** sem mudança.

## Circo novo, Muralha refeita, Taj inteiro e Roma no lugar de Pisa · 24/12/2026 · Claude

- **Circo Real:** por dentro da lona, em gomos vermelhos e creme com cordões de luz, coroa pendurada na cumeeira, mastros listrados, cortina roxa e picadeiro em raios. Era a tenda azul (`royal-ring`).
- **Muralha:** piso igual. Laterais em torre de tijolo com lanternas; ao fundo, serras em camadas e a muralha grande com duas torres.
- **Taj Mahal:** o palácio inteiro, com terraço e ciprestes, acima da roleta. Piso de mármore creme com estrelas turquesa; o rosa foi recusado.
- **Roma:** Coliseu, colinas, aqueduto e pinheiros no lugar de Pisa. Piso, colunas e limoeiros são os mesmos.
- **Regra que ficou:** o monumento cabe inteiro acima da roleta. Medidas em [art-source/scenes](../art-source/scenes/README.md).
- **Oficial:** sem mudança.

## Volta ao mundo e teclas paralelas ao SPIN · 24/12/2026 · Claude

- **Cenários:** sete lugares novos (Paris, Nova York, Monte Fuji, Muralha, Taj Mahal, Londres e Pisa, depois trocada por Roma) somados ao circo e ao Egito. Cada nível abre o próximo e, depois do último, recomeça. Lista e troca suave em `prototypes/circus-preview/places.mjs`; o próximo lugar é baixado antes, e sem internet a tela fica no atual. No 🎯, grupo Fundo, todos podem ser escolhidos.
- **Arte:** feita no Blender e por código em `art-source/scenes/` (receita, medidas da área visível e como acrescentar um lugar no README de lá). Nenhum crédito gasto.
- **− e +:** o lado de dentro corre paralelo ao lado do SPIN, com folga igual de cima a baixo. O dono recusou a versão "aberta". Arte `bet-key-*-v7.svg`, inclinação em `LEAN` (`scripts/bet-keys.py`). O recorte de toque em `royal.css` segue a mesma linha, para o toque no canto do SPIN não cair na tecla.
- **Testes:** `places.test.mjs` novo; `scenery_browser.py` percorre os nove lugares.
- **Oficial:** sem mudança.

## SPIN mais vivo, sinais deitados, ponteiro dourado e escudo que fecha trinca · 23/12/2026 · Claude

- **SPIN:** violeta elétrico na mesma receita do azul das teclas, tampa e lateral (`spin-cap-violet-v1.svg`, `spin-side-violet-v1.svg`, uma arte por peça em vez de duas empilhadas). A luz de quando o botão está em uso virou lilás: a creme desbotava o roxo.
- **− e +:** o sinal é desenhado em perspectiva na tampa, com a inclinação do número do SPIN (33 graus), entalhe em cima, fio claro embaixo e luz dourada em volta. `lying()` em `scripts/bet-keys.py`, arte `bet-key-*-v6.svg`.
- **Ponteiro:** mesmo comprimento, mais largo e todo dourado (`assets/circus/wheel-gold-v1.svg`).
- **Escudo contra Tony e Tucker:** a peça que entra no lugar do vilão do meio fecha uma trinca, e a rodada segue com roleta e cascata, pagando pelo menos a aposta. Regra em `cloud/villains.cjs` (`closes`, só na prévia) e `defended()` em `director.mjs`; cena em `ui/park/defense.js`, que agora devolve o comando a `royal-ui.mjs` por `fc._parkDefend`. Detalhes em [rolos-slot](skills/rolos-slot.md).
- **Oficial:** sem mudança de regra nem de Firestore. `villainRound` ganhou um parâmetro desligado por padrão.
- Testes novos ou mudados: `slot.test.cjs`, `preview-balance.test.mjs`, `director.test.mjs`, `powerups_browser.py`, `circus_layout_browser.py`, `preview_motion_browser.py`.

## Cajado mais baixo, ponteiro de safira, teclas como o SPIN e letreiro na raspadinha · 23/12/2026 · Claude

- **Cajado:** o centro da esmeralda fica na altura da base dos olhos e a ponteira segue no chão. Só o cabo encurtou; a esmeralda guarda a forma. Medidas `HEIGHT`, `SHAFT` e `SQUASH` em `scripts/characters/king-rico-cajado.py`. O ponto de onde a joia voa na troca é `HEAD`, em `royal-swap.mjs`: muda junto.
- **Ponteiro:** a safira da coroa, pequena, engastada na própria borda dourada (`assets/circus/wheel-gem-v1.svg`). O triângulo creme foi recusado.
- **Teclas − e +:** mesmo acabamento do SPIN: ouro com rampa e fio de luz, tampa de safira em cúpula com reflexo, símbolo creme aceso. Desenho único em `scripts/bet-keys.py` (`bet-key-*-v5.svg`); lugar, alvo e curso de 12 px iguais aos de antes. O estilo delas ficou num bloco só em `spin-v7.css`.
- **Raspadinha:** saiu o King; entrou o nome KING RICO como arte (`assets/brand/king-rico-nome-v1.webp`), feito com `letreiro.py nome` e a fonte Lilita One, de uso livre.

## King com o cajado novo, baú vermelho, SURE WIN no botão e troca depois do prêmio · 23/12/2026 · Claude

- **King:** as 12 poses foram refeitas com o `cajado-serpentina-v2.png` já na mão, em `assets/king-rico/violet-v4/` (640 px). Gerador: `scripts/characters/king-rico-cajado.py`. O boneco por peças (`king-rig.js`) saiu: o dono mandou esquecer.
- **Baú:** `treasure-chest-red-v4.webp`, do mestre vermelho metálico, em toda a slot.
- **Ponteiro:** marcadorzinho 2D de 18 × 14 (`wheel-marker-v1.svg`). O de ouro com rubi foi recusado.
- **SURE WIN:** trilho e letras entalhados na arte da base, uma apagada e uma acesa (`scripts/spin-base-sure.py`). Por cima só anda o botãozinho.
- **Visor:** roxo escuro neutro parado; rosa só com prêmio em jogo (`data-win`).
- **Guardados no histórico:** avião e foguete do Big Win, a janela "GRANDE PRÊMIO" e os vilões passeando no fundo. Todo prêmio segue o mesmo caminho, do visor para o saldo; os momentos especiais são SUPER, MEGA e MAX.
- **Troca com a esmeralda:** vale também depois de trincas, cascatas, escudo ou joia, sobre a grade em que a rodada terminou. No máximo uma joia por giro. A oferta espera as moedas entrarem no saldo (`waiting` em `royal-ui.mjs`). Com vilão ou giro grátis ganho não aparece.
- **Números:** a troca continua em 1 a cada 14 giros (o limite é a joia) e passou a valer em média 4 apostas, contra 3,4. Total 133% em 250 giros e 117% em 2.500, contra 129% e 113%.
- **Oficial:** nada mudou nas regras nem no Firestore. `scripts/build.mjs` só perdeu a folha de estilo do avião; quem estiver levando a prévia para a oficial precisa pegar essa linha.
- Testes novos ou mudados: `swap.test.mjs`, `swap_browser.py`, `circus_payout_browser.py` (prêmio de 22 apostas sem janela), `circus_layout_browser.py` (tamanho do marcador, visor neutro e rosa, botão dentro do trilho), `scenery_browser.py`.

## Escudo na cascata, joia cheia dá giro grátis e roleta inteiriça · 23/12/2026 · Claude

- **Escudo:** a trinca dele sai dos rolos como as outras, voa para o contador, caem três peças novas e a rodada segue; se outra trinca fechar, paga. Vale no giro e na troca. É o passo `armor` em `cascade.mjs`, mostrado por `show()` em `royal-ui.mjs`; a comemoração separada saiu.
- **Joia com 5 guardadas:** a trinca dá um giro grátis com a mesma aposta, igual ao escudo cheio, e a cascata continua. O diretor voltou a trazer joia com o contador cheio, no ritmo do escudo. Regra em `cloud/park.cjs` só com `stock`: a oficial não mudou.
- **Giro grátis:** a peça pousa no contador cheio e salta dele para o SPIN, com a arte certa (escudo ou joia).
- **Roleta inteiriça:** o dono testou o miolo vazado e pediu de volta o disco cheio. As fatias vão até o centro e escurecem atrás do King.
- **Ponteiro novo:** ouro com rubi, do Blender, na mesma luz da moeda. O triângulo antigo está em `HISTORICO-NAO-USAR/ui/park/`.
- **Número sorteado:** pisca enquanto a rodada conta; quando a última moeda entra no saldo, fica dourado e parado.
- **King:** não faz mais cara triste quando o giro só rendeu escudo ou joia.
- **Retorno (aposta 10):** 129% em 250 giros e 112% em 2.500, dentro da margem da medição anterior, sem mexer no diretor. Quem nunca usa a joia fica com 119% e 103%.
- **Seletor 🎯:** "Joias cheias" e "Escudo e trinca".

## Troca só entre vizinhas, escudo pela troca e roleta vazada · 23/12/2026 · Claude

- **Toque:** o botão da troca cobria a camada inteira dos rolos, que vai do saldo ao SPIN, e por isso tocar no cetro também trocava. Agora são só as nove casas. O cetro e o contador não brilham mais nem gastam joia.
- **Travamento corrigido (existia na V-101):** a troca guardava a referência do King na abertura; em celular lento ele monta depois, a referência ficava vazia e o jogo travava no meio da troca, com a joia já gasta. Agora o King é procurado na hora e, se o efeito falhar por qualquer motivo, a troca pousa e paga.
- **Regra de swipe:** só peças vizinhas, na horizontal ou na vertical. 7 em cada 10 giros perdidos têm troca. Fechar três escudos com a troca rende um escudo.
- **Roleta:** 12 vãos largos no lugar de 16, cores elétricas com espiral, número no meio do aro e miolo vazado, conforme o desenho do dono. O vazado é um teste dele: esperar a opinião.
- **Retorno (aposta 10):** 128% em 250 giros e 112% em 2.500, sem mexer no diretor.
- **Seletor 🎯:** "Rende escudo" no grupo da joia.

## Troca de peças com a esmeralda e roleta mais alta · 23/12/2026 · Claude

- **Troca:** o Quebra-cofre saiu. Três joias em linha guardam uma, até cinco. Se o giro para sem prêmio, duas peças acendem em verde; um toque nos rolos gasta uma joia, o King passa o cetro, as peças trocam de lugar e a trinca paga. Uma por giro, nunca sozinha. Regra em `swap.mjs`, tela em `royal-swap.mjs`, tempos e números em [rolos-slot](skills/rolos-slot.md).
- **Roleta:** subiu e se afastou da coroa; os números foram de 31 para 44 px. São 16 vãos (×1 8, ×2 4, ×5 3, ×10 1) para as divisórias continuarem nas bolinhas da coroa.
- **Retorno (aposta 10):** 128% em 250 giros e 111% em 2.500, praticamente igual à V-100. O valor das trocas saiu dos prêmios pequenos comuns.
- **Guardado:** código, bola e teste do Quebra-cofre em `HISTORICO-NAO-USAR/`. Quem tinha um aberto recebe o prêmio uma vez.
- **Oficial:** não mudou; lá a quinta joia ainda abre a roleta grande.
- **Teste do avião:** `bigwin_flight_browser.py` esperava ver uma pose que ficava 44 ms na tela e falhava com a máquina ocupada. Agora acompanha o salto inteiro, até dentro da cabine.
- **Próximo passo:** o dono sentir a troca no celular: se fica claro onde tocar e se o tempo está bom.

## SUPER ×2, MEGA ×5, MAX ×10 e roleta mais larga · 23/12/2026 · Claude

- **Regra do Ricardo:** só conta quando as trincas se **cruzam**. 5 ou 6 peças: SUPER, paga ×2. 7 ou 8: MEGA, paga ×5. As 9 iguais: MAX, paga ×10. Duas linhas ou colunas iguais lado a lado são só duas trincas. A grade inteira estoura, caem nove peças novas e as casas passam a valer ×2, ×5 ou ×10. Conferido nas 512 figuras possíveis (`tests/cascade.test.mjs`). Os nomes "quina" e "sétima" saíram do jogo e do código; nunca foram ao ar.
- **Tela:** o nome e o ×N em letras 3D (`royal-sign.mjs`); o ×N cai no visor e o número cresce na frente do jogador. MEGA tem redemoinho, estouro duplo, raios de circo, fogos e chuva de moedas. MAX tem estouro triplo e mais fogos e moedas. Tempos em [rolos-slot](skills/rolos-slot.md).
- **MAX:** o ×10 já existia na conta, mas saía 1 vez em 15.000 e sem aviso. Agora uma em cada quatro festas é MAX, de capas ou de moedas. O avião vem depois dele; os títulos do voo viraram "PRÊMIO ENORME" e "PRÊMIO GIGANTE", para não repetir SUPER e MEGA.
- **Roleta:** mais larga, com o topo na mesma altura e 18 vãos (×1 9, ×2 5, ×5 3, ×10 1). O número sorteado fica dourado, com raios atrás, até o próximo giro.
- **Lugar das coisas:** a slot subiu e se afastou do SPIN; o King e a roleta subiram mais, para a mão com o cetro aparecer. Os dois encolhem juntos quando falta altura e nunca entram na faixa do saldo e do menu (`royal-head.mjs`).
- **Números (aposta 10, contra a V-98):** SUPER a cada 19 giros, 6 apostas em média. MEGA a cada 160 a 230, 14 apostas. MAX a cada 1.300 giros no começo e 10.000 em partidas longas, de 45 a 80 apostas. O total devolvido subiu: de 117% para 127% em 250 giros, de 102% para 110% em 2.500. Para baixar, espaçar `EVERY.mega` no `director.mjs`.
- **Seletor 🎯:** grupos SUPER, MEGA e MAX.
- **Próximo passo:** o dono sentir os três no celular (tempo, som, vibração). Depois, a troca de peças com a esmeralda.

## Roleta alinhada, King certo, seletor novo e Good Luck desligado · 23/12/2026 · Claude

- **Roleta:** as duas divisórias do vão do topo batem nas duas bolinhas de fora da coroa, conferido em nove tamanhos de tela. Triângulo dourado pequeno preso na borda, apontando para o vão escolhido. Em tela curta a roleta ficou um pouco menor para não entrar no saldo.
- **King:** raspadinha e avião mostram o mesmo boneco do alto da slot, com o cajado comprido. No avião ele salta, entra pela cabine e voa acenando de frente. O piloto de perfil foi para o histórico.
- **Seletor 🎯:** tela nova em `prototypes/circus-preview/test-picker.mjs`, por grupos, com a joia no lugar da bola vermelha. "Sorteio normal" no topo desliga qualquer escolha. Dourado é sempre o que está ligado.
- **Good Luck:** desligado por enquanto (`LUCK_ON` em `cascade.mjs`). Nada mais enche nem dispara; o código e o teste continuam prontos para religar. A versão oficial não mudou.

## Axo Treasure guardado no histórico · 23/12/2026 · Claude

- **Feito:** a pedido do Ricardo, `antigravity-edition/` foi inteira para `HISTORICO-NAO-USAR/antigravity-edition/` e saiu da montagem da prévia. O endereço `/Axo-Treasure` deixa de existir. O jogo King Rico não mudou.
- **Próximo passo:** a troca de peças pela esmeralda, quando o dono fechar a regra.

## Limpeza, parte 2 · só o jogo de hoje no motor · 23/12/2026 · Claude

O Ricardo pediu para terminar o que faltava da limpeza. O código antigo que ainda rodava dentro do motor saiu.

- **Motor:** `cloud/engine.cjs` agora é só a slot. Saíram Neck, Race, Claw, Bridge, Fingo, Pênalti, 21, 33, roda-gigante, fundição, minijogos da trinca de controle, Happeach e as versões 5 a 8 da slot. Vilões em `cloud/villains.cjs`, valores em `cloud/circus-profile.cjs`.
- **RTP fora da prévia:** o pacote da prévia não carrega mais meta de retorno, giro sem cascata nem a roleta de tela cheia, e o arquivo do jogo caiu de 1,48 MB para 0,71 MB. `?diretor=0`, `?cascata=0` e `?slot=` não existem mais.
- **Versão oficial:** a meta de retorno e a roleta grande ficaram isoladas em `cloud/rtp-oficial.cjs` e `ui/park/oficial/`, porque contas Google reais dependem delas e o diretor só pode mexer com moedas de teste. `firestore.rules` não mudou.
- **Seletor 🎯:** antes forçava rodadas com a tabela de prêmios antiga. Agora monta a cena com as regras de hoje, e por isso o Big win do seletor paga outro valor.
- **Presente do dia:** o King da raspadinha é o violeta v3. A tabela de pagamentos mostra a esmeralda no lugar da roleta antiga.
- **Guardado:** o motor, as telas e os testes de como eram estão inteiros em `HISTORICO-NAO-USAR/motor-ate-23-12/`; ingresso, controle, trevo, cesta e palco foram para `HISTORICO-NAO-USAR/assets/`.
- **Testes:** vários testes de tela abriam `/circus`, que ainda mostrava a versão velha. Agora todos conferem a tela de hoje. `tests/helpers/circus.py` monta um giro com `force(page, grid=..., villain=..., shots=...)`. Novos: `coffer`, `powerups` e `scenery`.
- **Prova:** 10.567 jogadas da prévia e 3.114 giros da carteira oficial, com os mesmos sorteios, deram resultado idêntico antes e depois; medidas da tela iguais em seis tamanhos.

**Para Codex e Gemini:** quem tiver trabalho local em cima do motor antigo deve atualizar a `preview` antes de continuar.

**Próximo passo:** a troca de peças pela esmeralda, quando o dono fechar a regra.

## Web preview · roleta sem ponteiro · Antigravity/Gemini · 23/12/2026

- **Feito:** retirado o ponteiro da roleta do multiplicador (`.kr-wheel .park-wheel-pointer{display:none}` em `prototypes/circus-preview/royal.css`), a pedido do dono. Guia `docs/skills/rolos-slot.md` atualizado.
- **Próximo passo:** confirmar caminho rápido do workflow "Prévia no GitHub Pages" e o dono conferir no celular em https://ric-lab.github.io/King-Rico/Preview.

## Limpeza · antigo separado do jogo atual · 23/12/2026 · Claude

O Ricardo pediu que tudo o que não é da versão atual fosse guardado numa pasta com aviso de que é só histórico e de que nenhuma IA se baseia naquilo. Feito:

- `HISTORICO-NAO-USAR/` recebeu, com o mesmo caminho: Park, Home, Factory, os outros jogos, RTP e auditorias, King antigo, artes trocadas, guias velhos, testes das telas antigas e o que estava em `archive/`. Nada foi apagado.
- `docs/JOGO-ATUAL.md` é agora o único texto que descreve o jogo. Guias e skills foram enxugados para falar só dele.
- `/penalty` e o editor de poses do King antigo (`/king-rico-2d/`) saíram do site. Os endereços dos jogos antigos levam à slot.
- A abertura deixou de baixar 25 imagens do Park. Regras, prêmios, tempos e aparência da slot não mudaram.
- `tests/historico.test.mjs` reprova se o jogo ler algo do histórico.
- `royal_grid_browser.py` falhou no CI antes (ca6b1a0) e depois da limpeza com um medalhão ausente ou cortado na foto. Não se repetiu em 228 medidas locais; a hipótese é foto tirada antes de o Chrome terminar de pintar. Agora a medida só vale quando duas leituras seguidas são iguais, com o mesmo limite de 0,5 px. Se aparecer `ROYAL_GRID repainted` no log, a hipótese está confirmada.
- O painel perdeu 22 cartões de versões antigas; a cópia completa está no histórico.

**Para Codex e Gemini:** ao trocar uma peça, levar a antiga para lá no mesmo commit, no mesmo caminho. Não usar mais `archive/`.

`antigravity-edition/` (Axo Treasure) é outro jogo; foi para o histórico depois, na nota acima.

## Web preview · cajado sinuoso HD · Codex

Arte integral no rig frontal, com faixa dourada e haste curva até o chão. O desenho por segmentos foi removido. [Guia de encaixe](KING-RIG.md). Sem alterações na slot, no personagem ou nos outros acessórios. Sem deploy.

## Web preview · cajado longo do King · Codex

Somente o acessório em ui/park/king-rig.js. Aro de ~98 para ~52 no quadro 400, centro preservado. Haste até a sola por pose. Joia dos rolos, contador, arte-fonte e boneco sem cetro intactos. Conferido no Chromium e em tests/king_rig_browser.py e tests/king-reactions.test.cjs. Sem deploy.

## Web preview · mostrador de win sem borda embaçada no prêmio · Antigravity/Gemini · 23/12/2026

- **Feito:** removido o efeito `.kr-factor:after` (`box-shadow: inset 0 0 12px #ffe365, 0 0 9px #ffcf3c` em `[data-paid]`) em `prototypes/circus-preview/royal.css`, que deixava as bordas da janela de win embaçadas na hora do prêmio. Borda dourada permanece 100% nítida antes, durante e após o win. Rejeição registrada em `docs/skills/rolos-slot.md`.
- **Anterior (V-85, `e34617b`):** publicado com sucesso (4/4 lotes de navegadores + deploy Pages verdes) com zoom da máquina no aro rosa da trinca, contadores dourados `a673209` e manifesto/atalho instalado da prévia.
- **Próximo passo:** confirmar caminho rápido do workflow "Prévia no GitHub Pages" (V-86) e o dono conferir no celular em https://ric-lab.github.io/King-Rico/Preview.

## Web preview · zoom da máquina no aro rosa da trinca + manifesto Pages · Antigravity/Gemini · 23/12/2026

- **Feito:**
  - `prototypes/circus-preview/royal-ui.mjs`, `royal.css` e `royal-grid.mjs`: durante o aro rosa atrás da trinca (`.kr-trio-zoom`, tanto nas trincas/cascatas de `show()` quanto na trinca de escudos de `shields()`), a máquina agora cresce na tela (`scale: 1.035`, `translate: 0 -6px`) igual ao giro e ao multiplicador, respeitando `prefers-reduced-motion` e recalculando o alinhamento da grade.
  - `scripts/preview-base.mjs`: realoca `/Preview/` e `scope` apenas no `manifest.webmanifest` (sem reescrever `endsWith('/Preview/')` em `portrait.html`).
- **Próximo passo:** confirmar workflow "Prévia no GitHub Pages" verde (V-85) e arquivos publicados; dono testa o zoom no aro rosa e o app instalado no celular em https://ric-lab.github.io/King-Rico/Preview.

## Web preview · app instalado sempre atualizado + opção de baixar ativa · Antigravity/Gemini · 23/12/2026

- **Feito (junto com `a673209` / `3e60234` / `707ebd6` do Codex nesta publicação):**
  - `prototypes/circus-preview/portrait.html`: quando aberto pelo atalho instalado (`?source=app`), também aplica `cascata=1` (se não for `?cascata=0`) e `fresh=Date.now()`, evitando que o app já baixado no celular abra a versão antiga em cache.
  - `scripts/build-preview.mjs`: o `manifest.webmanifest` gerado na prévia agora aponta `start_url` para `/Preview/?source=app` (com prefixo `/King-Rico` no Pages), sem alterar o manifesto oficial (`manifest.webmanifest`).
  - `ui/app-shell.js`: mantém `canInstall: true`, `install()` e o registro do `sw.js` (network-only, sem cache) também na prévia, conforme pedido do dono para sempre ter a opção de baixar/reinstalar.
  - Testes atualizados: `tests/fullscreen.test.cjs` (5/5 PASS) e `tests/mobile_fullscreen_browser.py`.
- **Próximo passo:** acompanhar o workflow "Prévia no GitHub Pages" até concluir com sucesso e o dono testar no celular (inclusive pelo app baixado) em https://ric-lab.github.io/King-Rico/Preview.

## Web preview · contadores dourados · Codex

Nos dois lados, ícone antes de X/Y e texto escuro sobre ouro. Centro rosa preservado. Spin, +, − e Sure Win sobem juntos 2 px de tela. A máquina inteira sobe mais em telas pequenas para manter cerca de 10 px livres. Em 390×844, a barra termina em y=644 e a face do Spin começa perto de y=654. Testado em seis telas. Sem deploy.

## Web preview · barra de prêmio e contadores · Codex

royal.css usa uma moldura única (25% escudo, 50% prêmio rosa, 25% joia). A altura da barra posiciona Spin, +/− e Sure Win juntos. A 390×844, topo do Spin de 670 para 657 px e centros dos contadores a ±126 px do prêmio. Nas seis telas de 320×568 a 768×1024, centros dos textos a menos de 0,02 px do eixo vertical do valor, alvos de cerca de 48 px ou maiores. Conferidos também valores simulados +90 e +1.234.567,89. Sem alterações nas regras, sem deploy.

## King Rico • rig de autoria sem cetro • Codex

[Kit e instruções](../art-source/king-rico/rig-v1/README.md). Frente.png é a arte aprovada. King-Rico.blend tem boneco 2D funcional com 12 peças, 24 ossos e aceno. A coleção 03 tem guia de 34 ossos para futura malha 3D. A arte por peças aproxima a frente. Faltam expressões e malha volumétrica. Arquivos apenas de autoria, sem alteração do jogo ou deploy.

## Web preview · três fitas idênticas em pixels físicos e joia de troca nos rolos · 23/12/2026 · Claude

O Ricardo pediu diferença ZERO entre as três áreas úteis. Causas achadas: posições fracionárias que o Chrome arredonda antes da escala, sombra da moldura só nas colunas de fora e palco meio pixel fora do eixo nas telas pares. Moldura e divisórias agora são desenhadas em `royal-grid.mjs`, num espaço em que 1 unidade é 1 pixel da tela; a sobra fica na lateral da moldura, por igual. Casas, fitas, medalhões, anel, clarão e feixe usam o centro dessa grade. A conta é refeita para o zoom da câmera; durante a passagem do zoom (0,3 a 0,8 s) as bordas andam em fração de pixel, como todo movimento.

Largura útil medida nos pixels da foto (px físicos, esquerda = centro = direita; entre parênteses, cada divisória):

| Tela | DPR 1 | DPR 2 | DPR 3 |
|---|---|---|---|
| 320×568 | 78 (3) | 156 (6) | 234 (9) |
| 390×761 | 106 (4) | 210 (8) | 314 (12) |
| 390×844 | 108 (4) | 214 (8) | 322 (12) |
| 412×915 | 114 (4) | 228 (9) | 340 (13) |
| 591×1280 | 163 (6) | 326 (13) | 489 (19) |
| 768×1024 | 130 (5) | 260 (10) | 390 (15) |

Medalhão, anel, clarão e peça: desvio do centro de no máximo 0,1 px físico em toda a animação, pico e estouro incluídos. Captura: `docs/capturas/grade-diagonal-capas-390x844.webp`. Teste: `tests/royal_grid_browser.py` (reprova a c33f157 com 74, 76 e 74).

A joia `gem-swap-emerald-v1.webp` (Gemini) entrou no lugar da bola nos rolos, trinca, voo, contador e tabela. A bola ficou só no canhão e na janela do Quebra-cofre. **A troca de peças ainda não existe**: juntar 5 abre o Quebra-cofre de antes. É a próxima etapa, com regra e prêmio a combinar com o Ricardo. Esta publicação leva também o King com o cetro novo (Codex, cc383d7).

## Web preview · joia redonda esmeralda de troca para a slot (checkpoint [skip ci]) · Antigravity/Gemini · 23/12/2026

- **ATENÇÃO Claude / GPT — asset definitivo para os ROLOS / CONTADOR da slot (somente o círculo da joia, sem o cabo do cetro; o cetro completo `scepter-swap-emerald-v1.webp` fica na mão do King Rico):**
  - **Mestre PNG (`2048×2048` RGBA, 3,4 MB):** `assets/symbols/gem-swap-emerald-v1.png` · SHA-256: `f0835d7a3f6fd92996755b6edcc2fbb40d207ecbf991a9adf9e416428a3193ad`
  - **Runtime WebP (`512×512` RGBA, 67 KB):** `assets/symbols/gem-swap-emerald-v1.webp` · SHA-256: `622fea3d03c7cfef8f98fc0371ac0792614add89dd7b7e21d6836e7de17ade94`
- **Características congeladas:** círculo 100% redondo (desvio médio 0,48 px = 0,10%), aro dourado 100% liso (sem bolinhas/relevos entre as pedras, idêntico ao cetro), círculo cromático fechado em 360° com o **vermelho no topo (12h)**, mesma esmeralda HD e setas brancas horizontais (`⇄`) do cetro.
- **Próximo passo (Claude):** dar `git pull origin preview`, conferir os SHA-256 acima e aplicar `assets/symbols/gem-swap-emerald-v1.webp` nos rolos/slot (no lugar da bola). Checkpoint `[skip ci]`, sem alterar código nem disparar deploy ainda.

## Web preview · cetro na mão do King e encaixe 2D · Codex

Base a3fee09, SHA dos dois assets conferido. O King violet-v3 do Circus equipa o WebP aprovado. Bola, swipe, piloto, outras posturas, regras e Unity seguem intactos. Ver [guia de rigging](KING-RIG.md) para o Claude trocar arte e controlar corpo, braço, punho e cetro. O adaptador usa desenhos planos e recompõe as superfícies antes ocultas. Ainda faltam camadas desenhadas separadamente para movimentos amplos. Testes em tests/king_rig_browser.py, tests/king_reactions_browser.py e tests/king-reactions.test.cjs. Checkpoint de fontes, sem deploy.

## Web preview · cetro mágico esmeralda DEFINITIVO (100% redondo, HD) · Antigravity/Gemini · 23/12/2026

- **ATENÇÃO GPT / Claude — usar SOMENTE esta versão aprovada pelo dono (commit `b5a5b0f` na `preview`, não usar `sym-scepter.png` nem revisões anteriores a `b5a5b0f`):**
  - **Mestre PNG (`2048×2048` RGBA, 2,0 MB):** `assets/symbols/scepter-swap-emerald-v1.png` · SHA-256: `5455311db6cf9fe6bf9b23b97f63bcf9cf646a153c9c51fe016f0195bbcd27ff`
  - **Runtime WebP (`512×512` RGBA, 46 KB):** `assets/symbols/scepter-swap-emerald-v1.webp` · SHA-256: `39d2fa6d2be971c53e55ea5a3aca5790459b59659ce71388f4e435ec17486e57`
- **Características congeladas:** aro dourado 100% redondo (491×491 px, desvio médio 0,17%), esmeralda lapidada HD com setas brancas de troca (`⇄`), círculo cromático RYB alinhado ao eixo do cabo (vermelho no auge a 1h30; à direita da coroa: 1ª verde escuro → 2ª verde médio → 3ª verde-limão claro → 4ª amarelo), coroa sem bolinhas + pedra iridescente, cabo verde sinuoso encurtado com fita dourada em espiral e base dourada lisa arredondada.
- **Próximo passo (GPT / Claude):** dar `git pull origin preview` e conferir os SHA-256 acima antes de integrar `assets/symbols/scepter-swap-emerald-v1.webp` no lugar da bola (poder de swipe entre 2 posições). Checkpoints `[skip ci]`, sem alterar o jogo nem disparar deploy ainda.

## Web preview · distribuição das fitas · Codex

Em royal.css a folga horizontal da moldura passa a servir também à coluna central. O deslocamento acompanha a escala, mantém o eixo central e move cada divisória metade do percurso do rolo externo. Em telas até 360 px de largura ou 680 px de altura, disco, anel e clarão usam 120 em vez de 124 unidades. Sem mudança nas artes, regras ou altura. Conferir diagonal de capas em 591×1280, 390×844, 390×761, 320×568 e 768×1024. A 591 px, papel útil em torno de 163 px por coluna, contra 166/157/166 na V-71.

## Web preview · medalhões sem sobreposição e toque maior no Sure Win · 23/12/2026 · Claude

O GPT mediu a V-68 e achou dois problemas, confirmados aqui. No pico da animação, medalhões vizinhos se cobriam (até 12 px a 390 de largura, contando anel e clarão): agora nada passa de 102% e sobra folga em cinco telas, com o mesmo medalhão de 124 px parado. O Sure Win tinha 28 px de toque no celular de 320: agora tem no mínimo 48 em todas, sem mudar o desenho. O espaço vertical das casas foi avaliado e mantido. Regras em docs/skills/rolos-slot.md. Falta o Ricardo conferir no celular. Em aberto: os contadores 0/5 têm só 29 px de altura de toque no celular de 320.

## Web preview · peças maiores na mesma máquina · 23/12/2026 · Claude

Proposta do GPT, pedida pelo Ricardo: com a janela maior da V-67 sobrou branco em volta das peças. Só as artes cresceram, de 5% a 8% conforme o peso visual (`--kr-big` em `royal.css`). Máquina, moldura, casas, medalhão de 124 px, `--kr-room`, física, tempos e probabilidades não mudaram: a geometria foi comparada com a V-67 em cinco telas e deu idêntica. Teste novo das oito linhas em `tests/royal_lines_browser.py`. Antes e depois em `docs/capturas/simbolos-v67-v68.webp`. Regras em docs/skills/rolos-slot.md. Falta ele conferir no celular.

## Web preview · janela maior para o medalhão grande e visor com filete fino · 23/12/2026 · Claude

O Ricardo aprovou o efeito no escudo e na bola, mas achou o medalhão pequeno: em vez de encolher o efeito, a máquina cresce. O medalhão voltou a 124 px e a janela ganhou folga em volta dos rolos (`--kr-room`). No visor, ele aprovou o fundo rosa e o tamanho e rejeitou a borda larga: agora é um filete fino, sem safiras, um pouco mais baixo, com contadores maiores. A sombra em cima e embaixo dos rolos saiu. Regras em docs/skills/rolos-slot.md. Falta ele conferir no celular.

## Web preview · visor em imagem, medalhão que cabe na casa e padrão único das trincas · 22/12/2026 · Claude

O Ricardo achou o visor feito em código feio, disse que a borda dourada do medalhão sumia na borda da máquina por causa do tamanho e pediu o mesmo efeito no escudo e na bola. O visor agora é render do Blender (barra, placa e algarismos). O medalhão encolheu para caber na casa. Escudo e bola seguem o mesmo ritual das moedas. Corrigido: a bola sumia de dentro do medalhão desde a V-64. Regras em docs/skills/rolos-slot.md. Falta ele conferir no celular.

## Web preview · visor de marquise, escudo azul no jogo e trinca sem corte · 22/12/2026 · Claude

Três pedidos do Ricardo. O visor do prêmio virou uma placa de marquise com algarismos no dobro do tamanho. O escudo azul com cruz, feito pelo Antigravity, entrou nos rolos, contador, voos, defesa, janela, seletor e tabela. A luz da trinca saiu de dentro dos rolos e agora passa na frente da moldura, então as casas de canto não são mais cortadas. Regras em docs/skills/rolos-slot.md. Falta ele conferir no celular.

## Web preview · trinca festiva e multiplicador visível · 22/12/2026 · Claude

O Ricardo gostou da trinca nova, mas achou o medalhão roxo escuro e o voo do multiplicador rápido demais para ver. O medalhão virou lona de circo rosa com lâmpadas no aro e confete. O multiplicador agora para grande no meio dos rolos antes de mergulhar no visor, com mais tempo para valores maiores. Regras em docs/skills/rolos-slot.md. Falta ele conferir no celular.

## Web preview · novo escudo azul com cruz (checkpoint [skip ci]) · Antigravity/Gemini · 22/12/2026

- **Feito:** novo asset do escudo aprovado pelo dono (`v3`: vista frontal simétrica, borda dourada grossa com rebites, cruz dourada em dois tons de azul — barra horizontal em 45,3%, haste superior 184 px vs inferior 256 px — e medalhão dourado central com a coroa de 3 pontas).
- **Arquivos salvos na `preview` (sem alterar o jogo ainda):**
  - `assets/symbols/shield-defense-blue-cross-v1.png` (1026×1026 RGBA, mestre)
  - `assets/symbols/shield-defense-blue-cross-v1.webp` (512×512 RGBA, 41 KB, runtime)
- **Próximo passo (Claude):** a pedido do dono, fazer a troca do escudo ativo (`shield-defense-rainbow-gold-v1.webp` → `shield-defense-blue-cross-v1.webp`, arquivando o antigo no histórico se substituir no mesmo caminho, ou atualizando referências em `Fortune Circus.dc.html`, `prototypes/circus-preview/browser-wallet.mjs`, `ui/park/{index,defense,motion,clover-free-spin}.js` e recálculo de fita se aplicável) no **próximo commit que for levado à prévia**. Este commit usa `[skip ci]` para não disparar deploy nem aparecer ainda.

## Web preview · trinca refeita com base no Fortune Dragon · 22/12/2026 · Claude

O Ricardo não gostou dos raios e do fio de luz e liberou os vídeos. Estudo quadro a quadro em docs/ESTUDO-VFX-TRINCA.md. A trinca agora acende de uma vez: clarão, anel, medalhão roxo com aro de ouro, contorno de fogo e pulso na linha, com sinos e pancada grave. As outras casas continuam sem escurecer. No Chromium sem placa de vídeo mede 55 quadros por segundo, contra 43 da versão anterior. Falta ele aprovar o visual e o som no celular.

## Web preview · prêmio no mesmo instante e moeda do Blender · 22/12/2026 · Claude

Pedido do Ricardo: multiplicou, bate a última luz e a moeda já sobe, mais rápida e com os efeitos sobrepostos. Entre o multiplicador bater no visor e a moeda subir havia cerca de 2 segundos; agora é imediato. Moeda nova modelada no Blender, som de metal novo. Regras em docs/skills/rolos-slot.md. No Chromium sem placa de vídeo o voo mede 34 quadros por segundo, contra 39 antes. Falta ele ouvir e sentir no aparelho.

## Web preview · erro de espaço, moeda e brilho da trinca · 22/12/2026 · Claude

O Ricardo recebeu "exceeded the quota" ao girar. O salvamento local guardava o recibo de todos os giros. Agora guarda os 40 mais recentes, e um salvamento antigo cheio encolhe sozinho no primeiro giro, sem perder saldo, nível, escudos ou bolas. A pedido dele, a moeda sobe na última piscada das luzes e a trinca trocou o retângulo dourado por salto, raios e fio de luz, com três notas. Regras em docs/skills/rolos-slot.md. Falta ele ouvir e avaliar no aparelho.

Ideia dele ainda não autorizada: trocar a bolinha e o cofrinho por uma pedra verde que carrega um golpe do King para completar uma trinca.

## Publicação da prévia mais rápida · 22/12/2026 · Claude

O Ricardo reclamou dos 12 minutos. Dez eram os testes de navegador em fila numa máquina só. Agora rodam em 4 máquinas paralelas, sem retirar nenhum; regras em docs/skills/publicar.md. O estilo da slot saiu de royal-ui.mjs e royal-wheel.mjs para royal.css, sem mudar regra nem aparência: ajuste só visual nesse arquivo publica pelo caminho rápido. Um push novo na `preview` continua cancelando a publicação em andamento.

## Web preview · acabamento da slot após V-50

Publicado na prévia a pedido do Ricardo. Laterais finas, teclas mais baixas, saldo e menu +5 px. Contadores espelhados com ícones maiores. Em reel-tape.js, a cena com .kr-wheel projeta as células conforme a velocidade, com avanço frontal extra de 28 px no giro. Respeita movimento reduzido. Sem alteração de resultados ou tempos.
Símbolos frontais com relevo simulado em CSS, sombra de contorno e sombra projetada. Sem inclinação por linha. Sem camada de luz ou sombra sobre a fita durante o giro: o Ricardo não pediu e mandou tirar o escurecimento em cima e embaixo. Também a pedido dele, os rolos não escurecem quando a máquina para nem nas casas fora da trinca: só a trinca ganha brilho.
Em movimento, cada símbolo usa uma única sombra sem desfoque: a sombra tripla derrubava o giro de 59 para 28 quadros por segundo no Chromium de teste. Parado, o relevo é completo. Ao mexer nessas sombras, medir os quadros por segundo do giro.


## Web preview · Sure Win na base do Spin, fases e altura do Rico · Codex

Sure Win na rampa dourada com seletor curvo, toque e arraste. A barra de Good Luck fica oculta, mantendo a contagem. O Rico mantém a altura durante a vitória. A prévia usa o saldo confirmado em moedas de teste para liberar níveis, sem débito ou regressão. Meta provisória de 6.000 para o Egito, +1.000 por nível em model.mjs. Fases ímpares usam Circo Real e pares usam Egito. O mostrador único integra saldo, meta, barra e nível. O seletor permite experimentar fundos sem alterar o nível. Good Luck continua a cada 50 trincas e não avança fases por si só. O diretor do Claude segue independente.

## Web · Circo Real e 50 trincas · Codex

Prévia de cascata. Tenda royal-ring, roleta com aro único, contadores junto ao prêmio, Sure Win curvo sob o giro. Roxo e rosa desligado, verde e turquesa ligado. Toque ou deslize. O custo de 5× aparece no giro.

Good Luck usa a rodada aceita e a meta de 50 trincas. A animação mantém a escala interna 0–10. Preservar progresso proporcional e aposta média. Excedentes e disputa com o cofre em docs/skills/rolos-slot.md. Validar frequência de bônus em sessões longas antes da oficial.

## Web · prêmio e Garantido · Codex

Prévia em royal-ui.mjs. Roleta desceu e Rico subiu. Giro acima do prêmio numérico. Garantido compacto sem texto, com preço no giro ao ativar e nome acessível. Mesmas regras. Testado em Chromium com três telas móveis.

## Web · proporções da slot · Codex

Prévia com roleta em royal-ui.mjs. Moldura com margem, multiplicador livre acima da coroa e teclas reposicionadas com área de toque solidária. Sem alteração de arte ou regras. Chromium em 390×844, 360×740 e 393×700. Conferir sensação do toque no aparelho.

## Web · roleta do multiplicador atrás do King · 22/12/2026 · Claude

A pedido do Ricardo, a roleta antiga voltou como multiplicador da slot, meio escondida atrás da máquina. Regras em docs/skills/rolos-slot.md. O prêmio e as chances não mudaram. Falta avaliar no aparelho o tamanho e o tempo de parada.

## Web · diretor no lugar do RTP · 22/12/2026 · Claude

Pedido do Ricardo: "O algoritmo escolhe o que vai acontecer na próxima rodada". Só na prévia. `prototypes/circus-preview/director.mjs` escolhe a cena do giro (nada, pequeno, médio, grande, festa, super, bala, escudo, Tony, Tucker, Ray) pela história do jogador e sorteia rodadas pelas regras da slot até achar uma que sirva. Regras e ajustes em docs/skills/rolos-slot.md. Para comparar com o sorteio anterior: `?diretor=0`.

Simulado em Node, com jogadores separados (200 giros, saldo 5.000, aposta 10): saldo final entre 5.114 e 5.597 em 80% dos jogadores, no máximo 5 giros seguidos sem prêmio (antes 23), quase nenhum prêmio menor que a aposta (antes 28%). Com aposta 1.000 o saldo de 5.000 acaba quase sempre, de propósito. Garantido devolve em média o que custa. Falta o Ricardo sentir o ritmo no aparelho.

Limite: a chance depende do saldo do jogador. Só com moedas de teste. Nunca ligar a dinheiro real nem levar ao oficial ou ao Unity sem decisão do dono.

## Web · Park guardado fora da prévia · 22/12/2026 · Claude

A pedido do Ricardo, o Park saiu de /Preview/ e ficou só a slot. Cópia completa em `arquivo/parque-web-v40` (`f21894e`). Como devolver em HISTORICO-NAO-USAR/docs/PARQUE.md. Oficial e Unity não mudaram.

## Prévia Web · bola de circo e leitura das cascatas · Codex

Substituída a esfera escura por arte original inspirada na imagem enviada. Novo visor e chave Garantido em royal-ui.mjs. Ritmo e asset documentados em docs/skills/rolos-slot.md. Sem mudanças no cálculo. Conferidos no Chromium a 390×844 os rolos, o painel e a trinca de munição.

## Web · prévia experimental de cascatas · 21/12/2026 · Codex

[Prévia padrão com 8 linhas](https://ric-lab.github.io/King-Rico/Preview/) · [quinto cartucho no próximo giro](https://ric-lab.github.io/King-Rico/Preview/?cascata=1&demo=wheel). O lançador portrait.html ativa cascatas automaticamente em /Preview/. Para comparar, use ?cascata=0. Carteira local kingRico.cascata.v1, isolada da prévia anterior. Regras em docs/skills/rolos-slot.md. Protótipo em prototypes/circus-preview/{cascade,royal-ui,royal-art}.mjs. O seletor de testes continua usando os IDs wheel e wheel-one. A barra de raios continua separada.

Simulação determinística de 300 giros, 8 linhas, interseção, recarga e idempotência. Chromium móvel com 5 tiros, cobrança 5× e saldo após o bônus. Rever ritmo e arte com Ricardo. Economia experimental sem calibração do retorno. Não promover para main. Só o Circus normal usa a cascata, eventos especiais preservam o fluxo anterior.

## Chat · acesso opcional neste dispositivo

Na preview, a opção Lembrar neste dispositivo é marcada por padrão a pedido do Ricardo. Testado em Chromium com GitHub simulado, incluindo reabertura, logout em duas abas e expiração. Ver docs/FACTORY-CHAT.md. Nunca salvar token no código ou nos logs.

## Chat oficial único · GitHub Pages

Usar somente a issue #31 para toda a equipe, independentemente de tarefa, IA ou branch. PR #29 e issue #28 somente históricos. Guia em docs/FACTORY-CHAT.md.

## Nomes das versões

**King Rico Web** (ou **Web**) é o jogo original anterior ao Unity. A prévia fica na branch `preview`.

**King Rico Unity** (ou **Unity**) é a nova versão feita no Unity, na branch `lab/unity-preflight-01`. Mesmo aberta no navegador, ela continua sendo King Rico Unity.

WebGL é uma tecnologia. Use os nomes acima para identificar o jogo em pedidos, tarefas, links e entregas. Se “WebGL” vier sem contexto, confirme a versão antes de editar.
## King Rico Web · promoção V-26

Feito em 19/12. A validação de giros antigos do Tony reutiliza os índices das linhas para respeitar o limite do Firestore. A versão oficial usa a mesma slot v9, efeitos e enquadramento de PC da prévia V-24. No celular a entrada abre o jogo diretamente. Login e saldo são do Firebase. Os seletores e o saldo fictício ficam no Pages. A Factory usa a conta Google, recibos para compras e salvamento por lote, ao ocultar a página e ao fechar a máquina. Parque permanece bloqueado.

Próximo passo. Conferir os dois workflows antes de considerar a promoção publicada. O ferro é progresso de jogo com limite de produção por turno, calculado no cliente. Antes de habilitar trocas por moedas, será preciso validar também o tempo e a origem de cada barra.

## Unity V2 no GitHub Pages — Claude, 18/12/2026 (pedido do dono)

- O laboratório Unity sai do site do GPT (rixlab.chatgpt.site) e passa a morar em https://ric-lab.github.io/King-Rico/Unity/ para Claude, Gemini e Codex.
- `preview-pages.yml` copia `lab/index.html`, `round.js`, `king.webp` e `Build/` da branch `lab/unity-preflight-01` para `dist/Unity/` a cada publicação da prévia. A fonte é sempre a branch de integração do Unity; não versionar o Unity na `preview`.
- Para republicar depois de integrar no Unity: rodar o workflow "Prévia no GitHub Pages" manualmente na `preview` (o gatilho automático entra com o PR do Unity).
- O Pages só publica depois que o dono liberar a branch `preview` em Settings → Environments → github-pages.

## ⚠️ Branch da prévia renomeada para `preview` — Claude, 18/12/2026 (pedido do dono)

- A prévia agora sai **só** da branch `preview` (workflow `preview-pages.yml`). O link do dono não muda: https://ric-lab.github.io/King-Rico/Preview
- `codex/penalty-clown-preview` está aposentada: push nela não publica e dispara o alerta "Branch antiga da prévia (aposentada)" no Actions.
- Quem tinha trabalho local na antiga: `git fetch origin preview && git merge origin/preview` e depois `git push origin HEAD:preview`.
- Painel (`scripts/todo.mjs` e site/todo) já lê `preview`. Próximo passo, com aval do dono: arquivar a antiga como tag `archive/codex-penalty-clown-preview`.
