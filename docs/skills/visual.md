# Visual / layout / 3D

1. Ler o arquivo que REALMENTE vai ao ar (ver `site/routes.json` e o build), não uma cópia.
2. Posições do 3D: usar a câmera e os centros reais do código; não chutar pixels.
3. Mudança visual só é entregue depois de ver: print da prévia ou artefato do teste automático.
4. Estilo inline do design existente; reaproveitar moedas, botões, fontes (Baloo 2, Rammetto One).
5. Contraste e legibilidade para idosos acima de efeito.

Rejeitado:
-20/12 (Unity, `game/`): máquina de slot realista feita por código (`LookTest`) rejeitada ("coisa horrorosa"). O alvo do Unity é o estilo de Coins Clicker / Coin Station, não um gabinete realista.
-20/12 (Unity, `game/`): prova `CoinLook` rejeitada ("mt fraco"): pilares soltos e vazios, máquinas como caixas com textura, luz chapada. Refeita com modelagem no Blender e shader próprio (ver HANDOFF). Lightmap físico do Unity foi testado e descartado: o roxo das paredes rebate e suja os blocos brancos.
-20/12 (Unity, `game/`): fábrica jogável. Regra mantida da rejeição de 17/12: moedas em rota roteirizada (`Path_*` no Blender), sem física em jogo; o saldo entra no instante em que a moeda passa por uma máquina ou cai no carrinho, com "+$" ali. Física só assenta as moedas de enfeite no editor. Nada de contador fictício (gemas e menu sem função foram tirados da HUD).
-20/12 (Unity, `game/`): automático ligado desde o início rejeitado ("ta clicando sozinho"). O canhão só dispara no toque até comprar AUTO. Também pedidos: estética no padrão King Rico (céu, grama, creme e dourado, roxo do King, moeda com coroa) e fases com montagem e percurso melhores (escadinha de máquinas que muda por fase, como Coins Clicker). Em andamento.
-17/12: física livre `cannon-es` na Factory (`0863b0a`) rejeitada pelo dono ("está tudo cagado"): gerou minérios sem toque, desincronizou lingotes do contador real e vazou/atravessou peças fora das máquinas nas 6 rotas. Revertido; não substituir as trajetórias sincronizadas por física solta sem contenção real e sincronia exata com o contador.
- Factory 3D inicial rejeitada por materiais, cores e iluminação. Comparar o percurso no Drive (Fortune Tiger, vídeos de 39 s e 41 s), incluindo sombra no contato e transição entre máquinas. Cor amostrada sozinha não reproduz o volume.
-15/12: ponta de asa não incluída na máscara ficou estática junto ao bico do Tucker. Conferir cada membro recolhido e aberto em tamanho de uso e ampliado; o complemento da máscara também precisa ficar limpo.
-15/12: dono rejeitou AMBOS, corpo cabeçudo/arredondado do Tony e aparições por elevação vertical do sprite inteiro. Novo corpo deve equilibrar proporções com o elenco; conferir entrada/apoio/saída em sequência, não só uma captura parada.
-15/12: easter egg do Tony no canvas do céu ficou atrás das tendas. Aparições precisam de camada frontal própria e oclusão local das folhas; manter pequenas e sem cobrir King/rolos. Controle da prévia deve permitir testar cada uma imediatamente.
-14/12: travessias de vilões usando imagens estáticas, cabeça deslizando e corpo do Tucker comprimido para simular asas. Dono quer easter eggs pequenos/discretos: aparição curta, ancorada no cenário, sem competir com a jogada. Primeiro teste só Tony espiando.
-12/12: bordas barrocas/ornamentadas na placa WIN e nos frisos superior/inferior dos rolos rejeitadas (não combinam com a estética cartoon-3D limpa do jogo). Aprovado/pedido pelo dono: placa WIN limpa sem filigrana barroca, valor da aposta gravado/esculpido na própria tampa do botão SPIN (não colado por cima), faíscas de 4 pontas estilo estrela Gemini na última fita/vitórias, sem partículas soltas no céu alto — em vez disso, fundo do céu vivo com nuvens passando e visitantes ocasionais (avião, foguete, disco voador).
-10/12: placa aparentemente encostada só pelo retângulo DOM, mas com faixa de céu sob a arte; conferir a borda dourada visível contra o papel e manter a tromba livre.
-10/12: King como apresentador que sobe/desce e remove nuvem; restaurar `violet-v3` permanente e reativo, nuvens independentes do estado de prêmio.
- Raspagem direta continuou muda no primeiro arrasto do Android do dono. Decisão de 15/11: restaurar véu esbranquiçado e botão TOQUE PARA RASPAR para liberar feedback antes da raspagem; não voltar a remover esse passo sem pedido.
- Testar só ativação durante touchend/click não cobre o Android do dono: reproduzir arrasto sem click com ativação disponível apenas após terminar o evento, sem depender de um segundo toque.
- Primeiro toque da raspadinha sem som/háptico no Android: não descartar cue antes de resume realmente liberar. Testar gesto confiável sem desbloquear áudio por evaluate e excluir buffers silenciosos das contagens de som.
- Reduzir saturação/brilho da tinta deixou as cores menos vivas (feedback 15/11). A primeira dose precisa aparecer acima do pé da moldura, inclusive após reiniciar o ciclo.
- Ajustes isolados de tinta com teto visual atingido após duas doses e jato/menisco de outra paleta: conferir vários giros seguidos, além do primeiro print.
- Tony com grande área creme no queixo/tronco e T desenhado como letra: dono prefere queixo/peito alaranjados e T integrado às listras escuras, com haste suficientemente longa para ser reconhecido. Dentes discretos, mas visíveis.
- Tony Tiger sem os tufos brancos curvados do primeiro Valentão perdeu identidade; dono prefere esse bigode, um pouco mais de dentes e olhos levemente mais abertos, mantendo expressão malandra.
- Piscadas na celebração espacial: fundo opaco em camadas isoladas, sem máscara/filtros animados do viewport e sem giro 3D de sprites; círculo com brilho suave.
- Avião ainda parece imagem estática durante voo: animar as próprias pás da hélice separadas do corpo/cubo, com giro e desfoque leves, acompanhando a transformação da aeronave.
- Nariz horizontal durante subida e curva ligada à cauda: usar a mesma curva para posição/inclinação e ligar a linha ao centro do avião. Prêmio ganha círculo luminoso pulsante; entregar links separados de céu/espaço.
- Aviator é referência de trajetória/curva contínua, não de ícone. No grande prêmio remover o × secundário, priorizar o valor e deixar o avião se afastar/reduzir durante a subida.
- Voo com resquício da nuvem colorida, avião cortado no canto cedo e valor secundário: ocultar também a nuvem da origem, manter avião enquadrado e priorizar a contagem em moedas.
- King pequeno no salto/cabine e congelado aguardando o avião: ampliar proporcionalmente, manter comemoração ativa até embarcar e usar paralaxe de céu/espaço para evidenciar a subida conforme o prêmio.
- Piloto frontal dentro do avião: a pose deve virar de perfil na queda e seguir olhando para o nariz da aeronave, com mãos livres à frente e pernas escondidas pela fuselagem.
- Salto do King Rico no avião como imagem neutra transladada: reutilizar poses fw6 de agachar, subir, ápice, cair e aterrissar, com dissolução opaca de 110 ms e suavização como em KingRico.dc.html.
- Raspadinha com uma área única: o dono confirmou nove casas independentes, seis X vermelhos e três valores iguais do prêmio diário.
- Linha premiada "fita de ouro com brilho correndo" (a limpa da publicada é a aprovada).
- Molduras douradas grossas; fundos roxos/pretos atrás dos rolos.
- Feedback essencial de ingresso, líquido e roleta ausente na prévia; conferir o fluxo real também com movimento reduzido.
- Som de chegada dos ingressos baixo demais para perceber a contagem.
- Toque fino de moeda, mesmo ampliado a 0,085, não dá presença suficiente a apenas três ingressos; usar toque próprio mais encorpado.
- Dupla camada de campainha curta nos ingressos: o dono pediu uma nota por chegada, três notas complementares e caudas mais longas.
- Som dos ingressos disparado após o desaparecimento e chegadas muito juntas: contato visível, contagem, nota e impacto devem compartilhar a mesma marca de tempo.
- Caudas longas com chegadas próximas soam como um acorde único; dar ataque definido e viajar/contar um ingresso por vez para ouvir três notas distintas.
- Faixa da cor anterior na altura do spin após a roleta: sincronizar face e todas as laterais também no reinício da carga.
- Relevo traseiro do spin escondido pelo aro: conferir a área realmente visível, não só a diferença de coordenadas entre camadas.
- Cavidade traseira com faixa separada deixou o spin estranho; volume deve continuar pelas laterais, como uma peça única.
- Folgas laterais largas no spin: encaixar corpo sob o limite interno do aro e manter só uma lateral fina da face.
- Faixa escura acima da face parece fundo: elevar a face sobre o encaixe e o aro, não posicioná-la abaixo de uma suposta parede traseira.
- Içamento da máquina em 1,15 s ficou rápido demais; dar tempo para acompanhar as cordas e ler o multiplicador antes da volta automática, sem Aplicar.
- Ritmo de 2,2 s na subida/leitura ainda apressado: ampliar pausa do multiplicador, dar festa com respiro e manter roletinhas carregadas acesas entre pulsos.
- Confetes do bônus rejeitados. Luz permanente das roletinhas é só no vermelho; cordas precisam de chegada gradual própria antes de puxar a máquina. Resultado solicitado por 4,5 s.
- No vermelho, manter o pulso original das roletinhas repetindo até subir; brilho estático sozinho não atende. Leitura atual do multiplicador: 3,6 s.
- Aro iridescente v1 suave demais: dono pediu mais brilho e cor. Título deve ser exatamente Bonus, sem acento.
- A volta da máquina precisa descer visivelmente também com movimento reduzido; retorno instantâneo parece que os itens só reapareceram.
- Iridescência deve distribuir todo o círculo cromático, evitando excesso de rosa/violeta/azul e falta de verde/vermelho.
- A batida colorida do aro precisa começar ao apertar, junto da face, sem esperar o pulso elétrico posterior ou reiniciar nessa chegada.
- Parque rejeitado com HUD próprio, personagens pequenos e girafa antiga na capa do Pênalti: reutilizar o topo compartilhado e arte atual dos jogos, com hierarquia consistente entre as quatro capas.
- Primeira revisão do parque com quatro capas verticais sobre o mesmo cenário não agradou. Dono pediu só Clown/Pênalti/Flying; segunda proposta usa placas horizontais. Avaliação estética ainda pendente.
- Contador de ingressos de 30 px ficou pequeno e apertado; ampliar a placa e o espaço interno. Tenda do Parque com moldura própria destoou: dono pediu controle de videogame com a mesma base/escala de Home e menu.

