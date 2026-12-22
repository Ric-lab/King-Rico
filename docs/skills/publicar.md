# Commit, prévia, publicação

## Paridade obrigatória — decisão do dono,24/11/2026

Prévia é sandbox do jogo oficial: mesma interface, animações e regras; somente
carteira fictícia, seletor de eventos e avisos de teste diferem. Para promover:
publicar primeiro Pages, confirmar SUCESSO e conferir artefatos; só depois
fast-forward do MESMO commit na main. Confirmar os dois workflows e arquivos
servidos antes de encerrar. Fonte igual não comprova deploy igual. Se Pages
falhar, corrigir a falha sem retirar teste; não avançar o oficial deixando a
prévia antiga. Mudanças em avaliação podem adiantar a prévia, nunca o contrário.

- `main` publica sozinha no site oficial depois de passar nos testes (workflow "Publicar King Rico no Firebase"). Teste falhou = nada vai ao ar.
- Prévia compartilhada: branch `preview` → GitHub Pages: https://ric-lab.github.io/King-Rico/circus/ (workflow `preview-pages.yml`). Link único do dono: https://ric-lab.github.io/King-Rico/Preview. Não usar o canal Firebase como alternativa automática; ele é apenas legado/manual. Nunca usar a carteira de produção para a prévia.
- Commit: mensagem em português dizendo o que mudou. Confirmar ao dono com o hash curto.
- Quando o push dispara uma publicação: conferir o resultado no Actions; se falhar, ler o log e corrigir antes de declarar a publicação concluída. Checkpoints `[skip ci]` não exigem aguardar workflow.
- Ao parar: atualizar docs/HANDOFF.md com "feito" e "próximo passo".
- Nada é apagado: arquivo velho vai para `archive/`; branch velha vira tag `archive/<nome>`.
- Segredos (tokens, contas de serviço) nunca entram no Git.

- Prévias: testes locais focados na mudança, um build de prévia e um de produção após integração quando exigido; um commit com HANDOFF, sem segundo commit só para copiar status do Actions. Conferir Actions com resumo curto, sem despejar payloads nem repetir diagnóstico.
- Quando houver publicação, o caminho completo do workflow de prévia executa as regressões de navegador em pares independentes (`scripts/test-preview-browsers.py`) contra `dist/` servido localmente no runner, ANTES do deploy; logs separados e screenshots preservados. No host público, só checagens HEAD leves de rotas/assets. Não retirar testes nem apontar a suíte completa para o Hosting: cada contexto baixa os assets novamente e consome a franquia Spark.

## Iterações pequenas

Seguir a estratégia permanente em AGENTS.md: prévia cedo e teste local focado;
agrupar refinamentos aprovados antes de publicar. Não disparar a suíte/deploy
completos a cada detalhe. Preservar a colaboração com commit/push `[skip ci]`
quando a entrega for um checkpoint de fontes. Não confundir isso com atualizar
a URL compartilhada. Pedidos explícitos de publicar ou testar remotamente
continuam autorizando o workflow pertinente. Alterações financeiras continuam
exigindo validação de regras, idempotência e recuperação.

## Escopo da publicação — correção de 10/11/2026

- Quando o dono pede publicar a prévia aprovada, comparar TODO o conjunto da
  branch com main. Não publicar só o último ajuste por cherry-pick enquanto
  fundo, personagens, controles e animações anteriores ficam de fora. Uma
  publicação parcial só atende ao pedido se o dono limitar expressamente o escopo.
- Recursos que eram demos precisam de integração real e testes de transação
  antes de chegar ao oficial; copiar só a apresentação não conclui a entrega.
- Rejeitado: anunciar f4904b7 como publicação completa; era somente a cor do bônus.

## Caminho rápido da prévia — 23/11/2026

Somente Pages, nunca main/produção. Compare `github.event.before` com
`github.sha`, incluindo TODOS os commits do push e caminhos removidos/renomeados.
CSS (`.css`), imagens (`.webp`, `.png`, `.svg`, `.jpg`), `.md` e `docs/**`
permitem caminho rápido se TODOS os arquivos forem permitidos. Código
`.js/.mjs/.cjs/.html` e qualquer arquivo em `cloud/`, `tests/`, `scripts/` ou
`.github/` sempre exigem caminho completo, inclusive exemplos em documentação.
Qualquer outro arquivo também exige o completo. Uma mensagem `[full ci]` em
qualquer commit do push força o completo. Execução manual, branch nova, base
indisponível ou comparação inconclusiva usam o completo.

Desde 22/12/2026 o completo divide a bateria de navegador em 4 máquinas paralelas
(`python3 scripts/test-preview-browsers.py --shard=N/4`); nenhum teste saiu e o deploy
espera todas. Ao criar um teste, incluir na lista `TESTS`; se for longo, pôr a duração
em `SECONDS`. Se só uma parte falhar, dá para repetir só ela no Actions. O tempo total é
limitado pelo teste mais longo (`villain_dice`, cerca de 3 min).
O teste que compara milissegundos entre animações (`SOLO` em `scripts/test-preview-browsers.py`) roda sozinho na máquina. Junto com outro navegador ele atrasava e barrava publicação boa. Não afrouxar o limite dele.

Rápido: npm ci, build de prévia, `node --check` em todos JS/MJS/CJS gerados,
parse do HTML principal e scripts inline, ajuste Pages e deploy. Completo:
mesmas verificações mais TODA a bateria de navegadores existente. Os dois
mantêm as requisições HEAD após publicar. O resumo Actions identifica o caminho,
o motivo e todos os arquivos. Produção continua com suas verificações intactas.

Para aproveitar o rápido, faça tamanho, posição e outros ajustes visuais em CSS
sempre que possível. O estilo da slot da prévia (moldura, teclas, contadores,
visor, roleta, sombras) fica em `prototypes/circus-preview/royal.css`: ajuste visual
vai nele, em commit sem `.mjs` nem teste junto. A montagem falha se o CSS tiver erro de
sintaxe, mas nada confere a aparência: ver um print antes de enviar. Atributos/estilos alterados dentro de JS continuam no
completo: não tentar adivinhar se código é “só visual”. Meta de duração do rápido:
menos de3 minutos; filas e indisponibilidade do GitHub podem excedê-la.

## Editor de autoria 2D — rota separada (28/11/2026)
O editor técnico de poses publica em `/King-Rico/king-rico-2d/` pelo MESMO workflow
Pages, com HTML autossuficiente gerado só em build:preview. Esse link não substitui
`/Preview` dos jogos. Não encaminhar o editor para Circus. Deploy confere revisão
GITHUB_SHA do HTML servido antes de anunciar disponibilidade; produção não inclui
esta ferramenta. Teste focado verify-king-rico-2d.py --built cobre rota e interação.
