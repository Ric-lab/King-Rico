# King Rico em camadas (só no teste)

O King aprovado (`assets/king-rico/violet-v4`, na `preview`) cortado em peças e movido por código. O desenho é o mesmo. O que uma peça escondia da outra foi pintado (a testa atrás da tromba, a capa atrás do braço, a orelha atrás da cabeça).

**Sem cetro, sem trevo e sem marfins desde 31/12/2026.** O dono: "eu acho o king rico mt poluído. Cedro, coroa, capa Martins, orelhas, tromba, roxo, e trevo na barriga". Orelha, tromba e roxo ficam porque são o elefante; coroa e capa, porque são o rei e são peças da slot. A escolha do que sai é proposta minha e falta a opinião dele. A pele onde estavam o trevo e os marfins foi pintada por `oficina/limpo.py`; o braço da esquerda de quem olha, que segurava o cetro, é o da direita espelhado. O King da abertura e o "King de antes" continuam com tudo.

**Duas peças vieram de gerador de imagem**, porque o desenho aprovado não as tem: o braço dobrado que leva a mão à boca e o forro da capa aberta por dentro. O dono sugeriu gerar em 30/12/2026. A cor das duas sai do King aprovado (o roxo e as unhas do braço erguido, o vermelho e o ouro da capa); o resto do King não passou por gerador nenhum. Ver "As duas peças geradas".

**Está no teste da roleta desde a V-137** (dono, 30/12/2026: "Sim, coloca o king animado no teste da roleta"), com o King de antes a um toque, na aba Escolhas. Não está na prévia nem na oficial, e só vai para lá com o sim do dono.

## Ver

Na raiz do repositório: `python3 -m http.server 8000` e abrir `http://localhost:8000/testes/king-em-camadas/`. Dá para tocar em cada reação, comparar com o King de hoje, ver de perto e em câmera lenta, e ler quantos quadros por segundo o aparelho está fazendo. Em Parado, cada toque mostra um gesto.

## O que se mexe

| Peça | Como |
|---|---|
| Cabeça | desce, sobe, inclina e vira um pouco (o meio do rosto anda mais que a borda) |
| Orelhas | abrem, fecham e batem; a ponta chega depois da raiz |
| Tromba | dobra ao longo dela mesma, da raiz para a ponta, presa entre a boca e a gola |
| Olhos | o branco é uma peça inteira, limpa em qualquer direção; as duas íris andam sempre o mesmo tanto, abrem no prêmio e fecham no susto; as pálpebras fecham juntas; as sobrancelhas sobem e inclinam |
| Boca e bochechas | sorriso, triste, aberta e susto; no sorriso a bochecha sobe e o olho sorri junto; o queixo desce com a boca |
| Braços | os dois soltos: caído, mão aberta e erguido, os três desenhos aprovados, com cotovelo e punho; a troca de desenho leva um quadro só. Um desenho serve aos dois lados (`ESPELHO`) |
| Mão na boca | só no braço da direita de quem olha: braço dobrado inteiro (`bracoU`, com a frente repetida em `maoU` para passar por cima da gola). O cotovelo fica parado, o antebraço gira nele e a unha persegue a boca, esteja a cabeça onde estiver (`ROI`, em `king-camadas.mjs`) |
| Coroa | chega atrasada no pulo e assenta |
| Gola | a ponta sobe com o ombro no mesmo instante do braço e abre passagem para ele, como no desenho aprovado do braço erguido; no pulo assenta depois do peito |
| Capa | cada lado é pano e forro, separados. O alto do pano está preso por baixo do braço e vai com ele na hora; a barra dourada chega depois, e enche de ar na queda do pulo. Com o braço erguido aparece o forro aberto (`asaD`) entre a barriga e a barra dourada |
| Corpo inteiro | desce atrás da roda e volta (`desce`); orelhas, tromba, gola e coroa ficam para trás na descida e passam do ponto na volta |