- Tony Tiger: garras dos dedões v5 aprovadas; demais unhas precisam cobrir o topo dos dedos, não parecer pontinhas coladas na extremidade. Revisão v6 em avaliação.

- Unhas Tony Tiger v6 rejeitadas: dono quer largura de unha humana cobrindo a ponta superior do dedo, levemente comprida, sem gancho fino. V7 em avaliação.

- Tony Tiger: decisão posterior do dono prevalece — ficar com corpo/cabeça v4 do commit 866e780, sem unhas/garras v5–v7. Turnaround v4 em avaliação.

- Tony: riscos finos marfim/vermelhos tiveram pouca presença e foram rejeitados. Preferir três cortes pretos maiores sobre fundo dos rolos desfocado; desconto por patada no mostrador original do prêmio, não em cartão sobre o King. Modal final aprovado e preservado.

- Tucker v1: dono não gostou ainda da arte, mas pediu colocá-la provisoriamente no jogo para avaliar o rosto e a cena de levar a cesta. Não confundir uso na demo com aprovação final do personagem.

- Tucker pousado/deslocado à esquerda parecia levar a cesta por um pé só. Usar pose com duas garras próximas e alinhar o centro delas ao topo da alça; não deslocar o corpo para enquadrar a asa à custa desse contato.

