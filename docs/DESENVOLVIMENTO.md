# Desenvolvimento e testes

Node **22.23.3** (`.nvmrc`). Os testes de navegador usam Python, Playwright e Chromium; `KING_RICO_CHROMIUM` aponta outro executável. Java 21 só para as regras do site oficial.

## Prévia (o jogo de hoje)

```sh
npm ci
npm test                                  # lógica, interface e montagem
npm run build:preview
python3 -m http.server 4178 -d dist       # http://127.0.0.1:4178/Preview/
python3 scripts/test-preview-browsers.py  # todos, dois de cada vez
python3 scripts/test-preview-browsers.py royal_lines_browser.py   # um só
```

- `KING_RICO_TEST_URL` escolhe outra porta. Fotos e medidas vão para `work/`, fora do Git.
- `npm test` e as montagens apagam e refazem `dist/`. Não rodar junto com testes de navegador, ou servir uma cópia.
- Os testes de dado, voo e tempo entre animações sofrem com a máquina ocupada. Falhou em paralelo, repetir sozinho antes de concluir. Nunca afrouxar o teste.
- `build-preview.mjs` monta o cliente com os imports de `ui/park/index.js`, a carteira de `prototypes/circus-preview/wallet-client.js` e o resto a partir de `function toast`. Mudança no topo de `index.js` que não seja import não chega à prévia.
- Teste proporcional: ajuste visual pede o teste daquele assunto e um print. Regra, prêmio ou saldo pede `npm test` inteiro.

## Site oficial

```sh
npm run emulators          # http://127.0.0.1:5000, contas fictícias, projeto demo-king-rico
npm run test:rules         # regras e transações
npm run test:integration   # integração com o navegador
npm run build:production   # depois da integração
```

Auth usa a porta 9099 e o Firestore a 8085. Nunca apontar teste para contas ou moedas de verdade. A montagem de produção retira o seletor 🎯 e recusa emuladores. Publicação em [PUBLICACAO.md](PUBLICACAO.md).

## Fontes e saídas

Editar `Fortune Circus.dc.html`, `KingRico.dc.html`, `ui/`, `prototypes/circus-preview/`, `games/` e `cloud/`. Não commitar `dist/`, `runtime/`, `cloud/client.js`, `cloud/firebase-config.js`, credenciais ou `work/`.