O corpo fica sempre em pé e respira. No jogo, o alto da roda corta o desenho em y = 417 com ela parada e em 398 no suspense, igual nos três tamanhos de tela medidos (`ARO`, em `king-camadas.mjs`; `conferir.cjs` guarda essa conta). Cada parte persegue o alvo da reação como mola, então nada troca de desenho de repente.

## Regras de movimento

São regras de animador tiradas da skill `animate-characters` (github.com/codepawl/creator-generalist, licença MIT), aplicadas ao King. O jeito de conferir, com tira de quadros seguidos e folha de poses, veio da `claude-animation-skill` (github.com/buildwithhanif/claude-animation-skill, licença MIT). Nenhuma das duas desenha nem anima sozinha.

- **Nada para junto.** Olho primeiro, depois cabeça, corpo, e por fim tromba, orelha, coroa e capa. No código é o terceiro número de cada canal em `CANAIS`.
- **Os dois lados não são espelho.** Uma orelha e uma sobrancelha chegam depois das do outro lado; o lado que atrasa muda a cada reação (`LADOS`).
- **O que pende fica para trás.** Cotovelo depois do ombro, mão depois do cotovelo, ponta da tromba depois da raiz.
- **Ombro que sobe leva a gola e a capa.** Braço que gira mais de 25 graus sobe a ponta da gola no mesmo instante (até 0,06 s de diferença) e puxa o alto do pano; a barra chega depois dele, sem ficar balançando. O dono reclamou duas vezes: na primeira a capa não andava, na segunda só andava embaixo, onde a roda esconde. **O que conta é o que aparece acima da roda:** gola no ombro e o vermelho ao lado do braço.
- **Nunca pisca com um olho só, e os dois olhos olham para o mesmo lugar** (dono, 31/12: "as vezes fica meio vesgo e a psicada com 1 olho só e mt estranha"). No desenho aprovado as duas íris já nascem puxadas para o nariz (`NARIZ`), e andar igual a partir dali dava o vesgo: agora elas saem de uma linha paralela, com só um pouco de encontro ao olhar de frente (`JUNTA`). `king-animado.test.mjs` falha se uma reação fechar um olho sem o outro ou cruzar as íris.
- **O pulo tem peso.** Agacha antes, sobe freando, fica um instante no alto, cai mais depressa do que subiu e amassa um pouco na batida. O pé não escorrega no chão.
- **Todo caminho é curva.** Mão, orelha, tromba e coroa fazem arco, nunca linha reta.
- **Parado também vive.** Sete gestos pequenos (`CENAS`), um de cada vez, com descanso entre eles e nunca o mesmo duas vezes seguidas: troca o peso de perna, fareja, abana as orelhas, respira fundo, balança os braços, ajeita a coroa, sorri para quem joga.
- **Peça que sai da frente não deixa resto.** O que a tromba escondia (gola, aro da pedra, queixo) está pintado inteiro, e a beirada dela só tem a cor dela. Antes de mostrar, olhar de perto cada peça que se afasta do lugar de origem.
- **Continua valendo o que o dono já recusou:** corpo sempre em pé, sem tremida, sem tromba erguida e sem mão nova. As mãos pintadas em 30/12 (joinha e pata no olho) ele recusou duas vezes: "Os dedos sao gordinhos e curtos tipo pata e nao tipo.mao humana" e "Não ta legal essa mão". A variedade sai do corpo, da cabeça, das orelhas, da coroa e da capa.
- **A silhueta é de elefante o tempo todo.** Fechar as orelhas na frente do rosto foi tentado e saiu: no tamanho do jogo parecia um capuz.

`node oficina/animador.cjs [pasta das imagens]` passa todas as reações por essas regras. Em 30/12/2026 a primeira versão (commit `63f63f3`) reprovava nas 14 que havia, com 28 faltas; a segunda (commit `26b1498`) passava, e reprova em 19 pontos depois que entraram as conferências da capa e da piscada; a quarta (commit `486889c`) reprova em 5 com a conferência da gola; a quinta (commit `302803a`) e a de hoje não têm nenhuma. As mesmas contas saem em imagem: `caminhos.png` (por onde passam mão, tromba, coroa e orelha) e `silhuetas.png` (a pose lida só pelo contorno).

