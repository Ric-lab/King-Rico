# HISTÓRICO. NÃO USAR.

**Tudo nesta pasta é antigo e está fora do jogo. Serve só para saber que existiu.**

Nenhuma IA (Claude, GPT/Codex, Gemini/Antigravity ou outra) deve se basear em nada daqui: nem arte, nem regra, nem número, nem código, nem texto, nem "como era antes". Não ler como referência, não copiar, não comparar, não corrigir, não "aproveitar um pedaço". Se um arquivo daqui disser "aprovado", "atual", "definitivo" ou "obrigatório", isso valia na época e **não vale mais**.

O jogo de verdade está descrito em um lugar só: [docs/JOGO-ATUAL.md](../docs/JOGO-ATUAL.md).

Decisão do Ricardo em 23/12/2026: *"guarda em uma pasta com descrição clara de que é só pra ter histórico e nenhuma ia deve se basear naquilo para nada além de saber que foi algo antigo"*.

## O que tem aqui

Cada arquivo manteve o caminho que tinha no projeto. `HISTORICO-NAO-USAR/ui/park/home.js` era `ui/park/home.js`.

| Assunto | Onde | Por que saiu |
|---|---|---|
| Park, Home e as atrações (Fingo, Pênalti, Flying Clown, Bounce, Clown, Neck, Wheel, Race, Claw, Bridge, 21, 33) | páginas `.dc.html`, `games/`, `ui/`, `assets/`, `penalty3d.js`, `bounce3d.js`, `clownball.js` | O jogo hoje é só a slot |
| Factory, fundição, roda-gigante | `prototypes/circus-preview/` | Guardadas pelo dono em 22/12. O código que funcionava está na branch `arquivo/parque-web-v40` |
| RTP, metas de retorno, auditorias e simulações de economia | `scripts/`, `docs/ECONOMIA.md`, `docs/*audit*.json`, `docs/PLANO-V7.md`, `docs/CIRCUS-V6-VALIDACAO.md` | Na prévia o diretor escolhe a cena. Não existe meta de RTP |
| King Rico antigo: fw6, mestre v2, rig2d, leaning v4 e v5, apresentador com placa, estudos de coroa, cor e nuvem | `art-source/king-rico/`, `assets/king-rico/`, `docs/personagens/`, `scripts/characters/` | O King é o violeta v3 com o cajado longo |
| Peças antigas da slot: controles, moldura, ingresso, escudos, trevo arco-íris, visor, bola | `assets/machine/`, `assets/symbols/`, `assets/machine/README.md` | Trocadas pelas atuais |
| Guias, planos, revisões e skills de antes da limpeza | `docs/`, `docs/skills/`, `DESIGN-SYSTEM.md`, `ui/CONTROLS.md`, `guidelines/` | Descrevem versões que não existem mais |
| Passagem de trabalho até 20/12 | `docs/HANDOFF-ate-20-12.md` | Diário de versões antigas |
| Ideias que não entraram no jogo | `docs/IDEIAS-DE-JOGOS.md`, `docs/PLANO-PARQUE.md` | Antecipadas. Só voltam se o dono pedir |
| Interface de design do editor | `components/`, `tokens/`, `ui_kits/`, `styles.css`, `SKILL-antigo.md` | O jogo nunca usou em execução |
| Testes das telas antigas | `tests/` | Acompanham as telas |
| Motor e tela de antes de 23/12: jogos antigos, versões 5 a 8 da slot, RTP da prévia, giro sem cascata, roleta de tela cheia na prévia, minijogos, roda-gigante, fundição e Happeach, com os testes | `motor-ate-23-12/` (cópia inteira de como era) | A prévia só carrega o jogo de hoje |
| Peças que saíram da slot com esse motor: ingresso, controle, trevo, cesta, pêssego e palco | `assets/` | Nada mais as usa |
| Quebra-cofre: a quinta joia abria um cofrinho com canhão. Código, bola e teste | `prototypes/circus-preview/quebra-cofre.mjs`, `assets/symbols/royal-shot.webp`, `tests/coffer_browser.py` | A joia agora faz o King trocar duas peças. Pedido do dono em 22/12, feito em 23/12 |
| Grande prêmio: voo de avião e foguete, janela "GRANDE PRÊMIO", com cenário, máscaras, sons e testes | `ui/park/bigwin-flight.*`, `ui/park/king-boarding.js`, `assets/circus/` | Pedido do dono em 23/12: ficam só SUPER, MEGA e MAX |
| Vilões passeando no fundo | `assets/{tony,tucker,ray}/`, `art-source/circus/cameo-shrub/` | Pedido do dono em 23/12 |
| King montado por peças e o cajado v1, com as poses `violet-v3-ate-23-12` | `ui/park/king-rig.js`, `docs/KING-RIG.md`, `assets/king-rico/`, `scripts/characters/export-king-rico-v3.py` | O cajado novo já vem desenhado em cada pose, em `violet-v4` |
| Baú com ferragens douradas e ponteiro de ouro com rubi | `assets/symbols/treasure-chest-*`, `assets/circus/wheel-pointer-v1.webp`, `art-source/king-rico-roleta/` | Trocados pelo baú vermelho e pelo marcador 2D em 23/12 |
| Teclas − e + azuis chapadas (v1 e v4) e o ponteiro creme da roleta | `assets/machine/bet-key-*`, `assets/circus/wheel-marker-v1.svg` | Recusados pelo dono em 23/12. As teclas agora têm o acabamento do SPIN, e o ponteiro foi refeito |
| SPIN roxo claro (tampa, lateral e brilho em camadas), teclas v5 com o sinal de frente e ponteiro de safira | `assets/machine/spin-king-*-purple-*`, `assets/machine/spin-{cap,side}-gloss-aaa-v1.svg`, `assets/machine/bet-key-*-v5.svg`, `assets/circus/wheel-gem-v1.svg` | Pedido do dono em 23/12: roxo mais vibrante, sinais deitados como o número e ponteiro todo dourado |
| Teclas − e + v6, com a lateral que não acompanhava o SPIN | `assets/machine/bet-key-*-v6.svg` | Pedido do dono em 24/12: o lado da tecla corre paralelo ao do botão |
| Primeiros cenários do circo (tenda azul), Muralha, Taj Mahal e Pisa | `assets/scenes/royal-{ring,great-wall,taj-mahal,pisa}.webp` | Pedido do dono em 24/12: circo repensado, Muralha com laterais e fundo novos, Taj inteiro com piso claro, Roma no lugar de Pisa |
| Circo por dentro da lona, Egito pintado, Taj Mahal sobre nuvens e Roma | `assets/scenes/royal-{circus,egypt,taj-mahal-v2,rome}.webp` | Pedido do dono em 24/12: circo e Egito refeitos do zero, fundo do Taj melhor, Rio de Janeiro no lugar de Roma |
| Circo, Egito, Taj Mahal e Rio como paisagem 3D (V-112); Londres com ponteiro parado e Nova York com fogos parados | `assets/scenes/royal-{circus-v2,egypt-v2,taj-mahal-v3,rio,london,new-york}.webp` | Pedido do dono em 24/12: voltar ao estilo dos aprovados, sem Rio de Janeiro, e com movimento no cenário |
| Circo visto de fora e Holanda (V-113), com roda-gigante, lona e pás do moinho; versões anteriores de Egito, Fuji, Muralha, Taj Mahal e Londres | `assets/scenes/royal-{circus-v3,holland,egypt-v3,fuji,great-wall-v2,taj-mahal-v4,london-v2}.webp`, `assets/scenes/life-{wheel,tent,sails}.webp` | Pedido do dono em 24/12: circo por dentro, algo da América do Sul no lugar da Holanda e retoques nos outros |
| Circo por dentro com plateia, Egito com o Nilo e Machu Picchu (V-114), com trapezista, camelo, lhama e o primeiro monge; versões anteriores de Nova York, Fuji, Muralha e Taj Mahal, com todas as luzes acesas | `assets/scenes/royal-{circus-v4,egypt-v4,machu-picchu,new-york-v2,fuji-v2,great-wall-v3,taj-mahal-v5}.webp`, `assets/scenes/life-{trapeze,camel,llama,monk}.webp` | Pedido do dono em 24/12: Moscou no lugar de Machu Picchu, dragões e monge refeitos, luzes que apagam e acendem uma a uma, circo e Egito bem melhores |
| King azul do ícone do aplicativo, que o celular também usa na capa antes de o jogo abrir | `assets/app/icon-v2-{192,512}.png`, `assets/app/apple-touch-icon-v2.png` | Pedido do dono em 24/12: entrou o King Rico atual |
| King azul da tela de carregamento | `assets/brand/loading-king-rico{,-preview}.webp` | Pedido do dono em 24/12: entrou o King Rico atual, com o cajado |
| Dragões esculpidos nas torres da Muralha e o monge grande; versões anteriores de Circo, Egito, Paris, Londres e Moscou, sem peça que se mexe à esquerda | `assets/scenes/royal-{great-wall-v4,circus-v5,egypt-v5,paris,london-v3,moscow}.webp`, `assets/scenes/life-monk-v2.webp` | Pedido do dono em 24/12: decoração lateral nova na Muralha, monge menor e algo discreto com movimento em cada lugar |
| Muralha com a colina manchada e cheia de pinheiros (V-118) | `assets/scenes/royal-great-wall-v5.webp` | Pedido do dono em 24/12: colina de um verde só, liso |
| Muralha com a torre longe do verde (V-119) e Egito com colunas de hieróglifos | `assets/scenes/royal-{great-wall-v6,egypt-v6}.webp`, `assets/scenes/life-cover-egypt.webp` | Pedido do dono em 24/12: torre da direita ocupando o verde; laterais do Egito mais bonitas e sem símbolos egípcios |
| Axo Treasure, outro jogo, feito pelo Antigravity/Gemini em 11/12 | `antigravity-edition/` | Guardado a pedido do dono em 23/12. Era publicado em `/Axo-Treasure` |
| O que já estava em `archive/` | `guardado-antes-de-23-12/` | Mesma regra |

## Regras

1. O jogo, os testes e a montagem não podem ler nada daqui. Há teste que reprova (`tests/historico.test.mjs`).
2. Só o dono manda algo voltar. Aí o arquivo sai daqui com `git mv` para o lugar de uso, no mesmo commit em que passa a ser usado.
3. Quando algo for aposentado, entra aqui no mesmo commit que o tirou do jogo.
4. Não editar arquivos daqui. Não apagar também: o dono quer o histórico.
