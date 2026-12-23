# Circus · referência para o Unity

A referência visual é a prévia web V-15 (`a67eaf5`), rota `/circus?demo=off`. A V-17 acrescentou um laboratório separado, já retirado. A captura abaixo reproduz a prévia em Chromium a 390 × 844 com a grade `portrait` fixada, sem escurecimento. Use os elementos separados para adaptar a composição a cada tela.

![Circus com grade fixa](circus-v15.png)

## Como conferir a fidelidade

- [circus-v9.json](circus-v9.json) registra apostas, oito linhas, símbolos, recortes, tamanhos e hashes SHA-256 dos arquivos dos rolos e do King Rico. As células vão de 0 a 8 por linha, da esquerda para a direita. O campo `portrait` fixa a grade da captura.
- Compare os 91 casos de `engine.evaluate` com o Unity. Há 80 trincas pagas em duas apostas, cinco telas cheias, uma grade sem prêmio e cinco grades com símbolos especiais. Compare também células e linhas premiadas. Os casos não simulam saldo, sorteio, dados nem pagamentos posteriores de bônus.
- Na raiz, rode `node scripts/unity-reference.cjs --check`. Para atualizar a referência após uma mudança intencional, use `--write` e revise o diff. O JSON gerado pela versão limpa coincidiu com o gerado no checkout de `a67eaf5`.
- Para comparação responsiva, use `tests/reel_fit_browser.py` em 320×740, 390×844, 412×915, 844×390 e 768×1024. Confira grade parada, giro, retenção, rotação e área dos controles. Em 390×844, a comparação dos rolos encontrou variação de até 1 em 255 em 12 pixels na primeira linha da moldura.

## Fontes do comportamento

- `cloud/engine.cjs` e `cloud/circus-control-v6.cjs` regem a carteira e as regras v9. Preserve os valores fracionários. Horizontais multiplicam por 2, diagonais por 3 e verticais por 1. Tela cheia paga 10 vezes a soma das linhas. A mini slot do laboratório Unity em `6826bd1` tem cinco linhas, outra tabela e apostas incompletas. Substituir essas regras antes de comparar prêmios.
- `Fortune Circus.dc.html` coordena as paradas. A primeira tem alvo de 1810 ms ou 1190 ms no turbo, com 305 ms entre colunas no giro comum. Conferir suspense e interrupções à parte. `ui/park/reel-tape.js` e `spin-v7.css` definem a fita, o desfoque, o zoom e o pulso. Medir o início no botão e o fim na moldura durante o zoom.
- `assets/king-rico/violet-v3/` contém as poses. Conferir dois ciclos de piscar e a piscadela, olhar no giro, reação ao prêmio e ao vilão, interrupção e embarque. Ver `tests/king_reactions_browser.py`, `ui/park/king-boarding.js` e `ui/park/bigwin-flight.js`.
- Em `ui/park/`, acompanhar os eventos de `circus-sfx.js`, `circus-music.js` e `wheel-sound.js`. Comparar uma parada por rolo, a chegada de escudo e roleta e a música durante o giro.
