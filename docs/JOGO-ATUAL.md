# O jogo atual · King Rico Web

**Este é o único texto que descreve o jogo de hoje.** Se outro guia disser diferente, vale este. Se este divergir do código da `preview`, vale o código, e quem notou corrige aqui no mesmo commit. O que não está aqui é antigo e fica em [HISTORICO-NAO-USAR](../HISTORICO-NAO-USAR/README.md), que nenhuma IA usa como referência.

Teste: https://ric-lab.github.io/King-Rico/Preview (moedas fictícias, branch `preview`). O site oficial, na `main`, ainda é a V-26: sem cascata, sem diretor e com a arte anterior.

## O que é

Uma slot de circo, sozinha. Não há Park, Home, Factory, roda-gigante nem outros jogos. Público: terceira idade. Quase sem texto, alvos grandes, moedas fictícias.

## Um giro, do começo ao fim

1. A pessoa escolhe a aposta (− e +) e toca no botão roxo, que mostra só a aposta. Segurar 650 ms liga o automático; um toque para.
2. As três fitas giram inclinadas, cada uma 42% de casa acima da anterior, e a roleta atrás do King gira junto.
3. As fitas param uma a uma. Se a terceira ainda pode completar uma trinca, aparecem estrelas; se pode ser vilão, X vermelhos.
4. Trinca acende o medalhão de lona rosa, com confete e som. As peças premiadas somem, as de cima caem e entram novas (cascata), até não haver trinca.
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
| 8 | Tesouro | 1,5 | `assets/symbols/treasure-chest-v2.webp` |
| 5 | Escudo azul com cruz | guarda até 5; com 5 cheios, a trinca dá um giro grátis | `assets/symbols/shield-defense-blue-cross-v1.webp` |
| 11 | Joia de troca | cada trinca soma 1; a quinta abre o Quebra-cofre | `assets/symbols/gem-swap-emerald-v1.webp` |
| 12 | Tony | rouba moedas | `assets/tony/head.webp` |
| 13 | Tucker | rouba joias | `assets/tucker/head.webp` |
| 14 | Ray | rouba escudos | `assets/ray/head-v1.webp` |

Os nomes dentro do motor são de artes antigas (`curtain`, `tent`, `gem`, `ticket`, `happeach`, `cedros`, `peaches`, `clover`). Valem os IDs: `cedros` são os escudos e `peaches` são as joias.

## O diretor, no lugar do RTP

Não existe meta de RTP na prévia. `prototypes/circus-preview/director.mjs` escolhe a cena do próximo giro (nada, pequeno, médio, grande, festa, super, joia, escudo ou vilão) pela história do jogador e procura uma rodada verdadeira que a cumpra. O número da tela é sempre o creditado. Regras e ajustes em [rolos-slot](skills/rolos-slot.md). Só com moedas de teste: nunca ligar a dinheiro real.

## Especiais

- **Vilões:** trinca abre a mesa e o jogador lança o dado 3D, que diz quanto se perde ([guia](VILOES-DADO.md)). O escudo barra o Tony e o Tucker, nunca o Ray.
- **Sure Win (Garantido):** custa cinco apostas e garante uma combinação de dinheiro, sem garantir lucro. Fica na base do botão.
- **Quebra-cofre:** cinco disparos de canhão; o prêmio sai inteiro no quinto. É provisório, ver "Em aberto".
- **Good Luck:** a cada 50 trincas, cinco giros automáticos com raio. A barra aparece só pelo efeito.
- **Níveis:** a meta fica no saldo (6.000 e depois +1.000 por nível). Nível ímpar é Circo Real, par é Egito.
- **Presente do dia:** raspadinha. **+1.000:** botão redondo embaixo da engrenagem, com anúncio simulado de 30 s.
- **Grande prêmio:** voo de avião e, no maior, foguete.
- **Seletor 🎯** (menu ⚙): força eventos, cenário, saldo e aparições. Só existe na prévia.

## King Rico

