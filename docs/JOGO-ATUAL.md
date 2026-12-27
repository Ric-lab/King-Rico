# O jogo atual · King Rico Web

**Este é o único texto que descreve o jogo de hoje.** Se outro guia disser diferente, vale este. Se este divergir do código da `preview`, vale o código, e quem notou corrige aqui no mesmo commit. O que não está aqui é antigo e fica em [HISTORICO-NAO-USAR](../HISTORICO-NAO-USAR/README.md), que nenhuma IA usa como referência.

Teste: https://ric-lab.github.io/King-Rico/Preview (moedas fictícias, branch `preview`). O site oficial (https://king-rico.web.app, branch `main`, conta Google) é o mesmo jogo e recebe a versão que o dono mandar publicar.

## O que é

Uma slot de circo, sozinha. Não há Park, Home, Factory, roda-gigante nem outros jogos. Público: terceira idade. Quase sem texto, alvos grandes, moedas fictícias.

## Um giro, do começo ao fim

1. A pessoa escolhe a aposta (− e +) e toca no botão roxo, que mostra só a aposta. Segurar 650 ms liga o automático; um toque para.
2. As três fitas giram inclinadas, cada uma 42% de casa acima da anterior, e a roleta atrás do King gira junto.
3. As fitas param uma a uma. Se a terceira ainda pode completar uma trinca, aparecem estrelas; se pode ser vilão, X vermelhos.
4. Trinca acende o medalhão de lona rosa, com confete e som. As peças premiadas somem, as de cima caem e entram novas (cascata), até não haver trinca.
   **SUPER, MEGA e MAX:** trincas da mesma peça que se **cruzam** (X, T, L, cruz, U, quadro). Com 5 ou 6 peças é SUPER e paga ×2; com 7 ou 8 é MEGA e paga ×5; as 9 iguais são MAX e pagam ×10. As peças correm para o cruzamento, uma incha, pula para o meio e estoura a grade inteira; aparece o nome com o ×N, que cai no visor, e o número cresce. Caem nove peças novas e todas as casas passam a valer ×2, ×5 ou ×10. Em 70% das vezes essas peças fecham mais uma trinca (o **bis**), que soma no máximo o valor da explosão. Duas linhas ou colunas iguais lado a lado são só duas trincas.
5. Uma casa que já premiou vale ×2, ×4 e no máximo ×8 no mesmo giro.
6. No fim, o multiplicador da roleta (×1, ×2, ×5 ou ×10) salta para o visor e multiplica o total uma vez.
7. No mesmo instante, luz, impacto e moedas subindo para o saldo.

Oito linhas: colunas ×1, horizontais ×2, diagonais ×3. Apostas de 1 a 10.000.

## As peças

| ID | Peça | Valor base ou efeito | Arte |
|---|---|---|---|
| 10 | Capa | 0,3 | `assets/symbols-v7.webp` |
| 2 | Moeda | 0,5 | `assets/symbols-v7.webp` |
| 0 | Diamante | 0,7 | `assets/symbols-v7.webp` |
| 6 | Coroa | 1 | `assets/symbols-v7.webp` |
| 8 | Tesouro | 1,5 | `assets/symbols/treasure-chest-red-v4.webp` |
| 5 | Escudo azul com cruz | guarda até 5; com 5 cheios, a trinca dá um giro grátis. Sai dos rolos como as outras peças e a cascata segue | `assets/symbols/shield-defense-blue-cross-v1.webp` |
| 11 | Joia de troca | cada trinca guarda 1, até 5; cada joia faz o King trocar duas peças vizinhas; com 5 cheias, a trinca dá um giro grátis | `assets/symbols/gem-swap-emerald-v1.webp` |
| 12 | Tony | rouba moedas | `assets/tony/head.webp` |
| 13 | Tucker | rouba joias | `assets/tucker/head.webp` |
| 14 | Ray | rouba escudos | `assets/ray/head-v1.webp` |

Valem os IDs. No saldo e nos recibos, `cedros` são os escudos e `peaches` são as joias.

## O diretor, no lugar do RTP

Não existe meta de RTP na prévia. `prototypes/circus-preview/director.mjs` escolhe a cena do próximo giro (nada, pequeno, médio, grande, festa, SUPER, MEGA, MAX, joia, escudo ou vilão) pela história do jogador e procura uma rodada verdadeira que a cumpra (só o MAX já vem com a grade montada). O número da tela é sempre o creditado. Regras e ajustes em [rolos-slot](skills/rolos-slot.md). Só com moedas de teste: nunca ligar a dinheiro real.

## Especiais

