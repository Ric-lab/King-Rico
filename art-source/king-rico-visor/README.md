# Visor do prêmio

Barra, placa e algarismos renderizados no Blender (22/12/2026, sem serviço pago).

- `visor.py <saida.png> <calmo|aceso> 1260 32` gera `assets/machine/royal-win.webp` e `royal-win-lit.webp`. Quadro de 420 × 112 px do palco, em 3×.
- `algarismos.py <saida.png> 120 24` gera `assets/machine/royal-digits.webp`: 13 células na ordem `0123456789.,+`. Precisa de `baloo.ttf` ao lado, que é `assets/fonts/baloo2-latin.woff2` fixada em peso 800 com fontTools.
- Os PNG são convertidos para WebP com qualidade 90.