## Reações

As mesmas que o jogo já chama (`play` e `reelStop`): `idle`, `root` (olhando as fitas), `happy`, `cheer`, `sad`, `surprise`, `wave`, e os gestos entre os giros (`torce`, `espera`, `pisca`, `assente`, `olha`, `ombro`, `nega`, `anima`). A primeira nova foi `quase`: ele puxa o ar, abre as orelhas, ergue a mão e se debruça sobre a última fita quando ela acende.

`unha` (o jogo antigo chamava de `nail`) é o outro suspense: a tromba sai da frente, a mão vai à boca e ele morde devagar três vezes, com uma olhada para quem joga no meio. É a reação do King de outubro, que saiu em 28/11 quando as poses foram refeitas (commit `d52aeb3`) e que o dono pediu de volta em 30/12/2026. Nada do desenho antigo entrou. A primeira tentativa esticava o antebraço curto da pose de susto e o dono achou ruim; agora é um braço dobrado de verdade, com cotovelo baixo e os dedos na boca. São dois caminhos entre a mão solta e a boca: por baixo, o braço caído dobra e sobe (e desce do mesmo jeito quando não há prêmio); por cima, a mão sai da boca para o braço erguido e daí para a festa (`mao` em cada reação, `ROI.baixo` e `ROI.cima`).

As de 31/12/2026 ("Sim faz animacoes boas vc tem k fortune tiger para aprender..."). Do Fortune Tiger veio só o jeito de agir em cada momento, pelo que já está escrito em `docs/ESTUDO-FORTUNE-TIGER.md`: um foco por vez, apoio atrás da moldura, festa acima da área de leitura. Os vídeos não abriram aqui (passam do limite de 10 MB do conector do Drive), e nada do desenho, da roupa ou do cenário dele entrou.

| Reação | Momento no jogo | O que ele faz |
|---|---|---|
| `esconde` | suspense, um em cada três | não aguenta olhar: some atrás da roda com só a coroa e as orelhas de fora, sobe devagar até os dois olhos passarem do aro, leva um susto, desce e volta a espiar mais alto |
| `punho` | joia, escudo ou carimbo que não paga dinheiro | uma puxada de punho para baixo, com o corpo junto |
| `plateia` | terceira vitória seguida (e sexta, nona...) | uma mão na orelha e o corpo inclinado: pede mais barulho |
| `danca` | prêmio de 10 apostas para cima | quatro passos de lado com a coroa saltando em cada um, dois socos no ar e um pulo grande de braços erguidos |
| `boceja` | o último gesto da tela parada | boca bem aberta, espreguiça e fica com sono (`tom.sono`) até alguém tocar na tela |

`punho`, `plateia` e `wave` trocam de braço a cada vez (`VIRA`).

## Números (31/12/2026)

- Uma imagem de 110 KB e um arquivo de 1 KB. O King de antes são 12 imagens, 745 KB.
- Aberta na memória: 2,8 MB. O de antes, perto de 19 MB.
- Um canvas e uma chamada de desenho por quadro; a conta de cada quadro leva de 0,4 a 0,5 ms aqui e perto de 2 ms com o processador quatro vezes mais lento, mesmo com o segundo braço e a segunda capa soltos. O ponto de agora mora num vetor de números (`P`): em duas variáveis soltas a mesma conta custava quase o dobro. O que só depende do lugar do ponto no desenho parado está pronto em tabelas, e a peça que não aparece não entra na conta.
- **Não medido em celular de verdade.** A página mostra os quadros por segundo do aparelho.

## Arquivos