- **Vilões:** trinca abre a mesa e o jogador lança o dado 3D, que diz quanto se perde ([guia](VILOES-DADO.md)). O escudo barra o Tony e o Tucker, nunca o Ray. A cena dele é a mesma da esmeralda, passo a passo, em azul (dono, 24/12): o vilão do meio acende, o escudo pulsa ao lado e salta para a joia da coroa, o raio azul varre os rolos e o King troca o vilão pela peça que fecha uma trinca, e a rodada segue como as outras, com roleta e cascata: paga pelo menos a aposta.
- **Sure Win (Garantido):** custa cinco apostas e garante uma combinação de dinheiro, sem garantir lucro. O nome é entalhado no ouro da base do botão e acende em verde quando ligado.
- **Troca de peças:** é parte da mesma jogada (dono, 24/12). As trincas e cascatas do giro acabaram, com prêmio ou sem, e há joia guardada: antes de contar o saldo, duas peças vizinhas acendem em verde, com a joia entre elas. Só vale na horizontal ou na vertical, com a casa ao lado, como num swipe. Elas brilham por quase um segundo e a joia age sozinha, também no automático (dono, 24/12): o King passa o cetro, as peças trocam de lugar e a trinca paga, com cascata e SUPER se houver. As casas ×N que o giro acendeu continuam valendo, tudo soma num TOTAL só, e as moedas voam para o saldo uma vez, no fim. Um toque nos rolos, e só neles, adianta. A troca também pode fechar três escudos e render um. Uma joia por giro, no máximo. **Se dá para trocar, ele troca** (dono, 24/12): qualquer trinca de dinheiro, por menor que seja, ou de escudo com lugar no contador, também depois de o escudo barrar um vilão e no giro que ganhou outro grátis: a troca fecha este giro e o grátis sai em seguida. Quando a trinca é pequena, a cascata completa até a jogada devolver pelo menos a aposta. Só não há troca com vilão que ataca.
- **Começo cheio:** na primeira vez o jogador já tem 5 escudos e 5 joias, uma vez só (dono, 24/12). Por enquanto só na prévia.
- **Aulas do começo:** os dois primeiros giros são montados para ensinar, uma vez por jogador (dono, 24/12). No 1º a troca vem pronta, com a frase "A esmeralda troca duas peças e faz a trinca!". No 2º o Tony aparece e o escudo barra, com "O escudo barra o Tony e salva suas moedas!". Cena do 🎯, giro grátis e Garantido passam na frente, e a aula espera. Para rever: ⚙ → 🎯 → "Aulas do começo". Por enquanto só na prévia.
- **Good Luck:** desligado a pedido do dono em 23/12. As trincas não enchem barra nem abrem rodada. Religar é trocar `LUCK_ON` para `true` em `cascade.mjs`.
- **Níveis:** a meta fica no saldo (6.000 e depois +1.000 por nível). Cada nível abre um lugar da volta ao mundo: Circo Real, Egito, Paris, Nova York, Monte Fuji, Muralha, Taj Mahal, Londres e Moscou. Depois recomeça no circo. O botão ao lado da engrenagem abre as nove imagens e deixa o jogador escolher; a escolha fica no aparelho até ele trocar, e tocar no lugar do próprio nível volta a seguir a viagem. Cada um tem um movimento leve no fundo; quem pede menos movimento no celular vê a cena parada.
- **Presente do dia:** raspadinha, com o nome KING RICO no alto. **+1.000:** botão redondo embaixo da engrenagem, com anúncio simulado de 30 s.
- **Prêmio:** todo valor segue o mesmo caminho, do visor para o saldo em moedas. Os momentos especiais são só SUPER, MEGA e MAX: o avião e a janela de grande prêmio saíram em 23/12.
- **Visor:** roxo escuro neutro quando parado, rosa só na hora do prêmio.
- **Seletor 🎯** (menu ⚙): força eventos e saldo. Só existe na prévia. Monta rodadas com as regras e os valores de hoje.

## King Rico

Violeta, com o cajado de esmeralda já desenhado na mão em cada pose: a esmeralda na altura da base dos olhos, a ponteira no chão. Fica atrás da máquina e reage ao jogo. Player em `KingRico.dc.html` e `King Rico.dc.html` (iguais), poses em `assets/king-rico/violet-v4/`. Ver [o King](personagens/king-rico/README.md). Qualquer outro King que aparecer no repositório é antigo.

## Onde mexer

