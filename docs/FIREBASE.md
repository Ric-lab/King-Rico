# Firebase gratuito: login Google, saldo e métricas

Esta versão usa o plano **Spark**, sem vincular faturamento. O jogo usa conta Google e saldo no Firestore. Google Analytics (GA4) recebe os eventos consentidos. O deploy inclui somente regras do Firestore e Hosting; não há Cloud Functions, TTL ou exportação BigQuery.

> Isto é do site oficial. A prévia não usa Firebase: a carteira é local e fictícia.

A tela inicial tem um único botão, **Jogar**. O primeiro acesso pode exigir escolher ou autorizar a conta no Google; o jogo não força a escolha da conta em cada entrada. O login é lembrado no mesmo navegador e o saldo continua no Firestore, inclusive após fechar e reabrir o navegador. Limpar os dados, usar uma janela privada ou sair da conta pode exigir novo login. A preferência de dados de uso é opcional e fica recolhida na tela de entrada; também pode ser alterada no menu dos jogos. Não há contas anônimas nem migração de saldos nesta mudança.

Ao trocar de tela ou reabrir o navegador com uma sessão salva, o jogo recupera a conta em segundo plano. A tela de login só aparece quando o Firebase confirma que é preciso entrar. Enquanto o saldo é conferido, os controles do jogo ficam bloqueados; uma recuperação lenta mostra apenas um pequeno status sobre o jogo. Falhas ao carregar o saldo oferecem uma nova tentativa sem pedir outro login Google.

## Limite de proteção

A rodada é a da prévia (`prototypes/circus-preview/round.mjs`, com o diretor), calculada no navegador; `cloud/rodada.mjs` a prepara para o banco como versão 10. Transações do Firestore salvam o resultado inteiro antes da animação, com um ID que recupera pedidos repetidos. As regras restringem acesso à própria conta, saldo inicial, tipos, apostas, limites de prêmio, histórico imutável e bônus por dia do servidor.

As regras não conseguem provar que um sorteio do navegador foi honesto. Um cliente modificado pode escolher vitórias dentro dos limites. Esta arquitetura atende o cassino social com moedas virtuais; não deve servir como uma economia de prêmios de valor. Um sorteio confiável exigiria backend confiável, como Cloud Functions (que exige Blaze), ou um serviço externo. Nenhum desses serviços é necessário para ativar esta versão Spark.

Na versão 10 as regras conferem: aposta e débito (comum, garantido ou grátis), prêmio até 2.000 apostas, saldo igual ao recibo, joias e escudos só pelo que caiu, uma troca por rodada oferecida, Tony até cinco apostas, 700 ms entre giros e níveis que nunca descem. O maior prêmio em 598.800 giros simulados foi 204 apostas.

O Firestore aceita 1.000 verificações por gravação e as rodadas antigas (versão 9) passam perto disso. Ao mexer em `parkWrite`, `financial` ou `operationLedgers`, rode `npm run test:rules` e mantenha o giro como primeiro caso.

**Para voltar atrás, volte só o site, nunca as regras.** Conta que já jogou a versão 10 tem campos (`director`, `offer`, `coinLevel`) que as regras anteriores recusam. A V-26 com as regras novas foi testada e joga normalmente.

## Projeto e configuração

O projeto oficial **king-rico** já está configurado e publicado. A configuração
Web pública fica em `cloud/firebase-config.production.js`; o build de produção
a usa explicitamente. Não substituir pelo exemplo nem repetir uma configuração
administrativa inicial para atualizar jogos.

O desenvolvimento local usa `demo-king-rico`, sem conta Google real. Consulte
[Desenvolvimento](DESENVOLVIMENTO.md) para emuladores e testes, e
[Publicação](PUBLICACAO.md) para o workflow existente. Ele publica regras pela
API REST antes do Hosting; índices exigem implantação separada.

## Cotas e consumo

