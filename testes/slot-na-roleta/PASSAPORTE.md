# Passaporte: a volta ao mundo do teste

> **Montado só no teste da slot na roleta.** A prévia e a oficial não têm passaporte.

## O que o dono pediu (26/12/2026)

- "Pensei em fazer um passaporte verde para ser sorteado. Ele é a forma de liberar os cenários, aí você junta X e depois paga com moedas a viagem."
- "A viagem tem que ser difícil mesmo, quero chegar em 15 cenas, cada uma deve demorar umas 10h para passar. Ou seja, 150h de gameplay, porém a primeira é rápida e vai a cada uma mais demorada/difícil de passar."
- "Faça uma capa arte do passaporte caprichada, veja os padrões de arte que temos."
- "Vamos ajustar os pontos que apresentou. Tira o escrito passaporte do passaporte. Coloca aquela linha curva tipo de viagem de foguete, tipo da NASA, por cima do globo no passaporte. Aí colocar ali pra gente testar."
- "Essa coisa não é branca, é bolinha fina dourada com vermelho no meio."
- Sobre as duas cenas que faltavam: "O penúltimo é na lua. E o último é no espaço."
- Depois de ver as bolinhas: "O passaporte tem várias bolinhas vermelhas. Queria algo contínuo, com as pontas finas e o meio mais largo."
- "Vamos padronizar a coroa com o modelo da moeda, 3 pontas. No King continua a que está com 5, mas passamos a representá-la com 3 pontas e em vista frontal, assim como o passaporte também, sem mostrar as folhas dele."
- Depois de ver a coroa modelada: "Não gostei da coroa que fez, quero igual à do escudo." E a joia: "Fica na coroa. Na representação dela em outros lugares não tem a cor, fica só tipo em relevo."
- Com a coroa nova na capa: "O encaixe no globo do passaporte precisa melhorar, e pode deixar nessa aplicação com a joia azul." Depois: "O encaixe da coroa é na borda dourada e não no globo."
- Do traço que veio depois, que à direita subia reto e acabava numa ponta solta: "A linha vermelha do passaporte não faz a curva certo do lado direito."
- Depois de jogar: "Sem vilão roubar carimbo. Não rouba nada do passaporte."
- "Na hora de fechar e mudar de lugar, sem transição elaborada de pontinhos vermelhos e passaporte viajando. Apertou o viajar, já vai pra fase e pronto."
- "O limite máximo de aposta também é algo que libera com os níveis."

## Como funciona

1. **Ganhar.** O passaporte é a décima primeira peça das fitas. Três em linha valem 1 carimbo e não pagam moeda; solto, ele só enfeita. Todo passaporte sai da gráfica com 2 carimbos, e a primeira viagem pede só mais um.
2. **Prêmio da página.** Cabem 10 carimbos por página (3 no primeiro lugar, 6 no segundo). Página cheia paga 2 apostas por carimbo e enche os escudos e as joias. A primeira paga pelo menos 100 moedas, o preço da primeira passagem.
3. **Nenhum vilão mexe no passaporte.** Tony, Tucker e Ray continuam atrás do que sempre levaram; carimbos e moedas guardadas na página nunca saem.
4. **Viagem.** Com o visto completo, o botão VIAJAR cobra a passagem e, no mesmo toque, o passaporte some e o lugar novo já está na tela. Ele só acende se sobrarem 20 apostas na carteira.
5. **Aposta máxima.** Cada lugar tem a sua, da tabela abaixo. No limite, a tecla + vira um cadeado, e tocar nela mostra em que parada abre a próxima. O visto diz a aposta que a viagem libera, e a tecla + pulsa ao chegar. A carteira recusa valor acima do limite, e uma aposta guardada de antes desce sozinha para ele.
6. **O fim da volta.** A penúltima parada é a Lua e a última, o Espaço (dono, 26/12). Do Espaço não sai viagem: os 150 carimbos dele fecham a volta, o visto recebe o carimbo COMPLETA, o contador diz COMPLETO e os carimbos seguintes continuam enchendo páginas de prêmio.

A carteira decide tudo antes de a tela mostrar: recarregar no meio de um prêmio ou de uma viagem não perde nada. O contador de carimbos ficou no lugar do nível, na carteira, e tocar nele abre o passaporte.

Atalhos na aba Escolhas, no grupo Passaporte: ganhar carimbo, encher a página, viagem pronta e volta do começo. Os dois primeiros valem no próximo giro.

| Arquivo | O que é |
|---|---|
| `passaporte.cjs` | as regras e a curva, sem desenho |
| `passaporte.mjs`, `passaporte.css` | contador, passaporte aberto, página cheia, viagem, mapa e limite da aposta |
| `carimbos.mjs` | os 15 carimbos, todos preenchendo o mesmo círculo |
| `passaporte.test.mjs` | as regras testadas pelo motor do jogo |
| `curva.mjs` | joga a volta inteira e mede |

## A curva

