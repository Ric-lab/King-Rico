# TESTE · slot dentro da roleta

> **É só um teste, pedido pelo dono em 23/12/2026.** Não é a prévia, não é a oficial e não é tarefa aprovada. Nenhuma IA deve levar isto para `preview` ou `main` do jogo sem o dono pedir.

O jogo é a **V-109** da prévia (commit `2737aeb`), com as mesmas regras, peças, vilões, troca, SURE WIN, saldo de teste e efeitos. Muda só o formato: os rolos ficam dentro da roleta, como em [arte/referencia-do-dono.webp](arte/referencia-do-dono.webp). Resultado: [como-ficou.webp](como-ficou.webp).

## Isolamento

- Nada fora desta pasta foi alterado. O build da prévia e o da oficial não leem `testes/`.
- `montar.mjs` extrai a V-109 para `work/slot-na-roleta/` (ignorado pelo Git) e aplica as mudanças nessa cópia.
- O saldo de teste usa chave própria (`kingRico.teste.slotNaRoleta.v1`). Não há Firebase.
- O commit é fixo: mudanças novas na prévia não entram aqui sozinhas.

## Rodar

```
node testes/slot-na-roleta/montar.mjs
python3 -m http.server 4181 -d work/slot-na-roleta/site
```

## Arquivos

| Arquivo | O que é |
|---|---|
| `roda.css` | lugar, tamanho e moldura; tudo parte de `--tr-x` e `--tr-y`, o centro da roda |
| `vizinhas.mjs` | pedaços de peça nas pontas das fitas |
| `conferir.cjs` | mede centro, fitas, simetria, luzes e repetição em quatro telas |
| `roda.mjs` | papel e aro da slot, centralização, nome, ponteiro de rubi, contadores em arco e botão de tela cheia |
| `aula.mjs` | os dois giros de aprendizado e as frases |
| `montar.mjs` | copia a V-109, aplica as trocas e gera o site com caminhos relativos |
| `arte/cena.webp` | fundo, feito por `arte/cena.py` com o `royal-egypt` da V-109 e o céu da imagem do dono |

## Diferenças em relação à V-109

- **King:** não aparece, como na imagem. Na troca, a joia acende no rubi do ponteiro e o facho desce dali.
- **Vãos da roleta:** ×1, ×2, ×5, ×10 repetidos três vezes, como na imagem. É só desenho: a rodada continua escolhendo o multiplicador, com as chances da V-109. Como o ×10 aparece mais do que sai, isso precisa ser decidido antes de virar jogo.
- **Cores:** ×5 rosa e ×10 laranja, como na V-109 e nos letreiros MEGA e MAX. Na imagem estão trocadas.
- **Fundo:** o mesmo em todos os níveis.
- **O miolo é a slot (dono):** o centro da roda é dividido em três fitas verticais de largura igual, sem quadrado. As nove peças que valem cabem inteiras no círculo.
- **Cinco peças por fita (dono):** três valem e, em cada ponta, aparece um pedaço de outra, na sombra; na fita do meio aparece menos. `vizinhas.mjs` escolhe: nunca repete peça da linha vizinha nem entre as três fitas, e evita a mesma cor na própria fita. Não conta para prêmio. No SUPER, MEGA e MAX os seis pedaços explodem com a grade e os novos caem junto com as peças.
- **Tranco no giro (dono):** no SPIN a roda avança e, um instante depois, só o miolo salta para a frente e assenta (`pulso` em `roda.mjs`). Até a rodada acabar, a roda fica 8% maior e o miolo mais 8% por cima dela, sem cobrir número. O anel dos números é mais largo que na primeira versão.
- **Começa cheio (dono):** 5 escudos e 5 joias no primeiro acesso, para aprender a jogar. É uma vez por jogador.
- **Dois giros de aprendizado (dono):** o 1º giro tem uma troca pronta e o 2º traz o Tony contra o escudo, cada um com uma frase no lugar do letreiro (`aula.mjs`). Uma vez por jogador; para rever, 🎯 no menu e "Aulas do começo".
- **Troca sozinha (dono):** as duas peças se mostram por quase 1 s e a joia troca sem toque, também no giro automático. Na V-109 é preciso tocar, e no automático a joia fica guardada.
- **Efeitos:** clarão, sol do MEGA e do MAX, tremor, cometas da moldura, brilho do prêmio, respingos, voo do escudo e da joia e defesa miram a roda e a slot aberta.
- **Ponteiro:** pequeno, com a ponta no aro dourado, sem encostar no número.
- **Fora da placa (pedido do dono):** nome em cima da roda, escudos e joias nos dois cantos de baixo, visor entre a roda e o SPIN.
- **Tela cheia:** liga no primeiro toque em qualquer aparelho que ofereça, e há um botão para voltar a ela. Na V-109 é só em Android e só ao tocar no palco.
