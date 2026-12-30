# King Rico em camadas (teste, fora do jogo)

O King aprovado (`assets/king-rico/violet-v4`, na `preview`) cortado em peças e movido por código. O desenho é o mesmo: nada foi gerado nem redesenhado. Só foi pintado o que uma peça escondia da outra (a testa atrás da tromba, a capa atrás do braço, a orelha atrás da cabeça).

**Nada disto está em jogo nenhum.** Só entra no teste da roleta, e depois na prévia, com o sim do dono.

## Ver

Na raiz do repositório: `python3 -m http.server 8000` e abrir `http://localhost:8000/testes/king-em-camadas/`. Dá para tocar em cada reação, comparar com o King de hoje, ver de perto e em câmera lenta, e ler quantos quadros por segundo o aparelho está fazendo. Em Parado, cada toque mostra um gesto.

## O que se mexe

| Peça | Como |
|---|---|
| Cabeça | desce, sobe, inclina e vira um pouco (o meio do rosto anda mais que a borda) |
| Orelhas | abrem, fecham e batem; a ponta chega depois da raiz |
| Tromba | dobra ao longo dela mesma, da raiz para a ponta, presa entre a boca e a gola |
| Olhos | o branco é uma peça inteira, limpa em qualquer direção; a íris anda, abre no prêmio e fecha no susto; as pálpebras fecham cada uma por si; as sobrancelhas sobem e inclinam |
| Boca e bochechas | sorriso, triste, aberta e susto; no sorriso a bochecha sobe e o olho sorri junto; o queixo desce com a boca |
| Braço solto | caído, mão aberta e erguido, os três desenhos aprovados, com cotovelo e punho; a troca de desenho leva um quadro só |
| Mão na boca | mão fechada e antebraço da pose de susto aprovada, virados para as unhas ficarem para cima, com a luz refeita e só o trecho liso do antebraço alongado (`roendo`, em `corta.py`). A unha persegue a boca, esteja a cabeça onde estiver (`ROI`, em `king-camadas.mjs`) |
| Coroa e gola | chegam atrasadas no pulo e assentam |
| Capa | cada lado é pano e forro, separados. O pano pende do ombro: abre junto com o braço, a barra dourada chega logo depois, e enche de ar na queda do pulo. O forro quase não anda |
| Cajado | **rígido**: só gira em volta do pé, com a mão presa nele |

O corpo fica sempre em pé e respira. Cada parte persegue o alvo da reação como mola, então nada troca de desenho de repente.

## Regras de movimento

São regras de animador tiradas da skill `animate-characters` (github.com/codepawl/creator-generalist, licença MIT), aplicadas ao King. O jeito de conferir, com tira de quadros seguidos e folha de poses, veio da `claude-animation-skill` (github.com/buildwithhanif/claude-animation-skill, licença MIT). Nenhuma das duas desenha nem anima sozinha.

- **Nada para junto.** Olho primeiro, depois cabeça, corpo, e por fim tromba, orelha, coroa e capa. No código é o terceiro número de cada canal em `CANAIS`.
- **Os dois lados não são espelho.** Uma orelha e uma sobrancelha chegam depois das do outro lado; o lado que atrasa muda a cada reação (`LADOS`).
- **O que pende fica para trás.** Cotovelo depois do ombro, mão depois do cotovelo, ponta da tromba depois da raiz.
- **A capa vai com o braço.** Braço que gira mais de 20 graus leva o pano junto, e a barra chega até 0,45 s depois do ombro, sem ficar balançando. O dono viu o braço subir com a capa parada e não gostou.
- **Piscada com um olho só é um gesto.** Só em `pisca` e `olha`, com o King parado e olhando para quem joga. Em prêmio, tchau, torcida e no resto, os dois olhos piscam juntos.
- **O pulo tem peso.** Agacha antes, sobe freando, fica um instante no alto, cai mais depressa do que subiu e amassa um pouco na batida. O pé não escorrega no chão.
- **Todo caminho é curva.** Mão, orelha, tromba e coroa fazem arco, nunca linha reta.
- **Parado também vive.** Sete gestos pequenos (`CENAS`), um de cada vez, com descanso entre eles e nunca o mesmo duas vezes seguidas: troca o peso de perna, fareja, abana as orelhas, respira fundo, admira o cajado, ajeita a coroa, sorri para quem joga.
- **Peça que sai da frente não deixa resto.** O que a tromba escondia (gola, aro da pedra, queixo) está pintado inteiro, e a beirada dela só tem a cor dela. Antes de mostrar, olhar de perto cada peça que se afasta do lugar de origem.
- **Continua valendo o que o dono já recusou:** corpo sempre em pé, cajado rígido com a mão presa, sem tremida, sem tromba erguida.

