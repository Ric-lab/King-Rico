# King Rico Unity · laboratório Unity 6.3

**King Rico Web** (ou **Web**) é o jogo original anterior ao Unity. A prévia fica na branch `preview`.

**King Rico Unity** (ou **Unity**) é a nova versão feita no Unity, na branch `lab/unity-preflight-01`. Mesmo aberta no navegador, ela continua sendo King Rico Unity.

WebGL é uma tecnologia. Use os nomes acima para identificar o jogo em pedidos, tarefas, links e entregas. Se “WebGL” vier sem contexto, confirme a versão antes de editar.

Branch de integração `lab/unity-preflight-01` no repositório Ric-lab/King-Rico. A prévia clássica e a produção seguem separadas. O protótipo é local, com saldo fictício de 5.050 que reinicia ao recarregar. A V2 usa dez símbolos, oito linhas, treze apostas e reações. A tecla superior direita alterna as velocidades 1 e 2. A tela é experimental. Os pagamentos do bônus e as perdas locais são liquidados no resultado do giro. As telas do dado, da roleta e do avião ainda não foram portadas. O menu, o Park, anúncios e a trilha completa também ficam para outra etapa. Nunca ligar esta economia a contas reais.

## Jogar e revisar sem conta ChatGPT

[Demo pública no GitHub Pages](https://ric-lab.github.io/King-Rico/Unity/)

Para Claude, Gemini e Codex reproduzirem o mesmo jogo a partir do GitHub, use a branch de integração acima e rode na raiz do repositório

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory lab
```

Abra http://127.0.0.1:8080/ no navegador da mesma máquina. O WebGL da execução 50365143076 está versionado e funciona mesmo após expirar o artefato. Para outra hospedagem estática, sirva apenas index.html, round.js, king.webp e Build/ com MIME application/wasm. Não abra via file://. O canvas acompanha a tela até 68% da altura em largura. O Unity ajusta a câmera, a área dos rolos, os botões e o toque.

## Geometria e regras

- Em `Assets/Keys.cs`, cada tecla é uma malha de seções arredondadas com base, tampa e sinais separados. O shader Enamel usa normais em espaço mundial e reflexos calculados. Altere as medidas em Cast e a profundidade em Pose. O Unity cria as malhas uma vez e atualiza as transformações em resposta ao toque. Nenhuma tecla de aposta ou de giro usa imagem de botão.
- No WebGL, a ponte Rico.jslib chama o motor do Circus v9 em memória. Para recompilar o motor na raiz, execute `npx --no-install esbuild lab/round.cjs --bundle --minify --outfile=lab/round.js`. Rode `node lab/verify.cjs` para comparar uma sequência determinística de 25 mil giros com cloud/park.cjs.
- Na cena de teste do editor, RicoProbe verifica o ganho base em centésimos nos 91 casos da prévia e reproduz duas grades fixas. O editor usa sorteio simples para cliques manuais. Somente o WebGL usa a ponte v9. Para Android nativo será preciso outra integração.
- A referência de comparação está no commit bdad647 em docs/unity. Evite redimensionar os botões sem conferir os alvos em 390×844 e 360×740.

## Trabalho conjunto de Codex, Claude e Gemini

1. Atualize a branch antes de começar. Trabalhe em arquivos separados, cada assistente em sua branch de trabalho. Combine quem cuida da lógica, da arte e dos testes para cada rodada. Faça a integração de uma mudança por vez, sem sobrescrever commits dos outros.
2. A cena em Assets/Rico.unity é gerada. Edite Assets/RicoSlot.cs para o jogo e Assets/Editor/RicoProbe.cs para montagem e testes. O script prepare.sh gera Resources a partir da arte do repositório. Use Linux com ImageMagick, librsvg2-bin e woff2. Preserve a fonte original.
3. O push de mudanças no jogo ou nos assets na branch de integração executa o workflow unity-probe.yml. Ele gera idle, rolling, win e loss e testa o saldo com dois sorteios conhecidos. O marcador [web] na mensagem do último commit também pede o BuildPipeline WebGL. O filtro de caminhos do workflow não inclui lab/Enamel.shader isolado. Para recompilar só o shader ou repetir o build, crie ou atualize lab/rebuild com uma identificação da rodada e use [web] no commit. Agrupe ajustes antes de pedir WebGL. Alterações só em HTML podem reutilizar o último Build.
4. Confira o SHA no Actions e baixe o artefato king-rico-unity em até cinco dias. Extraia o ZIP, rode `bash lab/preview.sh /caminho/extraido` e sirva o diretório retornado via HTTP. Verifique toque em +, giro, crédito e repetição. O HTML é só o carregador do Unity.
5. Para atualizar a cópia jogável no GitHub, substitua lab/Build pelos quatro arquivos gerados do mesmo artefato. Confira que lab/king.webp acompanha o carregador. Registre a origem e teste antes do commit. O link público é https://ric-lab.github.io/King-Rico/Unity/, no mesmo Pages da prévia. O workflow da branch `preview` copia index.html, round.js, king.webp e Build/ desta branch para /Unity/. Um push em `lab/unity-preflight-01` que mude esses arquivos dispara `unity-pages.yml`, que pede a republicação. Qualquer assistente pode publicar assim; o site antigo do GPT foi aposentado. Nunca coloque credenciais ou dados pessoais na demo.

## Evidência

A execução 50347877683 do commit b5e3137 gerou o WebGL da V2. A execução 50351404083 do commit 4dc50aa acrescentou o sinal `ricoReady`: o carregador abre no primeiro quadro interativo, com limite de 6 s para builds sem o sinal. O CI também roda em branches `claude/**` e `codex/**`, para testar antes de integrar. A execução 50365143076 (commit b84be13) trouxe a interface oficial: textos em Baloo 2 ExtraBold (instância 800 gerada no prepare.sh), placas vetoriais do shader `Plate.shader` com cores e medidas do CSS da prévia V-19, e o céu com a arte-fonte do horizonte. Não usar recortes da página web no Unity. O ambiente foi temporário, sem editor interativo persistente. O teste técnico não confirma direitos de uso comercial ou licença para CI. Conferir os termos e o plano Unity aplicáveis antes de adotar para produção.
