# Passaporte: a volta ao mundo do teste

> **Montado só no teste da slot na roleta.** A prévia e a oficial não têm passaporte.

## O que o dono pediu (26/12/2026)

- "Pensei em fazer um passaporte verde para ser sorteado. Ele é a forma de liberar os cenários, aí você junta X e depois paga com moedas a viagem."
- "A viagem tem que ser difícil mesmo, quero chegar em 15 cenas, cada uma deve demorar umas 10h para passar. Ou seja, 150h de gameplay, porém a primeira é rápida e vai a cada uma mais demorada/difícil de passar."
- "Faça uma capa arte do passaporte caprichada, veja os padrões de arte que temos."
- "Vamos ajustar os pontos que apresentou. Tira o escrito passaporte do passaporte. Coloca aquela linha curva tipo de viagem de foguete, tipo da NASA, por cima do globo no passaporte. Aí colocar ali pra gente testar."
- "Essa coisa não é branca, é bolinha fina dourada com vermelho no meio."

## Como funciona

1. **Ganhar.** O passaporte é a décima primeira peça das fitas. Três em linha valem 1 carimbo e não pagam moeda; solto, ele só enfeita. Todo passaporte sai da gráfica com 2 carimbos, e a primeira viagem pede só mais um.
2. **Prêmio da página.** Cabem 10 carimbos por página (3 no primeiro lugar, 6 no segundo). Página cheia paga 2 apostas por carimbo e enche os escudos e as joias. A primeira paga pelo menos 100 moedas, o preço da primeira passagem.
3. **Tucker.** Do segundo lugar em diante, quando há carimbo na página, é atrás dele que o Tucker vem, com metade de chance no dado. Leva no máximo um por página e nunca mexe em página cheia. O escudo barra.
4. **Viagem.** Com o visto completo, o botão VIAJAR cobra a passagem e abre o lugar seguinte. Ele só acende se sobrarem 20 apostas na carteira.
5. **Depois do último lugar pronto** (Sydney, o 13º), a próxima parada aparece como "Em breve", e os carimbos continuam enchendo páginas de prêmio.

A carteira decide tudo antes de a tela mostrar: recarregar no meio de um prêmio ou de uma viagem não perde nada. O contador de carimbos ficou no lugar do nível, na carteira, e tocar nele abre o passaporte.

Atalhos na aba Escolhas, no grupo Passaporte: ganhar carimbo, encher a página, Tucker leva um, escudo protege, viagem pronta e volta do começo. Os quatro primeiros valem no próximo giro.

| Arquivo | O que é |
|---|---|
| `passaporte.cjs` | as regras e a curva, sem desenho |
| `passaporte.mjs`, `passaporte.css` | contador, passaporte aberto, página cheia, viagem e mapa |
| `carimbos.mjs` | os 15 carimbos, todos preenchendo o mesmo círculo |
| `passaporte.test.mjs` | as regras testadas pelo motor do jogo |
| `curva.mjs` | joga a volta inteira e mede |

## A curva

| Lugar | Tempo | Carimbos | Passagem |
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
| 13 | 18 h | 130 | 15.000 |
| 14 | 20 h | 140 | 17.000 |
| 15 | 21 h | 150 | final da volta |

Medido com `curva.mjs` em 8 voltas completas, com as regras que estão no jogo (Tucker, escudo e prêmio de página incluídos): apostas de 5, 10 e 100 com 5.000 moedas e aposta de 10 com 1.000, dois jogadores cada. O total ficou entre 146,6 e 150,5 horas, ninguém zerou e ninguém esperou por moeda. A hora vale 554 giros, o ritmo do automático medido no ar; quem gira na mão demora mais.

Numa volta, o Tucker leva de 47 a 63 carimbos e o escudo barra de 374 a 424 tentativas.

## O que as medidas mostram

- **Quem segura o jogador é o passaporte, e o preço é simbólico.** O saldo cresce uns 0,45 da aposta por giro, prêmio de página incluído. Quem aposta 10 chega ao fim com uns 295 mil, e quem aposta 100, com 3,8 milhões. Nenhum preço fixo pesa para todos.
- **Pagar a viagem recomeça a onda do diretor** (`phase:'sobe'`, `anchor` no saldo que sobrou). Sem isso o diretor lê a compra como azar, fica no modo de saldo baixo e o ganho dobra.
- **A trava das 20 apostas é necessária.** Sem ela, contas novas zeravam ao viajar.
- **MAX e festa sumiam depois do primeiro pico.** A onda entrava em `desce` e só voltava a subir quando o saldo caía até perto do começo, o que não acontecia, porque ele continuava subindo. Em 181 mil giros simulados depois da primeira meia hora não saiu nenhum MAX. Aqui a descida acaba também por tempo (120 a 180 giros, com prêmios menores), e depois de seis festas sem MAX a próxima é certa: sai um MAX por hora, com no máximo 2,5 horas de espera, até o fim da volta. **A prévia continua com o defeito**, porque usa o mesmo `director.mjs`; o conserto só entra lá se o dono pedir. A regra da oficial é outra e não foi medida.

## O que falta

- As cenas 14 e 15. Sugestão: México, com Chichén Itzá, e o Castelo do King Rico como final. Ao entrar cada uma, subir `PRONTOS` em `passaporte.cjs`, pôr o lugar em `PLACES` e tirá-lo da lista extra de `VOLTA`, em `passaporte.mjs`.
- Onde salvar: 150 horas de avanço precisam ficar na conta, porque o teste e a prévia guardam só no aparelho.
- Quem já joga a oficial: hoje o botão de fundo abre os nove lugares para todo mundo. Se o passaporte for para lá, é preciso decidir o que essas pessoas mantêm aberto.

## A capa

`arte/passaporte/`: `capa.webp` é a capa inteira, `roda-passaporte.webp` é a peça da slot, com coroa e globo maiores, e `roda-capa-passaporte.webp` é a capa que abre na tela. A palavra PASSAPORTE saiu. A curva é a do emblema da NASA, um rastro que passa por cima do globo e sobe para fora dele, feita de bolinhas douradas finas com o centro vermelho; o mesmo rastro aparece na viagem e no mapa.

Passaporte de verdade tem 88 × 125 mm, e a capa segue essa proporção; mais larga, ela tapava 60% do medalhão colorido, como a moeda redonda que o dono reprovou. Agora tapa 53%, com a cor à vista dos dois lados. A coroa segue as proporções da coroa da slot, a letra é a do letreiro aprovado e o acabamento é o de `arte/padrao.py`. Os continentes são os de verdade (Natural Earth, domínio público, pelo pacote world-atlas 2.0.2). O verde é mais fundo e mais frio que o da esmeralda.

```
export PASTA=testes/slot-na-roleta/arte/passaporte
python -B $PASTA/capa.py /tmp/capa 1600 32 && python -B $PASTA/acaba.py /tmp/capa $PASTA/capa.webp
python -B $PASTA/capa.py /tmp/peca 900 32 versao=fita && python -B $PASTA/acaba.py /tmp/peca $PASTA/roda-passaporte.webp versao=fita
python -B $PASTA/capa_da_tela.py $PASTA/capa.webp $PASTA/roda-capa-passaporte.webp
```

A foto do visto e a do mapa são as mesmas do botão de fundo (`arte/minis/`); mudou um cenário, rodar `minis.cjs` de novo.
