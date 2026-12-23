# Manutenção do King Rico

**King Rico Web** (ou **Web**) é o jogo original anterior ao Unity. A prévia fica na branch `preview`.

**King Rico Unity** (ou **Unity**) é a nova versão feita no Unity, na branch `lab/unity-preflight-01`. Mesmo aberta no navegador, ela continua sendo King Rico Unity.

WebGL é uma tecnologia. Use os nomes acima para identificar o jogo em pedidos, tarefas, links e entregas. Se “WebGL” vier sem contexto, confirme a versão antes de editar.

> **Branch da prévia mudou (18/12/2026): agora é `preview`.** A antiga `codex/penalty-clown-preview` está aposentada e não publica mais. Trabalhe e faça push em `preview` (`git fetch origin preview && git checkout -B preview origin/preview`).

**OBRIGATÓRIO antes de qualquer tarefa (qualquer modelo):** puxar o último commit e ler `docs/skills/README.md`, `docs/skills/00-sempre.md`, a skill da área e `docs/HANDOFF.md`. Na resposta final, citar as skills lidas. Ao parar: commit + HANDOFF.

**O jogo de hoje está descrito em um lugar só: [`docs/JOGO-ATUAL.md`](docs/JOGO-ATUAL.md).** O mapa das pastas está no [README](README.md) e o índice dos guias em [docs/README.md](docs/README.md).

> **`HISTORICO-NAO-USAR/` é só histórico (decisão do dono, 23/12/2026).** Park, Factory, outros jogos, RTP, King antigo, artes e guias velhos ficam lá apenas para constar. Nenhuma IA lê, copia, compara, corrige ou se baseia em nada daquela pasta, mesmo que o arquivo diga "aprovado" ou "atual". Se a busca trouxer algo de lá, ignorar. Só o dono manda algo voltar. O que for aposentado entra lá no mesmo commit.

## Regra permanente: equipe e conhecimento compartilhado

Claude, Gemini (inclusive pelo Antigravity) e Codex têm a **mesma hierarquia,
autonomia e responsabilidade**. O dono decide a direção e aprova o produto;
nenhum agente é chefe ou aprovador obrigatório dos demais.

Antes de agir, ler também `docs/FLUXO-CLAUDE-CODEX.md`, consumir as mudanças e
pendências dos colegas e conferir se há trabalho paralelo. Compartilhar pelo
GitHub o código, assets, decisões, descobertas, padrões e ferramentas úteis —
não apenas a conclusão da tarefa. Atualizar o guia pertinente e o HANDOFF no
mesmo trabalho. Nada essencial pode ficar só na conversa, memória ou VM de um agente.

Quando houver trabalho paralelo, explicitar escopo/arquivos e coordenar a divisão
em um registro ou canal realmente compartilhado. Não sobrescrever mudanças de
outro agente nem presumir que ele viu uma mensagem. Todos têm o dever recíproco
de ler, contribuir, revisar e dar continuidade ao trabalho dos demais. Detalhes
operacionais ficam no fluxo entre agentes, sem criar regras conflitantes locais.

## Fontes e limites

- O jogo é só a slot: `Fortune Circus.dc.html` e `ui/` são a base,
  `prototypes/circus-preview/royal*` é a camada da versão atual.
- "Antigo, mas ainda ligado" em `docs/JOGO-ATUAL.md` lista o código velho que o jogo
  ainda carrega. Não é referência e não deve crescer.
- Nunca editar `dist/`, `runtime/` ou `cloud/client.js` como fonte. O build gera
  `/game.html` como redirecionamento; não commitar o export empacotado do editor.
- Os dois arquivos `King Rico.dc.html` e `KingRico.dc.html` têm consumidores;
  não apagar um deles apenas por terem nomes parecidos.
- Assets podem ser referenciados por nomes montados em código. Busca textual
  sem resultados não prova que uma imagem, sprite ou modelo pode ser apagado.

## Compatibilidade

Preserve login Google persistente, saldo compartilhado no Firestore, IDs de
operação e recuperação após recarga. Não importar moedas antigas do localStorage.
Crédito financeiro confirmado e animação do saldo são responsabilidades distintas:
um erro visual não pode perder nem duplicar moedas.

Mudanças na matemática exigem conferir `cloud/engine.cjs`, módulos do jogo,
`firestore.rules`, interface e testes; rodadas já pagas mantêm suas versões.
Firebase deve continuar no Spark, sem Blaze ou Cloud Functions. Preserve o
publicador REST de regras e o workflow existente. Configuração Web pública não
é chave administrativa; credenciais temporárias e arquivos de conta de serviço
nunca entram no Git.

## Trabalho e entrega

Use `docs/DESENVOLVIMENTO.md` para testes proporcionais. Builds apagam e recriam
`dist/`: não executar testes que geram build em paralelo ao navegador de integração.
Gere produção depois da integração. Quando publicar, confirme o resultado real
em Actions e no site, preservando commits que tenham chegado à main.

Para arte, leia `docs/skills/assets.md` e `DESIGN-SYSTEM.md`. Reaproveite o padrão visual
existente. Evidências locais ficam em `work/`, ignorado pelo Git. Documente só o
comportamento atual; proposta e relatório vencido saem dos guias.


## Manter os padrões documentados

Ao finalizar uma mudança aprovada, confira no mesmo commit o guia do assunto:
`docs/JOGO-ATUAL.md` para o que o jogo é, `DESIGN-SYSTEM.md` para direção visual,
`ui/CONTROLS.md` para controles, `docs/skills/rolos-slot.md` para a slot. Troque a
orientação velha pela nova; não deixe as duas lado a lado. Uma mudança só de
documentação exige conferir coerência, links e diff, sem repetir partidas nem
publicar outro build do jogo.

## Estratégia permanente de iteração econômica (decisão do dono, 09/11/2026)

- Pequeno ajuste visual: editar só o necessário, conferir a tela e executar apenas
  o teste específico. Não repetir suítes completas, leituras extensas ou builds
  de produção em cada detalhe sem uma dependência concreta que os exija.
- Entregar a prévia para avaliação cedo. Agrupar ajustes aprovados para uma única
  publicação e conferência completa, evitando um deploy a cada refinamento.
- Commit/push de fonte para colaboração é diferente de publicar: usar `[skip ci]`
  em documentação e checkpoints que não devem disparar deploy. Não chamar uma
  URL remota antiga de prévia atualizada; informar quando a amostra é só local.
  Se o dono precisar testar no celular, publicar o lote no canal de prévia.
- Saldo, pagamentos, matemática e regras exigem os testes financeiros e de
  persistência pertinentes. Preservar as verificações obrigatórias da publicação.
- Reaproveitar o contexto já lido, limitar chamadas e saídas ao necessário e
  comunicar marcos úteis; evitar mensagens repetitivas só para dizer que aguarda.

**Painel e lista de tarefas única: `docs/todo.json` + `docs/TODO.md` (site: https://ric-lab.github.io/King-Rico/todo/)** — compartilhada pelo dono, Claude, GPT/Codex e Gemini. Usar `node scripts/todo.mjs` (`list` / `add` / `move` / `sync`) para ler antes de começar e atualizar ao parar. Nada é de um modelo só.

**Link de teste do dono (único, definitivo): https://ric-lab.github.io/King-Rico/Preview** — ver docs/skills/00-sempre.md.
