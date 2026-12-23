# Peças das fitas

Fonte única: `scripts/reel-symbols.py` (Pillow). Ele mede cada arte pela transparência e gera `ui/park/reel-symbols.css` e `reel-symbols.json`. Não altera imagem.

- Área visível: até 90% da largura e 82% da altura da caixa, centrada pelo desenho, sem contar margem transparente. Cada peça mantém seu formato.
- O mesmo CSS vale parado, na fita e na cascata, com arte lisa. A fita usa células de 126 × 128.
- O tamanho extra por peça é `--kr-big`, em `prototypes/circus-preview/royal.css`.
- A janela em pixels físicos, as três larguras iguais e as divisórias são de `royal-grid.mjs`.

Ao trocar uma arte: mudar o caminho no script, rodar `python3 scripts/reel-symbols.py`, retirar o preload do controle que ele acrescenta (essa peça não sai mais), rodar `npm run build:preview` e:

```sh
python3 scripts/test-preview-browsers.py circus_symbols_browser.py royal_lines_browser.py royal_grid_browser.py
```

O primeiro compara todas as peças nas nove posições, parado e na fita, e grava fotos em `work/`. Tolerância: 0,15 px normal, 0,2 px travado. Não redesenhar arte para mudar margem.

A peça 7 ainda existe na grade inicial de salvamentos antigos e aparece como a coroa 6. Não reativar.
