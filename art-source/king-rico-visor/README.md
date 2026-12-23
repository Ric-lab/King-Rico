# Visor do prêmio

Barra, placa e algarismos renderizados no Blender (22/12/2026, sem serviço pago).

Hoje o jogo usa só os algarismos. A barra atual é desenhada em `prototypes/circus-preview/royal.css`; `visor.py` ficou para gerar uma placa em imagem se o dono pedir.

- `visor.py <saida.png> <calmo|aceso> 1260 32` gerava as placas calma e acesa da barra anterior. Quadro de 420 × 84 px do palco, em 3×.
- `algarismos.py <saida.png> 120 24` gera `assets/machine/royal-digits.webp`: 13 células na ordem `0123456789.,+`. Precisa de `baloo.ttf` ao lado, que é `assets/fonts/baloo2-latin.woff2` fixada em peso 800 com fontTools.
- Os PNG são convertidos para WebP com qualidade 90.