| Lugar | Tempo | Carimbos | Passagem | Aposta até |
|---|---|---|---|---|
| 1 | 3 min | 1 (pede 3, começa com 2) | 100 | 25 |
| 2 | 20 min | 6 | 300 | 50 |
| 3 | 1 h | 20 | 800 | 100 |
| 4 | 2 h | 30 | 1.500 | 250 |
| 5 | 4 h | 50 | 3.000 | 500 |
| 6 | 6 h | 60 | 5.000 | 500 |
| 7 | 8 h | 70 | 6.500 | 1.000 |
| 8 | 10 h | 80 | 8.000 | 1.000 |
| 9 | 12 h | 90 | 10.000 | 2.500 |
| 10 | 14 h | 100 | 11.500 | 2.500 |
| 11 | 16 h | 110 | 13.000 | 5.000 |
| 12 | 17 h | 120 | 14.000 | 5.000 |
| 13 | 18 h | 130 | 15.000 | 10.000 |
| 14 | 20 h | 140 | 17.000 | 10.000 |
| 15 | 21 h | 150 | final da volta | 10.000 |

Medido com `curva.mjs` em 4 voltas completas, com as regras que estão no jogo: apostas de 5 e 100 com 5.000 moedas, aposta de 10 com 1.000 e a aposta máxima de cada lugar com 5.000. O total ficou entre 148,7 e 150 horas, ninguém zerou e ninguém esperou por moeda. A hora vale 554 giros, o ritmo do automático medido no ar; quem gira na mão demora mais. Sem o roubo de carimbos a volta tinha encolhido para 142 horas, e o vão entre as trincas subiu uns 5% para devolver a meta.

A aposta não apressa a viagem, porque o carimbo conta giro. Quem joga sempre no limite chega a cada lugar com mais de 100 apostas novas na carteira.

## O que as medidas mostram

- **Quem segura o jogador é o passaporte, e o preço é simbólico.** O saldo cresce uns 0,45 da aposta por giro, prêmio de página incluído. Quem aposta 10 chega ao fim com uns 290 mil, quem aposta 100, com 3,8 milhões, e quem joga no limite, com uns 220 milhões. Nenhum preço fixo pesa para todos.
- **Pagar a viagem recomeça a onda do diretor** (`phase:'sobe'`, `anchor` no saldo que sobrou). Sem isso o diretor lê a compra como azar, fica no modo de saldo baixo e o ganho dobra.
- **A trava das 20 apostas é necessária.** Sem ela, contas novas zeravam ao viajar.
- **MAX e festa sumiam depois do primeiro pico.** A onda entrava em `desce` e só voltava a subir quando o saldo caía até perto do começo, o que não acontecia, porque ele continuava subindo. Em 181 mil giros simulados depois da primeira meia hora não saiu nenhum MAX. Aqui a descida acaba também por tempo (120 a 180 giros, com prêmios menores), e depois de seis festas sem MAX a próxima é certa: sai um MAX por hora, com no máximo 2,5 horas de espera, até o fim da volta. **A prévia continua com o defeito**, porque usa o mesmo `director.mjs`; o conserto só entra lá se o dono pedir. A regra da oficial é outra e não foi medida.

## O que falta

- O prêmio de quem completa a volta: hoje sai só o da página. É decisão do dono.
- Onde salvar: 150 horas de avanço precisam ficar na conta, porque o teste e a prévia guardam só no aparelho.
- Quem já joga a oficial: hoje o botão de fundo abre os nove lugares para todo mundo. Se o passaporte for para lá, é preciso decidir o que essas pessoas mantêm aberto.

## A capa

`arte/passaporte/`: `capa.webp` é a capa inteira, `roda-passaporte.webp` é a peça da slot, com coroa e globo maiores, e `roda-capa-passaporte.webp` é a capa que abre na tela. A palavra PASSAPORTE saiu. A curva é uma órbita, como a do emblema da NASA: sai de trás do aro à esquerda, dá a volta, cruza por cima do globo, dá a mesma volta à direita e some atrás do aro. É um traço só, de ouro com o miolo vermelho, fino nas pontas e largo no meio. O mesmo traço liga os lugares no mapa e, nas laterais, passa de uma fileira para a outra em meia-lua. A capa é vista de frente, com a lombada marcada à esquerda e sem folhas aparecendo.

Passaporte de verdade tem 88 × 125 mm, e a capa segue essa proporção; mais larga, ela tapava 60% do medalhão colorido, como a moeda redonda que o dono reprovou. Agora tapa 53%, com a cor à vista dos dois lados. A coroa é a do escudo, desenhada em `arte/coroa/coroa.mjs`, a mesma da peça da slot; ela entra em `acaba.py`, encaixada no aro dourado: a base ganha a curva do aro e assenta no ouro, que segue inteiro embaixo dela, sem chegar ao globo (`ENCAIXE`). A letra é a do letreiro aprovado e o acabamento é o de `arte/padrao.py`. Os continentes são os de verdade (Natural Earth, domínio público, pelo pacote world-atlas 2.0.2). O verde é mais fundo e mais frio que o da esmeralda.

```
export PASTA=testes/slot-na-roleta/arte/passaporte
python -B $PASTA/capa.py /tmp/capa 1600 32 && python -B $PASTA/acaba.py /tmp/capa $PASTA/capa.webp
python -B $PASTA/capa.py /tmp/peca 900 32 versao=fita && python -B $PASTA/acaba.py /tmp/peca $PASTA/roda-passaporte.webp versao=fita
python -B $PASTA/capa_da_tela.py $PASTA/capa.webp $PASTA/roda-capa-passaporte.webp
```

A foto do visto e a do mapa são as mesmas do botão de fundo (`arte/minis/`); mudou um cenário, rodar `minis.cjs` de novo.
