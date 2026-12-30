# TESTE · slot dentro da roleta

> **É só um teste, pedido pelo dono em 23/12/2026.** Não é a prévia, não é a oficial e não é tarefa aprovada. Nenhuma IA deve levar isto para `preview` ou `main` do jogo sem o dono pedir.

O jogo é a prévia de 26/12/2026 (commit `70f4e0d`: a oficial de 25/12 mais a aba Escolhas), com as mesmas regras, bis, vilões, troca, escudo, SURE WIN, saldo de teste e efeitos. Até 26/12 a base era `bd7bcdd`, que ainda não tinha a cena azul do escudo nem a troca verde nova. A primeira versão do teste partia da V-109. Muda o formato: os rolos ficam dentro da roleta, como em [arte/referencia-do-dono.webp](arte/referencia-do-dono.webp). Desde 26/12 muda também o jeito de abrir os lugares, que era por saldo e aqui é pelo passaporte ([PASSAPORTE.md](PASSAPORTE.md)). Resultado: [como-ficou.webp](como-ficou.webp).

## Isolamento

- Nada fora desta pasta foi alterado. O build da prévia e o da oficial não leem `testes/`.
- `montar.mjs` extrai essa versão para `work/slot-na-roleta/` (ignorado pelo Git) e aplica as mudanças nessa cópia.
- O saldo de teste usa chave própria (`kingRico.teste.slotNaRoleta.v1`). Não há Firebase.
- O commit é fixo: mudanças novas na prévia não entram aqui sozinhas.

## Rodar

```
node testes/slot-na-roleta/montar.mjs
python3 -m http.server 4181 -d work/slot-na-roleta/site
```

Refazer um fundo (Python com bpy, numpy, opencv, pillow, scipy e scikit-image; `montar.mjs` antes, porque a receita vem da base):

```
export ORIGEM=$PWD/work/slot-na-roleta/jogo/art-source/scenes SAIDA=/tmp/pecas
python $ORIGEM/run.py bank cloud && python $ORIGEM/run.py paris monument    # também new-york: monument
python testes/slot-na-roleta/arte/pecas.py paris frame arco city city_off       # peças de cada lugar: ver fundos.py
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas paris
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas luzes
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas enfeites    # barquinhos, peixes, tsurus, fumaça, cometa, panda (pede pecas.py great-wall panda) e caravana (pede run.py egypt camel)
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas acenos      # as patas dos maneki-neko e a Skytree em azul (pede pecas.py fuji neko_e neko_d skytree skytree_azul)
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas festa       # a bandeira da França
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas ganges      # o barco, a lamparina e as chamas do muro (pede pecas.py taj-mahal barco)
python testes/slot-na-roleta/arte/letreiro.py testes/slot-na-roleta/arte/cenas                      # as lâmpadas de Dubai, a partir de novos.mjs
```

Por último, em qualquer cena refeita (as de `fundos.py`, as pintadas e o parque), acender os círculos do piso. O script lê a pintura sem luz e grava a acesa no lugar dela:

```
python testes/slot-na-roleta/arte/luz/aros.py paris=testes/slot-na-roleta/arte/cenas/roda-paris.webp    # a pintura nova, uma vez só: passar de novo acenderia duas vezes
python testes/slot-na-roleta/arte/luz/aros.py                                                            # as quinze de 29/12, a partir das pinturas sem luz guardadas no histórico
```

Depois dos círculos, `chao.py` leva o chão do lugar e os pilares até o terceiro aro. Ele lê as pinturas acesas do commit `ANTES`, no alto do arquivo, e grava em `arte/cenas/`; cena refeita entra com o caminho dela, como em `aros.py`:

```
python testes/slot-na-roleta/arte/luz/chao.py                                                            # os quinze, uns 10 s cada
python testes/slot-na-roleta/arte/luz/chao.py paris=testes/slot-na-roleta/arte/cenas/roda-paris.webp    # a pintura nova já acesa, uma vez só
python testes/slot-na-roleta/arte/luz/agua.py                                                            # depois, a cor da água do Taj Mahal e do Mediterrâneo sem os risquinhos pintados
```

O Parque Real não passa por `fundos.py`. **O que está no site é o da V-82** (castelo com vitrais, jardins e uma cachoeira à esquerda), que chegou pronto em `arte/cenas`; a receita dele não está aqui. O que segue descreve o parque pintado que ficou guardado em `arte/parque/gerada/` como alternativa, e rodar `gerada.py` na pasta das cenas apaga o do site.

O parque guardado é uma **pintura de gerador de imagem** (dono: "vc fez um castelo inteiro em 3d", "quero que vc faça a imagem"), feita aqui mesmo por um modelo aberto, o FLUX.2 klein (Apache 2.0, uso comercial liberado), sem conta, sem custo e sem mandar nada para fora. As fontes estão em `arte/parque/gerada/`: a cena pintada, já com o carrossel vazio; a moldura do jogo com o vão transparente; os recortes do castelo e da barra da lona; os pedidos e a imagem de partida. Trocar a pintura é trocar `cena.webp`, refazer os dois recortes, medir de novo janelas e lâmpadas no alto de `gerada.py` e rodar:

```
python testes/slot-na-roleta/arte/parque/gerada.py testes/slot-na-roleta/arte/cenas [/tmp/cavalos]                # veste a cena, recorta e grava as peças do jogo (com a pasta, refaz também a folha dos cavalos)
```

Como pintar outra está no alto de `arte/parque/pinta.py`: de dois a cinco minutos por imagem neste computador, sem placa de vídeo. A cena anterior, modelada em três dimensões e fotografada com uma luz só, serviu de imagem de partida e ainda faz a moldura, o piso e a volta dos cavalos. A segunda medida é a densidade: 2.5029 fotografa a cena com o dobro da largura que o jogo carrega (2160 pontos), e a redução no fim limpa o traço. A cena inteira leva uns seis minutos em quatro núcleos e a volta dos cavalos, um e meio; com 1.25 e 8 amostras sai um rascunho.

```
python testes/slot-na-roleta/arte/parque/cavalo.py /tmp/cavalos 2.5029 24                                         # os 48 rumos do cavalo, cada um no lugar dele na volta
python testes/slot-na-roleta/arte/parque/quadro.py /tmp/parque 2.5029 24 moldura mascaras piso cena junta         # cada parte e o quadro pronto
python testes/slot-na-roleta/arte/parque/jogo.py /tmp/parque 2.5029 /tmp/cavalos /tmp/parque-em-3d                 # as peças da versão em três dimensões; na pasta das cenas elas apagariam a pintura nova
```

Londres também é pintada, do mesmo jeito. Em `arte/londres/gerada/` estão a cidade com sol manso (`cena.webp`) e as outras horas, feitas a partir dela (`forte.webp`, `ocaso.webp`, `noite.webp`, `chuva.webp`, `aurora.webp`; a noite junta duas pinturas, as janelas acesas de uma e o calçamento seco da outra, com o céu mais fundo e estrelas), a parte de baixo da coluna, as nuvens em fundo preto, os quatro retratos da roda-gigante, os recortes (`frente.png`, `coluna.png`), o piso, os pedidos e a imagem de partida. O gerador pôs um prédio no lugar da roda-gigante e ponteiros parados no Big Ben: `gerada.py` tira os dois, põe cada hora exatamente em cima da cena de sol (o gerador devolve a imagem uns pontos mais aberta a cada vez), continua o calçamento até o piso na mesma perspectiva, acende o 30 St Mary Axe e grava tudo o que o jogo carrega:

```
python testes/slot-na-roleta/arte/londres/gerada.py testes/slot-na-roleta/arte/cenas
```

A roda-gigante é o London Eye, visto de frente, e é a única peça de Londres em três dimensões, porque gira de verdade: 32 cabines, aro em treliça, cabos e pernas em A. `roda.py` (Python com bpy) tira os quatro retratos, a parte que gira e a que fica parada, de dia e acesa; `gerada.py` põe a parte parada na pintura e faz as peças que giram:

```
python testes/slot-na-roleta/arte/londres/roda.py /tmp/roda 220                # quatro PNG, uns 15 s cada; guardar em gerada/ como webp
```

Nova York segue a mesma receita e o mesmo relógio do dia (`cidade`, em `vida.mjs`). Em `arte/nova-york/gerada/` estão o porto com sol manso (`cena.webp`), as outras horas, os dois barcos em fundo verde, de dia e acesos, o pedestal das colunas, os recortes, o piso, os pedidos e a imagem de partida. `gerada.py` alinha as horas, ilumina as colunas com a luz medida em cada uma (`ilumina`; as cores estão em `HORAS`), desce as colunas até o piso, acende o pedestal da Estátua à noite, separa as janelas que acendem e apagam, tira a luz da coroa do Empire State e solta os barcos do fundo:

```
python testes/slot-na-roleta/arte/nova-york/gerada.py testes/slot-na-roleta/arte/cenas
```

O Egito também (`arte/egito/`), com uma hora a menos: lá não chove (dono, 29/12). Sem a pintura da chuva, `cidade` usa o relógio `SEM_CHUVA`, em que a noite vai direto até o amanhecer. O piso é o de sempre, desenhado sem as colunas (`piso.webp`), e só a base delas foi pintada à parte (`coluna.webp`); `gerada.py` mede a luz do mármore em cada hora e aplica na base. O desenho da Esfinge é um só em todas as horas (`mesma_esfinge`): da pintura de cada hora vem só a luz dela. A caravana sai de `gerada/caravana.webp`, que `enfeites` faz, e ganha volume e a versão da noite:

```
python testes/slot-na-roleta/arte/egito/gerada.py testes/slot-na-roleta/arte/cenas
python testes/slot-na-roleta/arte/luz/aros.py egypt=testes/slot-na-roleta/arte/cenas/roda-egypt.webp      # acende os círculos do piso, uma vez só
```

O passo `enfeites` grava também a bandeira do dragão (`arte/bandeira.py`).

Rio, Mediterrâneo, Dubai, Sydney, Lua e Espaço não existem na prévia. A receita inteira é daqui (`arte/novas/` e `arte/fundos_novos.py`), chamada pelo mesmo `fundos.py`, que também grava as medidas deles em `novos.mjs`:

