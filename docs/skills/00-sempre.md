# Sempre

- **O jogo de hoje está em [`docs/JOGO-ATUAL.md`](../JOGO-ATUAL.md).** Ler antes de tudo.
- **`HISTORICO-NAO-USAR/` é só histórico.** Nenhuma IA se baseia em nada de lá, nem para arte, regra, número, código ou "como era". Se a busca trouxer algo da pasta, ignorar. Só o dono manda algo voltar. O que for aposentado entra lá no mesmo commit.
- Trabalho em equipe obrigatório: Claude, Gemini/Antigravity e Codex são colegas de mesma hierarquia. Ler e compartilhar o trabalho pelo GitHub, guias e HANDOFF; nada essencial só na própria sessão/VM. Seguir `docs/FLUXO-CLAUDE-CODEX.md`, coordenar sobreposições e preservar mudanças dos colegas.
- Público: terceira idade, como criança. Arrastar e ver o que acontece. Quase sem texto. Alvos grandes.
- Tudo ancorado no circo: King Rico, Tony, Tucker e Ray. Colorido e alegre. Nada que destoe.
- O dono é o revisor humano. O modelo é o game designer: decide e executa; não devolve perguntas óbvias.
- Respostas curtas. Não falar de tokens/limites.
- Commit só quando o dono pedir, e confirmar com o hash.
- Fonte oficial = GitHub `main`. Cópias de trabalho (projeto do Claude, VM do Codex) não valem até o commit.
- Nunca mexer no que não foi pedido. Mudança pequena = só aquilo.
- Antes de dizer "pronto": ver o resultado (print/teste). Sem ver, dizer "não conferi".
- O jogo é só a slot (`/circus`). Os endereços antigos redirecionam para ela.

## Lista de tarefas (Painel Web + JSON/MD)
- Site compartilhado: **https://ric-lab.github.io/King-Rico/todo/** (3 colunas: **A Fazer**, **Na Prévia (Testar)**, **Feito**).
- Fonte estruturada única dos 3 modelos (Claude, GPT/Codex, Gemini): `docs/todo.json` + CLI `node scripts/todo.mjs` (que atualiza `docs/todo.json` e regenera `docs/TODO.md` automaticamente). Toda resposta ao dono inclui o link do painel.


## Link de teste da prévia — SEMPRE este, sem nada depois
**https://ric-lab.github.io/King-Rico/Preview**
- É o único link que se manda ao dono. Nunca `/circus`, `?v=`, `?demo=` nem outro caminho.
- Ele sempre abre o Circus na versão mais nova (cache furado automaticamente).
- Eventos a testar: dono usa ⚙ → 🎯 Escolhas (tela cheia, fundo e próximos giros). Se faltar uma opção, acrescentar ali.
- Antes de mandar o link: confirmar que o workflow "Prévia no GitHub Pages" terminou com SUCESSO e que a mudança está nos arquivos publicados.