`node oficina/animador.cjs [pasta das imagens]` passa as 15 reações por essas regras. Em 30/12/2026 a primeira versão (commit `63f63f3`) reprovava nas 14 que havia, com 28 faltas; a segunda (commit `26b1498`) passava, e reprova em 19 pontos depois que entraram as conferências da capa e da piscada; esta não tem nenhuma. As mesmas contas saem em imagem: `caminhos.png` (por onde passam mão, tromba, coroa e orelha) e `silhuetas.png` (a pose lida só pelo contorno).

## Reações

As mesmas que o jogo já chama (`play` e `reelStop`): `idle`, `root` (olhando as fitas), `happy`, `cheer`, `sad`, `surprise`, `wave`, e os gestos entre os giros (`torce`, `espera`, `pisca`, `assente`, `olha`, `ombro`, `nega`, `anima`). A nova é `quase`: ele puxa o ar, abre as orelhas, ergue a mão e se debruça sobre a última fita quando ela acende. Hoje o suspense não chama o King.

`unha` (o jogo antigo chamava de `nail`) é o outro suspense: a tromba sai da frente, a mão vai à boca e ele morde devagar três vezes, com uma olhada para quem joga no meio. É a reação do King de outubro, que saiu em 28/11 quando as poses foram refeitas (commit `d52aeb3`) e que o dono pediu de volta em 30/12/2026. Foi refeita com as peças do King aprovado; nada do desenho antigo entrou. O resultado pode chegar com a mão na boca: sem prêmio ela desce, e no prêmio ela sai por cima, já indo para a mão aberta ou erguida (`mao` em cada reação e `ROI.volta`).

## Números (30/12/2026)

- Uma imagem de 142 KB e um arquivo de 1 KB. Hoje são 12 imagens, 745 KB.
- Aberta na memória: 4,3 MB. Hoje, perto de 19 MB.
- Um canvas e uma chamada de desenho por quadro; a conta de cada quadro leva 0,6 ms aqui e 2,9 ms com o processador quatro vezes mais lento.
- Parado, montado de novo, difere do desenho aprovado em 1,5 nível de 255, em média (gola, aro e beirada da tromba foram limpos).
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
node animador.cjs    # as regras de movimento
node folha.cjs '[["cheer.png",[[0,"cheer"]],[0.1,0.3,0.5,0.7],0.5,4]]'
```

`grava.cjs` grava a comparação com o King de hoje, ou com outra versão deste (quarto argumento: a pasta dela; quinto: o roteiro, `antes` ou `detalhes`, que tem câmera de perto), e `jogo.cjs` grava dentro do teste montado (`JOGO=pasta`), com `no-jogo.js` pondo o King novo no lugar do atual.

## Para entrar no teste, se o dono aprovar

`no-jogo.js` mostra o encaixe: o canvas vai no lugar das 12 imagens, no mesmo `[data-k=registration]`, sem o filtro de sombra (a sombra já vem nas peças) e com as mesmas chamadas `play` e `reelStop`. O suspense começa quando o palco ganha a classe `tr-suspense`, e ali `quase` e `unha` se revezam. Sem WebGL, `criaKing` devolve `null` e o King de hoje continua. Com "menos movimento" ligado no aparelho, desenhar um quadro parado.