```
python testes/slot-na-roleta/arte/pecas.py rio cristo corcovado pao cidade guardasol cadeira arcos bonde bondinho frame
python testes/slot-na-roleta/arte/pecas.py mediterranean coliseu acropole pinheiros veleiro frame
python testes/slot-na-roleta/arte/pecas.py dubai atlantis khalifa khalifa_on vela predios palmeiras frame
python testes/slot-na-roleta/arte/pecas.py sydney opera ponte balsa placa vulto parado pulando frame
python testes/slot-na-roleta/arte/pecas.py moon modulo jipe roda astronauta bandeira frame
python testes/slot-na-roleta/arte/pecas.py space foguete estacao frame
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas rio mediterranean dubai sydney moon space
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas novos       # o que se mexe nos seis: precisa das peças de todos, ou diga o lugar depois de novos
```

Refazer uma música (Python com numpy e scipy, `apt-get install fluidsynth musescore-general-soundfont` e a libmp3lame):

```
python testes/slot-na-roleta/musica/gravar.py /tmp/som fuji london      # sem lugares, grava as quinze (alguns minutos)
cp /tmp/som/roda-*.mp3 testes/slot-na-roleta/musica/faixas/
```

Se mudar o andamento ou o número de compassos de uma partitura, ajustar a linha dela em `MUSICAS` (`musica.mjs`), que diz onde a volta fecha.

Peças que só existem no teste (`pecas.py <lugar> <peças>`): egypt `piramides esfinge`; paris `arco city city_off`; new-york `monument veleiro balsa`; fuji `frame carpa neko_e neko_d skytree skytree_azul`; great-wall `monument panda`; taj-mahal `irmas muro barco`; moscow `pinheiro kremlin giro` (este último filma a catedral girando, uns 6 minutos) e a catedral da prévia redesenhada de perto (`monument monument_off`). Com `HI=.5` sai um rascunho em poucos segundos; nos gatos, `HI=1 PASSO=1` é o rascunho e `PASSO=.5` é a final; na Esfinge, `HI=1 PASSO=.5` é o rascunho e a final sai sem nenhum dos dois (cerca de um minuto).

## Arquivos

| Arquivo | O que é |
|---|---|
| `roda.css` | lugar, tamanho e moldura; tudo parte de `--tr-x` e `--tr-y`, o centro da roda |
| `vizinhas.mjs` | pedaços de peça nas pontas das fitas |
| `conferir.cjs` | mede centro, fitas, simetria, luzes e repetição em seis telas |
| `roda.mjs` | papel e aro da slot, centralização, ponteiro, contadores em arco |
| `vaivem.mjs` | o vai e vem da roda no giro e a freada |
| `zoom.mjs` | o pulinho do King em cada momento da rodada; o zoom da roda e da slot está em `roda.css` |
| `king-animado.mjs`, `king-animado.test.mjs` | o King que se mexe por peças, no lugar das 12 imagens, e a troca entre ele e o de antes; ver "King animado" |
| `medalhoes.mjs`, `avisos.js` | os medalhões da trinca, da troca e da defesa e os aros de aviso dos vilões, como estão na V-101 do site |
| `minis.cjs`, `arte/minis/` | fotografa os cenários daqui para o botão de fundo; rodar de novo quando um cenário mudar |
| `agua.mjs` | a água que anda em Nova York, no Taj Mahal, no Mediterrâneo e em Dubai |
| `vida.mjs` | o que se mexe só aqui: o carrossel, os fogos e as janelas do parque, o Egito com a caravana, as tochas e a luz que muda de cor nas pirâmides, dois barquinhos, a Skytree, os maneki-neko, os tsurus e os peixes do Japão, o cometa do Taj Mahal, a neve, as estrelas e as luzinhas de Moscou, as bandeiras da Muralha e de Paris e, em Londres, as nuvens, a chuva, a roda-gigante e o relógio |
| `arte/parque/` | o Parque Real: `paleta.py` (todas as cores da cena e as luzes, separadas em onde a cor é forte e onde ela descansa), `oficina.py` (ferramentas e câmera), uma receita por peça (`castelo`, `carrossel`, `cavalo`, `praca`, `moldura`, `piso`, `ceu`), `luz.py`, `quadro.py` (fotografa e junta) e `jogo.py` (tira dali o que o jogo carrega). O parque do site é outro, o da V-82; aqui ficam também o pintado: `pinta.py` (o gerador de imagem), `gerada/` (o que ele pintou, a moldura e os recortes) e `gerada.py` (encaixa no jogo) |
| `arte/king/` | três graus de King de pelúcia; o dono viu e escolheu deixar o King como está (28/12), então não entra no jogo |
| `arte/londres/` | Londres pintada: `gerada/` (as pinturas, os retratos da roda-gigante, os recortes e os pedidos), `roda.py` (a roda-gigante) e `gerada.py` (encaixa no jogo) |
| `arte/pecas.py`, `arte/fundos.py` | fundos dos outros sete lugares da prévia para a roda: peças do Blender e composição |
| `PASSAPORTE.md` | o passaporte que abre os lugares: regras, curva de 15 lugares e umas 150 horas, medidas e capa |
| `passaporte.cjs`, `passaporte.mjs`, `passaporte.css`, `carimbos.mjs`, `passaporte.test.mjs`, `curva.mjs`, `arte/passaporte/` | regras, tela, carimbos, testes, simulador e arte do passaporte |
| `POR-QUE-FUNCIONA.md` | o que os cenários de nota 9 e 10 têm em comum, com medidas, e a lista para passar antes de mostrar um cenário |
| `so-a-arte.cjs`, `arte/medir.py` | a foto da arte sem King e roda, e as contas dessa análise |
| `arte/letreiro.py` | as lâmpadas de Dubai em três levas prontas |
| `arte/fundos_novos.py` | composição do Rio, do Mediterrâneo, de Dubai, de Sydney, da Lua e do Espaço |
| `arte/terra.py`, `arte/saturno.py` | a Terra vista da Lua, com os continentes de verdade, e Saturno, com os anéis na medida de verdade |
| `arte/simbolos.py`, `arte/padrao.py`, `arte/regua.py` | as dez peças da slot: desenho, direção de arte comum e medidas |
| `arte/traco/` | capa, baú, moedas, escudo e esmeralda em curvas, no traço da coroa (até a V-77; ver "Símbolos em relevo") |
| `disco.txt` | o desenho do disco da roleta que entra em `royal-wheel.mjs`: casas com reflexo, divisórias de ouro com pino e borda |
| `inteiro.mjs` | acusa se o site pede arquivo que não existe; a montagem roda sozinha, e quem mexe direto no `gh-pages` roda antes de publicar |
| `arte/luz/` | feixes de luz da vitória (`luz.py`), a luz dos círculos do piso (`aros.py`), o chão e os pilares até o terceiro círculo (`chao.py`) e a cor lisa da água (`agua.py`) |
| `arte/pecas/`, `arte/symbols-v7.webp` | as dez peças prontas |
| `arte/novas/` | peças que a prévia não tem, uma receita por lugar; `mexico.py` é um rascunho que ficou fora do jogo |
| `arte/bandeira.py`, `franca.py` | peças que se mexem, desenhadas quadro a quadro ou em camadas de luz |
| `arte/egito/` | Egito pintado: `gerada/` (as pinturas, o piso, o pé da coluna, os recortes e os pedidos) e `gerada.py` (encaixa no jogo) |
| `arte/nova-york/` | Nova York pintada: `gerada/` (as pinturas, os barcos, os recortes e os pedidos) e `gerada.py` (encaixa no jogo) |
| `arte/cenas/` | o que `fundos.py`, `londres/gerada.py` e `nova-york/gerada.py` geram, mais o parque da V-82, com os círculos do piso acesos por `luz/aros.py` e o chão levado até eles por `luz/chao.py`, e o jogo carrega: cenas, luzes, recortes e medidas |
| `musica.mjs` | toca a música do lugar que está na tela; entra no lugar de `ui/park/circus-music.js` só nesta cópia |
| `musica/partituras.py` | as quinze partituras, em texto: notas, acordes e batidas |
| `musica/banda.py`, `mesa.py`, `tambores.py`, `gravar.py` | instrumentos gravados, mesa de som, tambores e sinos com a altura mudada, e a gravação em MP3 |
| `musica/faixas/` | os quinze MP3 que o jogo carrega, um de cada vez |
| `presente.mjs`, `daily-reward.test.mjs` | presente do dia: valor de cada dia, sequência e testes |
| `sessao.mjs`, `sessao.test.mjs` | contas do contexto da sessão: tamanho da festa, suspense, humor do King, embalo e ritmo. Sem tela e sem acesso ao sorteio |
| `festa.mjs`, `festa.css` | o que a tela e o som fazem com essas contas |
| `efeitos.mjs`, `efeitos.test.mjs` | o que saiu ou mudou na base pelas regras dos efeitos, e o teste que as guarda |
| `roleta.css` | o que entrou direto no site montado entre a V-60 e a V-63: ponteiro, slot ampliada até a última trinca, folga de 5 px em volta das peças, movimento reduzido. As trocas de código dessas versões estão num bloco só de `montar.mjs`. Mexer no site montado sem trazer para cá faz a próxima montagem apagar |
| `arte/botoes/` | desenhos do SPIN, do − , do +, do botão do Garantido e do visor de prêmio, em SVG, como estão no site desde a V-115 |
| `desempenho.patch` | os ajustes de peso da V-107, aplicados por último e sem tolerância: só as peças à vista ficam na fita, a tela não é medida a cada partícula, os sons se preparam nos intervalos e o saldo anda uma vez por quadro. Se a base mudar, a montagem para nele e o arquivo tem de ser refeito |
| `VERSOES.md` | todas as publicações do teste, contadas desde a primeira; o número da linha do alto aparece no menu, ao lado de "TESTE". Some uma linha antes de publicar |
| `montar.mjs` | copia a base, aplica as trocas e gera o site com caminhos relativos e o `?v=` de cada arquivo tirado do conteúdo final |

## King animado

Pedido do dono em 30/12: "Sim, coloca o king animado no teste da roleta". É o King aprovado, o mesmo desenho, cortado em peças e movido por código; as peças e as regras de movimento estão em [`testes/king-em-camadas`](../king-em-camadas/LEIA-ME.md). `montar.mjs` copia de lá e liga no jogo.

