# Estudo de VFX: trinca premiada no Fortune Dragon e no Fortune Tiger

22/12/2026 · Claude · vídeos da pasta Slots do Drive do Ricardo, lidos quadro a quadro. Os vídeos não entram no repositório.

## O que acontece, em milissegundos

Zero é o quadro em que a linha acende. O último rolo já está parado há cerca de 150 ms.

| Tempo | Fortune Dragon |
|---|---|
| 0 | As três peças acendem **juntas**: disco amarelo quase branco atrás de cada uma. A linha e o valor do prêmio aparecem no mesmo quadro |
| 70 | O disco vira um anel de vidro com poeira de luz |
| 70 a 450 | O anel abre e some |
| 100 a 300 | As outras casas escurecem |
| 150 em diante | Contorno de fogo colado na silhueta (amarelo, laranja, rosa) |
| Sempre | Um traço branco corre pela linha, uma volta a cada 0,5 s |
| cerca de 900 | O multiplicador sai do globo, cresce em dourado e cai no visor |

No Tiger a ordem é a mesma, mais lenta: linha, escurecimento em 250 ms e um halo dourado em forma de cabeça de tigre, com fagulhas.

## O que se aprende

1. **A peça quase não se mexe.** Quem trabalha é a luz, e ela fica sempre atrás da peça.
2. **Tudo acende no mesmo quadro.** Sequência peça por peça tira o impacto.
3. **Curto e forte, depois calmo.** O clarão dura 70 ms, e o que fica é o contorno.
4. **A luz precisa de fundo escuro.** Os dois jogos escurecem o resto para ela aparecer.
5. **Som em dois tempos.** Corrida de sinos agudos (740 a 1970 Hz) em cerca de 0,1 s. Uns 150 ms depois do começo, pancada grave perto de 75 Hz.

## Como ficou no King Rico

- Papel dos rolos claro e proibição de escurecer as outras casas: luz dourada sumia. O contraste agora vem de um **medalhão** só atrás das peças premiadas. A primeira versão era roxa e o dono achou escura; ficou lona de circo rosa, com lâmpadas no aro e confete.
- Ignição em tempo real. O turbo vem ligado de fábrica e encurtava os efeitos para 58%.
- Na saída, o clarão volta e a peça estoura dentro dele.
- Código: `royal-trio.mjs` (luz), `royal.css` (`.kr-orb`, `.kr-flash`, `.kr-ring`, `.kr-beam`), `trio()` em `royal-coins.mjs` (som).

## Não copiado de propósito

Escurecimento das outras casas, número da linha na borda e os 1,5 segundo de multiplicador em todo prêmio: aqui só o ×10 leva isso.
