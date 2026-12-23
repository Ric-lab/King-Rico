# Letreiros SUPER ×2, MEGA ×5, MAX ×10 e o nome KING RICO

`letreiro.py <baloo.ttf> <saida.png> <super|mega|max>` gera, sem serviço pago (23/12/2026):

- `assets/machine/super-letters.webp`: S U P E R ×2.
- `assets/machine/mega-letters.webp`: M E G A ×5.
- `assets/machine/max-letters.webp`: M A X ×10.

Uma célula de 264 px por letra e a última com o ×N. O PNG vira WebP com qualidade 90.

- A fonte é `assets/fonts/baloo2-latin.woff2` fixada em peso 800 com fontTools, como nos algarismos do visor.
- Precisa de numpy, scipy e Pillow.
- O ×N tem a cor dele na roleta: ×2 roxo, ×5 vermelho rosado, ×10 laranja.
- As letras são separadas porque entram uma por uma (`prototypes/circus-preview/royal-sign.mjs`).

## Nome KING RICO, da raspadinha

`letreiro.py lilita-one.ttf <saida.png> nome 236` gera `assets/brand/king-rico-nome-v1.webp` (cortar no contorno, WebP 90). As letras vão em arco e com o contorno fundido. Fonte Lilita One, licença OFL em `lilita-one-OFL.txt`; só entra na arte, o jogo não a carrega.
