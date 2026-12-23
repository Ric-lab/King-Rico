# Peças da máquina em uso

Só está nesta pasta o que o jogo carrega ou o mestre do que ele carrega. Versão trocada vai para `HISTORICO-NAO-USAR/assets/machine/` no mesmo commit, junto com a lista antiga de tentativas.

| Peça | Arquivos | Onde se ajusta |
|---|---|---|
| Barra do prêmio | desenhada em CSS; algarismos em `royal-digits.webp` (fonte em `art-source/king-rico-visor`) | `prototypes/circus-preview/royal.css` |
| Letreiros SUPER, MEGA e MAX | `super-letters.webp`, `mega-letters.webp`, `max-letters.webp` (fonte em `art-source/king-rico-letreiros`) | `prototypes/circus-preview/royal-sign.mjs` e `royal.css` |
| Botão principal | `spin-king-base-gold-v1.svg`, `spin-king-cap-purple-v1.svg`, `spin-king-side-purple-v*.svg`, `spin-*-aaa-v1.svg`, `spin-base-sure.svg`, `spin-rim-gold-contour-v1.svg` | `ui/park/spin-v7.css` |
| Teclas − e + | `bet-key-{left,right}-{base,cap,side}-v4.svg`, `bet-key-*-blue-v1.svg`, `bet-key-base-gold-v1.svg` | `ui/park/spin-v7.css` |
| Fitas e base | `reel-paper-v2.webp`, `reel-frame-v1.webp`, `base-controls-v4.svg` | `ui/park/cabinet.css` |

`cabinet.css` ainda carrega peças da máquina anterior que a camada atual cobre. Não criar nada em cima delas.