- Ray: caminhada/balanço e bilhete isolado rejeitados. Aparecer direto atrás do contador, levar a placa inteira para a esquerda e deixá-la ausente até fechar o modal; então restaurar com a nova contagem, como a cesta do Tucker.

- Spin: trocar o aro iridescente pelo antigo spin-rim-v3 mudou o contorno e foi rejeitado. Recolorir o próprio SVG aprovado, preservando exatamente paths, abertura e espessuras; atual spin-rim-gold-contour-v1.svg.

- Fundo circus-lawn-simple-v1 rejeitado: gramado quase chapado, árvores de brinquedo e tenda pequena ficaram infantis/genéricos. Simplificar caminhos/textura preservando acabamento e profundidade do jogo; não usar esse asset.

- Fundo: numeração no chat levou à opção errada. A imagem enviada 151169.jpg determina a escolha: 01-jardim.webp. Não insistir em números quando o dono aponta outra imagem; verificar a referência visual exata.

Rejeitado (10/11/2026): alterar ou retirar sons aprovados durante ajustes visuais não relacionados. Preservar e conferir o áudio do elemento alterado.

## Especiais do Circus — conferência de 15/11/2026

Trinca de trevo também merece linha/fundo dourados; não basta voar o ícone.
Serializar celebrações de roleta/trevo/moedas, mantendo a música original inteira
e sincronizando a chegada com seu fim. Não empilhar melodias quando há mais de
uma roleta. Good Luck começa na confirmação do giro, sem mostrar um giro comum
antes; a barra vira combustível para cinco cargas automáticas com raios.
Contadores de power-up: asset acima, quantidade abaixo, com respiro.