- **Abre por padrão.** Na aba Escolhas, o grupo King troca entre "King animado" e "King de antes", e a escolha fica guardada no aparelho. Quem fica no animado não baixa as 12 imagens do outro.
- **Quem manda nele é o jogo de sempre** (`KingRico.dc.html`): humor, embalo e a parada de cada fita chegam pelas mesmas chamadas. `king-animado.mjs` só desenha.
- **Suspense:** quando a última fita acende, ora ele se debruça sobre ela, ora rói a unha. Com dois vilões é sempre a unha, e ela continua enquanto o vilão estiver na tela. No ritmo rápido ele se apressa, para a mão chegar à boca antes de a fita parar.
- **Os raios verde e azul** saem da joia do cajado e da coroa onde elas estiverem naquele quadro.
- **Fica o de antes, sozinho:** sem WebGL, com "menos movimento" ligado no aparelho, sem a folha de peças, ou enquanto o celular estiver sem a placa de vídeo. Se o jogador pedir o animado e não der, a aba Escolhas diz o motivo.
- **Peso:** parado ou olhando as fitas, 30 quadros por segundo; reagindo, até 60. Se a conta de um quadro passar de 5 ms no aparelho, fica nos 30. Baixa 144 KB no lugar de 745. Aqui a conta de um quadro leva meio milésimo de segundo; **em celular de verdade não foi medido.**

## Regras dos efeitos

Pedido do dono em 29/12: "tem tanto efeito visual, acho que tem uns meio ?? Organiza isso tipo com regras claras, se algum sobrar tudo bem a gente tira". Efeito novo só entra se couber nas sete regras; `efeitos.test.mjs` e `conferir.cjs` guardam as que dão para medir.

1. **Todo efeito diz uma coisa:** o que aconteceu, com qual peça ou quanto valeu. Se não diz, sai.
2. **Uma cor, um recado:** rosa é trinca, verde é joia, azul é escudo, vermelho é vilão, dourado é prêmio.
3. **Uma estrela por momento.** O resto da tela ajuda ou fica quieto.
4. **A festa é do tamanho do prêmio.** Cada degrau tem uma coisa que o de baixo não tem, e o embalo não pula degrau.
5. **A luz fica atrás das peças** e nunca tapa número da roda nem visor. O raio do King é a exceção, e acaba na peça que ele muda.
6. **Nada acontece duas vezes** para o mesmo acerto.
7. **Tela parada é calma:** só as peças e o King se mexem na máquina. O que se mexe no cenário, como o fogo atrás do castelo, é do lugar.

| Momento | Estrela | Quem ajuda | O que saiu na V-121 |
|---|---|---|---|
| toque no SPIN | a onda dourada que sai do botão | a slot salta, os números encolhem, o King pula | duas bolas de luz por cima das peças, oito estrelinhas atrás da onda, um brilho na moldura que não aparecia |
| suspense (quase trinca) | a última fita: dourada quando falta uma peça para a trinca, vermelha quando falta um vilão | o par, num dos quatro jeitos, e o King animado, que se debruça sobre a fita ou rói a unha | nada; a fita vermelha, que não acendia desde a V-116, voltou na V-122 |
| trinca | as três peças no medalhão | o risco que liga as três, o papel picado por trás delas (saiu na V-121 e o dono pediu de volta na V-122), a slot cresce, o King festeja | faísca correndo sem fim no risco |
| SUPER, MEGA e MAX | o letreiro | explosão e papel picado; em MEGA e MAX, feixes de luz, fogos e chuva de moedas | os quatro fogos que abriam por cima dos números foram para o céu |
| joia e escudo | as peças que mudam | medalhão da cor e o raio do King, que agora para nelas | o raio passava direto e apontava para a coluna errada |
| número da roda | a casa sorteada | o ponteiro; se multiplica, o número voa até o visor | nada |
| total | o visor e as moedas | um clarão, a luz que percorre a roda, o King | clarões repetidos, brilho extra da moldura, onda nas peças, fogos pequenos no céu, tremida da slot e oito bolinhas antigas no prêmio grande |
| tela parada | as peças em onda e o King, um de cada vez | | fogos no céu sem prêmio |

O código da base que mudou por causa destas regras está em `efeitos.mjs`.

## Apresentação × motor

Pedido do dono em 27/12: "não altere a matemática da engine, apenas a apresentação". O motor (`director.mjs`, `round.mjs`, `cascade.mjs`, `model.mjs`, `browser-wallet.mjs`) sorteia e paga; `sessao.mjs` e `festa.mjs` só leem o que ele já confirmou. `sessao.test.mjs` falha se um lado passar a usar o outro.

| O que o jogador vê | Quem decide | De onde vem |
|---|---|---|
| peças, trincas, número da roda, prêmio, joia, escudo, vilão, carimbo | motor | recibo da carteira |
| tamanho da festa | apresentação | prêmio ÷ o que o giro custou (no Garantido, 5 apostas; no giro grátis, a aposta) |
| suspense na última fita | apresentação | só as duas primeiras fitas: dois pares ligam sempre; um par, depois de dois giros sem suspense (`ESPERA`) ou nos quatro primeiros giros da volta. A última fita nunca é consultada. Medido em 9 mil giros do motor: 35,5% dos giros sem prêmio, e nunca mais de seis giros seguidos sem ele. O teste refaz a conta em 1.400 giros e exige de 31% a 40% |
| cara de cada suspense | apresentação | um desenho, um som e um movimento de câmera por jeito. **Estrelas:** a última fita em ouro, estrelas subindo por ela, câmera macia. **Traço:** o risco sai do par e fecha uma mira na casa que falta, câmera de uma vez só. **Pulsa:** par e última fita batem em ouro no mesmo compasso (era rosa até a V-122; dono, 29/12: "esse rosa aí não gostei, muda para amarelo/dourado"), câmera um degrau por batida. **Lupa:** o par cresce, o resto encolhe, câmera devagar até a fita parar. Com dois vilões iguais no par, a última fita fica vermelha nos quatro jeitos: é aviso de perigo, e não de prêmio. É raro: medido em 4.200 giros do motor, 1 em cada 200; na aba Escolhas, o botão Vilão mostra. A cor fica sempre atrás das peças; vermelho é só dos vilões |
| qual dos quatro suspenses | apresentação | os dez últimos giros: fase seca pede pulsa e lupa, fase boa pede estrelas e traço. Nunca repete em seguida |
| reação do King | apresentação | tamanho do prêmio e quantos giros seguidos sem prêmio ou com prêmio. Quando volta só parte, um de três jeitos, sem repetir em seguida. No primeiro giro sem prêmio ele suspira, dá de ombros ou balança a cabeça e pisca; no segundo e no terceiro, observa, dá de ombros ou se anima para o próximo (`SUSPIROS`), também sem repetir |
| recepção (volta e pausa) | apresentação | abrir o jogo, ficar 1 minuto fora ou 3 sem girar: o King acena (menos no último caso) e as peças fazem uma onda. Por quatro giros (`CHEGADA`) um par já liga o suspense e ele dura perto do máximo, o King sorri, responde ao giro sem prêmio com `ACOLHE` (anima, pisca, torce) e festeja um degrau acima, e o embalo sobe 1,7 vez mais rápido e quase não cai |
| tela parada entre os giros | apresentação | 1 segundo depois do giro as peças fazem uma onda; daí em diante King e peças se alternam, cada vez mais espaçados (`PAUSAS`), e em cerca de um minuto tudo descansa. Três rumos de onda e quatro gestos do King, sem repetir em seguida; com o embalo quente os gestos são os mais animados e no topo ele ginga. Não roda no automático, durante o giro, nem com menu ou passaporte aberto |
| sorriso e ginga do King (embalo) | apresentação | prêmios e giros seguidos; perde metade em 20 minutos parado |
| vigor da festa (embalo baixo × alto) | apresentação | o embalo no momento do prêmio (`vigor`). Frio é a festa de sempre, nunca menor. Morno: números da roda pulando atrás da luz, mais moedas. Quente: duas luzes e duas voltas na roda, King um degrau acima e com dois pulos inteiros (`tom.bis`). Topo: três luzes na roda, 2,7 vezes mais moedas num jorro mais aberto (14 viram 38, teto de 44), King pulando até 1,85 vez mais forte. O embalo só aumenta o que a festa já tem; nunca dá a ela o que é do prêmio maior. As moedas a mais são só desenho: o valor creditado é o do recibo |
| duração do giro e das cenas (ritmo) | jogador, no menu | `RITMOS` em `sessao.mjs`; o rápido são os tempos de sempre |

| Festa | Voltou, sobre o que foi pago | O que acontece |
|---|---|---|
| `minima` | menos de 0,5 | número e um toque baixo |
| `parte` | de 0,5 a menos de 1 | visor azul em vez de rosa, por perto de 2 segundos (ou até o próximo giro), duas notas calmas, piscadela do King; sem clarão nem raios |
| `normal` | de 1 a menos de 3 | um clarão, moedas voando até a carteira, a luz que percorre a roda e o King contente |
| `maior` | de 3 a menos de 10 | mais feixes de luz curtos atrás da roda, acorde e pulo do King |
| `maxima` | 10 ou mais | mais feixes de luz na tela inteira, fogos, chuva de moedas, fanfarra e dança do King |

**Faixa de 0,5 a menos de 1 no giro comum.** O tamanho da festa já é calculado pelo custo de qualquer giro, então ela apareceria sozinha. Ela não aparece porque o motor não paga isso: em 12 mil giros comuns simulados em 27/12, o menor prêmio foi 1 aposta. Criar esse prêmio seria mudar o motor.

**Automático.** O intervalo entre giros é o do ritmo escolhido e não acelera com a sequência.

No giro comum todo prêmio cobre a aposta (regra do dono), então `minima` e `parte` só aparecem no Garantido.

## Diferenças em relação à prévia

