# King Rico em camadas (teste, fora do jogo)

O King aprovado (`assets/king-rico/violet-v4`, na `preview`) cortado em peças e movido por código. O desenho é o mesmo: nada foi gerado nem redesenhado. Só foi pintado o que uma peça escondia da outra (a testa atrás da tromba, a capa atrás do braço, a orelha atrás da cabeça).

**Nada disto está em jogo nenhum.** Só entra no teste da roleta, e depois na prévia, com o sim do dono.

## Ver

Na raiz do repositório: `python3 -m http.server 8000` e abrir `http://localhost:8000/testes/king-em-camadas/`. Dá para tocar em cada reação, comparar com o King de hoje, ver de perto e ler quantos quadros por segundo o aparelho está fazendo.

## O que se mexe

| Peça | Como |
|---|---|
| Cabeça | desce, sobe, inclina e vira um pouco (o meio do rosto anda mais que a borda) |
| Orelhas | abrem, fecham e batem; a ponta chega depois da raiz |
| Tromba | dobra ao longo dela mesma, da raiz para a ponta, presa entre a boca e a gola |
| Olhos | a íris anda, as pálpebras fecham cada uma por si, as sobrancelhas sobem e inclinam |
| Boca | sorriso, triste, aberta e susto |
| Braço solto | caído, mão aberta e erguido, os três desenhos aprovados |
| Coroa, gola, capa | chegam atrasadas no pulo e assentam |
| Cajado | **rígido**: só gira em volta do pé, com a mão presa nele |

O corpo fica sempre em pé e respira. Cada parte persegue o alvo da reação como mola, então nada troca de desenho de repente.

## Reações

As mesmas que o jogo já chama (`play` e `reelStop`): `idle`, `root` (olhando as fitas), `happy`, `cheer`, `sad`, `surprise`, `wave`, e os gestos entre os giros (`torce`, `espera`, `pisca`, `assente`, `olha`, `ombro`, `nega`, `anima`). A nova é `quase`: ele puxa o ar, abre as orelhas e se debruça sobre a última fita quando ela acende. Hoje o suspense não chama o King.

## Números (30/12/2026)

- Uma imagem de 127 KB e um arquivo de 3 KB. Hoje são 12 imagens, 745 KB.
- Aberta na memória: 3,8 MB. Hoje, perto de 19 MB.
- Um canvas e uma chamada de desenho por quadro; a conta de cada quadro leva 0,4 ms aqui e 2 ms com o processador quatro vezes mais lento.
- Parado, montado de novo, difere do desenho aprovado em 1 nível de 255, em média.
- **Não medido em celular de verdade.** A página mostra os quadros por segundo do aparelho.

## Arquivos

- `king-camadas.mjs` o King que se mexe; `king-atlas.webp` e `king.json` as peças e onde cada uma vive.
- `king-hoje.mjs` e `hoje/` o King que está no ar, só para comparar.
- `index.html` a página de toque; `cena-fundo.webp` e `cena-frente.webp` a tela do teste sem o King.
- `oficina/` o que corta, confere e grava.

## Refazer as peças

```
mkdir -p work/king-em-camadas/src
git archive origin/preview assets/king-rico/violet-v4 art-source/king-rico scripts/characters/king-rico-cajado.py | tar -x -C work/king-em-camadas/src
cd testes/king-em-camadas/oficina
python3 base.py      # as poses aprovadas a 1280 px, com o cajado separado
python3 corta.py     # as camadas; imprime a diferença para o desenho aprovado
python3 exporta.py   # king-atlas.webp e king.json
node mede.cjs        # cajado rígido, mão presa, limites de cada parte e custo
node folha.cjs '[["cheer.png",[[0,"cheer"]],[0.1,0.3,0.5,0.7],0.5,4]]'
```

`grava.cjs` grava a comparação e `jogo.cjs` grava dentro do teste montado (`JOGO=pasta`), com `no-jogo.js` pondo o King novo no lugar do atual.

## Para entrar no teste, se o dono aprovar

`no-jogo.js` mostra o encaixe: o canvas vai no lugar das 12 imagens, no mesmo `[data-k=registration]`, sem o filtro de sombra (a sombra já vem nas peças) e com as mesmas chamadas `play` e `reelStop`. O `quase` começa quando o palco ganha a classe `tr-suspense`. Sem WebGL, `criaKing` devolve `null` e o King de hoje continua. Com "menos movimento" ligado no aparelho, desenhar um quadro parado.
