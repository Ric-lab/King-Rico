# King Rico Web

Slot de circo com moedas fictícias, em português, feita para a terceira idade.

- **Jogar a versão atual (prévia):** https://ric-lab.github.io/King-Rico/Preview, publicada pela branch `preview`.
- **Site oficial:** https://king-rico.web.app, publicado pela `main`. Ainda é a V-26.
- **O que o jogo é hoje:** [docs/JOGO-ATUAL.md](docs/JOGO-ATUAL.md). É o único texto que descreve o jogo.
- **Painel de tarefas:** https://ric-lab.github.io/King-Rico/todo/

**King Rico Web** (ou **Web**) é este jogo. **King Rico Unity** (ou **Unity**) é a versão feita no Unity, na branch `lab/unity-preflight-01`; mesmo aberta no navegador, ela continua sendo a Unity. Se alguém disser só "WebGL", confirmar de qual fala.

> **`HISTORICO-NAO-USAR/` é só histórico.** Park, Factory, outros jogos, RTP, King antigo e guias velhos estão lá para constar. Nenhuma IA se baseia em nada daquela pasta.

## Onde fica cada coisa

| Pasta | O que tem |
|---|---|
| `prototypes/circus-preview/` | A camada da versão atual: `royal*`, cascata, diretor, carteira de teste |
| `Fortune Circus.dc.html`, `ui/` | A base da slot e a interface comum |
| `KingRico.dc.html`, `King Rico.dc.html` | O King (os dois arquivos são iguais de propósito) |
| `games/villain-dice/` | O dado 3D dos vilões |
| `cloud/`, `firestore.rules` | Conta, saldo e regras do site oficial |
| `assets/`, `art-source/` | O que o jogo carrega e os mestres da arte |
| `scripts/`, `.github/workflows/`, `site/` | Montagem, publicação, painel e chat |
| `tests/` | Testes de lógica e de navegador |
| `antigravity-edition/` | Axo Treasure, outro jogo, em `/Axo-Treasure`. Não faz parte do King Rico |
| `docs/` | Guias em uso. Comece pelo [índice](docs/README.md) |

`dist/`, `runtime/` e `cloud/client.js` são gerados: não editar nem versionar.

## Rodar

Node indicado em [.nvmrc](.nvmrc).

```sh
npm ci
npm run build:preview
python3 -m http.server 4178 -d dist   # abrir http://127.0.0.1:4178/Preview/
```

Testes e ambiente com contas emuladas em [Desenvolvimento](docs/DESENVOLVIMENTO.md). Publicação em [publicar](docs/skills/publicar.md) (prévia) e [Publicação](docs/PUBLICACAO.md) (oficial). Regras da equipe em [AGENTS.md](AGENTS.md).