- **King (dono, 24/12):** espia por trás do topo da roda, no lugar do letreiro. A troca sai do cetro dele, como na prévia.
- **Fundos próprios (dono, 24/12):** a roda redonda deixa mais fundo à vista que a máquina quadrada: os dois lados do King e os cantos de baixo. Nos lugares da prévia o monumento cresceu e foi para a direita, a segunda peça cresceu à esquerda, e o que se mexe acompanha cada uma pelos números de `GRUPOS`.
- **O piso do jogo começa no terceiro aro de luz (dono, 30/12: "só deixa os 3 aros, os pilares laterais por trás disso", "o fundo precise continuar para ocupar o espaço que vai ficar livre", "a máquina e contadores não tocarem o piso"):** vale no lugar da regra de 24/12, em que o piso ia até atrás da máquina. `arte/luz/chao.py` faz isso na própria pintura, então não pesa no celular:
  - O chão de cada lugar continua até o aro na mesma perspectiva: laje e calçada seguem a linha de fuga, água e areia são a mesma textura vista mais de perto, terra e neve levam ondulações baixas. Nada é esticado.
  - O pilar repete o próprio desenho (`VOLTA`) até passar por trás do aro, sem esticar nada, e o pé não aparece (dono, 30/12: "o pé dos pilares laterais inclusive pode estar escondido"). O poste de Paris some do mesmo jeito. As janelas acesas de Paris, Moscou e Nova York se repetem junto.
  - **Água anda (dono, 30/12: "água sem se mexer não existe"):** em Nova York, no Taj Mahal, no Mediterrâneo e em Dubai, `agua.mjs` lê a própria pintura e faz as ondas virem do horizonte até o aro, largas perto e finas longe, com o reflexo balançando no lugar dele. Em Nova York ela troca de cor com a hora e recebe pingos na chuva. Corre a 30 quadros por segundo na placa de vídeo, pesa uns 6 MB, desce a resolução em celular que não acompanha e se desliga ao trocar de lugar. Sem WebGL, ou com movimento reduzido no aparelho, fica a pintura parada, que está embaixo. Lugar novo com água entra com uma chamada: onde os pilares acabam, onde a água começa e a altura do horizonte.
  - Em Londres, Nova York e no Egito cada hora tem a folha do chão dela (`roda-chao-*.webp`), com os pilares na mesma luz. As folhas só com os pés (`roda-pillar-hours.webp` e `roda-column-hours.webp`, que os `gerada.py` ainda gravam) saíram do jogo: servem de entrada para `chao.py`.
  - Roda, slot, contadores, King e +1.000 sobem 12 pontos (`--tr-elevacao`), e o visor fica solto no vão, com 12 pontos ou mais até o aro. Nada do conjunto encosta no piso, nem no maior salto; `conferir.cjs` mede. Mais que isso encosta a coroa no passaporte. Os tamanhos e os zooms não mudaram.
- **Regras do dono para as cenas (24/12):** toda peça pisa num chão visível, nunca em nuvem nem em gramado grande; construção de traço simples no lugar de bicho ou boneco complicado; figura viva só pequena e longe; o que está longe de quem olha fica pequeno; partir do que já está bom na prévia.
  - Parque Real, que até 27/12 se chamava Circo Real (dono, 26/12: "o parque tem que ficar mais disney"; 27/12: "um pouco menos colorida", "muita informação na tela", "feito mais como uma imagem", "super profissional AAA" e "o mais leve possível que abra em todo celular"; ao ver essa versão, no mesmo dia: "ficou muito sem cor", "escolher onde ter cor e onde não ter, como deixar bonito"; e depois: "quero que vc faça a imagem"). No site está o da V-82; o descrito aqui é o pintado que ficou guardado: uma pintura de gerador de imagem, ao pôr do sol, com pouca coisa e a cor em lugar escolhido. Cor viva no telhado azul-real, na lona vermelha e creme, na cortina e nas colunas carmim, no céu que vai do violeta ao rosa, no clarão dourado atrás do King e no que está aceso; muro de marfim, praça lisa que reflete as luzes, colinas de um tom só e piso ameixa escuro deixam o olho descansar. À direita, o castelo de conto de fadas, com torres de telha azul e fio de ouro, janelas acesas e o portão iluminado por dentro. À esquerda, o carrossel de uma lona só, com um tambor de ouro no meio e seis cavalos de porcelana branca, sela vermelha e manta azul. Entre os dois, a claridade do poente atrás do King; na frente, colunas lisas com anéis e pé de ouro, a cortina e o piso de losangos quase da mesma cor, com os quatro aros no mesmo lugar dos outros cenários.
    - O que se mexe: os cavalos dão a volta em 15 s, algumas janelas do castelo, o portão e as lâmpadas do carrossel mudam de brilho devagar, e de seis em seis segundos um fogo de artifício abre atrás das torres. Os cavalos são os fotografados em três dimensões, cada um no lugar dele, com a sombra da lona e a distância certas, e giram dentro do carrossel que o gerador pintou vazio (`parque` em `vida.mjs`, medidas em `parque.mjs`).
    - Peso: 268 KB para baixar, com tudo o que se mexe (a versão em 4K tinha 1,2 MB), e uma pintura só na memória. As contas e o que elas ensinaram estão em [POR-QUE-FUNCIONA.md](POR-QUE-FUNCIONA.md).
    - O castelo é desenho nosso: o da Disney é marca registrada e este jogo vai ser publicado, por isso não copiar as torres, o relógio nem o arco de luz dele, nem pôr personagem ou orelhas de rato.
  - Egito: a Esfinge fica à esquerda, ao fundo, menor que as duas pirâmides, com o pé da base atrás de uma duna e o rosto no vão entre a coluna e a pirâmide (dono, 25/12). O toucado azul e dourado, a serpente e o colar verdes são os da prévia; o rosto é só em tons da pele, com olho castanho e sobrancelha fina, sem preto nem branco (dono, 24/12). Desde 29/12 a cena é pintada em cinco horas do dia, sem chuva ("no egito nao chove"): as pirâmides acendem à noite, em ouro, azul e esmeralda, a ponta da grande brilha, e as tochas ficam presas nas colunas. Um grupo de quatro, menor que ela, atravessa a tela da esquerda para a direita, atrás do King, e o deserto descansa uns 15 s antes do próximo. De noite o grupo fica azul de luar e o guia leva uma lanterna.
  - Paris: Arco do Triunfo de frente para o King, com a bandeira da França pendurada na vertical no vão dele, balançando com o vento (dono, 25/12), e uma rua com calçada, meio-fio e faixa embaixo do Arco e da torre.
  - Nova York (dono, 28/12: "Faça nova york assim como fez Londres"): pinturas de gerador de imagem, o mesmo porto em seis horas do dia, feitas em `arte/nova-york/`, com a arrumação que já era nota 9. À direita a Estátua da Liberdade no pedestal e, longe, o One World Trade Center; à esquerda, do outro lado da água, o Empire State e, mais longe, o Chrysler; no fundo, silhuetas de prédios na névoa. Nas laterais, as colunas art déco. O dia é o de Londres, com os mesmos 108 s.
    - O que se mexe (`novaYork` em `vida.mjs`, medidas em `nova-york.mjs`): com sol, cinco nuvens passam por trás do Empire State e da Estátua; o veleiro e a balsa laranja vão e voltam entre a coluna e a roda, e só no rio, porque os de baixo da máquina saíram. A luz das colunas muda com a hora, de cima até o pedestal. Do pôr do sol ao amanhecer acendem as janelas dos prédios e das colunas (umas ficam acesas, outras acendem e apagam de nove em nove segundos), a tocha e os barcos, e a coroa do Empire State passa do branco dourado ao azul e ao vermelho, como a de verdade. Os fogos sobem só de noite, longe da Estátua, e param antes da chuva.
  - Monte Fuji: dois maneki-neko brancos em pedestais de pedra, em segundo plano na beira do cais, um de cada lado do King, acenando um de cada vez com a pata do lado dele, que sobe acima da orelha. O da esquerda tem detalhes dourados, pretos, vermelhos e rosa, o martelo da fortuna (uchide no kozuchi) de pé ao lado do rosto e o koban na base; o da direita tem verde, azul, amarelo, roxo e prata, o peixe na mão e a bola de cristal na base. O dono trocou o peixe e o martelo de mão pelo contraste das cores e pediu que nada suma da mão deles (24/12). Lá longe, atrás da encosta esquerda do Fuji, a Tokyo Skytree acesa: o miolo passa do roxo ao azul, as lâmpadas piscam e a luz vermelha da ponta respira. No céu, tsurus brancos de papel; no lago, peixes bem pequenos, só à direita. Sem pagode, sem travessa nas colunas, sem baleia e sem lanternas.
  - Muralha: do lado de dentro só há muralha: a parede de tijolo desce até sumir atrás da roda, sem colina, terraço nem jardim (dono, 24/12). Nas torres, nós chineses vermelhos no lugar das janelas marrons; em cada casinha, quatro lanternas vermelhas acesas no beiral e dois leões guardiões pequenos nos cantos; na torre da direita, um panda pequeno come bambu, que nunca sai da pata dele (diminuído de novo em 25/12); duas bandeiras vermelhas com um dragão dourado balançam penduradas em varões, uma na torre do panda e a menor na passagem, viradas uma para a outra (dono, 25/12); as paredes não podem parecer uma só, lisa e reta: as torres têm quinas de pedra clara e a passagem fica na sombra; as fileiras de tijolo seguem na mesma linha de uma parede para a outra (dono, 25/12); no mirante, três monges treinam juntos, com 58% do tamanho (dono, 25/12). Todo caminho chega na torre por uma porta vermelha de pregos dourados e, entre a torre dos monges e a do panda, só uma passagem curta na altura da porta dos monges, com parede inteira embaixo, beiral de pedra clara e ameias. O caminho que descia por ali e o vão embaixo da passagem saíram a pedido do dono (dono, 25/12). As peças novas estão em `arte/novas/great_wall.py`.
  - Taj Mahal: no centro, atrás do King, visto do outro lado do rio (dono, 25/12: "talvez ele no centro fique melhor"). A cúpula fica na frente da lua cheia; os quatro minaretes, dois de cada lado, enchem as laterais, e atrás deles ficam os dois prédios vermelhos de três cúpulas que ladeiam o Taj de verdade. Embaixo, um muro de arenito com uma lamparina acesa em cada arco e o rio, de coluna a coluna, com barcos de toldo listrado e lamparinas de flores que descem a corrente. O cometa passa à esquerda, por trás dos minaretes, e as lanternas de papel sobem nas duas laterais. As colunas são mais rosadas que o mármore, para não se misturarem com ele. Saíram a escadaria do Ganges, o jardim e os ciprestes: eram dois lugares colados por uma margem na diagonal. Sem pavão.
  - Londres (dono, 27/12: "faça Londres com imagem"): pinturas de gerador de imagem, a mesma cidade em seis horas do dia, feitas em `arte/londres/`. À direita o Big Ben e o Parlamento, que acaba atrás do King. À esquerda, longe e com a névoa da distância na frente, o 30 St Mary Axe no meio dos outros prédios de vidro do centro financeiro, sem casas (dono, 27/12: "é grande, mas na imagem ele fica distante", "ele tem outros prédios próximos e não casas"). Embaixo, rua de asfalto com faixa, nunca rio (dono, 24/12): na chuva o asfalto perde quase todo o reflexo para não parecer água. Nas laterais, as torres da Tower Bridge com a bandeira britânica.
    - O dia (dono, 27/12: "sol, aí ir para o pôr do sol, aí de noite, aí chuva, aí amanhece, aí sol em várias intensidades"): numa volta de 108 s, sol manso, sol forte, uma nuvem que passa, sol dourado, pôr do sol, noite, chuva por uns 13 s, amanhecer e sol de novo. Quem abre a cena vê sol. Os horários estão em `HORAS`, em `vida.mjs`.
    - O que se mexe (`londres` em `vida.mjs`, medidas em `londres.mjs`): com sol, cinco nuvens soltas atravessam o céu da esquerda para a direita, cada uma no seu passo; os ponteiros do Big Ben andam; o London Eye gira, apagado com sol e aceso do pôr do sol ao amanhecer, com as cabines em âmbar e o neon correndo no aro (dono, 25/12). Ele fica lá no fundo da cidade, pequeno, com névoa e com luz de coisa distante, atrás dos prédios baixos (dono, 27/12: "mais pra trás", duas vezes, e "diminuir um pouco o brilho"); as pernas dele estão na pintura. Junto com ele acende o 30 St Mary Axe (dono, 27/12): os andares em faixas que sobem em caracol, como no prédio de verdade, com a claridade subindo devagar.
    - Sem travar nem piscar (dono, 25/12): as horas carregam uma de cada vez, segundos depois de a cena abrir (`veste`), e se não chegaram a tempo o dia não escurece naquela volta. Cada hora entra por cima da anterior, que só sai depois de coberta, então nunca há mais de duas pinturas em cena nem um buraco de luz na passagem. A pintura vai até o degrau e, dali para baixo, o piso muda com cor lisa, que não ocupa memória de vídeo. A chuva é riscada gota a gota numa tela pequena (`chuva`).
  - Moscou: a Catedral de São Basílio no centro, atrás do King (dono, 25/12: "deixa o Kremlin no centro da tela"), com as cúpulas abrindo dos dois lados dele. Ao longe, de coluna a coluna, o Kremlin de verdade em tons de fim de tarde: a muralha de ameias, a torre Spasskaya com o relógio à direita e uma mais baixa à esquerda, as duas com a estrela de rubi que brilha devagar. As sete cúpulas giram no próprio eixo, como exaustor eólico, com as torres paradas embaixo, e os ponteiros do relógio andam (dono, 25/12). O giro é o render de verdade, quadro a quadro (`pecas.py moscow giro`), e sai numa tela só (`cupulas` em `vida.mjs`); com movimento reduzido fica a pintura parada. Na praça nevada, um pinheiro de Ano-Novo de cada lado; janelas acesas e um cordão de lâmpadas na mureta da catedral. A neve é riscada floco a floco numa tela só (`neve` em `vida.mjs`): a da prévia pesava 18 MB de memória de vídeo. Saíram o campanário com os três sinos e o morro de neve em diagonal. Sem matrioscas.
