# TESTE · slot dentro da roleta

> **É só um teste, pedido pelo dono em 23/12/2026.** Não é a prévia, não é a oficial e não é tarefa aprovada. Nenhuma IA deve levar isto para `preview` ou `main` do jogo sem o dono pedir.

O jogo é a prévia de 24/12/2026 (commit `bd7bcdd`, já com as colunas novas do Egito e a torre grande da Muralha), com as mesmas regras, peças, bis, vilões, troca, SURE WIN, lugares por nível, saldo de teste e efeitos. A primeira versão do teste partia da V-109. Muda só o formato: os rolos ficam dentro da roleta, como em [arte/referencia-do-dono.webp](arte/referencia-do-dono.webp). Resultado: [como-ficou.webp](como-ficou.webp).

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
python $ORIGEM/run.py bank cloud && python $ORIGEM/run.py london monument   # também paris e new-york: monument
python testes/slot-na-roleta/arte/pecas.py london frame gherkin                 # peças de cada lugar: ver fundos.py
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas london
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas luzes
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas carrossel   # depois de circus: pede pecas.py circus horse
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas enfeites    # barquinhos, peixes, tsurus, fumaça, cometa, panda (pede pecas.py great-wall panda) e caravana (pede run.py egypt camel)
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas acenos      # as patas dos maneki-neko e a Skytree em azul (pede pecas.py fuji neko_e neko_d skytree skytree_azul)
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas festa       # a bandeira da França e, de Londres, a roda-gigante apagada e acesa, o relógio, as janelas e o 30 St Mary Axe (pede pecas.py london monument gherkin gherkin_noite)
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas trem        # os carros da montanha-russa (pede pecas.py circus carrinho)
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas ganges      # o barco, a lamparina e as chamas do muro (pede pecas.py taj-mahal barco)
python testes/slot-na-roleta/arte/letreiro.py testes/slot-na-roleta/arte/cenas                      # as lâmpadas de Dubai, a partir de novos.mjs
```

O mesmo passo `enfeites` grava a bandeira do dragão (`arte/bandeira.py`), as nuvens de Londres e o banco de nuvem carregada (`arte/chuva.py`). O temporal vem por último, porque junta o que os outros passos gravaram:

```
python testes/slot-na-roleta/arte/chuva.py testes/slot-na-roleta/arte/cenas
```

Rio, Mediterrâneo, Dubai e Sydney não existem na prévia. A receita inteira é daqui (`arte/novas/` e `arte/fundos_novos.py`), chamada pelo mesmo `fundos.py`, que também grava as medidas deles em `novos.mjs`:

```
python testes/slot-na-roleta/arte/pecas.py rio cristo corcovado pao cidade guardasol cadeira arcos bonde bondinho frame
python testes/slot-na-roleta/arte/pecas.py mediterranean coliseu acropole pinheiros veleiro frame
python testes/slot-na-roleta/arte/pecas.py dubai atlantis khalifa khalifa_on vela predios palmeiras frame
python testes/slot-na-roleta/arte/pecas.py sydney opera ponte balsa placa vulto parado pulando frame
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas rio mediterranean dubai sydney
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas novos       # o que se mexe nos quatro: precisa das peças de todos
```

Refazer uma música (Python com numpy e scipy, `apt-get install fluidsynth musescore-general-soundfont` e a libmp3lame):

```
python testes/slot-na-roleta/musica/gravar.py /tmp/som fuji london      # sem lugares, grava as treze (alguns minutos)
cp /tmp/som/roda-*.mp3 testes/slot-na-roleta/musica/faixas/
```

Se mudar o andamento ou o número de compassos de uma partitura, ajustar a linha dela em `MUSICAS` (`musica.mjs`), que diz onde a volta fecha.

Peças que só existem no teste (`pecas.py <lugar> <peças>`): circus `tenda pipoca carrinho palco`; egypt `piramides esfinge`; paris `arco city city_off`; new-york `monument veleiro balsa`; fuji `frame carpa neko_e neko_d skytree skytree_azul`; great-wall `monument panda`; taj-mahal `irmas muro barco`; moscow `pinheiro kremlin giro` (este último filma a catedral girando, uns 6 minutos) e a catedral da prévia redesenhada de perto (`monument monument_off`). london `gherkin gherkin_noite`, além das peças da prévia (`frame monument`), com dois retoques em `pecas.py`. Com `HI=.5` sai um rascunho em poucos segundos; nos gatos, `HI=1 PASSO=1` é o rascunho e `PASSO=.5` é a final; na Esfinge, `HI=1 PASSO=.5` é o rascunho e a final sai sem nenhum dos dois (cerca de um minuto).

## Arquivos

| Arquivo | O que é |
|---|---|
| `roda.css` | lugar, tamanho e moldura; tudo parte de `--tr-x` e `--tr-y`, o centro da roda |
| `vizinhas.mjs` | pedaços de peça nas pontas das fitas |
| `conferir.cjs` | mede centro, fitas, simetria, luzes e repetição em quatro telas |
| `roda.mjs` | papel e aro da slot, centralização, ponteiro, contadores em arco e botão de tela cheia |
| `vaivem.mjs` | o vai e vem da roda no giro e a freada |
| `aula.mjs` | os dois giros de aprendizado e as frases |
| `vida.mjs` | o que se mexe só aqui: a caravana que atravessa o Egito, dois barquinhos, a Skytree, os maneki-neko, os tsurus e os peixes do Japão, o cometa do Taj Mahal, a neve, as estrelas e as luzinhas de Moscou, as bandeiras da Muralha e de Paris e, em Londres, as nuvens, a chuva, a roda-gigante, o relógio e as janelas acesos e o 30 St Mary Axe |
| `arte/pecas.py`, `arte/fundos.py` | fundos dos nove lugares para a roda: peças do Blender e composição |
| `POR-QUE-FUNCIONA.md` | o que os cenários de nota 9 e 10 têm em comum, com medidas, e a lista para passar antes de mostrar um cenário |
| `so-a-arte.cjs`, `arte/medir.py` | a foto da arte sem King e roda, e as contas dessa análise |
| `arte/letreiro.py` | as lâmpadas de Dubai em três levas prontas |
| `arte/fundos_novos.py` | composição do Rio, do Mediterrâneo, de Dubai e de Sydney |
| `arte/simbolos.py`, `arte/padrao.py`, `arte/regua.py` | as dez peças da slot: desenho, direção de arte comum e medidas |
| `arte/pecas/`, `arte/symbols-v7.webp` | as dez peças prontas |
| `arte/novas/` | peças que a prévia não tem, uma receita por lugar |
| `arte/bandeira.py`, `franca.py`, `chuva.py`, `luzes_de_londres.py` | peças que se mexem, desenhadas quadro a quadro ou em camadas de luz |
| `arte/cenas/` | o que `fundos.py` gera e o jogo carrega: cenas, luzes, recortes e medidas |
| `musica.mjs` | toca a música do lugar que está na tela; entra no lugar de `ui/park/circus-music.js` só nesta cópia |
| `musica/partituras.py` | as treze partituras, em texto: notas, acordes e batidas |
| `musica/banda.py`, `mesa.py`, `tambores.py`, `gravar.py` | instrumentos gravados, mesa de som, tambores e sinos com a altura mudada, e a gravação em MP3 |
| `musica/faixas/` | os treze MP3 que o jogo carrega, um de cada vez |
| `montar.mjs` | copia a base, aplica as trocas e gera o site com caminhos relativos e o `?v=` de cada arquivo tirado do conteúdo final |

## Diferenças em relação à prévia

- **King (dono, 24/12):** espia por trás do topo da roda, no lugar do letreiro. A troca sai do cetro dele, como na prévia.
- **Fundos próprios (dono, 24/12):** a roda redonda deixa mais fundo à vista que a máquina quadrada: os dois lados do King e os cantos de baixo. Nos nove lugares o monumento cresceu e foi para a direita, a segunda peça cresceu à esquerda, e o que se mexe acompanha cada uma pelos números de `GRUPOS`.
- **O piso vai até atrás da máquina (dono, 24/12):** embaixo da roda só aparece o piso do jogo, na mesma cor, em todos os lugares (`piso` em `fundos.py`). Água, areia e grama ficam do King para cima.
- **Regras do dono para as cenas (24/12):** toda peça pisa num chão visível, nunca em nuvem nem em gramado grande; construção de traço simples no lugar de bicho ou boneco complicado; figura viva só pequena e longe; o que está longe de quem olha fica pequeno; partir do que já está bom na prévia.
  - Circo: refeito em 25/12 com o que Paris, Fuji, Muralha, Egito e Nova York ensinaram ([POR-QUE-FUNCIONA.md](POR-QUE-FUNCIONA.md)). Uma praça só, de coluna a coluna: à esquerda, a tenda grande vermelha e creme com frontão azul de estrela e, na frente, o carrinho de pipoca; à direita, o carrossel aprovado, agora de pé no mesmo chão, sem a parede listrada; a mureta azul do picadeiro, com estrelas, atravessa a tela. Ao longe, a montanha-russa em silhueta violeta, com um trem de três carros que passa a cada 15 s por trás da tenda. Tenda, carrinho e carrossel são vistos de frente, na mesma câmera (dono, 25/12). As colunas são mais escuras que a cena.
  - Egito: a Esfinge fica à esquerda, ao fundo, menor que as duas pirâmides, com o pé da base atrás de uma duna e o rosto no vão entre a coluna e a pirâmide (dono, 25/12). O toucado azul e dourado, a serpente e o colar verdes são os da prévia; o rosto é só em tons da pele, com olho castanho e sobrancelha fina, sem preto nem branco (dono, 24/12). Um grupo de quatro, menor que ela, atravessa a tela da esquerda para a direita, atrás do King, e o deserto descansa uns 15 s antes do próximo.
  - Paris: Arco do Triunfo de frente para o King, com a bandeira da França pendurada na vertical no vão dele, balançando com o vento (dono, 25/12), e uma rua com calçada, meio-fio e faixa embaixo do Arco e da torre.
  - Nova York: só os dois barquinhos do rio; os de baixo da máquina saíram.
  - Monte Fuji: dois maneki-neko brancos em pedestais de pedra, em segundo plano na beira do cais, um de cada lado do King, acenando um de cada vez com a pata do lado dele, que sobe acima da orelha. O da esquerda tem detalhes dourados, pretos, vermelhos e rosa, o martelo da fortuna (uchide no kozuchi) de pé ao lado do rosto e o koban na base; o da direita tem verde, azul, amarelo, roxo e prata, o peixe na mão e a bola de cristal na base. O dono trocou o peixe e o martelo de mão pelo contraste das cores e pediu que nada suma da mão deles (24/12). Lá longe, atrás da encosta esquerda do Fuji, a Tokyo Skytree acesa: o miolo passa do roxo ao azul, as lâmpadas piscam e a luz vermelha da ponta respira. No céu, tsurus brancos de papel; no lago, peixes bem pequenos, só à direita. Sem pagode, sem travessa nas colunas, sem baleia e sem lanternas.
  - Muralha: do lado de dentro só há muralha: a parede de tijolo desce até sumir atrás da roda, sem colina, terraço nem jardim (dono, 24/12). Nas torres, nós chineses vermelhos no lugar das janelas marrons; em cada casinha, quatro lanternas vermelhas acesas no beiral e dois leões guardiões pequenos nos cantos; na torre da direita, um panda pequeno come bambu, que nunca sai da pata dele (diminuído de novo em 25/12); duas bandeiras vermelhas com um dragão dourado balançam penduradas em varões, uma na torre do panda e a menor na passagem, viradas uma para a outra (dono, 25/12); as paredes não podem parecer uma só, lisa e reta: as torres têm quinas de pedra clara e a passagem fica na sombra; as fileiras de tijolo seguem na mesma linha de uma parede para a outra (dono, 25/12); no mirante, três monges treinam juntos, com 58% do tamanho (dono, 25/12). Todo caminho chega na torre por uma porta vermelha de pregos dourados e, entre a torre dos monges e a do panda, só uma passagem curta na altura da porta dos monges, com parede inteira embaixo, beiral de pedra clara e ameias. O caminho que descia por ali e o vão embaixo da passagem saíram a pedido do dono (dono, 25/12). As peças novas estão em `arte/novas/great_wall.py`.
  - Taj Mahal: no centro, atrás do King, visto do outro lado do rio (dono, 25/12: "talvez ele no centro fique melhor"). A cúpula fica na frente da lua cheia; os quatro minaretes, dois de cada lado, enchem as laterais, e atrás deles ficam os dois prédios vermelhos de três cúpulas que ladeiam o Taj de verdade. Embaixo, um muro de arenito com uma lamparina acesa em cada arco e o rio, de coluna a coluna, com barcos de toldo listrado e lamparinas de flores que descem a corrente. O cometa passa à esquerda, por trás dos minaretes, e as lanternas de papel sobem nas duas laterais. As colunas são mais rosadas que o mármore, para não se misturarem com ele. Saíram a escadaria do Ganges, o jardim e os ciprestes: eram dois lugares colados por uma margem na diagonal. Sem pavão.
  - Londres: moldura, London Eye, Parlamento, Big Ben e a rua da prévia, com calçada e mureta. No canto esquerdo, o 30 St Mary Axe, atrás da mureta, que tapa o pé dele (dono, 25/12); a roda-gigante é baixa e pequena, ao longe, encostada no King (dono, 25/12); o Parlamento e o Big Ben foram um pouco para a direita (dono, 25/12). O Parlamento sai do Big Ben e acaba atrás do King, sem a parte que ia para a esquerda, e as nuvens atravessam o céu devagar, da esquerda para a direita, atrás da roda-gigante e dos prédios (dono, 25/12). Com sol a roda-gigante fica apagada: aço branco de contorno azulado, treliça no aro e cabines de vidro. Quando o céu fecha ela acende no mesmo traço: o aro vira um tubo de neon contínuo cujas cores correm em volta dela, e as cabines, os raios e as pernas ganham luz (dono, 25/12). As janelas do Palácio de Westminster ficam acesas, em três grupos que apagam e acendem aos poucos, e na chuva acendem todas (dono, 25/12). De tempos em tempos o tempo vira (volta de 58 s em `vida.mjs`): o céu fecha com nuvem carregada, a cidade acende, chove por uns 14 s e o sol volta. Quem abre a cena vê sol; na chuva, o relógio do Big Ben acende com luz amarela por trás dos dois mostradores, o 30 St Mary Axe ganha salas acesas, a roda continua clara, o King e a slot ficam na frente da água e o piso do jogo fica seco (dono, 25/12). Sem rio, ponte, ônibus nem roda colorida. O temporal travava o celular quando a chuva começava (dono, 25/12): eram umas quinze peças grandes nascendo ao mesmo tempo. Agora a cidade na chuva é uma pintura só (`londres_chovendo` em `arte/chuva.py`), e cada imagem carrega sozinha, segundos antes, com a cena no sol (`veste` em `vida.mjs`); se a pintura não chegou a tempo, o céu não fecha naquela volta. Depois a tela passou a piscar (dono, 25/12): as camadas de Londres somavam 35 MB de memória de vídeo, contra 16 de Paris, e com pouca memória o navegador solta pedaços da tela e redesenha. Agora o pico é de 13 MB: sol e temporal só coexistem na passagem de um para o outro (`tempo`), a frente da cidade só tem camada onde há tinta (`frenteDaCidade`) e a chuva é riscada gota a gota numa tela pequena (`chuva`), sem folha que se repete no mesmo lugar três vezes por segundo.
  - Moscou: a Catedral de São Basílio no centro, atrás do King (dono, 25/12: "deixa o Kremlin no centro da tela"), com as cúpulas abrindo dos dois lados dele. Ao longe, de coluna a coluna, o Kremlin de verdade em tons de fim de tarde: a muralha de ameias, a torre Spasskaya com o relógio à direita e uma mais baixa à esquerda, as duas com a estrela de rubi que brilha devagar. As sete cúpulas giram no próprio eixo, como exaustor eólico, com as torres paradas embaixo, e os ponteiros do relógio andam (dono, 25/12). O giro é o render de verdade, quadro a quadro (`pecas.py moscow giro`), e sai numa tela só (`cupulas` em `vida.mjs`); com movimento reduzido fica a pintura parada. Na praça nevada, um pinheiro de Ano-Novo de cada lado; janelas acesas e um cordão de lâmpadas na mureta da catedral. A neve é riscada floco a floco numa tela só (`neve` em `vida.mjs`): a da prévia pesava 18 MB de memória de vídeo. Saíram o campanário com os três sinos e o morro de neve em diagonal. Sem matrioscas.
- **Quatro lugares novos (dono, 25/12):** entram depois de Moscou, e a volta ao mundo passa a ter treze lugares.
  - Rio: refeito no mesmo dia porque a primeira versão tinha mata demais ("não temos floresta"). À esquerda, o Pão de Açúcar com um lado quase em pé, dois bondinhos que sobem e descem ao mesmo tempo entre as estações e, na frente, os Arcos da Lapa com o bonde amarelo e a rosa dos ventos no chão da praça. À direita, a praia: a areia, a espuma que vai e vem, cinco guarda-sóis de cores diferentes (os de longe menores), duas cadeiras e a bandeira do Brasil num mastro; o Corcovado e o Cristo ficam pequenos, lá no fundo. O dono mandou tirar o Maracanã, que ficava no lugar da praia, e os sobrados coloridos ao lado do King: no fim dos Arcos o bonde só passa por trás dele. O piso é o calçadão de Copacabana visto de frente (dono, 25/12: "estou de frente para ele e não em cima dele"): as ondas cruzam a tela de um lado ao outro, com a praia atrás. Cada beira é uma fila de meias-luas, e a faixa seguinte repete a mesma beira um raio adiante; por isso o preto e o branco se encaixam, largos na curva e finos na passagem. O desenho foi conferido na dissertação de Tatiana Waintraub sobre essa calçada (PUC-Rio, 2012). Este piso começa um pouco mais perto que os outros (`fundo=1000`), para as faixas de longe não virarem listras finas em tela larga. Árvore nenhuma: o verde é pintura rala no pé dos morros, e só os cantos têm folhas.
  - Mediterrâneo (refeito em 25/12, dono: "melhore o mediterrâneo"): os dois países no mesmo cais, que vai de coluna a coluna, com o mar na frente. À esquerda o Coliseu inteiro, de poucos arcos largos, com um pinheiro-manso atrás do lado quebrado; à direita o Partenon de frente, no alto da escadaria, com as casas brancas de cúpula azul no pé. As duas bandeiras tremulam, um veleiro passa de cada lado e as gaivotas atravessam o céu. Colunas de mármore branco, para não se confundirem com a pedra quente.
  - Dubai (refeito em 25/12, dono: "melhore dubai"; o pedido original era "Burj Khalifa e outra coisa do Oriente Médio, meio cassino, brilhante, noite, luzes, grandioso"): à esquerda, no lugar do palácio inventado, o Atlantis The Palm, com as duas torres e o arco gigante aberto para o céu, janelas acesas e lâmpadas de cassino correndo no arco e nas cornijas; à direita o Burj Khalifa, esguio, com filetes de ouro em pé, recuos em espiral e as faixas escuras dos andares de máquinas, e o Burj Al Arab, o hotel em vela, cujo vidro muda de cor. Uma onda de luz sobe o Burj Khalifa e no fim ele pisca inteiro. No lago, uma fila de jatos dança com uma onda que atravessa a tela por trás da roda, como na Dubai Fountain; holofotes e fogos passam atrás dos prédios. Ouro contra azul-violeta, com turquesa de acento. As lâmpadas vêm prontas em imagem (`arte/letreiro.py`): desenhadas uma a uma em CSS, travavam a abertura (dono, 25/12).
  - Sydney (refeito em 25/12, dono: "melhore sydney"; o pedido original era "Opera de sydney e cangurus"): um lugar só, a baía vista da margem de terra vermelha, que vai de coluna a coluna. A Harbour Bridge atravessa a tela por trás do King, com o pilar de pedra à esquerda, e a Opera House fica inteira à direita, branca contra o azul, com o vidro cor de bronze e o cais de granito rosa. Na margem, à esquerda, a mãe canguru: o filhote sobe na bolsa, ela mexe a orelha, vira o rosto para quem joga e pisca. Três cangurus atravessam pulando de coluna a coluna, por trás dela, da roda e da placa amarela, e dois voltam. A balsa verde cruza a baía nos dois sentidos, um veleiro passa à esquerda e as gaivotas atravessam o céu. As colunas são de aço treliçado azul, como o da ponte, com eucalipto e acácia nos cantos, e o piso é terracota com as telhas em V da Ópera quase no mesmo tom. A mãe também está pintada no fundo (é ela que aparece no menu): com a cena viva, um remendo da própria pintura sem ela (`roda-roo-patch.webp`) a cobre, para não haver orelha dobrada.
- **Uma música por lugar (dono, 25/12):** treze músicas de fundo próprias, de 51 a 60 s, que repetem sem emenda. A troca é suave quando o cenário muda; o resto é como na prévia: linha "Música" do menu, volume guardado, baixada no giro e nos dados, pausa com o jogo.
  - Circo: marcha com o tema que o jogo já tinha, clarinete, xilofone, realejo a vapor, trompete e tuba. Egito: alaúde, flauta de cana, cordas e darbuca. Paris: valsa de sanfona e violino. Nova York: big band com suingue. Monte Fuji: shakuhachi, koto, shamisen e taiko. Muralha: flauta, erhu, pipa e gongo. Taj Mahal: cítara, bansuri e tabla sobre o bordão da tanpura. Londres: pífano e caixa, os sinos do Big Ben e metais. Moscou: balalaica, bayan e guizos.
  - Rio: samba, com surdos, caixa, repique, tamborins, pandeiro, agogô e cuíca na frente, cavaquinho e violão de sete cordas atrás, e um coro de "lá, laiá" que responde aos metais. A primeira versão era um choro com a percussão quase muda, e o dono não reconheceu samba nela (25/12). Mediterrâneo: tarantela, canção com bandolim e, na parte grega, bouzouki. Dubai: cordas árabes, alaúde, metais e palmas do Golfo. Sydney: didjeridu e varas de madeira, rabeca, sanfona e banjo.
  - As melodias foram escritas para o teste. Só duas citações: o tema do próprio jogo, no Circo, e o toque dos quartos de hora do Big Ben (1793, domínio público), em Londres.
  - Os instrumentos são gravações da biblioteca MuseScore General (S. Christian Collins, a partir da FluidR3 de Frank Wen e Michael Cowgill), com licença MIT e partes em domínio público e CC0: pode ser usada em jogo comercial, mantendo o crédito de `musica/LICENCA-INSTRUMENTOS.txt`.
  - Onde a biblioteca não tem o instrumento do lugar, toca o parente mais próximo: violão com um toque de banjo no alaúde, flauta de Pã na flauta de cana, saltério na balalaica, banjo com saltério na pipa, violino no erhu, flauta no bansuri e na dizi, conga e bongô na darbuca e na tabla, sino de prato bem mais lento no gongo.
  - Nos quatro lugares novos: cavaquinho feito de ukulele e bandolim, surdo de bumbo de concerto afinado mais alto com pele de tom, tamborim de bongô com aro, coro de vozes em "á" e "u" passadas por um filtro que põe o l do "lá" e o i do "iá", bouzouki de viola de doze cordas e saltério, varas australianas de uma clave mais grave, e didjeridu de trompa e sax barítono passados por um filtro que imita a boca mudando de vogal.
- **+1.000 no canto de baixo:** saiu do lado direito do King para o monumento aparecer inteiro. Fica embaixo da roda, à direita; o botão de tela cheia, quando aparece, fica no canto da esquerda. É uma regra em `roda.css`, fácil de desfazer.
- **Vãos da roleta:** os mesmos da prévia, com um ×10 só. A imagem do dono tinha três, e isso fazia o ×10 parecer mais comum do que é.
- **Cores:** ×5 rosa e ×10 laranja, como na prévia e nos letreiros MEGA e MAX. Na imagem estão trocadas.
- **O miolo é a slot (dono):** o centro da roda é dividido em três fitas verticais, sem quadrado. As nove peças que valem cabem inteiras no círculo.
- **Proporção da roda, das fitas e das peças (dono, 25/12: "o tamanho das fitas, dos itens nas fitas, do espaço no centro da roleta, da roleta precisa ajustar melhor. Use medição, psicologia de cores, formas, tamanhos"):**
  - Fitas: o círculo inteiro são três fitas da mesma largura, de aro a aro, e mais nada (dono, 25/12: "quero a fita igual em largura" e "essas barras douradas não têm nada a ver, o meio fica só com as fitas"). Duas versões recusadas: um terço da área para cada uma, que estreitava a do meio, e fitas estreitas com chapa dourada nas sobras.
  - Miolo e faixa dos números: raio do miolo de 156 para 169 (17% mais área) e faixa 26% mais estreita, com a permissão dele ("pode estreitar um pouco a área da roleta para crescer um pouco o meio"). Na slot aberta o miolo cresce só 3% além da roda, porque a faixa já não tem folga.
  - Divisa: um filete dourado de 2,4 (era 4,6) com meia sombra mais curta e mais clara (dono, 25/12: "a barra que divide as fitas pode ser mais estreita").
  - Grade: colunas a 100,6 e linhas a 76,2 do centro. Com as fitas de aro a aro, a peça lateral não fica no meio da própria fita: ela sairia do círculo na casa do canto. Fica a 10 pontos da divisa.
  - Luz: o papel é quase branco embaixo de cada peça, porque ouro em cima de bege perdia contraste, e a luz cai em cima e embaixo, onde a peça só passa. Claro é onde vale prêmio. Nenhuma peça escurece (regra do dono).
  - Roda: no giro ela crescia 8% e o aro dourado saía da tela dos dois lados. Agora cresce 2%, até a beira. O tranco do começo continua igual.
  - Números: 33 (já foram 39, 34 e 31), centrados na faixa com a slot fechada e aberta. Antes o aro interno comia a base do número sorteado.
  - Papel, fitas e aro andam na mesma camada (`.kr-cabinet-impact`). Com o papel preso à roda, o navegador animava os dois à parte e, por alguns quadros ao abrir e ao fechar, a faixa aparecia no vão entre eles.
  - Etiqueta de prêmio (×2, ×5, ×10): recuada para caber inteira na casa do canto, com 4 pontos ou mais até o aro.
  - Terceira fita: depois do suspense ela piscava vazia por um instante antes de mostrar a peça (`reel-tape.js`). A fita agora espera uns quadros atrás da peça.
  - `conferir.cjs` mede tudo isso. Quem mexer numa medida tem de refazer as outras: roda, miolo, faixa, divisa, coluna, linha e peça dependem uma da outra.
- **Símbolos todos do mesmo tamanho e nenhum passando do limite (dono, 25/12: "aumentar em ~15%", "todos tem que ter o mesmo tamanho" , "todos exatamente do msm tamanho e sem nenhum passar dos limites" e, por fim, "talvez diminuir um pouco para dar mais respiro visual"):** o lado maior da parte pintada mede 66 pontos do palco em todos, nas nove casas (já foi 71). Folga menor medida: 4 até o aro, 10 até a divisa e 10 entre linhas. A etiqueta "×10" do canto também cabe. Coroa e capa eram baixas e pareciam menores; o dono mandou redesenhar mais altas ("Sim, redesenha a coroa e a capa mais altas") e agora têm quase a altura do baú (61, 60 e 64). O desenho novo sai de `python -B testes/slot-na-roleta/arte/simbolos.py`, que parte da pintura aprovada e não estica a peça: na coroa crescem as hastes e a faixa, com as bolas redondas e a safira na proporção de sempre; na capa cresce o tecido entre o broche e a barra. O resultado é `arte/symbols-v7.webp` (coroa, capa, moeda e diamante) e `arte/pecas/` (as outras seis), e vale também na tabela de prêmios, onde o lado maior mede 50 em todas as peças. Símbolo novo ou arte trocada: medir a parte pintada e acertar `--kr-big` para dar os mesmos 66 (e o fator da tabela, no fim de `roda.css`).
- **Uma direção de arte só para as dez peças (dono, 25/12: "os ícones precisam de melhoria", "a coroa e a capa tem que verificar se tem o mesmo efeito dos outros na arte" e "padroniza todos os assets com a mesma direção artística usando psicologia, matemática", só os que podem ser sorteados):** `arte/padrao.py` passa a mesma receita, com os mesmos números, por capa, moeda, diamante, coroa, baú, escudo, joia de troca, Tony, Tucker e Ray:
  - Ouro: um dourado só. A cor depende apenas da luz do ponto, na rampa do aro da roleta e da coroa do King; antes eram seis (moeda laranja, escudo ocre, moedas do baú limão). Vermelho: o mesmo na capa e no baú.
  - Contorno: escuro, com 1% do lado maior, marrom nas peças quentes e azul-marinho nas frias. Contraste da borda com o papel acima de 13 em todas (ia de 2,8 a 13). É o que faz a peça ser reconhecida de relance.
  - Tons: preto, branco e claridade média na mesma faixa. Vermelhos ficam um pouco mais fundos que os outros, para não virarem rosa.
  - Luz de cima, um pouco da esquerda, e um filete claro logo por dentro do contorno. Nos vilões a correção é menor, para não mexer no rosto.
  - Traço: a mesma quantidade de detalhe no tamanho do celular; peça macia ganha nitidez, peça carregada perde um pouco.
  - A silhueta, o desenho e o tamanho não mudam. A coroa continua inclinada, com a boca aparecendo: o dono prefere essa profundidade a uma base reta (25/12: "acho que fica melhor que chapado").
  - Os vilões padronizados valem na fita e na tabela de prêmios. Nas cenas em que eles atacam, a cabeça continua a original, que combina com o corpo.
  - Peça nova: pôr em `PECAS` (`simbolos.py`), rodar `python -B testes/slot-na-roleta/arte/simbolos.py` e conferir com `python -B testes/slot-na-roleta/arte/regua.py` (com `previa` no fim, mede as da prévia).
  - A coroa tinha um furo na haste direita, por onde o papel aparecia cinza: `tapa()` fecha com ouro.
- **Cinco peças por fita (dono):** três valem e, em cada ponta, aparece um pedaço de outra, na sombra; na fita do meio aparece menos. `vizinhas.mjs` escolhe: nunca repete peça da linha vizinha nem entre as três fitas, e evita a mesma cor na própria fita. Não conta para prêmio. No SUPER, MEGA e MAX os seis pedaços explodem com a grade e os novos caem junto com as peças.
- **Tranco no giro (dono):** no SPIN a roda avança e, um instante depois, só o miolo salta para a frente e assenta (`pulso` em `roda.mjs`). Até a rodada acabar, a roda fica 2% maior, até a beira da tela, e o miolo mais 3% por cima dela, sem cobrir número. O anel dos números é mais largo que na primeira versão.
- **Começa cheio (dono):** 5 escudos e 5 joias no primeiro acesso, para aprender a jogar. É uma vez por jogador.
- **Dois giros de aprendizado (dono):** o 1º giro tem uma troca pronta e o 2º traz o Tony contra o escudo, cada um com uma frase em cima do visor (`aula.mjs`). Uma vez por jogador; para rever, 🎯 no menu e "Aulas do começo".
- **Troca sozinha (dono):** as duas peças se mostram por quase 1 s e a joia troca sem toque, também no giro automático. Na prévia é preciso tocar, e no automático a joia fica guardada.
- **Efeitos:** clarão, sol do MEGA e do MAX, tremor, cometas da moldura, brilho do prêmio, respingos, voo do escudo e da joia e defesa miram a roda e a slot aberta.
- **Ponteiro bem pequeno (dono, 26/12: "deixar o ponteiro bem pequeno, veja como temos ele na versão oficial"):** a mesma pedra de ouro lapidado da oficial, com 15 pontos de largura (o triângulo de rubi tinha 26), engastada no aro. A ponta nunca chega ao número, com a slot fechada ou aberta.
- **Aros finos (dono, 26/12):** o de fora caiu de 8,6 para 5,2 e o de dentro, "um tiquinho", de 4,2 para 3,2. A roda e o miolo têm o mesmo tamanho; quem ganhou espaço foi a faixa dos números.
- **Vai e vem no giro (dono, 26/12):** "gira, gira revés (mais tempo), gira (rapidinho para parar)", com os números sempre nítidos (`vaivem.mjs`). São cerca de 0,45 s para a frente, 1,1 s no revés e 0,5 s da arrancada até parar.
  - A primeira versão imitava a ilusão do fidget spinner com um borrão e doze riscos, e ele recusou: "não precisava disso, era só fazer o normal, com os números fazendo esse vai e vem". Nada de borrão, risco ou brilho por cima da roda.
  - A segunda versão freava antes de voltar, e ele pediu: "tem que fazer girar mais rápido". Foi de 0,62 para 1,05 grau por ms, e na terceira ele pediu para dobrar: hoje são 2,1 para a frente e 2 no revés, com viradas de 130 ms, para ela não parecer parar no meio.
  - Em tela de 60 quadros a roda anda 35 graus por quadro. Pela energia de movimento entre quadros, o olho ainda lê o sentido certo nessa faixa (1,8 a 2,2); perto de 1,6 o sentido se perde e em 3 ela parece girar ao contrário. Mudar a velocidade pede refazer essa conta.
  - A velocidade nunca dá salto. Não decide nada: o vão da parada continua sendo o do valor confirmado, e o giro inteiro leva cerca de 2,1 s, como sem o vai e vem.
  - Quem pediu menos movimento no aparelho continua sem giro.
  - `conferir.cjs` cobra as duas coisas: o revés tem de ser o trecho mais longo do giro, e a roda tem de parar no valor confirmado.
- **Fora da placa (pedido do dono):** escudos e joias nos dois cantos de baixo, visor entre a roda e o SPIN.
- **Tela cheia:** liga no primeiro toque em qualquer aparelho que ofereça, e há um botão para voltar a ela. Na prévia é só em Android e só ao tocar no palco.
