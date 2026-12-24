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
python testes/slot-na-roleta/arte/pecas.py london eye frame                 # peças de cada lugar: ver fundos.py
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas london
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas luzes
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas carrossel   # depois de circus: pede pecas.py circus horse
python testes/slot-na-roleta/arte/fundos.py /tmp/pecas testes/slot-na-roleta/arte/cenas bichos      # barcos, baleia, carpa, esguicho, pavão, ônibus e London Eye
```

Peças que só existem no teste (`pecas.py <lugar> <peças>`): circus `tenda palco mureta`; paris `arco city city_off`; new-york `monument veleiro balsa`; fuji `frame baleia carpa esguicho`; great-wall `monument`; taj-mahal `pavao pavao_corpo`; london `frame horizon eye wheel bus`; moscow `matrioscas`. Com `HI=.5` sai um rascunho em poucos segundos.

## Arquivos

| Arquivo | O que é |
|---|---|
| `roda.css` | lugar, tamanho e moldura; tudo parte de `--tr-x` e `--tr-y`, o centro da roda |
| `vizinhas.mjs` | pedaços de peça nas pontas das fitas |
| `conferir.cjs` | mede centro, fitas, simetria, luzes e repetição em quatro telas |
| `roda.mjs` | papel e aro da slot, centralização, ponteiro de rubi, contadores em arco e botão de tela cheia |
| `aula.mjs` | os dois giros de aprendizado e as frases |
| `vida.mjs` | o que se mexe só aqui: barcos, baleia, carpas, pavão, ônibus e a bandeira do Arco |
| `arte/pecas.py`, `arte/fundos.py` | fundos dos nove lugares para a roda: peças do Blender e composição |
| `arte/novas/` | peças que a prévia não tem, uma receita por lugar |
| `arte/cenas/` | o que `fundos.py` gera e o jogo carrega: cenas, luzes, recortes e medidas |
| `montar.mjs` | copia a base, aplica as trocas e gera o site com caminhos relativos |

## Diferenças em relação à prévia

- **King (dono, 24/12):** espia por trás do topo da roda, no lugar do letreiro. A troca sai do cetro dele, como na prévia.
- **Fundos próprios (dono, 24/12):** a roda redonda deixa mais fundo à vista que a máquina quadrada: os dois lados do King e os cantos de baixo. Nos nove lugares o monumento cresceu e foi para a direita, a segunda peça cresceu à esquerda, e o que se mexe acompanha cada uma pelos números de `GRUPOS`.
- **Chão do próprio lugar, sem verde sobrando (dono, 24/12):** nada se apoia em nuvem (o Egito é a referência, porque usa a areia) e gramado grande não entra. Quem ocupa o espaço é o que é típico do lugar:
  - Circo: tenda de listras à esquerda, carrossel em cima do palco à direita e a mureta do picadeiro embaixo.
  - Paris: prédios e o Arco do Triunfo com a bandeira, no lugar do moinho.
  - Nova York: estátua redesenhada; dois barquinhos no rio, atrás, e dois embaixo.
  - Monte Fuji: portal sem lanternas; carpas pulam e uma baleia aparece, sopra a água para cima e mergulha.
  - Muralha: sobe pelos dois lados e passa atrás do King, em volta da roda.
  - Taj Mahal: pavão abrindo o leque, no lugar da torre branca.
  - Londres: as laterais são as torres da Tower Bridge, com a passarela no alto e o guarda-corpo embaixo; London Eye colorida e ônibus na avenida.
  - Moscou: três matrioscas na neve.
  - Egito: igual, aprovado como estava.
- **+1.000 no canto de baixo:** saiu do lado direito do King para o monumento aparecer inteiro. Fica embaixo da roda, à direita; o botão de tela cheia, quando aparece, fica no canto da esquerda. É uma regra em `roda.css`, fácil de desfazer.
- **Vãos da roleta:** os mesmos da prévia, com um ×10 só. A imagem do dono tinha três, e isso fazia o ×10 parecer mais comum do que é.
- **Cores:** ×5 rosa e ×10 laranja, como na prévia e nos letreiros MEGA e MAX. Na imagem estão trocadas.
- **O miolo é a slot (dono):** o centro da roda é dividido em três fitas verticais de largura igual, sem quadrado. As nove peças que valem cabem inteiras no círculo.
- **Cinco peças por fita (dono):** três valem e, em cada ponta, aparece um pedaço de outra, na sombra; na fita do meio aparece menos. `vizinhas.mjs` escolhe: nunca repete peça da linha vizinha nem entre as três fitas, e evita a mesma cor na própria fita. Não conta para prêmio. No SUPER, MEGA e MAX os seis pedaços explodem com a grade e os novos caem junto com as peças.
- **Tranco no giro (dono):** no SPIN a roda avança e, um instante depois, só o miolo salta para a frente e assenta (`pulso` em `roda.mjs`). Até a rodada acabar, a roda fica 8% maior e o miolo mais 8% por cima dela, sem cobrir número. O anel dos números é mais largo que na primeira versão.
- **Começa cheio (dono):** 5 escudos e 5 joias no primeiro acesso, para aprender a jogar. É uma vez por jogador.
- **Dois giros de aprendizado (dono):** o 1º giro tem uma troca pronta e o 2º traz o Tony contra o escudo, cada um com uma frase em cima do visor (`aula.mjs`). Uma vez por jogador; para rever, 🎯 no menu e "Aulas do começo".
- **Troca sozinha (dono):** as duas peças se mostram por quase 1 s e a joia troca sem toque, também no giro automático. Na prévia é preciso tocar, e no automático a joia fica guardada.
- **Efeitos:** clarão, sol do MEGA e do MAX, tremor, cometas da moldura, brilho do prêmio, respingos, voo do escudo e da joia e defesa miram a roda e a slot aberta.
- **Ponteiro:** pequeno, com a ponta no aro dourado, sem encostar no número.
- **Fora da placa (pedido do dono):** escudos e joias nos dois cantos de baixo, visor entre a roda e o SPIN.
- **Tela cheia:** liga no primeiro toque em qualquer aparelho que ofereça, e há um botão para voltar a ela. Na prévia é só em Android e só ao tocar no palco.
