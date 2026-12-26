# Passaporte: a ideia do dono, a curva e a capa

> **Ainda não está no jogo.** É proposta medida, guardada no teste. O dono pediu a opinião e a capa; montar no teste depende do sim dele.

## O que o dono pediu (26/12/2026)

- "Pensei em fazer um passaporte verde para ser sorteado. Ele é a forma de liberar os cenários, aí você junta X e depois paga com moedas a viagem."
- "A viagem tem que ser difícil mesmo, quero chegar em 15 cenas, cada uma deve demorar umas 10h para passar. Ou seja, 150h de gameplay, porém a primeira é rápida e vai a cada uma mais demorada/difícil de passar."
- "Faça uma capa arte do passaporte caprichada, veja os padrões de arte que temos."

## A curva proposta

Trinca de passaportes vale 1 carimbo. Dez carimbos enchem uma página, e cada página cheia dá um prêmio; da cena 5 em diante, a cena de número N pede N páginas. As trincas ficam mais raras com o avanço: uma a cada 28 giros no começo e uma a cada 80 no fim.

| Cena | Tempo | Carimbos | Preço da viagem |
|---|---|---|---|
| 1 | 3 min | 1 (pede 3, começa com 2) | 100 |
| 2 | 20 min | 6 | 300 |
| 3 | 1 h | 20 | 800 |
| 4 | 2 h | 30 | 1.500 |
| 5 | 4 h | 50 | 3.000 |
| 6 | 6 h | 60 | 5.000 |
| 7 | 8 h | 70 | 6.500 |
| 8 | 10 h | 80 | 8.000 |
| 9 | 12 h | 90 | 10.000 |
| 10 | 14 h | 100 | 11.500 |
| 11 | 16 h | 110 | 13.000 |
| 12 | 17 h | 120 | 14.000 |
| 13 | 18 h 30 | 130 | 15.000 |
| 14 | 20 h | 140 | 17.000 |
| 15 | 21 h | 150 | final da volta |

`curva.mjs` joga isso no motor do jogo, giro por giro. Em 16 jornadas completas (apostas de 5, 10 e 100 com 5.000 moedas e aposta de 10 com 1.000, quatro jogadores cada), o total ficou entre 148,6 e 150,7 horas, ninguém zerou e ninguém esperou por moeda. A hora vale 554 giros, o ritmo do automático medido no ar.

## O que as medidas mostram

- **Quem segura o jogador é o passaporte.** O saldo cresce uns 0,3 da aposta por giro, então nenhum preço fixo dura: quem aposta 100 termina com 2,5 milhões.
- **Pagar a viagem precisa recomeçar a onda do diretor** (`phase:'sobe'`, `anchor` no saldo que sobrou). Sem isso o diretor lê a compra como azar, fica no modo de saldo baixo e o ganho dobra.
- **A viagem só acende quando sobra moeda para mais 20 giros.** Sem essa trava, contas novas zeravam.
- **MAX e festa somem depois do primeiro pico.** A onda entra em `desce` e só volta a subir quando o saldo cai de novo até perto do começo, o que não acontece, porque ele continua crescendo na descida. Em 36 jogadores simulados com aposta fixa de 10 a 100, somando 181 mil giros depois do giro 300 (a primeira meia hora), não saiu nenhum MAX; SUPER e MEGA continuam saindo. A prévia usa o mesmo `director.mjs`; a regra da oficial é outra e não foi medida. Não foi mexido: é decisão de economia do dono, e pesa num jogo de 150 horas.

## A definir com o dono

- As duas cenas que faltam para 15 (há 13 no teste).
- O prêmio de cada página cheia.
- Se vilão pode roubar carimbo, com o escudo protegendo: hoje a curva fica mais longa, e isso a deixaria também mais difícil.
- Onde salvar: 150 horas de avanço precisam ficar na conta, porque o teste e a prévia guardam só no aparelho.
- Quem já joga a oficial: hoje o botão de fundo abre os nove lugares para todo mundo. Se o passaporte for para lá, é preciso decidir o que essas pessoas mantêm aberto.

## A capa

`arte/passaporte/`: `capa.webp` é a capa inteira e `roda-passaporte.webp` é a peça da slot, com coroa e globo maiores. Passaporte de verdade tem 88 × 125 mm, e a capa segue essa proporção; mais larga, ela tapava 60% do medalhão colorido, como a moeda redonda que o dono reprovou. Agora tapa 53%, com a cor à vista dos dois lados.

A coroa segue as proporções da coroa da slot, a letra é a do letreiro aprovado e o acabamento é o de `arte/padrao.py`. Os continentes são os de verdade (Natural Earth, domínio público, pelo pacote world-atlas 2.0.2). O verde é mais fundo e mais frio que o da esmeralda.

```
export PASTA=testes/slot-na-roleta/arte/passaporte
python -B $PASTA/capa.py /tmp/capa 1600 32 && python -B $PASTA/acaba.py /tmp/capa $PASTA/capa.webp
python -B $PASTA/capa.py /tmp/peca 900 32 versao=fita && python -B $PASTA/acaba.py /tmp/peca $PASTA/roda-passaporte.webp versao=fita
```

Para entrar no jogo, a peça usa os mesmos números de quadro e recorte do escudo em `reel-symbols.css`.
