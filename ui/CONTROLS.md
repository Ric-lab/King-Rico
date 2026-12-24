# Botões, saldo e vibração

## Botão principal e teclas

- Mostra só a aposta. Um toque é um giro. Segurar 650 ms desenha o contorno e liga o automático; um toque para. `_spinHoldMs` e `--park-hold-duration` usam o mesmo tempo.
- Clique rígido: tampa e texto descem 8 px juntos; base, aro e alvo não se mexem. Sem escala, inclinação ou deformação. `ui/park/spin-tactility.js` segura a pose por no mínimo 140 ms sem atrasar a aposta nem os rolos.
- Teclas − e +: um toque, um passo na aposta. Mesmo acabamento do SPIN (ouro com rampa, cúpula, reflexo), sinal deitado na tampa e aceso como o valor da aposta, e o lado de dentro paralelo ao lado do SPIN, com a mesma folga de cima a baixo. A tampa desce 12 px e clareia.
- Toque interrompido não aposta. Um toque completo gera uma operação.
- Arte em `assets/machine/spin-{cap,side}-violet-v1.svg`, `spin-king-base-gold-v1.svg`, `spin-base-*.svg` e `bet-key-*-v7.svg` (`scripts/bet-keys.py`); estilo em `ui/park/spin-v7.css` e `prototypes/circus-preview/royal.css`.
- Alvos com pelo menos 44 px reais; o Sure Win tem 48.

## Saldo e menu

- `ui/header.css` e `ui/interface.js`: saldo e engrenagem. O saldo cresce com o número, sem diminuir a fonte.
- `ui/wallet.js` e `ui/wallet-value.js`: o número sobe quando a primeira moeda chega e desce sem voo no gasto. O valor vem confirmado da carteira.
- `ui/menu.js`: música, efeitos e vibração em níveis, tabela de pagamentos, tela cheia, instalar.
- `ui/controls.css`: botões dos modais (`kr-button`, `--gold`, `--red`). Não duplicar gradiente e estado de toque em estilo local.
- `ui/reward-ad.js` e `ui/reward-receipt.js`: anúncio simulado de 30 s e recibo do +1.000.

## Vibração

A tabela é `HAPTIC`, em `Fortune Circus.dc.html`. O navegador controla só a duração: abaixo de 18 ms o motor do celular quase não gira.

Vibra o que é físico: toque, afundar de botão, parada de cada fita (a última mais forte), prêmio, impacto. Não vibra com as fitas girando, com moedas voando, em luz ou enfeite, nem nas paradas do automático. No iPhone o Safari não oferece vibração de jogo.