- **Seis lugares novos (dono, 25 e 26/12):** entram depois de Moscou, e a volta ao mundo passa a ter quinze lugares.
  - Rio: refeito no mesmo dia porque a primeira versão tinha mata demais ("não temos floresta"). À esquerda, o Pão de Açúcar com um lado quase em pé, dois bondinhos que sobem e descem ao mesmo tempo entre as estações e, na frente, os Arcos da Lapa com o bonde amarelo e a rosa dos ventos no chão da praça. À direita, a praia: a areia, a espuma que vai e vem, cinco guarda-sóis de cores diferentes (os de longe menores), duas cadeiras e a bandeira do Brasil num mastro; o Corcovado e o Cristo ficam pequenos, lá no fundo. O dono mandou tirar o Maracanã, que ficava no lugar da praia, e os sobrados coloridos ao lado do King: no fim dos Arcos o bonde só passa por trás dele. O piso é o calçadão de Copacabana visto de frente (dono, 25/12: "estou de frente para ele e não em cima dele"): as ondas cruzam a tela de um lado ao outro, com a praia atrás. Cada beira é uma fila de meias-luas, e a faixa seguinte repete a mesma beira um raio adiante; por isso o preto e o branco se encaixam, largos na curva e finos na passagem. O desenho foi conferido na dissertação de Tatiana Waintraub sobre essa calçada (PUC-Rio, 2012). Este piso começa um pouco mais perto que os outros (`fundo=1000`), para as faixas de longe não virarem listras finas em tela larga. Árvore nenhuma: o verde é pintura rala no pé dos morros, e só os cantos têm folhas.
  - Mediterrâneo (refeito em 25/12, dono: "melhore o mediterrâneo"): os dois países no mesmo cais, que vai de coluna a coluna, com o mar na frente. À esquerda o Coliseu inteiro, de poucos arcos largos, com um pinheiro-manso atrás do lado quebrado; à direita o Partenon de frente, no alto da escadaria, com as casas brancas de cúpula azul no pé. As duas bandeiras tremulam, um veleiro passa de cada lado e as gaivotas atravessam o céu. Colunas de mármore branco, para não se confundirem com a pedra quente.
  - Dubai (refeito em 25/12, dono: "melhore dubai"; o pedido original era "Burj Khalifa e outra coisa do Oriente Médio, meio cassino, brilhante, noite, luzes, grandioso"): à esquerda, no lugar do palácio inventado, o Atlantis The Palm, com as duas torres e o arco gigante aberto para o céu, janelas acesas e lâmpadas de cassino correndo no arco e nas cornijas; à direita o Burj Khalifa, esguio, com filetes de ouro em pé, recuos em espiral e as faixas escuras dos andares de máquinas, e o Burj Al Arab, o hotel em vela, cujo vidro muda de cor. Uma onda de luz sobe o Burj Khalifa e no fim ele pisca inteiro. No lago, uma fila de jatos dança com uma onda que atravessa a tela por trás da roda, como na Dubai Fountain; holofotes e fogos passam atrás dos prédios. Ouro contra azul-violeta, com turquesa de acento. As lâmpadas vêm prontas em imagem (`arte/letreiro.py`): desenhadas uma a uma em CSS, travavam a abertura (dono, 25/12).
  - Sydney (refeito em 25/12, dono: "melhore sydney"; o pedido original era "Opera de sydney e cangurus"): um lugar só, a baía vista da margem de terra vermelha, que vai de coluna a coluna. A Harbour Bridge atravessa a tela por trás do King, com o pilar de pedra à esquerda, e a Opera House fica inteira à direita, branca contra o azul, com o vidro cor de bronze e o cais de granito rosa. Na margem, à esquerda, a mãe canguru: o filhote sobe na bolsa, ela mexe a orelha, vira o rosto para quem joga e pisca. Três cangurus atravessam pulando de coluna a coluna, por trás dela, da roda e da placa amarela, e dois voltam. A balsa verde cruza a baía nos dois sentidos, um veleiro passa à esquerda e as gaivotas atravessam o céu. As colunas são de aço treliçado azul, como o da ponte, com eucalipto e acácia nos cantos, e o piso é terracota com as telhas em V da Ópera quase no mesmo tom. A mãe também está pintada no fundo (é ela que aparece no menu): com a cena viva, um remendo da própria pintura sem ela (`roda-roo-patch.webp`) a cobre, para não haver orelha dobrada.
  - Lua (dono, 26/12: "o penúltimo é na lua"): à esquerda o módulo lunar da Apollo, com as proporções do de verdade, a escada e a luz que pisca; à direita a Terra cheia de azul, que gira, e embaixo dela o astronauta batendo continência para a bandeira do King, que pula duas vezes, como na Apollo 16. O jipe lunar sai de trás de uma coluna, levanta poeira, some atrás da outra e volta pela mesma trilha. O chão cinza-lilás com crateras vai de coluna a coluna e continua no piso. As colunas são o foguete Saturno V, com o xadrez, as faixas vermelhas e as aletas.
  - Espaço (dono, 26/12: "e o último é no espaço"): Saturno gigante no centro, atrás do King, com os anéis de coluna a coluna, cada um na distância e no tom de verdade; à direita, a Estação Espacial Internacional vista de frente. À esquerda, o foguete vermelho e branco liga, sobe, some no alto e volta a pousar na mesma base, como os de hoje. A lua Titã cruza na frente dos anéis e o Sol bate nos painéis da estação. O convés azul tem quadriculado em perspectiva, e no piso há uma galáxia. As colunas são de ouro liso, com um tubo de luz.
- **Uma música por lugar (dono, 25/12):** quinze músicas de fundo próprias, de 51 a 63 s, que repetem sem emenda. A troca é suave quando o cenário muda; o resto é como na prévia: linha "Música" do menu, volume guardado, baixada no giro e nos dados, pausa com o jogo.
  - Parque: marcha com o tema que o jogo já tinha, clarinete, xilofone, realejo a vapor, trompete e tuba. Egito: alaúde, flauta de cana, cordas e darbuca. Paris: valsa de sanfona e violino. Nova York: big band com suingue. Monte Fuji: shakuhachi, koto, shamisen e taiko. Muralha: flauta, erhu, pipa e gongo. Taj Mahal: cítara, bansuri e tabla sobre o bordão da tanpura. Londres: pífano e caixa, os sinos do Big Ben e metais. Moscou: balalaica, bayan e guizos.
  - Rio: samba, com surdos, caixa, repique, tamborins, pandeiro, agogô e cuíca na frente, cavaquinho e violão de sete cordas atrás, e um coro de "lá, laiá" que responde aos metais. A primeira versão era um choro com a percussão quase muda, e o dono não reconheceu samba nela (25/12). Mediterrâneo: tarantela, canção com bandolim e, na parte grega, bouzouki. Dubai: cordas árabes, alaúde, metais e palmas do Golfo. Sydney: didjeridu e varas de madeira, rabeca, sanfona e banjo. Lua: canção de ninar em celesta, flauta e harpa. Espaço: fanfarra de trompetes e tímpanos que vira disco com sintetizador.
  - As melodias foram escritas para o teste. Só quatro citações: o tema do próprio jogo, no Parque; o toque dos quartos de hora do Big Ben (1793), em Londres; o tema de "Clair de lune", de Debussy (morto em 1918), na Lua; e a chamada que abre "Assim falou Zaratustra", de Richard Strauss (morto em 1949), no Espaço. As obras estão em domínio público no Brasil, os arranjos e as gravações são daqui, e os dois últimos temas foram escritos de memória, sem partitura à vista.
  - Os instrumentos são gravações da biblioteca MuseScore General (S. Christian Collins, a partir da FluidR3 de Frank Wen e Michael Cowgill), com licença MIT e partes em domínio público e CC0: pode ser usada em jogo comercial, mantendo o crédito de `musica/LICENCA-INSTRUMENTOS.txt`.
  - Onde a biblioteca não tem o instrumento do lugar, toca o parente mais próximo: violão com um toque de banjo no alaúde, flauta de Pã na flauta de cana, saltério na balalaica, banjo com saltério na pipa, violino no erhu, flauta no bansuri e na dizi, conga e bongô na darbuca e na tabla, sino de prato bem mais lento no gongo.
  - No Rio, no Mediterrâneo e em Sydney: cavaquinho feito de ukulele e bandolim, surdo de bumbo de concerto afinado mais alto com pele de tom, tamborim de bongô com aro, coro de vozes em "á" e "u" passadas por um filtro que põe o l do "lá" e o i do "iá", bouzouki de viola de doze cordas e saltério, varas australianas de uma clave mais grave, e didjeridu de trompa e sax barítono passados por um filtro que imita a boca mudando de vogal.
