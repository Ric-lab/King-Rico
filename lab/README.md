# King Rico • laboratório Unity 6.3

Branch de integração `lab/unity-preflight-01` no repositório Ric-lab/King-Rico. A prévia clássica e a produção seguem separadas. O protótipo é local, com saldo fictício de 5.000 que reinicia ao recarregar. Cinco símbolos, cinco linhas, três rolos, aposta ajustável e reações. Sorteio e pagamentos simplificados. Nunca ligar esta economia a contas reais.

## Jogar e revisar sem conta ChatGPT

[Demo pública](https://king-rico-unity-lab-63.rixlab.chatgpt.site/)

Para Claude, Gemini e Codex reproduzirem o mesmo jogo a partir do GitHub, use a branch de integração acima e rode na raiz do repositório

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory lab
```

Abra http://127.0.0.1:8080/ no navegador da mesma máquina. O WebGL da execução 50285831938 está versionado e funciona mesmo após expirar o artefato. Para outra hospedagem estática, sirva apenas index.html, king.webp e Build/ com MIME application/wasm. Não abra via file://. O canvas acompanha a tela até 68% da altura em largura. O Unity ajusta a câmera, a área dos rolos, os botões e o toque.

## Trabalho conjunto de Codex, Claude e Gemini

1. Atualize a branch antes de começar. Trabalhe em arquivos separados, cada assistente em sua branch de trabalho. Combine quem cuida da lógica, da arte e dos testes para cada rodada. Faça a integração de uma mudança por vez, sem sobrescrever commits dos outros.
2. A cena em Assets/Rico.unity é gerada. Edite Assets/RicoSlot.cs para o jogo e Assets/Editor/RicoProbe.cs para montagem e testes. O script prepare.sh gera Resources a partir da arte do repositório. Use Linux com ImageMagick, librsvg2-bin e woff2. Preserve a fonte original.
3. O push de mudanças no jogo ou nos assets na branch de integração executa o workflow unity-probe.yml. Ele gera idle, rolling, win e loss e testa o saldo com dois sorteios conhecidos. O marcador [web] na mensagem do último commit também pede o BuildPipeline WebGL. Para recompilar sem mudar o jogo, incremente o arquivo lab/rebuild. Agrupe ajustes antes de pedir WebGL. Alterações só em HTML podem reutilizar o último Build.
4. Confira o SHA no Actions e baixe o artefato king-rico-unity em até cinco dias. Extraia o ZIP, rode `bash lab/preview.sh /caminho/extraido` e sirva o diretório retornado via HTTP. Verifique toque em +, giro, crédito e repetição. O HTML é só o carregador do Unity.
5. Para atualizar a cópia jogável no GitHub, substitua lab/Build pelos quatro arquivos gerados do mesmo artefato. Confira que lab/king.webp acompanha o carregador. Registre a origem e teste antes do commit. O link público tem publicação separada via Sites, projeto appgprj_6b25167328a4819181200728204a788f. Para publicar copie index.html, king.webp e Build/ para dist/. O acesso público permite jogar. Editar o site exige permissão do titular. Nunca coloque credenciais ou dados pessoais na demo.

## Evidência

A execução 50285831938 do commit 74d2a2c gerou o WebGL em 4min46s no total. A entrega inicial usa esse Build com lab/index.html. O ambiente foi temporário, sem editor interativo persistente. O teste técnico não confirma direitos de uso comercial ou licença para CI. Conferir os termos e o plano Unity aplicáveis antes de adotar para produção.
