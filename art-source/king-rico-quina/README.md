# Letreiros da quina e da sétima

`letreiro.py <baloo.ttf> <saida.png> <quina|setima>` gera, sem serviço pago (23/12/2026):

- `assets/machine/quina-letters.webp`: seis células de 264 px, Q U I N A ×2.
- `assets/machine/setima-letters.webp`: sete células de 264 px, S É T I M A ×5.

O PNG vira WebP com qualidade 90.

- A fonte é `assets/fonts/baloo2-latin.woff2` fixada em peso 800 com fontTools, como nos algarismos do visor.
- Precisa de numpy, scipy e Pillow.
- O ×N tem a cor dele na roleta: ×2 roxo, ×5 vermelho rosado.
- As letras são separadas porque entram uma por uma (`prototypes/circus-preview/royal-quina.mjs`).