- **+1.000 no canto de baixo:** saiu do lado direito do King para o monumento aparecer inteiro. Fica parado embaixo da roda, à direita. É uma regra em `roda.css`, fácil de desfazer.
- **Vãos da roleta:** os mesmos da prévia, com um ×10 só. A imagem do dono tinha três, e isso fazia o ×10 parecer mais comum do que é.
- **Cores:** ×5 rosa e ×10 laranja, como na prévia e nos letreiros MEGA e MAX. Na imagem estão trocadas.
- **O miolo é a slot (dono):** o centro da roda é dividido em três fitas verticais, sem quadrado. As nove peças que valem cabem inteiras no círculo.
- **Proporção da roda, das fitas e das peças (dono, 25/12: "o tamanho das fitas, dos itens nas fitas, do espaço no centro da roleta, da roleta precisa ajustar melhor. Use medição, psicologia de cores, formas, tamanhos"):**
  - Fitas: o círculo inteiro são três fitas da mesma largura, de aro a aro, e mais nada (dono, 25/12: "quero a fita igual em largura" e "essas barras douradas não têm nada a ver, o meio fica só com as fitas"). Duas versões recusadas: um terço da área para cada uma, que estreitava a do meio, e fitas estreitas com chapa dourada nas sobras.
  - Miolo e faixa dos números: raio do miolo de 156 para 169 (17% mais área) e faixa 26% mais estreita, com a permissão dele ("pode estreitar um pouco a área da roleta para crescer um pouco o meio"). O miolo cresce no máximo 4% além da roda, porque dali em diante o aro encosta na sombra dos números; o resto do crescimento é dos dois juntos.
  - Divisa: um filete dourado de 2,4 (era 4,6) com meia sombra mais curta e mais clara (dono, 25/12: "a barra que divide as fitas pode ser mais estreita").
  - Grade: colunas a 100,6 e linhas a 76,2 do centro. Com as fitas de aro a aro, a peça lateral não fica no meio da própria fita: ela sairia do círculo na casa do canto. Fica a 10 pontos da divisa.
  - Luz: o papel é quase branco embaixo de cada peça, porque ouro em cima de bege perdia contraste, e a luz cai em cima e embaixo, onde a peça só passa. Claro é onde vale prêmio. Nenhuma peça escurece (regra do dono).
  - Roda: parada, ela ocupa a largura da tela, até a beira. No giro cresce 6,8% e os doze números continuam inteiros na tela (ver "Tamanho no giro").
  - **Cada número na casa dele (dono, 26/12: "os números na roleta estão invadindo espaços"):** com 33 de corpo eles tomavam quase toda a faixa, e o sorteado saltava por cima do aro, do ponteiro e do King. Agora são 25: com contorno e sombra ocupam dois terços da faixa parada, no meio dela. O sorteado cresce pelo próprio centro e a casa dele acende por dentro, com brilho e raios que param no aro, na slot e nas divisas (`clip-path` em `roda.css`). Folga menor medida em todos os zooms: 6 pontos até o aro, 1,5 até a slot e 21 até a divisa.
  - Papel, fitas e aro andam na mesma camada (`.kr-cabinet-impact`). Com o papel preso à roda, o navegador animava os dois à parte e, por alguns quadros ao abrir e ao fechar, a faixa aparecia no vão entre eles.
  - Etiqueta de prêmio (×2, ×5, ×10): recuada para caber inteira na casa do canto, com 4 pontos ou mais até o aro.
  - Terceira fita: depois do suspense ela piscava vazia por um instante antes de mostrar a peça (`reel-tape.js`). A fita agora espera uns quadros atrás da peça.
  - `conferir.cjs` mede tudo isso. Quem mexer numa medida tem de refazer as outras: roda, miolo, faixa, divisa, coluna, linha e peça dependem uma da outra.
- **Símbolos todos do mesmo tamanho e nenhum passando do limite (dono, 25/12: "aumentar em ~15%", "todos tem que ter o mesmo tamanho" , "todos exatamente do msm tamanho e sem nenhum passar dos limites" e, por fim, "talvez diminuir um pouco para dar mais respiro visual"):** o lado maior da parte pintada mede 66 pontos do palco em todos, nas nove casas (já foi 71). Folga menor medida: 4 até o aro, 10 até a divisa e 10 entre linhas. A etiqueta "×10" do canto também cabe. Coroa e capa eram baixas e pareciam menores; o dono mandou redesenhar mais altas ("Sim, redesenha a coroa e a capa mais altas"). O resultado é `arte/symbols-v7.webp` (coroa, capa, moeda e diamante) e `arte/pecas/` (as outras seis), e vale também na tabela de prêmios, onde o lado maior mede 50 em todas as peças. Símbolo novo ou arte trocada: medir a parte pintada e acertar `--kr-big` para dar os mesmos 66 (e o fator da tabela, no fim de `roda.css`).
- **Uma direção de arte só para as dez peças (dono, 25/12: "os ícones precisam de melhoria", "a coroa e a capa tem que verificar se tem o mesmo efeito dos outros na arte" e "padroniza todos os assets com a mesma direção artística usando psicologia, matemática", só os que podem ser sorteados):** `arte/padrao.py` passa a mesma receita, com os mesmos números, por capa, moeda, diamante, coroa, baú, escudo, joia de troca, Tony, Tucker e Ray:
  - **Traço da coroa e do passaporte (dono, 27/12: "refaça capa, baú, moedas, escudo e esmeralda para o estilo que temos na coroa, passaporte"):** as cinco eram pinturas da prévia passadas pela receita; agora são desenhadas em curvas, por `arte/traco/pecas.mjs`, com o traço da coroa (`arte/traco/base.mjs`): mesmo contorno marrom, ouro em cordão com luz de cima, bolas, cor cheia sem respingo branco. A coroa da moeda, do escudo e do baú é a mesma de `arte/coroa/coroa.mjs`. Na moeda a joia é relevo; no escudo não há joia e fica a sombra leve embaixo; no baú ela continua um objeto de verdade, inclinado e meio enterrado nas moedas. A silhueta do escudo é a que o dono aprovou, a capa é de frente e a esmeralda guarda as duas setas da troca.
  - **Moeda em trio (dono, 26/12: "a moeda não funciona bem porque, por ser redonda, encobre os efeitos azuis, verdes e rosa"):** o disco tapava o miolo do medalhão e sobrava ouro sobre ouro. Agora são três moedas de frente, com o mesmo lado maior de antes; a cor aparece nos vãos (`moedas` em `arte/traco/pecas.mjs`). A joia de troca também é redonda e tem o mesmo limite na trinca dela.
  - Ouro: um dourado só. A cor depende apenas da luz do ponto, na rampa do aro da roleta e da coroa do King; antes eram seis (moeda laranja, escudo ocre, moedas do baú limão). Vermelho: o mesmo na capa e no baú.
  - Contorno: escuro, com 1% do lado maior, marrom nas peças quentes e azul-marinho nas frias. Contraste da borda com o papel acima de 13 em todas (ia de 2,8 a 13). É o que faz a peça ser reconhecida de relance.
  - Tons: preto, branco e claridade média na mesma faixa. Vermelhos ficam um pouco mais fundos que os outros, para não virarem rosa.
  - Luz de cima, um pouco da esquerda, e um filete claro logo por dentro do contorno. Nos vilões a correção é menor, para não mexer no rosto.
  - Traço: a mesma quantidade de detalhe no tamanho do celular; peça macia ganha nitidez, peça carregada perde um pouco.
  - A silhueta, o desenho e o tamanho não mudam.
  - **Coroa igual à do escudo, com joia (dono, 26/12: "não gostei da coroa que fez, quero igual à do escudo", "não vai recortar, você vai fazer, e vai fazer certo", "precisa joia na coroa" e "a joia fica na coroa; na representação dela em outros lugares não tem a cor, fica só tipo em relevo", e depois, sobre o passaporte, "pode deixar nessa aplicação com a joia azul"; na altura da joia, "quero que fique só tocando, sem passar" a linha da faixa):** `arte/coroa/coroa.mjs` desenha a coroa em curvas, com as medidas e as cores tiradas da pintura do escudo; nada é recorte. São três pontas com bolas, faixa curva na base e a boca escura por baixo. A safira é azul na peça da slot e na capa do passaporte; no carimbo e na moeda a joia é só o relevo, sem cor. A coroa do King continua com 5 pontas.
  - Os vilões padronizados valem na fita e na tabela de prêmios. Nas cenas em que eles atacam, a cabeça continua a original, que combina com o corpo.
  - **Símbolos em relevo (V-78, publicada direto no site em 27/12):** capa, moedas, coroa, diamante, baú, escudo, esmeralda e passaporte viraram imagens com volume e luz, no mesmo tamanho e na mesma casa. Os arquivos em `arte/pecas`, `arte/passaporte/roda-passaporte.webp` e `arte/symbols-v7.webp` são os do site, ponto por ponto. Rodar `simbolos.py` de novo traz de volta o traço antigo por cima deles.
  - **Diamante (V-85 a V-90, publicadas direto no site em 28/12):** é uma pedra azul redonda de seis facetas, com aro de ouro. Está na folha `arte/symbols-v7.webp`.
  - Peça nova no traço antigo: desenhar em `arte/traco/pecas.mjs`, pôr em `PECAS` (`simbolos.py`), rodar `python -B testes/slot-na-roleta/arte/simbolos.py` e conferir com `python -B testes/slot-na-roleta/arte/regua.py` (com `previa` no fim, mede as da prévia).
