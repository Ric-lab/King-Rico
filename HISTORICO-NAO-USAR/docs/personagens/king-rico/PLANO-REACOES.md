> Atualização 29/11: implementado na branch da prévia com a referência violeta v3
> aprovada; ver README.md desta pasta. Tempos efetivos: intervalo de piscada4,8s,
> pálpebra140ms/wink200ms, alegria720ms e hold, lamento480ms. Plano abaixo preserva
> contexto da direção; fonte/runtime e documentação atual prevalecem.

# King Rico — plano de reações integradas, 29/11/2026

Planejamento solicitado pelo dono. Sem novas poses ou alteração de runtime nesta
etapa. Base visual: proposta simpática violeta hoje na prévia, escala 1,50 e
posição atual. Preservar rosto acolhedor, cores, coroa e acessórios.

## Princípio

O personagem acompanha a APRESENTAÇÃO do resultado. Conhecer o recibo antes do
fim dos rolos não autoriza antecipar a expressão. Um controlador possui a reação
atual e cancela transições antigas quando começa outra rodada/cena. Nunca um
setTimeout de uma rodada passada deve devolver idle no meio de outra animação.
Não acrescentar espera ao botão para terminar uma expressão cosmética.

## Estados e tempos propostos (a validar em movimento)

| Evento visível | Reação | Ritmo inicial proposto |
|---|---|---|
| Repouso | Pose neutra sem balanço/juggling. Duas piscadas normais, depois uma com um olho só, repetindo. | Intervalos suaves de 4–6s; normal 100–150ms, wink 180–240ms. Contagem só no repouso. |
| Giro aceito/início dos rolos | Olhar para baixo e pequena inclinação da cabeça; manter atenção nos rolos. | Entrada 120–180ms. Sustentar até a última parada real, inclusive suspense/turbo. |
| Linha premiada começa a acender | Sorriso cresce, olhos alegres e gesto curto da mão livre. Sem salto comum. | Gesto 600–900ms; depois pose feliz calma enquanto prêmio/voos continuam. |
| Último rolo para sem prêmio nem especial | Pequena queda de sobrancelhas/ombros, sorriso se desfaz por um instante, recuperação. | 250–400ms, recuperação ~150ms; novo giro pode interromper. |
| Vilão revelado/linha vermelha | Olhos abrem e leve recuo, expressão alerta. | Susto inicial 200–300ms, manter alerta durante a cena. |
| Defesa bloqueia ataque | Alívio/sorriso curto após o contato da defesa. | ~400ms; sem lamento de roubo inexistente. |
| Especial coletado (escudo/roleta/controle) | Reconhecimento alegre discreto na revelação/contato. | Compartilhar os cues existentes, não competir com voos/música. |
| Big/Super Win | Celebração mais ampla, preparação para embarcar, salto, piloto de perfil. | Seguir cronologia única do avião; não começar outro loop independente. |

Intervalos são direção de produção, não código aplicado nem valores aprovados por
teste. A piscada com um olho é bem breve e simpática, sem sobrancelha malandra.
Dois olhos fechados / um olho fechado exigem desenhos próprios; não esmagar o
olho por escala. O olhar para baixo precisa continuar dentro das órbitas.

## Transições e prioridades

1. Avião e cena de vilão possuem o personagem durante sua sequência.
2. Giro seguinte substitui celebração/lamento/repouso assim que aceito pelo jogo.
3. Prêmio/especial substitui olhar para os rolos somente ao ser revelado.
4. Repouso é fallback após encerrar a reação, não um timer concorrente.

Se tocar spin durante uma piscada, abrir suavemente em cerca de 60–100ms enquanto
começa a baixar o olhar. Não esperar a piscada acabar e não cortar para outra
pose desalinhada. Se o giro falhar por saldo/rede, voltar ao repouso sem simular
resultado. Se trocar de aba, pausar apresentação; na volta sincronizar com o
estado atual, sem reproduzir fila atrasada de piscadas/reações.

Prêmio pequeno continua sendo prêmio, mesmo abaixo da aposta: reação proporcional,
sem lamento simultâneo. Não chamar rodada de perda se entregou um power-up. No
Good Luck/turbo/auto usar entradas curtas e gesto→pose sustentada, evitando
reiniciar pulos em cada parada ou atrasar os cinco giros.

Com o personagem ampliado e parcialmente atrás do prêmio, priorizar olhos,
sobrancelhas, boca, ombros e mão visível. Comemoração normal não deve invadir o
saldo/engrenagem. Movimento corporal completo só quando sair para o avião.

## Avião: continuidade

Implementação atual em ui/park/bigwin-flight.js: aproximação até 1500ms, embarque
1500–2600ms, piloto/voo após 2600ms. ui/park/king-boarding.js define fases de
agachar, subir, ápice, cair e perfil. Reusar esses marcos, sem timer separado.
Ajustar antecipação final ao ponto de saída: terminar o gesto, apoiar/agachar,
pular e assumir o perfil no contato com cockpit, mantendo coroa/escala/posição.
O ator da nuvem e o ator do salto devem parecer uma continuação; nunca duplicar
King visível ou trocar de expressão/escala no corte. Retorno só após concluir a
cena real, sem idle disparado no meio do voo.

## O que foi encontrado no código

- Fortune Circus.dc.html: giro entra em root; três colunas têm paradas nominais
  1800/2420/3040ms antes de suspense/turbo; payout após último onDone +240ms.
- payout hoje escolhe cheer/happy/idle/sad e agenda idle em 3400/2200ms; tristeza
  comum depende de sequência seca. Isso difere do novo pedido e deverá mudar.
- Tony/Tucker/Ray já pedem surprise na entrada e idle na saída. Precisam passar
  pela mesma autoridade de estados para não concorrer com payout/avião.
- Cenas especiais, moedas e roletas podem prolongar apresentação; não deduzir
  término apenas de spinning=false ou usar atraso fixo para todas as situações.

## Produção por etapas

1. Fazer neutro→piscar→wink e neutro→olhar para baixo com a MESMA fonte visual.
   Validar mudança de direção durante a piscada e manutenção de identidade.
2. Acrescentar felicidade curta, lamento e susto; ligar às marcações reais antes
   de refinar movimentos secundários. Ver em tamanho final, não só arte grande.
3. Adaptar celebração/embarque/perfil ao mesmo personagem e cronologia do avião.
4. Revisar combinações em giro normal, turbo/auto, bônus, vilão com/sem defesa,
   zero estoque e prêmio grande; interrupção em início/meio/fim da expressão.

A fonte anterior/master/editor e biblioteca existente ficam preservados. Não gerar
outra família de 24 poses antes de validar as transições curtas da etapa 1.
