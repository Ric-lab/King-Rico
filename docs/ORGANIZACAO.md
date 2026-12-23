# Como o projeto é organizado

Três regras, desde a limpeza de 23/12/2026:

1. **O que o jogo usa fica no lugar dele.** O mapa das pastas está no [README](../README.md) e o dos arquivos da slot em [JOGO-ATUAL.md](JOGO-ATUAL.md).
2. **O que foi aposentado vai para `HISTORICO-NAO-USAR/`, com o mesmo caminho**, no mesmo commit que o tirou do jogo. Nada é apagado e nada de lá é referência.
3. **O jogo tem um único texto que o descreve**, `docs/JOGO-ATUAL.md`. Guia antigo não fica ao lado do novo com a palavra "histórico": sai.

`tests/historico.test.mjs` reprova se o jogo, a montagem ou os testes lerem algo do histórico, ou se o aviso da pasta sumir.

## Antes de aposentar uma arte

Há nomes montados em código: `assets/king-rico/violet-v3/<pose>.webp` e `assets/sfx/wheel-tick-N.wav`. Fora isso, a busca pelo nome do arquivo é confiável. Conferir também o que o navegador pede de verdade nos testes. Os dois arquivos do King são iguais e os dois são usados.

Não apagar dados de jogadores, regras do Firestore nem operações financeiras como limpeza de código.