- **Cinco peças por fita (dono):** três valem e, em cada ponta, aparece um pedaço de outra, na sombra; na fita do meio aparece menos. `vizinhas.mjs` escolhe: nunca repete peça da linha vizinha nem entre as três fitas, e evita a mesma cor na própria fita. Não conta para prêmio. No SUPER, MEGA e MAX os seis pedaços explodem com a grade e os novos caem junto com as peças.
- **Tranco no giro (dono):** no SPIN a roda avança e, um instante depois, só o miolo salta para a frente e assenta (`pulso` em `roda.mjs`), por cima do crescimento abaixo.
- **Tamanho no giro (dono, 26/12):** ele pediu para "valorizar mais a slot, crescendo bastante ela na tela", a slot passou a crescer de 25% a 38%, e ao ver ele disse: "as coisas estão crescendo muito na tela". O tamanho de hoje está em "Zoom da rodada", mais abaixo. Quando sai o número, só a casa sorteada brilha.
- **Base pelos círculos do piso (dono, 26/12: "os botões ficam no círculo central do piso; o botão de spin é alto e atinge o próximo círculo; o mostrador de win tem de tocar o 3º aro, assim dando espaço para os botões"):** o visor fica parado sobre o terceiro aro, e a roda cresce até perto dele. Em 27/12 o dono pediu para "descer o mostrador de win só o suficiente para acomodar a roleta", que no maior tranco passava por trás dele: desceu até 11 pontos, conforme a tela, e o aro agora passa atrás da parte de baixo dele (`--tr-visor`). Nas telas 20:9 a roda já não chegava nele, então quase não desce. Em 29/12 ele pediu "sobe um pouco o mostrador de win": subiu 8 pontos e ficou com quase a mesma folga em cima e embaixo; nas telas 20:9 o terceiro aro agora passa logo abaixo dele, em vez de encostar. O SPIN continua livre, com 14 px na menor tela. Nos dois maiores saltos do MEGA e do MAX a roda e a slot sobem juntas, de 6,5 a 11,5 pontos, para não passar por trás dele (`--tr-sobe`). Os aros estão no mesmo lugar nos quinze cenários, porque o piso é um desenho só; `roda.mjs` mede em cada tela onde o terceiro passa (`ARO3`, `--tr-aro3`). Em 30/12 o piso passou a começar nesse aro, o visor subiu 6 pontos e o dono ainda viu "o mostrador de win sobre o piso": subiu mais 14 e agora fica solto entre a roda e o piso, com 12 pontos ou mais até o aro e longe da roda até no MAX. Visor, +1.000, SPIN e botões não se mexem no giro.
- **Os círculos do piso são luz, e são três (dono, 29/12: "os cenários têm círculos no chão, faça esses círculos serem luz que iluminam um pouco"):** `arte/luz/aros.py` pinta a luz dentro da própria imagem de cada lugar, então ela não custa nada no celular. O aro de ouro vira fita acesa, com friso de ouro nos dois lados no da frente, clarão curto em volta e brilho no verniz. O piso clareia perto dos aros e escurece longe deles, sempre com a cor e o desenho dele: luz multiplica a pedra, não é véu por cima. O mais forte é o dos botões, e os de trás vão enfraquecendo. Ao ver, o dono pediu "a luz dos círculos um pouco mais forte" (V-120): a força está em `FORCA` e `CLARAO`, no alto do script. O holofote que existia no meio do piso saiu, porque a luz agora vem dos aros. Eles continuam no mesmo lugar, porque são a régua dos botões, do SPIN e do visor.
  - Piso claro (Mediterrâneo, Lua, Rio, Londres) precisa de mais sombra, e fria, senão a luz dourada some nele.
  - Em Londres, Nova York e no Egito a cor de cada hora passa por cima do piso e apagava os aros. `roda-aros-*.webp` é o mesmo piso aceso, só até onde a luz chega, e entra e sai junto com essa cor (`aros`, em `cidade`). Para a memória não subir, a chuva agora só começa com a noite já fora da cena e acaba antes de o amanhecer entrar.
- **Botões de baixo e visor (V-108 a V-115, publicados direto no site em 29/12):** o SPIN, o −, o +, o botão do Garantido e o visor de prêmio têm o acabamento das joias da roleta, em SVG (`arte/botoes/`), sem filete dourado nas teclas. O − e o + são redondos, de frente para quem joga. Os botões pintados que fiz antes ("precisamos melhorar os botões de baixo", "gosto dos botões meio de vidro transparente") saíram: o dono respondeu "não vamos usar isso, mudamos o rumo, mas o que fez nos ajudou". Partir sempre do que está no site.
  - O visor muda só de cor, na pedra (`--pedra`): roxo parado, rosa no prêmio, azul quando volta só parte.
  - **Contadores presos ao aro (dono, 26/12: "os mostradores inferiores precisam acompanhar melhor o crescimento da roleta ou ficar parados"):** trilho e peças são uma coisa só, sempre a 19 pontos da beira da roda, na mesma curva. As peças ficam em pé.
  - O fundo fica parado. É contra ele que a slot parece vir para a frente, e ampliar a tela inteira junto custava um quarto dos quadros na abertura e na trinca.
  - Com movimento reduzido no aparelho, tudo cresce só 2%.
- **Travamentos e defeitos (dono, 26/12: "verifique travamentos, erros etc"):** o que apareceu em sessões longas de giros variados, com troca de fundo, menu, tela virada, aba escondida e toques repetidos no meio da rodada.
  - A primeira trinca parava a tela uns 0,2 s no celular lento: a folha das peças era aberta na hora de desenhar a luz. Agora ela é aberta na entrada, fora da linha principal. A prévia recebeu a mesma correção em 26/12; **a oficial ainda tem a parada.**
  - Cada trinca premiada ficava na memória para sempre, porque o raio de luz é uma animação sem fim (`SOLTA` em `montar.mjs`). A prévia já foi corrigida; **a oficial ainda acumula.** Quem achou foi a contagem de elementos vivos depois de cada prêmio, que tem de ficar igual.
  - Cada troca de cenário deixava vivas as animações da cena anterior: depois de 40 trocas, o jogo parado dava 55% mais trabalho ao processador. Agora a cena cancela as próprias animações antes de sair (`solta` em `montar.mjs`). A prévia já foi corrigida; **a oficial ainda acumula**, com nove lugares; pesa em quem troca muito de fundo.
  - As cem lâmpadas do palco antigo estão escondidas, mas acendiam a cada giro. Desligadas em `roda.mjs`, com uma lista vazia em vez de nada: sem lista, o jogo ficava procurando as lâmpadas de 0,12 em 0,12 s para sempre. Na prévia também foram desligadas; na oficial ainda acendem sem aparecer.
  - Os gomos da roda piscavam atrás das peças quando o celular levava um quadro para repintar o papel. O meio da roda agora é forrado com a cor do papel.
  - A slot abria atrasada em relação à roda em celular lento. As duas agora crescem pela mesma medida, na mesma curva, e o avanço da slot fica na caixa de dentro, como na oficial.
  - O trilho escuro dos contadores chegava depois dos escudos e das joias: quem anda agora é uma caixa em volta do desenho.
  - O site pedia um `sw.js` que não existe aqui e deixava um erro 404 em toda abertura.
- **Abertura (dono, 27/12: "o mais leve possível que abra em todo celular"):** em internet de 2 megabits com processador 6 vezes mais lento, o jogo não abria: parava em "Não foi possível carregar as imagens do jogo". Antes de aparecer, ele esperava por doze desenhos da máquina quadrada que a slot redonda nunca mostra (1,9 MB para baixar e até 66 MB abertos na memória), e cada desenho da fila tinha só 15 s para chegar.
  - Os doze saíram da fila (`SOBRA` em `montar.mjs`), e o prazo de cada desenho passou a 90 s. O aviso de demora, com o botão de tentar de novo, continua aos 15 s.
  - No lugar deles entrou a cena em que a pessoa parou, que fica anotada no aparelho (`kingRico.teste.cena`): quem estava em Paris já abre em Paris. Antes aparecia uma cor lisa, depois o parque, e Paris só entrava quase 2 s depois. A abertura espera pela pintura; o que se mexe nela vem junto, sem segurar.
  - Medido em simulação: naquela internet o jogo abre em 17 s; em 10 megabits com processador 4 vezes mais lento, foi de 5,7 para 4,3 s.
  - Antes de tirar os doze, os 36 resultados da aba Escolhas, a tabela de prêmios e o passaporte foram percorridos sem que nenhuma tela pedisse um deles. Se uma peça nova da base usar algum, ele carrega sozinho quando aparecer.