- `king-camadas.mjs` o King que se mexe; `king-atlas.webp` e `king.json` as peças e onde cada uma vive.
- `king-hoje.mjs` e `hoje/` o King que está no ar, só para comparar.
- `index.html` a página de toque; `cena-fundo.webp` e `cena-frente.webp` a tela do teste sem o King.
- `oficina/` o que corta, confere e grava.

## As duas peças geradas

Feitas com o FLUX.2 [klein] 4B (licença Apache 2.0) rodando na máquina da sessão, sem mandar a arte para fora. O gerador recebeu o King aprovado e, para a unha, a pose de outubro como referência; do que ele devolveu só saíram estas peças, recortadas em `oficina/pintado/`. `pintado.py` acerta a beirada, troca a cor pela do King aprovado, claridade por claridade, e põe a sombra da gola no ombro.

- `braco-unha.webp`: "Draw the cartoon purple elephant king of image 1, exactly the same design [...] but now nervously biting his nails like in image 2: the arm on the right side of the picture is bent, elbow low and close to the body, forearm going up, and the fingertips touch his open mouth between the teeth. [...]"
- `forro-aberto.webp`: "Edit this image. Keep the cartoon purple elephant king exactly as he is [...] Change only the red cape on the side of the raised arm. The cape is fastened to his shoulder, so the raised arm lifts it: the golden collar band goes up over the raised shoulder, and the red velvet cloth is draped over the upper arm and falls from the raised arm in soft wide folds, spread open like a wing [...]"

## Refazer as peças

```
mkdir -p work/king-em-camadas/src
git archive origin/preview assets/king-rico/violet-v4 art-source/king-rico scripts/characters/king-rico-cajado.py | tar -x -C work/king-em-camadas/src
cd testes/king-em-camadas/oficina
python3 base.py      # as poses aprovadas a 1280 px, com o cajado separado
python3 corta.py     # as camadas; imprime a diferença para o desenho aprovado
python3 pintado.py   # as duas peças geradas, na cor do King aprovado
python3 limpo.py     # tira cetro, trevo e marfins e pinta a pele que estava atrás
python3 exporta.py   # king-atlas.webp e king.json
node mede.cjs        # limites de cada parte e custo por quadro
node animador.cjs    # as regras de movimento
node folha.cjs '[["cheer.png",[[0,"cheer"]],[0.1,0.3,0.5,0.7],0.5,4]]'
```

`grava.cjs` grava a comparação com o King de hoje, ou com outra versão deste (quarto argumento: a pasta dela; quinto: o roteiro, `antes` ou `detalhes`, que tem câmera de perto), e `jogo.cjs` grava dentro do teste montado (`JOGO=pasta`), com o King animado ou com o de antes.

## No teste da roleta

O encaixe está em `testes/slot-na-roleta/king-animado.mjs` e no bloco "King animado" de `montar.mjs`: o canvas vai no lugar das 12 imagens, no mesmo `[data-k=registration]`, do tamanho de `VISTA` (à direita sobra lugar para a capa aberta), sem o filtro de sombra (a sombra já vem nas peças) e com as mesmas chamadas `play` e `reelStop`. O suspense avisa o King direto, e ali `quase`, `esconde` e `unha` se revezam; com dois vilões é sempre `unha`. Quem diz qual é o momento é `festa.mjs`, em `tom.momento`, e cada reação do momento acontece uma vez só por giro. O que o jogo usa a mais:

- `play(nome, ja)`: pedir o parado não corta uma reação no meio, a não ser com `ja`.
- `segue`: o que ele faz quando a reação acaba e a cena continua (olhar as fitas, roer a unha).
- `pressa`: velocidade da reação de agora, de 1 a 1,6. Volta a 1 sozinha.
- `calmo`: diz se dá para desenhar só 30 quadros por segundo.
- `ponto(nome, x, y)`: onde está agora um ponto do desenho parado. Os raios verde e azul saem os dois da joia da coroa.

Sem WebGL, `criaKing` devolve `null` e o King de antes continua. Com "menos movimento" ligado no aparelho, também fica o de antes, que já sabe ficar quieto.