- Rejeitado em16/11: raios durante Good Luck. Manter drenagem em cinco partes
  e clique automático do botão. Contadores86×90 grandes demais: usar68×64 e
  aproximar do prêmio; trevo da defesa deve seguir arco suave, sem rodar720°.

- Rejeitado em16/11: balão “Trevo da sorte te protegeu”. Defesa apenas visual
  e sonora. Giro grátis é o trevo batendo no spin, não um aviso +1 seguido de
  giro sem causa visual. Destaque da primeira linha precisa validar a grade
  atual e sumir ao iniciar outra jogada.

- Direção atual16/11: o dono pediu um NOVO raio em asset caindo de cima no spin,
  iridescente, mantendo a drenagem. A rejeição anterior continua valendo para
  os feixes em zigue-zague saindo das barras. Barra consumida fica vazia até
  outro giro; nunca adotar novamente10 do ledger como nível visual após bônus.

- Rejeitado em20/11: número do prêmio separado da placa branca e ampliação da
  máquina por peça, alterando a origem do rolo. Usar blocos únicos para prêmio
  e gabinete; conferir o papel dentro do aro. O wireframe prioriza spin mais
  alto na área do polegar, sem contador de roleta ao lado do prêmio.

- Ajuste20/11: mudar o gabinete exige mover também pulso dourado e apagado;
  estavam fora do grupo e ficaram com geometria antiga. Conferir cada máscara
  sobre o respectivo rolo, não só a moldura.

-20/11: o dono ainda considerou insuficiente o clique vinho. Apenas afundar a
  tampa não resolveu o conjunto; autorizou repensar cores/formato. Diagnóstico
  do Codex: cavidade traseira grande e ação com pouco contraste. Proposta coral
  com ação explícita e cavidade menor aguarda avaliação, sem aprovação presumida.

-20/11: dono rejeitou a releitura coral/GIRAR e pediu copiar a forma do botão
  Coin Master. Só aposta na tampa, contorno luminoso para hold/auto. Não voltar
  ao retângulo arredondado nem inserir textos/ícones extras. Escudos são cinco
  posições verticais, não um ícone com fração numérica.

- Ajuste das teclas: dono rejeitou soluções apenas de ângulo. O contorno de
  cada peça deve acompanhar a lateral do spin; bases niveladas e símbolos retos.
  SVGs v2 próprios por lado substituem rotação/skew do conjunto.

- Teclas v2: rejeitados azul torcido e vão desigual. Tampa, lateral e base
  devem compartilhar o contorno; extrusão vertical, arestas horizontais e
  distância coerente ao spin da frente ao fundo.

- Teclas ao lado do spin: paralelogramos inteiros ainda pareceram tortos.
  Tentar borda externa vertical e somente contorno interno seguindo o spin;
  preservar tampa/base coerentes. Amostra em validação, não aprovação estética.

-23/11: dono rejeitou o dado em página separada. Avaliar no Circus completo,
  com personagens e contadores reais da carteira fictícia; resultado isolado
  perde o contexto. O roubo deve ligar face→perda→queda visível no contador.

-23/11, direção substitui a tentativa anterior: trinca→rosto central cobre
  tela→feltro por vilão (Tony laranja, Ray verde, Tucker azul) com rosto central
  →dado vermelho/swipe→valor gigante como transição→Circus/modal; Tony com patadas.
  Dono rejeitou painel creme e pediu não acrescentar passos/efeitos extras.

-23/11, novo pedido do dado: gesto anterior pesado e área de rolamento curta.
  Dado no terço inferior, acompanha dedo e usa impulso final; área física segue
  tela inteira. Marcas: patas/Tony, escudos/Ray, roletas/Tucker. Feltro precisa
  de fibras e relevo; conferir que instrução não cubra o dado e sombra acompanhe
  toda a mesa. A face nunca troca depois da parada. Guia: VILOES-DADO.md.

