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
| `roda.mjs` | placa dourada, nome, ponteiro de rubi, contadores em arco e botão de tela cheia |
| `montar.mjs` | copia a V-109, aplica as trocas e gera o site com caminhos relativos |
| `arte/cena.webp` | fundo, feito por `arte/cena.py` com o `royal-egypt` da V-109 e o céu da imagem do dono |

## Diferenças em relação à V-109

- **King:** não aparece, como na imagem. Na troca, a joia acende no rubi do ponteiro.
- **Vãos da roleta:** ×1, ×2, ×5, ×10 repetidos três vezes, como na imagem. É só desenho: a rodada continua escolhendo o multiplicador, com as chances da V-109. Como o ×10 aparece mais do que sai, isso precisa ser decidido antes de virar jogo.
- **Cores:** ×5 rosa e ×10 laranja, como na V-109 e nos letreiros MEGA e MAX. Na imagem estão trocadas.
- **Fundo:** o mesmo em todos os níveis.
- **Tamanho das casas:** cerca de 76 px num celular de 390 px, contra 111 px na V-109 (a primeira versão do teste tinha 64 px).
- **Fora da placa (pedido do dono):** nome em cima da roda, escudos e joias nos dois cantos de baixo, visor entre a roda e o SPIN. A slot passa por cima do anel nos cantos; com a roda parada, ali é sempre divisória.
- **Tela cheia:** liga no primeiro toque em qualquer aparelho que ofereça, e há um botão para voltar a ela. Na V-109 é só em Android e só ao tocar no palco.