| Quero mudar | Arquivo |
|---|---|
| Tamanho, posição, cor da máquina, visor, contadores, roleta, medalhão | `prototypes/circus-preview/royal.css` |
| Ordem dos efeitos, visor, níveis, Sure Win | `prototypes/circus-preview/royal-ui.mjs` |
| Brilho da trinca, explosão do SUPER, do MEGA e do MAX | `royal-trio.mjs` (mesma pasta) |
| Letreiros "SUPER ×2", "MEGA ×5" e "MAX ×10" | `royal-sign.mjs`, arte em `assets/machine/{super,mega,max}-letters.webp` |
| Fogos e chuva de moedas do MEGA e do MAX | `royal-fest.mjs` |
| Altura do King com a roleta, abaixo do saldo | `royal-head.mjs` |
| Moedas e sons do prêmio | `royal-coins.mjs` |
| Roleta do multiplicador | `royal-wheel.mjs` |
| Largura das fitas em pixels | `royal-grid.mjs` |
| Cascata, regra do SUPER, do MEGA e do MAX e contagem do Good Luck | `cascade.mjs` |
| Ritmo de prêmios e vilões | `director.mjs` |
| Regra da troca: pares vizinhos, prêmio, escudo, limite | `swap.mjs` |
| Cena das joias do King, igual para as duas cores: acende, salta, raio, cruza, assenta | `royal-power.mjs` |
| Troca com a esmeralda (verde) | `royal-swap.mjs` |
| Escudo que barra o vilão (azul) | `royal-guard.mjs`, chamado por `ui/park/defense.js` |
| Raios do King: verde do cetro, azul da coroa | `royal-beam.mjs` |
| Começo cheio e as duas aulas: giros, frases e tempo de leitura | `aula.mjs` |
| Saldo, níveis, recibos, pagamento da troca | `model.mjs` |
| Carteira local da prévia | `browser-wallet.mjs` |
| Aba 🎯 Escolhas da prévia: tela cheia, fundo e próximos giros | `test-picker.mjs` |
| Fitas, giro e parada | `Fortune Circus.dc.html`, `ui/park/reel-tape.js` |
| Botões, câmera e teclas | `ui/park/spin-v7.css`, `ui/park/cabinet.css` |
| Cenários por nível | `prototypes/circus-preview/places.mjs`, arte em `assets/scenes/`, gerador em `art-source/scenes/` |
| Botão de fundo ao lado da engrenagem | `place-button.mjs`, miniaturas de `art-source/scenes/minis.py` |
| Vilões e dado | `cloud/villains.cjs`, `cloud/villain-dice.cjs`, `ui/park/{tony,tucker,ray,villain-dice}.js`, `games/villain-dice/` |
| Valores das peças e linhas | `cloud/circus-profile.cjs` |
| Música e sons | `ui/park/{circus-music,circus-sfx}.js` |

`Fortune Circus.dc.html` + `ui/park/` são a base; `royal-*` é a camada da versão atual por cima dela.

## Número da versão

Cada envio na `preview` vale uma versão, contada desde o primeiro dia do projeto (07/10/2026). O número aparece ao lado do título do menu ⚙, só na prévia. Até 26/12 a contagem começava em 17/12: anotação com número até V-129 está na contagem antiga, e o número de hoje é **o antigo + 693** (V-127 antiga = V-820).

## Prévia e versão oficial

É o mesmo jogo: mesma tela, mesmas regras, mesma rodada (`prototypes/circus-preview/round.mjs`). O que muda:

| | Prévia | Oficial (conta Google) |
|---|---|---|
| Saldo e contadores | moedas de teste no aparelho (`model.mjs`) | Firestore, por `cloud/rodada.mjs` e `cloud/store.mjs`, conferido em `firestore.rules` |
| Seletor 🎯 e aviso PRÉVIA | tem | não tem |
| Começo cheio e aulas do começo | tem | ainda não: pede `rodada.mjs`, `store.mjs` e `firestore.rules` |
| Compilação | `npm run build:preview` | `npm run build:production` |

Mudou uma regra do jogo? Mexa em `round.mjs`, `director.mjs`, `cascade.mjs` ou `swap.mjs` e as duas mudam juntas. **Se a rodada passar a gravar um campo novo, ganhar um contador ou pagar de outro jeito, `firestore.rules` precisa aceitar** (`royalSpin`, `royalSwap`, `royalPark`), senão a oficial recusa o giro. `npm run test:rules` mostra.

`cloud/rtp-oficial.cjs` e o resto de `ui/park/oficial/` só atendem o que ficou de versões anteriores: aba antiga ainda aberta, roleta de tela cheia por girar e Royal Rico por fechar. Não são referência para nada novo.

`firestore.rules` ainda aceita e protege rodadas de jogos aposentados: existem contas com esse histórico. Não apagar. Só as rodadas da versão atual são criadas; as partes antigas atendem abas antigas e a volta de versão.

Nomes herdados que hoje significam a slot: `.park-*`, `_parkHook`, `KingRicoPark`, `peaches` (joias), `cedros` (escudos).

## Em aberto

- Nada pendente de regra. Ideias e ajustes ficam no [painel](TODO.md).

## Testes

`npm test`, depois `npm run build:preview` e `python3 scripts/test-preview-browsers.py`. Ver [Desenvolvimento](DESENVOLVIMENTO.md).