O Spark oferece cotas gratuitas, não capacidade ilimitada. No Firestore, a cota gratuita usual é 1 GiB de armazenamento, 50 mil leituras e 20 mil escritas por dia para um banco elegível por projeto. Conferir os valores atuais e as regras de elegibilidade na [documentação de cotas](https://firebase.google.com/docs/firestore/quotas) e no [preço oficial](https://firebase.google.com/pricing).

Um giro ou bônus concedido grava **dois documentos**: jogador e operação. Também há leituras da transação, do listener e das regras, além de retries em conflitos. Portanto, 20 mil escritas não equivalem a 20 mil giros; o máximo teórico seria menos de 10 mil giros/dia antes dos outros usos. Mudanças de ajustes gravam somente o jogador, agrupadas por 400 ms. O login de uma conta existente não cria outra operação. Analytics não grava eventos no Firestore.

O histórico cresce com as jogadas. Os índices de operações estão desativados para economizar armazenamento; elas continuam legíveis por ID. Não há remoção automática: manter os IDs permite recuperar respostas perdidas. Monitorar a aba Usage e planejar a retenção antes de crescer. Hosting também possui cotas de armazenamento e transferência; as imagens e os modelos deste jogo podem consumir transferência rapidamente. GA4 padrão é gratuito, mas tem limites e atraso nos relatórios.

Ao atingir limites de um produto no Spark, pedidos podem ser recusados ou o produto restringido. O aplicativo mostra falha de confirmação e não concede saldo offline; o comportamento exato e o período da cota dependem do produto. Permanecer no Spark evita converter esse consumo automaticamente em cobrança.

## Desenvolvimento e verificações

Usar Node 22.23.3 (`.nvmrc`), npm, Java 21 e, para o navegador, Python Playwright e Chromium em `/usr/bin/chromium`.

```sh
npm ci
npm test
npm run test:integration
```

`npm run emulators` inicia Auth (9099), Firestore (8085) e Hosting (5000), no projeto fictício `demo-king-rico`. A tela de login indica explicitamente a conta fictícia. A simulação não acessa uma conta Google verdadeira e não envia Analytics. `npm run test:integration` executa testes das regras e transações no Firestore emulado, depois os fluxos de navegador, recarga e isolamento de contas.

O primeiro uso baixa o JAR oficial do Firestore de `storage.googleapis.com`; esse domínio precisa ser permitido na rede. O cache fica em `.firebase-cache/emulators/`. Testes unitários usam transações em memória. A integração executa as regras compiladas no Firestore emulado; login Google real, GA4 e persistência em produção exigem validação no projeto real.

`npm run build` gera `dist/`, com React/Babel local e os hashes SRI do projeto. `game.html` encaminha para a fonte atual para evitar um pacote antigo ignorando login. Builds de produção rejeitam configuração de emuladores e configuração ativa incompleta. Com `enabled: false`, permanece o protótipo local, sem persistência em nuvem.

## Dados e recuperação

- `players/{uid}`: saldo em centésimos inteiros de moeda, joias guardadas (`peaches`), ajustes/apostas, bônus, consentimento, revisão e datas de servidor.
- Rodadas de jogos aposentados (`neckRound`, `fingoRound` e outras): os jogos saíram do ar, mas os dados das contas reais e as regras que os protegem continuam. Não apagar.
- `players/{uid}/operations/{requestId}`: parâmetros, versão das regras e resultado do pedido financeiro, incluindo a Rodada Especial inteira. Uma repetição retorna o mesmo registro; parâmetros diferentes com o mesmo ID são recusados. Alteração e exclusão pelo cliente são negadas.
- `players/{uid}/park/state`: escudos (`cedros`), giro grátis, memória do diretor (`director`), troca oferecida (`offer`) e nível (`coinLevel`). Os campos `tickets`, `spins`, `economyV6` e `royal` são de versões anteriores e ficam guardados.
- A cascata vai no recibo como texto, porque o Firestore não aceita lista dentro de lista.
- GA4: eventos consentidos, sem documentos de eventos no Firestore. Ver [ANALYTICS.md](ANALYTICS.md).

Conta nova recebe 1.000 moedas. O saldo antigo do aparelho fica em `kingRico.legacyBackup`, sem importação automática. O pedido é salvo localmente antes do envio; uma resposta perdida é recuperada com o mesmo ID no próximo acesso. Sem conexão, a versão de nuvem aguarda confirmação e não inicia a animação nem aplica um crédito local. Fechar uma Rodada Especial perde a animação; seu prêmio inteiro já foi persistido. Mudanças de outro aparelho são aplicadas quando termina a animação atual.

O bônus mantém o ciclo 50 → 100 → 150 → 200 → 250 → 500 → 1.000, uma vez por dia em São Paulo (UTC−3), validado pelo relógio do Firestore. O navegador propõe o dia; relógios incorretos podem causar recusa, sem crédito extra.

Quando o saldo fica abaixo de 1 moeda, **Recarregar** concede 1.000 moedas virtuais, mesmo depois de receber o presente diário. Eventuais centavos são preservados. A recarga grava jogador e operação na mesma transação; cliques repetidos, outro aparelho ou recuperação de uma resposta perdida não duplicam o crédito. As regras rejeitam valores diferentes, recarga com saldo suficiente e alterações de outros campos. A recarga não muda bônus diário, ajustes, progresso Happeach nem rodadas em aberto de qualquer jogo.

A barra da Home usa `recharge` com `source: home`: acrescenta 1.000 moedas mesmo com saldo disponível e incrementa `players/{uid}.rechargeCount` uma vez por operação confirmada. Repetir o mesmo ID recupera o saldo atual sem outro crédito ou incremento. A Home permite recargas sem limite diário. O contador `rechargeDaily: {dayIndex, count}` mostra as recargas de hoje, usando o dia de São Paulo (UTC−3), validado pelo relógio do Firestore. A sexta recarga e as seguintes são aceitas; a reinicialização fraudulenta do contador é rejeitada. À meia-noite, um pedido novo começa o contador diário em 1. A simulação de anúncio de 30 segundos continua sendo exigida pela interface a cada recarga. Contagem e moedas são gravadas na mesma transação. A recarga de emergência dos jogos com saldo abaixo de 1 permanece separada. A origem e a contagem também ficam na operação privada. O presente diário permanece separado e só pode ser recebido uma vez no dia.

Nesta etapa não há SDK nem anúncio real. A barra abre uma simulação identificada de anúncio: tela preta, contagem circular de 30 segundos visíveis e retorno automático após confirmar 1.000 moedas. Fechar antes ou recarregar a página durante a contagem não concede moedas. Ocultar a página pausa o tempo. Uma falha na confirmação permite tentar novamente sem repetir a espera, usando a mesma operação pendente. `rechargeCount` continua contando recargas confirmadas; não deve ser usado como métrica de anúncios reais assistidos.

O projeto Android mencionado em `ANDROID.md` não está completo neste checkout. Esta integração cobre o Web; login nativo, certificados SHA e APK são uma etapa posterior.

## Histórico do Hosting no Spark

Antes de publicar, `scripts/cleanup-hosting.mjs --apply` remove versões antigas
somente de `sites/king-rico`. Preserva as cinco versões mais recentes de cada
canal e todas as versões ativas, inclusive de canais de prévia. Uploads sem
publicação só são removidos depois de 24 horas. O canal live fica configurado
para reter cinco publicações anteriores. Se a versão ativa mudar durante a
limpeza, ela é interrompida. A rotina não acessa Auth ou Firestore.
Sem `--apply`, o script apenas lista o plano. Usa as credenciais temporárias do
workflow existente; não exige chave privada ou mudança para Blaze.
