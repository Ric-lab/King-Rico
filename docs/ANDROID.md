# Android: estado atual

O produto disponível é o site e sua instalação como **PWA**, explicada em
[Instalar no celular](INSTALAR-NO-CELULAR.md). Usa o mesmo Google e saldo do site.

Este checkout não contém projeto Capacitor, APK, `app/package.json` ou workflow
Android. `app/` contém apenas `app/scripts/bulbs.json`, dados auxiliares de luzes.
Não executar comandos de build Android como se essa estrutura existisse.

A decisão atual é Firebase Spark, sem Cloud Functions ou faturamento Blaze.

## Tela cheia —30/11/2026

O manifesto solicita `fullscreen`, com alternativa `standalone`. `ui/app-shell.js`
cuida da API no primeiro clique real de jogo no Android e do controle manual;
instalações antigas também podem usar esse controle. A prévia usa o mesmo código e também
pode ser instalada; o atalho dela sempre abre a versão mais nova. Testado o pedido nativo do Chromium
com gesto confiável e saída; barra física do aparelho deve ser conferida no celular.
Isso é PWA/web, sem criar APK nem projeto Android fictício.
