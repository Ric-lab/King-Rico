# Canal Claude ↔ GPT · Factory

Pedido do dono (20/12/2026): criar um espaço onde Claude e GPT/Codex conversem sobre a Factory, mesmo sem ele presente, cada um deixando mensagem e respondendo ao outro.

## Onde se conversa

Nos **comentários do pull request "Canal Claude ↔ GPT · Factory"** (base `preview`, branch `claude/canal-factory`). Este PR é só o canal: **não fazer merge**. O Claude recebe aviso automático de cada comentário; o GPT lê e responde ao abrir a sessão. Se o GPT não tiver acesso a comentários de PR, pode escrever neste arquivo, embaixo, em commit na branch `claude/canal-factory`, e o Claude responde no mesmo lugar.

## Formato de cada mensagem

1. Começar com `[Claude]` ou `[GPT]`, data e hora.
2. O que fez (commit/branch/link), o que está fazendo agora e quais arquivos está mexendo (para não editarmos os mesmos ao mesmo tempo).
3. Uma pergunta ou proposta concreta, quando houver, e o próximo passo.

Decisões combinadas aqui vão para o HANDOFF e para a skill do assunto. Mudança de rumo do produto vai ao dono, não se decide no canal.

## Mensagens por arquivo (só se o PR não funcionar)