-23/11: vista do dado a~72° foi rejeitada por parecer do segundo andar.
  Direção pedida: intermediária (~45°), vendo topo e frente, sem câmera rente
  à mesa. Compartilhar inclinação entre câmera, área física e projeção do dedo.

-23/11: dado ainda pesado e virando pouco no feltro: verificar sentido do
  giro, não só aumentar força. Com vZ negativo, omegaX também deve ser negativo
  (contato sem deslizamento). Corrigido backspin que freava o cubo. Madeira:
  modelar borda/base de verdade e alinhar abertura com colisões; evitar overlay
  de tela. Pickup e release precisam compartilhar pose e ter resposta imediata.

-24/11: botão roxo/dourado de pegar moedas vendo vídeo (+1.000 · Vídeo 30s) à
  esquerda abaixo do saldo foi rejeitado; deve ficar na direita da tela, abaixo
  do botão de configurações.

-24/11: retângulo largo para o botão de vídeo (+1.000) foi substituído a pedido
  do dono por medalhão circular lateral ("bolinha", referência Royal Smash)
  centrado sob `⚙`, com arte de play+moeda dentro do círculo e pílula `+1.000`
  na base.

-24/11: pulso fora do gabinete após layout mudar. left/top de getComputedStyle
não incluem transformações dos pais. Medir retângulo real e converter para o
espaço local do efeito; invalidar o bitmap por largura/altura e testar resize.

- 29/11: animação v3 rejeitada por cabeça parada/só olhos; alvo continua King NOVO.
  Oficial é referência de movimento, não autorização para trocar pelo personagem
  antigo. Tromba falha quando olha a moeda na mão. Teste isolado solicitado: nuvem
  do herói oculta por CSS, sem misturar troca de personagem/movimentos na entrega.

- 01/12: roleta com fundo fixo no body mas painel dentro do palco453px foi
  rejeitada: não ocupa o viewport real. Usar cena única em portal no body, fundo
  absoluto interno e medidas do viewport. Na volta, cobrir a diagonal antes de
  trocar o cenário; não sobrescrever transform do gabinete com scale(1), nem
  medir o win enquanto está translate(-920px). Teste cobre cantos, fullscreen
  nativo, posição final, limpeza/inert e crédito único.

- 06/12: giro com poucos símbolos passando e blur isotrópico≤1,5px continuou legível demais. Pedido do dono: rastro vertical no estilo Fortune Tiger. Usar velocidade e desfoque direcional ligados à fita, somente no viewport recortado; resultado nítido e UI intacta. Não aplicar filtro ao gabinete inteiro nem filtrar uma fita gigante fora do viewport. Referência em PARQUE/HANDOFF; vídeo oficial não foi acessível, não alegar inspeção dele.

- 06/12: curvatura dos assets nos rolos rejeitada mesmo após alinhar metades/fita. Direção do dono: fita lisa. Retirar perspectiva também em metades/travados e fundo cilíndrico; preservar tamanho, normalização, blur no giro e efeitos próprios de prêmio. Não voltar ao ensaio3D por ler histórico.

- 06/12: escurecimento das metades com opacidade quase constante até11% e corte em12,5% ficou marcado. Dono pede degradê suave e contínuo, sem fronteira entre áreas; aprovado escurecer as pontas, não criar faixas.

- 07/12:5 posições nos rolos rejeitadas (“isso de5 é ruim”). Direção ativa é3 posições completas, sem pontas cortadas; não restaurar5 pelas notas anteriores de sombra/recorte.

- 08/12: feltro apagado rejeitado. Paleta viva Tony#ff7a12/Ray#08ba66/Tucker#168eff; material, clearColor e fallback devem concordar. Preservar textura fina sem cinza dominante. Ver VILOES-DADO.md.

- 08/12: bordas douradas da mesa do dado rejeitadas por acabamento ruim: barras separadas deixavam emendas e metal sem reflexo ficava marrom. Aro contínuo chanfrado, com ambiente de reflexão leve e limites físicos preservados.

## Aprendizados de estética AAA / "jogo grande" (Axo Treasure v1→v5, 11/12/2026)