Violeta v3, com o cajado longo de esmeralda. Fica atrás da máquina e reage ao jogo. Player em `KingRico.dc.html` e `King Rico.dc.html` (iguais), poses em `assets/king-rico/violet-v3/`, cajado em `ui/park/king-rig.js`. Ver [o King](personagens/king-rico/README.md) e [o encaixe do cajado](KING-RIG.md). Qualquer outro King que aparecer no repositório é antigo.

## Onde mexer

| Quero mudar | Arquivo |
|---|---|
| Tamanho, posição, cor da máquina, visor, contadores, roleta, medalhão | `prototypes/circus-preview/royal.css` |
| Ordem dos efeitos, visor, canhão, níveis, Sure Win | `prototypes/circus-preview/royal-ui.mjs` |
| Brilho da trinca | `royal-trio.mjs` (mesma pasta) |
| Moedas e sons do prêmio | `royal-coins.mjs` |
| Roleta do multiplicador | `royal-wheel.mjs` |
| Largura das fitas em pixels | `royal-grid.mjs` |
| Cascata e contagem do Good Luck | `cascade.mjs` |
| Ritmo de prêmios e vilões | `director.mjs` |
| Saldo, níveis, recibos, Quebra-cofre | `model.mjs` |
| Seletor 🎯 e carteira local | `browser-wallet.mjs` |
| Fitas, giro e parada | `Fortune Circus.dc.html`, `ui/park/reel-tape.js` |
| Botões, câmera e teclas | `ui/park/spin-v7.css`, `ui/park/cabinet.css` |
| Vilões e dado | `ui/park/{tony,tucker,ray,villain-dice}.js`, `games/villain-dice/` |
| Música e sons | `ui/park/{circus-music,circus-sfx,wheel-sound}.js` |

`Fortune Circus.dc.html` + `ui/park/` são a base; `royal-*` é a camada da versão atual por cima dela.

## Antigo, mas ainda ligado

Estes trechos continuam no lugar só porque o jogo ou a proteção das contas ainda os carrega. **Não são referência e não devem crescer.** Sair daqui exige cirurgia e teste, um de cada vez.

- Motor: jogos antigos em `cloud/engine.cjs`, `cloud/{claw,race,ladder,fingo-card,thirty-three,twenty-one,truncated-normal,factory}.*`, `games/fingo/`. As regras do Firestore ainda protegem rodadas antigas de contas reais.
- RTP: `drawRound` em `cascade.mjs`, `cloud/circus-control-v5.cjs`, `cloud/circus-control-v6.cjs`, metas em `cloud/circus-profile.cjs`. Só rodam com `?diretor=0`, com o seletor 🎯 ou na versão oficial. Do `circus-control-v6` o diretor usa apenas a montagem dos vilões.
- Versão sem cascata (`?cascata=0`) e a roleta bônus de tela cheia (`ui/park/wheel-transition.js`, `wheel-award.js`).
- Minijogos da trinca de controle, que não sai mais: `ui/park/{game-pick,trinca,bubble}.js`.
- Roda-gigante e fundição na carteira local: `forge.mjs`, `ride.mjs` e as ações de atração em `model.mjs`.
- Happeach: `HP_FRAMES` em `Fortune Circus.dc.html`, `assets/happeach/`, `assets/fx/{basket,peach}*`.
- King antigo na raspadinha do Presente do dia: `assets/symbols/sym-wild-s.webp`, em `ui/park/daily-reward.js`. Falta trocar pelo violeta v3.
- `.park-*`, `_parkHook` e `KingRicoPark` são só nomes: hoje significam a slot.

## Em aberto

- **Troca de peças:** com cinco joias o King trocaria duas peças para completar a trinca, uma por giro, no lugar do Quebra-cofre. Falta o dono fechar a regra.

## Testes

`npm test`, depois `npm run build:preview` e `python3 scripts/test-preview-browsers.py`. Ver [Desenvolvimento](DESENVOLVIMENTO.md).
