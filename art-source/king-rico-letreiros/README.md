# Letreiros SUPER ×2, MEGA ×5 e MAX ×10

`letreiro.py <baloo.ttf> <saida.png> <super|mega|max>` gera, sem serviço pago (23/12/2026):

- `assets/machine/super-letters.webp`: S U P E R ×2.
- `assets/machine/mega-letters.webp`: M E G A ×5.
- `assets/machine/max-letters.webp`: M A X ×10.

Uma célula de 264 px por letra e a última com o ×N. O PNG vira WebP com qualidade 90.

- A fonte é `assets/fonts/baloo2-latin.woff2` fixada em peso 800 com fontTools, como nos algarismos do visor.
- Precisa de numpy, scipy e Pillow.
- O ×N tem a cor dele na roleta: ×2 roxo, ×5 vermelho rosado, ×10 laranja.
- As letras são separadas porque entram uma por uma (`prototypes/circus-preview/royal-sign.mjs`).