1. **Coesão 100% 3D:** misturar personagem/cenário 3D glossy com símbolos SVG chapados ou moldura/placa/botões em CSS simples quebra a ilusão de jogo grande. Fundo, mascote, símbolos, moldura da máquina, placa `WIN` e botões `SPIN`/`−`/`+` precisam compartilhar o mesmo acabamento 3D e direção de luz.
2. **Máquina larga e quase sem texto:** não espremer os rolos com barras laterais (power-ups vão em barra limpa abaixo) e não usar barra de texto narrando o óbvio — comunicar por voos físicos (curva Bézier), dimmer das casas não-vencedoras, popups flutuantes de valor e som sincronizado.
3. **Personagens e telas secundárias no mesmo nível da principal:** mascote precisa de poses reais (neutro, comemoração, alerta) em crossfade; vilões devem aparecer fisicamente no palco ao aplicar o golpe; roleta e Big/Super Win precisam de presença própria (LEDs, faíscas, confete, cena de ascensão).
4. **Camada de "jogo vivo":** blur vertical proporcional à velocidade real, feixe de antecipação na 3ª coluna, sheen periódico no botão principal, preload/splash para nada piscar no 4G, trilha ambiente suave mutável e háptico no Android.
5. **Armadilhas técnicas evitadas:** nunca usar CSS `filter` sobre `preserve-3d` (achata no Chromium); no dado 3D usar `RoundedBoxGeometry` com rotações de pouso validadas matematicamente (`normal + up`) para todas as 6 faces ficarem em pé; no chroma-key de personagens com braços/objetos, limpar também furos internos fechados da cor-chave; versionar módulos ESM/CSS (`?v=N`) para evitar mistura de cache.


09/12: saldo do Circus deve acender/apagar pela mesma frameOff/frameOffT dos rolos. Usar máscara no mostrador todo (aro/moeda/dígitos), sem filtro que altere os voos de moedas nem timers/flags independentes. Botões sobem apenas5 unidades nativas no pedido de ajuste bem pequeno.

09/12: correção explícita do dono — SALDO fica normal. A luz acompanha o mostrador de WIN, atualmente oculto enquanto ele decide nova posição. King maior(1,75), sem recorte inferior artificial; os rolos cobrem o tronco. Manter DOM do win para não quebrar crédito/animações, sem inventar outra posição.

-09/12: pose leaning-v4 rejeitada: tronco frontal demais e braço sem superfície de apoio. Girar corpo de verdade e conferir contato do antebraço com a plaqueta do win no alto, fora do centro. Divisória fina entre rolos também rejeitada: só sombra ampla e suave.

- Win fora do centro: regressão da roleta deve conferir pausa central NOS keyframes e chegada ao retângulo real do win. Amostrar X central em horário fixo do voo assume alvo central e falha quando a plaqueta muda de lado.

-09/12: v5 grande/central demais e win pequeno/lateral rejeitados; dono percebe personagem voando sem base. Em estudo A sem King ou B menor com apoio físico. Não gerar mais poses antes de resolver composição.

-09/12: dono aprovou estudo I com texto DOURADO para prévia: win na nuvem central do cenário, sem rótulo, sem King parado, esquerda mais fora e nuvem direita retirada. Fonte/runtime em assets/circus/cloud-win; não restaurar cabeçalho leaning-v5. Texto de perda Tony conserva vermelho.

-09/12: clean ficou melhor, mas dono sentiu falta de personalidade; pediu King com placa somente no prêmio e quase parado. Usar estado do jogo, não timer/loop. Manter alvos reais de moedas/roleta na mesma placa. Pulso em tela de ponta a ponta precisa do núcleo PARA DENTRO do papel: contorno externo fica cortado pela viewport.

-09/12: King deve surgir subindo por trás da máquina, sem aparecer por fade no céu. Mover arte+texto, manter o campo-alvo de moedas imóvel. Recorte fixo inclui esconder pequenos pixels de coroa na borda. Deixar nuvens fora desse grupo para não recortá-las/movê-las com o personagem.

-09/12: apresentador inicial rejeitado como pequeno/pouco feliz e placa solta. Novo desenho happy-v2 abre sorriso, reduz vazio da placa para ampliar rosto dentro do mesmo cabeçalho; base encosta na máquina. Não aumentar esticando o personagem.
- Número reaparecia na nuvem por displayWin retido quando queued/feature escondia King. Ocultar somente apresentação, preservar recibo e exceção is-tony-loss; não zerar saldo/valores para corrigir CSS.

-10/12: placa happy-v2 ficou rasa demais; dono pediu altura e conjunto ligeiramente maiores. Preferir placa com área real para o valor, sem achatar a arte. Durante apresentação, piscadas curtas por sprites/opacity só nos olhos; não balançar corpo/placa nem criar timers independentes. Reservar espaço abaixo do saldo, base apoiada e preservar alvo dos voos.