- **Zooms da oficial (dono, 26/12: "veja os efeitos da roleta, os zooms, o verde, o azul, o rosa por trás das pedras da slot [...] analisar tudo no oficial, trazer pra cá certinho [...] esses efeitos que dão o charme viciante"):** a primeira versão travava a câmera. Voltaram os níveis da oficial, com as mesmas medidas e os mesmos tempos: parado, 0,7%, 2,3% ou 3,5% enquanto as fitas correm (sorteio só de enfeite, não olha o resultado), 3,5% na trinca e o máximo no prêmio grande.
- **Zoom da rodada (dono, 29/12: "antes tinha mais graça [...] tinha mais força visual, porque você via mais mudança de tamanho e mais impacto com isso" e "pode deixar a roleta mais larga quando é a vez dela, tipo tudo parado ela é maior, como era antes"):** cada momento tem a estrela dele. Com tudo parado e na hora do multiplicador é a roleta, larga; com as fitas girando e nas trincas é a slot, que toma a tela. Tudo em `roda.css`: `--tr-s` é o tamanho da slot e `--tr-z`, o da roda por fora.

  | Momento | Slot | Faixa da roleta | O que se vê |
  |---|---|---|---|
  | parada | 0,93 | 38 | números grandes, em casas largas |
  | toque no SPIN | salta a 1,20 | coberta | a slot cobre a roleta e assenta |
  | fitas girando | 1,11 | 19 | os doze números inteiros em volta, pequenos |
  | suspense | cresce devagar até 1,17 | coberta | até a última fita parar |
  | joia e escudo | 1,16 | coberta | enquanto as peças brilham e trocam de lugar |
  | trinca | salta a 1,20, 1,22 na segunda e 1,24 da terceira em diante | coberta | volta a 1,11 quando as peças novas caem |
  | SUPER, MEGA, MAX | 1,24, 1,27 e 1,30 | coberta | um degrau por clarão |
  | revelação | 0,94 | 45 | a roleta abre e o número sorteado salta em ouro |

  - A V-106 (publicada direto no site em 29/12) encolheu os saltos da slot, o salto do número e o confete. No mesmo dia o dono pediu: "volte os zooms da slot, o salto do número sorteado e a quantidade de moedas que existiam na V-105 (desfaça a redução da V-106)". A tabela acima é a da V-105. Do que veio da V-106 em diante ficou a arte e o jeito de os números sumirem e voltarem macios (`tr-foco`).
  - Cada suspense mexe a câmera do seu jeito (`[data-suspense]` em `roda.css`); a lupa é a que chega mais perto.
  - A medida 1 é a slot parada da V-97 à V-104. Para a faixa voltar aos 38 da V-96 ela cede 7% parada, e ainda fica 4% maior que a da V-96, porque o aro de ouro é mais fino. A roda parada tem o mesmo tamanho por fora, e nada na rodada fica menor que parado.
  - As casas (`disco.txt`) vão do aro até 158 do centro. A quina de baixo fica sempre atrás da slot: quando aparecia, na revelação, parecia um contorno escuro solto.
  - Acima de 1,11 a slot passa por cima da faixa dos números. Eles somem inteiros, em vez de ficar cortados, e voltam na revelação. Nenhuma peça da grade sai da tela, e a roda no maior tamanho não chega ao visor.
  - **O que não funcionou:** da V-97 à V-101 a slot parada ficou maior e o zoom quase sumiu (1,7%). Na V-102 pus recuo no SPIN e um tranco pequeno a cada fita, e ele respondeu "não ficou bom". Na V-103 voltou o degrau único da V-62 à V-96, e ele achou sem graça. Em 26/12, com 25% a 38% o tempo todo, ele tinha dito que "as coisas estão crescendo muito na tela": por isso o tamanho grande só dura o momento.
  - O King continua com o pulinho dele em cada momento (`zoom.mjs`). Os contadores e os aros do aviso dos vilões (`avisos.js`) seguem a câmera.
  - `conferir.cjs` mede em seis telas o tamanho de cada momento, a largura da faixa, os números inteiros ou apagados, a roda longe do visor e, quadro a quadro em giros de verdade, a slot nunca menor que parada. Com movimento reduzido no aparelho, os saltos ficam desligados.
- **Número sorteado (dono, 29/12: "traz de volta os efeitos"):** comparei os movimentos de 12 versões, da V-51 à V-99, com a V-104. O que tinha se perdido estava quase todo na roleta e saiu na V-97. Voltou: o salto, o ouro com reflexo que passa, os raios girando atrás dele, a batida do ponteiro, os dois pulsos quando ele multiplica, a onda dos números com o embalo alto e o clarão grande atrás do número que voa (560 pontos, contra 266). O brilho é recortado pela casa e não passa para o aro nem para a slot.
  - **Volta de luz (V-115, direto no site):** contado o prêmio, uma luz dourada corre as doze casas e volta à sorteada. Ela tomou o lugar da onda dos números da V-105, que animava a casa inteira e, da V-97 à V-114, juntava as doze casas no alto da roda enquanto passava. Com embalo a mesma luz vira corrida e os números pulam quando ela passa (`volta` em `montar.mjs`); quem se anima é o número, nunca a casa.
  - Ficaram de fora, de propósito, o que ele já recusou: as bolinhas de luz em volta da roda (V-64) e os trancos na roda e na slot (V-49 à V-59 e V-102).
- **Rosa, verde e azul atrás das peças:** rosa é prêmio, verde é a esmeralda trocando, azul é o escudo defendendo. São as cenas da oficial, sem redesenho. A peça daqui ocupa mais da casa, então o medalhão foi de 124 para 137 e mede 1,3 vez a peça, como lá.
- **Letreiro e número que salta:** SUPER, MEGA, MAX e o ×N mediam-se pela casa. A janela da oficial tem 3 casas de largura e o círculo daqui tem 4,3; vezes 1,3, eles voltam a tomar a janela inteira.
- **Luz da vitória (dono, 27/12: "a iluminação amarela e vermelha na hora que ganha precisa melhorar"):** eram faixas chapadas de amarelo e rosa. Agora são duas folhas de feixes macios, ouro e rubi, que giram em sentidos opostos atrás da máquina (`arte/luz/luz.py`, `festa.css`). O clarão, o fio entre as três peças e a luz atrás do ×N seguem as mesmas cores.
- **Multiplicador da casa nas cascatas (dono, 27/12: "o mostrador de multiplicadores dentro da slot nas cascatas precisa melhorar"):** era uma pílula escura de letra miúda, no canto. Agora é uma plaquinha no pé da peça, com a letra dos números da roda e uma cor por valor (×2 azul, ×4 lima, ×5 laranja, ×8 vermelho, ×10 ouro; ×2, ×5 e ×10 são as da roda, e mudam junto com ela). Ela nasce grande no meio da casa vazia, desce quando a peça chega e dá um pulo quando a trinca paga. Cabe no círculo nas nove casas.
- **Número sorteado na roda:** salta 30% dentro da própria casa, que acende, e dá um toque no ponteiro.
- **Começa cheio (dono):** 5 escudos e 5 joias no primeiro acesso, para aprender a jogar. É uma vez por jogador.
- **Dois giros de aprendizado e troca sozinha:** nasceram aqui e a oficial já os tem; agora valem os dela. As regras da troca também são as da oficial.
- **Efeitos:** clarão, sol do MEGA e do MAX, tremor, cometas da moldura, brilho do prêmio, respingos, voo do escudo e da joia e defesa miram a roda e a slot aberta.
- **Ponteiro bem pequeno (dono, 26/12: "deixar o ponteiro bem pequeno, veja como temos ele na versão oficial"):** a mesma pedra de ouro lapidado da oficial, engastada no aro. O triângulo de rubi tinha 26 pontos de largura; a pedra cresceu na V-60 e em 27/12 ele pediu menor: hoje são 13,5 de altura. A ponta nunca chega ao número, com a slot fechada ou aberta.
- **Aros finos (dono, 26/12):** o de fora caiu de 8,6 para 5,2 e o de dentro, "um tiquinho", de 4,2 para 3,2. A roda e o miolo têm o mesmo tamanho; quem ganhou espaço foi a faixa dos números.
- **Vai e vem no giro (dono, 26/12):** "gira, gira revés (mais tempo), gira (rapidinho para parar)", com os números sempre nítidos (`vaivem.mjs`). São cerca de 0,45 s para a frente, 1,1 s no revés e 0,5 s da arrancada até parar.
  - A primeira versão imitava a ilusão do fidget spinner com um borrão e doze riscos, e ele recusou: "não precisava disso, era só fazer o normal, com os números fazendo esse vai e vem". Nada de borrão, risco ou brilho por cima da roda.
  - A segunda versão freava antes de voltar, e ele pediu: "tem que fazer girar mais rápido". Foi de 0,62 para 1,05 grau por ms, e na terceira ele pediu para dobrar: hoje são 2,1 para a frente e 2 no revés, com viradas de 130 ms, para ela não parecer parar no meio.
  - Em tela de 60 quadros a roda anda 35 graus por quadro. Pela energia de movimento entre quadros, o olho ainda lê o sentido certo nessa faixa (1,8 a 2,2); perto de 1,6 o sentido se perde e em 3 ela parece girar ao contrário. Mudar a velocidade pede refazer essa conta.
  - A velocidade nunca dá salto. Não decide nada: o vão da parada continua sendo o do valor confirmado, e o giro inteiro leva cerca de 2,1 s, como sem o vai e vem.
  - Quem pediu menos movimento no aparelho continua sem giro.
  - `conferir.cjs` cobra as duas coisas: o revés tem de ser o trecho mais longo do giro, e a roda tem de parar no valor confirmado.
- **Fora da placa (pedido do dono):** escudos e joias nos dois cantos de baixo, visor no piso, entre a roda e o SPIN.
- **Tela cheia e fundo na aba Escolhas (dono, 26/12: "coloca essas funções na parte onde eu já escolho os resultados, vamos chamar de Escolhas essa aba"):** engrenagem, Escolhas. Ali ficam o botão de tela cheia, os quinze fundos e os resultados do próximo giro. É a mesma aba da prévia. Aqui saíram o botão de tela cheia solto e o botão de fundo ao lado da engrenagem, e os monumentos ficam livres; na prévia o de fundo continua. A tela cheia também liga no primeiro toque em qualquer aparelho que ofereça; na prévia é só em Android e só ao tocar no palco. Em aparelho que não deixa a página abrir assim, o botão mostra um aviso.
- **Passaporte (dono, 26/12: "ele é a forma de liberar os cenários", "aí colocar ali pra gente testar"):** peça nova nas fitas. Três em linha valem um carimbo, os carimbos completam o visto do próximo lugar e as moedas pagam a viagem. Depois de jogar, o dono pediu três mudanças: nenhum vilão mexe no passaporte, VIAJAR cai direto no lugar novo, sem animação no caminho, e a aposta máxima sobe com os lugares, de 25 no parque a 10.000 em Sydney. O contador fica na carteira, no lugar do nível, e abre o passaporte. Regras, curva e medidas em [PASSAPORTE.md](PASSAPORTE.md).
- **Presente do dia (dono, 29/12: "se perder um dia já era, recomeça e nunca sabe o prêmio do dia seguinte (só sabe que aumenta)"):** cada dia seguido paga mais que o anterior e quem falta um dia volta ao primeiro. Sobe em média 250 moedas por dia, sem fim (dono, 29/12: "sobe em média 250 por dia", "tira os textos que colocou"): o valor sai da data, dentro da faixa do dia (400 a 600 no 1º, 650 a 850 no 2º, 1.900 a 2.100 no 7º), e cada faixa começa acima do fim da anterior. A raspadinha mostra só o dia e o valor de hoje, sem aviso sobre amanhã nem sobre quem faltou. O dia é o de São Paulo. Na base, abrir a página apagava a sequência e o teste mostrava sempre o 1º dia. O presente também aparece quando o dia vira com o jogo aberto, com a tela parada e o automático desligado. Em Escolhas dá para ver o 1º, o 3º, o 7º dia e quem faltou; essas moedas de teste entram no saldo.
- **MAX a volta inteira (26/12):** na prévia, festa e MAX param de sair depois da primeira meia hora, porque a descida da onda de sorte só acaba se o saldo voltar ao começo. Aqui ela acaba também por tempo, e sai um MAX por hora. O defeito continua na prévia.
