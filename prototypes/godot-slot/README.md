# King Rico em Godot Web

Experimento híbrido isolado em `/Godot/`. Abra com a barra final. Para repetir uma jogada, use o seletor de resultados nas configurações ou acrescente `?demo=tony`, `?demo=wheel` ou `?demo=bigwin`.

- A cena de Godot 4.6.3 (Compatibility, Web sem threads) move três fitas e 15 sprites reciclados, calcula aceleração, frenagem, suspense e impacto e aplica desfoque direcional. O relógio acompanha a pausa do Circus. O motor precisa de WebGL 2.
- A ponte recebe a sequência de figuras e o destino do simulador. Devolve os eventos de cada coluna ao jogo. Tabuleiro parado, giros parciais de bônus, pagamentos simulados, animações do personagem, botões, áudio e demais telas continuam web. A chave de saldo local é exclusiva do laboratório.
- Rode `npm run build:preview` para usar o pacote pronto. Sirva dist por HTTP. Após mudanças em src, rode `./prototypes/godot-slot/export.sh` com Godot 4.6.3 e os templates Web, confira erros e atualize web/index.pck. O script também prepara os assets locais antes de abrir o projeto no editor. A cena isolada mostra apenas as fitas de referência.
- Teste dois giros com pausa e turbo. Confira três impactos por giro, alinhamento na entrega à grade e ausência de elementos com data-physical-moving ao encerrar. Teste também a tela de prêmio.
- web/web_nothreads_release.zip é o template Web oficial do Godot 4.6.3 stable. Licença MIT em web/LICENSE.txt. [Créditos e licenças de terceiros](https://github.com/godotengine/godot/blob/4.6.3-stable/COPYRIGHT.txt).
