> **Guardado em 22/12/2026, a pedido do Ricardo.** O Park inteiro (Factory, Linha de peças, roda-gigante e o botão Park) saiu da prévia. A versão completa que estava no ar, a V-40 (`f21894e`), está na branch `arquivo/parque-web-v40`. Os arquivos continuam em `prototypes/circus-preview/`, porque a versão oficial ainda os usa em `cloud/client-src.js`. Os estoques salvos no navegador não foram apagados. Para devolver à prévia, reverter o commit "Web · guarda o Park fora da prévia". O texto abaixo descreve a versão guardada.

## Linha de peças · decisões compartilhadas da Web

A V-29 (7fbc977) está na prévia. Abrir Park → Factory → Linha de peças. O dono pediu amadurecer a ideia na Web antes de migrá-la ao Unity, como na slot. A V-29 ainda está em avaliação. Manter a Factory clássica e seu saldo independentes. A aba Bolinhas foi descartada.

### Receita definida pelo dono

- Cada toque coloca um minério bruto na fila da escavadeira. O triturador produz um minério limpo. A plataforma depois do triturador começa vazia, acumula material e permite ver a garra retirar dois por viagem.
- Dois minérios limpos na fundição rendem uma barra. Quatro barras no forno rendem uma peça. A máquina sorteia o tipo, com uma cor fixa por forma. Um ciclo completo consome oito minérios. A regra antiga de duas barras por peça foi substituída.
- Cada brinquedo do Parque deve exigir quantidades específicas das quatro peças. Na experiência atual, a roda-gigante custa uma de cada. Custo, capacidade de 12 minérios, tempos, sorteio uniforme e associação de formas a cores são parâmetros de teste. Quadrado vermelho, linha amarela, canto azul e T verde.
- Cada fase deve preservar a receita e combinar mecanismos para variar o percurso. Na V-29 há nove percursos e um circuito que alterna entre eles. Ainda falta avaliar combinações simultâneas e a diversidade das fases.

### Referências e validação

Nos vídeos do dono, observar Coin Station Idle Pusher, fase 6 (13–16 s), para o acúmulo, o avanço da pilha e a recompensa na chegada ao vagão. Em Coins Clicker Idle Collector, fase 13 (57–60 s), observar a leitura do trajeto, os portais e a retenção na esteira. A versão 0.3 de Coin Station foi informada pelo dono. O vídeo não identifica a versão. O pacote 1.0.14 de Coins Clicker contém 24 prefabs de fases. Usar as referências para avaliar movimento e acabamento, preservando os assets próprios.

1. Desligar Auto, esvaziar a fila e testar de um estado novo. Sete entradas deixam três barras e um minério limpo. A oitava completa uma peça. Dezessete entradas rendem duas peças e um minério limpo.
2. Conferir em movimento a saída da caçamba, a pegada da garra, o contato com a lava, os quatro moldes, a pintura e a permanência no vagão. Verificar cortes, sobreposições e travamentos ao trocar o percurso. A física é guiada, com gravidade nos voos. A experiência anterior de física livre foi revertida na Factory clássica.
3. Executar `node --test tests/workshop-motion.test.mjs tests/preview-balance.test.mjs`. A V-29 passou na verificação publicada em Chromium com viewport 390 × 844. Permanecem pendentes fluidez em celular físico e aprovação do acabamento pelo dono. O padrão AAA é a meta.
4. A implementação está em `prototypes/circus-preview/workshop/`. A chave local `kr-preview-marbles-1` foi preservada para manter estoques antigos. Somente o build de prévia inclui a linha de peças.

## Factory 3D na prévia

Na prévia, Park → Factory → Linha de peças abre a oficina em prototypes/circus-preview/workshop. A tela usa o mesmo forge-kit.glb da Factory e muda para Canvas 2D quando WebGL falha. Os nove percursos e o circuito automático compartilham estoque local próprio. O botão Factory retorna à linha original.
A aba Factory carrega Three.js sob demanda. O build gera `dist/ui/park/forge-kit.glb` com os modelos de `prototypes/circus-preview/factory-assets.mjs`. O arquivo `factory-three.mjs` controla a câmera, os materiais, as sombras e o movimento. A versão 2D continua disponível se a inicialização 3D falhar. Ambas usam as mesmas regras em `forge.mjs`.

A rota Resfriamento (primeira ocorrência na fase 6) usa os rolos do Triturador, cadinho aberto com lava, jato de água e vapor. O primeiro canal ocupado inicia o despejo. Cada barra se forma no seu próprio tempo de impacto. O seletor da prévia altera só a rota exibida. Para testar, escolha a fase 6 e use Sacudir.
## Acesso ao Park na prévia

King Rico abre na slot. O balão Park fica à esquerda, espelhado ao +1.000. Escudo e roleta ficam abaixo de − e +. As abas no topo dão acesso à Factory, ao Parque e ao Bubble Rico livre. Com a Factory aberta, a esteira recebe minério a cada ciclo. Toques extras adicionam minério e aceleram a esteira quando o lote está cheio. A prensa produz ferro. Produção e velocidade usam moedas de teste. A fase muda com 30 e 90 barras produzidas no total. Construir a roda-gigante consome 30 barras do estoque e preserva a fase. O seletor antigo ainda permite testar a compra direta por moedas. A Factory salva o progresso localmente e pausa ao sair. A roda-gigante continua acumulando moedas fora da tela. Valores provisórios em `prototypes/circus-preview/forge.mjs`. A seta retorna à mesma partida. Arquivos em `prototypes/circus-preview/destinations.*` e `ui/park/bubble.js`. Teste em `tests/park_ride_browser.py`.

## Nuvens alternadas na prévia

As duas camadas compartilham o avanço e ficam separadas por meio intervalo. A altura, o tamanho e a transparência continuam variando. Verificação em Chromium e 7.201 posições do ciclo com um centro de nuvem em cada metade do palco.

## Tony atrás da folhagem na prévia

O Tony para no centro do arbusto esquerdo, com os pés abaixo do gramado. Uma extensão baixa da folhagem cobre a entrada e a saída. Conferido em cinco fases pelo seletor em 390 × 844.

## Pouso do Tucker na prévia · 15/12/2026

Tucker com largura 45 na escala da cena. Pousa no topo da árvore esquerda, mantém as asas abertas até apoiar os pés e decola abaixo do saldo. Conferido no Chromium em 390 × 844 pelo seletor de aparições.

## Experimento de 15/12 · somente prévia

Em Configurações → Prévia → Abrir parque, a roda-gigante custa 1.000 moedas de teste. Rende uma por minuto completo, até 120. O relógio do dispositivo e a carteira local simulam o período fechado. Apagar os dados do site reinicia a compra. Preço, ritmo e capacidade provisórios ficam em `prototypes/circus-preview/ride.mjs`. Sem alteração no RTP. Antes de levar ao oficial, definir a emissão, usar tempo confiável e validar as operações na carteira persistente.

As aparições automáticas aguardam o céu livre. O disparo manual tem prioridade. A troca de movimento reduzido limpa a cena e permite retomar sem recarregar.

> **Tucker15/12 — ajuste atual:** máscara da asa inclui as pontas que sobravam junto ao bico. Pouso com acomodação, pequeno salto lateral, ajuste de asa e decolagem para cima,4,8s. Tony/Ray4,4s; mantém botões imediatos, frequência rara e recolhimento ao girar. Original do ataque intacto. Só prévia.

> **Revisão15/12 após rejeição:** Tony com corpo-v2/colete vermelho e proporções equilibradas; entradas curtas laterais com pernas articuladas para Tony/Ray; Tucker pousa e recolhe asas. Plantas fixas com alfa dão apoio/oclusão natural no primeiro plano.3botões de teste imediato mantidos. A tentativa50d744c foi rejeitada/cancelada, não aprovada. Proposta atual continua para avaliação, só na prévia.

> **Aparições15/12 — versão atual:** Tony(com corpo novo), Ray e Tucker pequenos no PRIMEIRO plano, acima da paisagem e atrás do King/máquina. Tony/Ray espiam na vegetação lateral; Tucker no ramo esquerdo, asas em partes. Seletor da prévia tem3botões APARIÇÕES NO CENÁRIO para disparar cada um na hora, preservando preset do próximo giro e saldo. Uma aparição por vez,4,4s(Tony/Ray)/4,8s(Tucker), com intervalos ociosos longos; recolhe ao girar. Substitui o teste anterior só com a cabeça distante do Tony.

> **Easter egg14/12 — versão discreta:** só Tony espiando num ponto fixo atrás da vegetação esquerda,26 unidades nativas. Surge por2,6s após18–30s de descanso; próximos intervalos60–100s. Recolhe rapidamente quando começa jogada. Sem som, recompensa ou novas travessias. Ray/Tucker ficam fora desta primeira amostra; ataques reais intactos.

> **Som da chegada10/12:** trinca de roletas mantém1jingle e toca1impacto ao encostar no contador, com o mesmo bell+pluck do escudo. Volume/silêncio do menu preservados.

> **Roleta10/12 — pulso após coleta:** as três casas da trinca permanecem selecionadas/pulsando depois do voo central, até o giro seguinte; a chegada ao contador não desliga só o centro.1 crédito/1 som preservados.

> **Contato da placa10/12:** King12 unidades mais alto (top18); placa com deslocamento óptico+2, base dourada tocando o papel visível da máquina, tromba livre. Placa240×48 e fonte preservadas. Só prévia.

> **Prévia10/12 — King permanente + roletas em trinca (`slotVersion:8`):** restaurado King `violet-v3` com piscadas, olhar para o giro, reações e avião, sempre visível. Placa fina `prize-v2` fixa encostada na máquina; nuvem central independente e recorte do vestígio à direita da nuvem esquerda. Retirado apresentador que subia/descia.
>
> Seletor ⚙ → 🎯 agora tem **Saldo de teste / APLICAR SALDO**, aceita1.000 e100.000, persiste no navegador e atualiza a carteira/mostrador juntos. Bloqueado durante rodada pendente; não existe esse comando na carteira oficial.
>
> **Roleta:** três símbolos numa linha/coluna/diagonal concedem **1 crédito**;5 créditos abrem o bônus. Trio reúne-se numa única animação/som/voo. Sem símbolos avulsos premiados; recibo antigo não é alterado pelo renderer. Controle15 removido dos novos sorteios, fita, preload, tabela e seletor; Royal/Bubble já pagos continuam recuperáveis. Demais pagamentos e meta98% preservados. Auditoria e compatibilidade em ECONOMIA.md. Somente prévia; main não promovida.

> **Direção ativa07/12 — três posições:** tentativa de5 posições rejeitada. Cada fita mostra só3 símbolos completos; pontas cortadas e sombra de áreas fora do jogo removidas. Largura, altura atual da moldura e controles preservados. Janela384, buffer lógico512 somente para movimento; sem alterar grid9/pagamentos.

> **Controles07/12:** spin, +/− e contadores20 unidades nativas mais altos; vão até a máquina~40,7px em390px. Mantida a máquina na altura da linha vermelha. Substitui manter os controles imóveis do ajuste anterior.

> **Altura atual06/12 — referência da linha vermelha:** gabinete scale(1.214,.98), topo preservado; controles ficam nas posições anteriores, abrindo respiro. Artes compensadas emY×1,1326530612 para manter proporção/tamanho, sem curva. Janela lógica e9 casas premiáveis intactas. Essa direção substitui subir botões junto com toda redução de altura.

> **Borda colada06/12:** moldura com pintura estendida3px nativos nas laterais (border-image-outset), eliminando a fresta transparente da arte até os pixels extremos da tela. Área lógica e altura dos rolos preservadas.

> **Janela atual06/12:** 3 símbolos válidos completos +48/128 de cada ponta (3/8, antes metade). Janela visível480, fita lógica512, moldura mais baixa e gabineteX1,214 até a borda da tela. Controles acompanham a redução. Efeitos/cortes de travas continuam alinhados; sem mudar sorteio ou tamanho dos símbolos.

> **Largura atual06/12:** gabinete scale(1.20,1.11), fitas/efeitos scale(.95,.8376963351), centrados comX−.791667. Fitas~2,3% mais largas, altura preservada e moldura inteira visível.

> **Intensidade atual06/12:** sombra das pontas reforçada para55% no extremo, mantendo o degradê suave que desaparece em16% e o centro claro.

> **Refino da sombra06/12:** corte marcado rejeitado. Pontas com degradê progressivo suave (35% no extremo, desaparecendo até16% da altura de cada lado), centro claro, sem divisão rígida.

> **Metades06/12:** as posições cortadas superior/inferior ficam escurecidas em toda a faixa64/512 (12,5% em cada ponta), delimitando as3 casas claras premiáveis. Sobreposição fixa, igual no repouso/giro/trava; fita permanece plana.

> **Direção ativa06/12 — fita lisa:** ensaio cilíndrico rejeitado. Artes planas, sem perspectiva, nas9 casas, fitas e metades; fundo creme contínuo sem sombra arredondada. Mantidos tamanho aprovado,3 casas válidas+2 metades, giro rápido/desfoque e efeitos de prêmio. Só prévia.

> **Giro06/12:** fita acelera em180ms para3,35px/ms (turbo×1,35), mantendo a sequência de paradas atual. Motion blur vertical progressivo, teto20px, só na janela recortada126×512 de cada fita. Some ao desacelerar/parar; moldura, fundo e UI permanecem nítidos. Sem mudanças em sorteio, crédito, áudio ou paylines.

> **Refino06/12:** gabinete scale(1.19,1.11): mais largo e~5% mais baixo, controles sobem26,55 unidades mantendo o vão. Três posições válidas e duas metades preservadas; sem banner.

> **Prévia06/12/2026 — composição atual:** banner removido, palco453×960, máquina quase nas laterais. Cada um dos3 rolos mostra5 posições:3 completas premiáveis e duas metades decorativas nas extremidades. Grid financeiro continua3×3. Fita HEIGHT512/PITCH128, margem inicial64; linhas, sombras e pulso seguem a moldura. Esse layout substitui dimensões anteriores de palco802/janela382 apenas no Circus atual. Main não alterada.

> Prévia `slotVersion: 7`, 28/11/2026: 5 símbolos universais ativos nos rolos (**Capa 0,2 · Moeda 0,5 · Diamante 1,5 · Coroa 2,5 · Tesouro 5,0**; ID 7 inativo, arte preservada), pagamento por direção (**Coluna ×1 · Linha ×2 · Diagonal ×3**, tela cheia **150× base**), 6º cartão visual de direções em `PRÊMIOS` e RTP calibrado em **98% (atualizado 08/12/2026)** ([ECONOMIA.md](ECONOMIA.md)). O site oficial (`main`) permanece em `slotVersion: 6` até promoção aprovada pelo dono.

> Atualização24/11/2026: escudo e roleta sob as teclas acompanham o gabinete
> nas cordas, ficam ocultos durante o bônus e retornam com a máquina. Seus
> contadores mantêm o clique de ajuda após a transição. Não içar o saldo/HUD.

> Prévia v7,20/11/2026: composição segue o wireframe do dono. Mostrador e valor
> unidos acima da máquina, contador de roleta oculto e spin mais alto. Geometria
> compartilhada em ui/park/spin-v7.css; não reativar machine-scale.js. Economia
> oficial v6 e a migração futura continuam descritas separadamente abaixo.

# Nova fase do Circus v6 — integração oficial validada, 17/11/2026

A decisão nova substitui o parque publicado descrito no histórico abaixo.
Somente Circus permanece ativo. `site/routes.json` marca as atrações como
`archived`; seus HTML publicados redirecionam para Circus. Fontes, modelos,
assets e recibos antigos continuam no Git. Não há novas entradas no catálogo.
O botão do anúncio de 30s / +1.000 moedas fica no cabeçalho do Circus, reutilizando
anúncio simulado, recibo e voo de moedas existentes. A raspadinha diária permanece. Por decisão de 15/11, abre com véu
esbranquiçado e botão **TOQUE PARA RASPAR**, para o gesto real liberar feedback
antes de começar a raspar. Essa abertura substitui a tentativa anterior sem
botão; REVELAR continua como alternativa acessível.

Seis símbolos pagam moedas, sem coringa: **ingresso 0,4×, circo 0,8×, capa 1,2×,
moeda 2,5×, diamante 5×, coroa 10×**. São as mesmas oito linhas (inclusive colunas).
Tela cheia mantém ×10. IDs históricos do atlas não são renumerados. Bumbo,
nuvem, trevo e King deixam os sorteios novos; seus assets e pagamentos antigos
continuam disponíveis para recibos históricos. O King continua como personagem.

Três **trevos** (`assets/symbols/clover-rainbow-gold-v1.webp`, sobre a célula 5 dos rolos)
numa linha dão **1 defesa**, com estoque máximo **5**, indicado à esquerda do
prêmio como **n/5**. Cada linha completa conta uma vez. Um trevo bloqueia um
evento inteiro de **Tony ou Tucker — nunca de Ray**, sendo consumido na mesma
transação do giro; Tony não consome três defesas pelas três patadas. Mesmo com `0/5`
roletas guardadas, o trevo ainda protege contra o Tucker. Ray rouba de **1 a 4 trevos**
(limitado ao estoque); sem estoque, Ray aparece sem perda (`"Sem trevos!"`).
A defesa não exibe balão de texto. Um aviso sonoro curto precede
o voo do trevo até a cabeça central da trinca. O recibo contém `defense.beforeGrid`,
`cell` e `replacement`; após o impacto, mostra a grade final. A troca pode completar
uma linha pagante transversal, calculada no motor na mesma aposta. A animação não
credita nem faz outra requisição. Ingressos antigos não viram trevos nem
moedas. O contador antigo de entradas deixa a interface.

O **Happeach** deixa de ser sorteado e saem seu contador e cesta (arquivos
mantidos no repositório). No lugar onde o Happeach ficava guardado (topo direito,
`0/5`), passa a ficar guardada a **Roleta** em arco-íris (`assets/wheel/wheel-symbol-v1.webp`,
célula 11 de `symbols-v7.webp`, chance `0,015` por célula). O contador `0/5` sobe junto
com as cordas quando a máquina é içada. Quando juntar **5**, abre a tela da roleta bônus
v6 com multiplicadores `×2, ×4, ×6, ×8, ×10` e `baseUnits = round(wheelUnits * 0,20)`
(onde `wheelUnits` soma as 5 apostas em que cada roleta foi guardada; roletas antigas
v1–v5 mantêm `[1, 2, 3, 5, 10]`).

As **barras laterais** alimentam o **Good Luck**, sem nuvens sobre os tubos.
A barra deixa de encher nos 10 giros
fixos e passa a encher de forma aleatória (`BAR_P1_V6 = 0,12`, máximo de 1 nível por giro),
exigindo **no mínimo 25 giros** no ciclo (média ~88 giros) para chegar ao topo (`10`).
A exibição mantém um pequeno depósito visual entre níveis reais: em giros sem
avanço, aproxima-se gradualmente do próximo nível (sem atingir `10` nem disparar
Good Luck por animação). O jato e a superfície usam a mesma paleta do líquido;
o jato é liso, sem faixas brancas rolando. A primeira dose tem mínimo visual de
0,65 de nível para aparecer acima do pé da moldura, inclusive após reiniciar o
ciclo. Roxo/azul saturados, filtro 1,45 e brilho 1,18; não reduzir a vivacidade
para corrigir a tinta. Não alterar o sorteio para corrigir tinta.
O giro que guarda a **5ª roleta** e o que chega ao topo da barra sempre
pagam moedas também na grade inicial. Prêmio existente é mantido; uma grade
sem prêmio recebe uma linha pagante de ingresso (mínimo 0,4×), sem substituir
as roletas coletadas. A garantia não altera os multiplicadores nem as bases
acumuladas dos bônus e está incluída na auditoria de retorno de ~90%.
Quando chega ao topo (`10`), entra diretamente nos **5 giros Good Luck**, com
a chamada e o háptico do bônus, antes de qualquer giro base visual. O prêmio da
grade inicial permanece no recibo e na soma final. Cada rodada automática gasta
1/5 do líquido enquanto um raio iridescente cai de cima e aciona o clique
visual/sonoro do botão no contato (não são os antigos feixes laterais).
`featureBet = floor(cycleWagerUnits / 10) / 100`; símbolos pagantes reais ficam
travados na grade. Mantida a conclusão antecipada quando a grade já está cheia.

Na prévia atual (`slotVersion:8`), controle15 está inativo e não aparece na fita,
tabela ou seletor. Código/arte legados só permanecem para recuperar rodadas
Royal/Bubble já reservadas. Tony/Tucker/Ray passam durante o giro sem antecipar
o sorteio. Roletas premiam somente em trinca, com um crédito por linha completa.
Cenas/sons aprovados (patada, raspagem, moedas, roleta, botão) ficam preservados.

Economia v6 usa ledger separado (`economyV6`), moedas + Good Luck + roleta − Tony;
ingresso comum não tem valor adicional de 25 moedas. Trevos são defesa, não dinheiro.
Auditoria e cenários adversariais: `circus-economy-v6-audit.json` e
`circus-economy-v6-stress.json`. Publicação oficial depende de passar regras e
persistência; documentação de prévia não significa mudança já publicada em live.

---
## Histórico anterior à decisão v6 (não reativar automaticamente)

## Economia v5 publicada — b394d9f

Novas rodadas usam a tabela literal pedida pelo dono, cedro fora da fita e
vilões com perdas variáveis: Tony 1–25×, Tucker 1–4 Happeach, Ray 5–50% inteiros,
respeitando recursos e controle acumulado de retorno. Cenas e sons preservados;
recibos v1–v4 seguem seus termos. Aposta permanece livre: roleta a cada dez giros, base de 4% das apostas do
ciclo, prêmio normal separado. Matemática e gate contra concentrar aposta no
décimo giro: [ECONOMIA.md](ECONOMIA.md).

# Circus e parque

Na versão publicada em 05/11/2026 (`87244fe`), Circus é a tela inicial.
`/home` mantém compatibilidade com `/circus`. O parque usa `/park`, com
`Home.dc.html` como fonte, e reúne **Pênalti, Flying Clown e Bounce**.
**Basquete, Bubble Plinko e Race Horse** têm cards **Em breve**, sem ação nem cobrança.
Clown foi guardado: fontes e rodadas permanecem, mas não há rota pública.
Fingo conserva a rota direta fora do catálogo. Demais arquivados em ARQUIVADOS.md.

Tocar no contador do Circus, usar o controle de videogame no cabeçalho ou
arrastar o cenário para baixo abre o parque. O gesto ignora controles, gestos
horizontais e rodadas/modais ativos. Home volta ao Circus; Parque volta ao catálogo.
O anúncio de moedas fica no alto, antes das atrações. Google e carteira Firestore
reais são usados no build de produção; a prévia mantém moedas de teste isoladas.

A pintura da face e lateral apaga **instantaneamente**; o LED leva 40 ms e o
acendimento circular continua em 420 ms.
A mudança é visual, sem alterar a confirmação das apostas ou o saldo.

## Presente diário (prévia de 07/11/2026)

Na primeira abertura do dia, depois da conta e da tela de carregamento, abre
uma raspadinha. Funciona no Circus e nas rotas do parque, antes da escolha de
entrada. A grade 3×3 contém seis X vermelhos e três casas com o mesmo valor do
presente, em posições embaralhadas. Cada casa é raspável independentemente:
remover cerca de 36% de sua cobertura a revela. Ao encontrar os três valores,
as casas restantes são reveladas e PEGAR MOEDAS fica disponível. Os três valores
representam **um único prêmio diário**, não três créditos. REVELAR oferece a
alternativa de abrir todas as casas por botão/teclado.
Após os três acertos, a grade permanece legível por 650 ms; as casas se recolhem
ao centro e dão lugar a uma moeda grande, ao valor único e a PEGAR MOEDAS.
Durante essa transição o botão aguarda, sem efetuar crédito. Movimento reduzido
encurta a transição; falha de animação não impede revelar/receber.
PEGAR MOEDAS confirma o bônus existente no Firestore. Falha mantém
o cartão aberto para tentar de novo. Raspar sozinho não grava nem credita nada.

Mantida a sequência de 50, 100, 150, 200, 250, 500 e 1.000 moedas e o calendário
de São Paulo; faltar um dia reinicia a sequência. A transação existente limita
o recebimento a uma vez ao dia, inclusive entre abas e dispositivos. Recarregar
antes de receber reabre o cartão; após receber conserva o crédito e não reabre.
O saldo visual fica retido durante a confirmação; ao fechar, usa o voo e a
contagem compartilhados, com fallback em caso de erro de animação. O anúncio
de recarga continua separado. Não altera a matemática dos jogos.

**Exceção de teste na prévia:** por pedido do dono, cada abertura/recarga de
página reinicia apenas o presente da carteira fictícia. A raspadinha reaparece
e concede 50 moedas de teste ao receber; dentro da mesma visita não paga duas
vezes. Esse reinício vive somente em `prototypes/circus-preview/model.mjs`.
O cliente e o bônus diário reais conservam o limite de uma vez por dia.

## Voo do grande prêmio (prévia de 07/11/2026)

Na prévia v3, os prêmios monetários grandes (a partir de 20× a
aposta) passam a usar uma cena automática: avião chega da diagonal inferior
esquerda, King Rico salta da posição real da nuvem para a cabine e sobe como
piloto. O multiplicador e o valor crescem durante a subida; o resultado fica
em destaque antes da saída e do voo de moedas existente. Sem botão de parar.

Atualização da prévia, 29/11: personagem violeta v3 aprovado; poses do embarque
agora vêm de `assets/king-rico/violet-v3/` e mantêm os mesmos cues/cronologia.
Piloto próprio de perfil, mesmas proporções de cabine; sem mudanças financeiras.
A ficha atual e os hashes das fontes estão em `docs/personagens/king-rico/README.md`.

Histórico da técnica (08/11): embarque usa o método do `cheer` de KingRico.dc.html:
poses fw6 `crouch2 → cheerRise → cheer → cheerFall → land`, dissolução opaca
de 110 ms, transformações suaves a 22/s e pivô nos pés (97%). A pose visível
na nuvem é copiada antes da antecipação; não há desaparecimento na aproximação.
O pouso é amortecido na cabine, seguido de respiração sutil. Avião e pagamentos
preservados; implementação compartilhável em `ui/park/king-boarding.js`.
Na descida final, a pose passa para `pilotSide`: King Rico de perfil olhando
para a direita, com as mãos à frente e sem cetro. Essa mesma pose permanece
durante o voo, com pernas ocultadas pela frente da fuselagem. Arte gerada a
partir de `assets/brand/king-rico-turnaround.png` e do desenho oficial fw6.

Esta etapa **apresenta o resultado já confirmado**: ×20 significa prêmio total
de vinte apostas, sem multiplicar novamente esse prêmio nem sortear um extra.
`ui/park/bigwin-flight.js` não chama carteira/RNG. Mantém a continuação de auto,
Happeach e roleta após o recebimento visual; bloqueia outra rodada durante a
cena. Falha do asset ou timeout liberam a apresentação para o fluxo de crédito
existente. Crédito persistido não depende da animação.

Para revisar sem esperar um prêmio raro: na prévia, `/circus?demo=bigwin`
direciona o primeiro giro de cada abertura para uma trinca de diamantes (20×).
O dono ainda aperta Girar; são exclusivamente moedas de teste. A opção vive no
transporte fictício, fora do build financeiro de produção.

Revisão de proporções/altura (08/11): piloto ocupa 43% da largura do asset do
avião (antes 31%). O salto conserva essa proporção na chegada e começa levemente
maior, ancorado nos pés. Durante a aproximação, o King continua o ciclo de
comemoração desenhado, com impulso/ápice/queda/pouso, até o embarque.

A câmera é sugerida pelo movimento para baixo das nuvens e paralaxe das estrelas.
A altura final e a duração da subida dependem do multiplicador já confirmado:
prêmios menores ficam no céu; intermediários passam à estratosfera; maiores
alcançam espaço, estrelas, lua e curvatura azul do horizonte. Multiplicador
central ampliado, com alto contraste. O cenário não altera probabilidades nem
pagamentos. `/circus?demo=spacewin` demonstra 200× na prévia (primeiro giro),
enquanto `?demo=bigwin` continua demonstrando 20×.

### Cenário ilustrado do voo — prévia (08/11)
O atlas `flight-scenery-atlas.webp` substitui o fundo plano: céu luminoso e
nuvens pintadas à esquerda; espaço com lua e Terra à direita. Duas camadas de
`flight-cloud-bank.webp` descem em velocidades diferentes, com as próximas
mais rápidas; estrelas irregulares têm paralaxe suave. Centro limpo para ler
multiplicador e prêmio. Assets entram no preload do Circus. Apenas cenário;
avião, piloto e pagamento confirmado preservados. Revisão seguinte: nuvem
colorida da origem é ocultada junto do mascote após embarcar e restaurada ao
terminar/falhar. Voo de 6,8–9,8 s (conforme altitude), câmera mantém a aeronave
numa curva para o alto à direita, reduzindo de 100% para 42% da escala
de embarque; rastro parte da base esquerda e termina no centro da aeronave. A trajetória e
a inclinação do nariz derivam da mesma curva quadrática; rotação entra
suavemente após embarque, sem cortar a aeronave no canto. Contagem em moedas
é o foco único, sem multiplicador separado, com pulso suave e círculo dourado
luminoso (1,6 s, sem flash rápido; estático em movimento reduzido); valor final
permanece por 2,1 s. Movimento reduzido mantém leitura sem balanço/pulso.

## Ingressos e entrada

Uma trinca de ingressos no Circus dá **3 ingressos**. A prévia de 07/11/2026
usa oito combinações (v2 histórica; v3 balanceada em teste): pagam moedas ou ingressos, sendo três
horizontais, três verticais e duas diagonais. Um ou dois ingressos também podem
aparecer sem conceder entradas; não substituem células de prêmio ou Happeach.
As fitas incluem ingressos durante o giro, sem anunciar uma trinca antecipadamente.
O prêmio em moedas é recalculado pela grade efetivamente mostrada.
A chance de conceder ingressos e a quantidade de três permanecem iguais.
Pedidos antigos sem essa versão conservam as cinco combinações originais.
Esta revisão está somente na prévia: a auditoria em ECONOMIA.md encontrou
retorno elevado e precisa orientar o balanceamento antes de levar à produção.
A conta começa com zero
ingressos; nenhum saldo ou ingresso da prévia local é importado.
Na prévia local (carteira do navegador, começa em 5.000), `/Preview?saldo=999999999.99`
(ou `999.999.999,99`) define o saldo daquele aparelho uma vez; ele fica salvo depois.
Só existe em `prototypes/circus-preview/`; produção e Firestore não leem esse parâmetro.

Na prévia, cada ingresso toca uma única nota ao incrementar o contador:
dó (523,25 Hz), mi (659,25 Hz) e sol (783,99 Hz), formando uma frase de três notas distintas de um acorde maior. Uma voz
triangular filtrada, ataque de ganho 0,48, corpo em 0,30 e cauda baixa após
240 ms; durações de 0,9, 1,0 e 1,15 segundo. Não usa a dupla camada metálica da
tentativa anterior. Moedas e outros efeitos permanecem iguais. Respeita
volume/silêncio do menu; falha de áudio não interrompe a contagem.

O incremento, a nota e o impacto usam o mesmo contato na linha de tempo do
voo, com o ingresso ainda visível no centro do contador. A absorção/fade vem
depois, nos 20% finais. Cada ingresso voa sozinho, e o próximo só parte ao terminar a absorção do
anterior. As chegadas ficam separadas por 700 ms (450 ms no modo reduzido),
permitindo associar uma nota a cada item. O contexto de áudio é
preparado antes do voo, e o ataque da nota leva 6 ms. Não disparar o som só
no `animation.finished`, quando o ingresso já desapareceu.



Cada partida do parque custa **1 ingresso ou 25 moedas**. Escolher a forma de
entrada apenas autoriza: a cobrança acontece na primeira jogada confirmada.
Recarregar a página conserva a partida e não cobra uma segunda entrada.
Rodadas antigas já pagas mantêm aposta e versão originais.

O Fingo rápido mantém tabuleiro, cartela 5×5, coringa central e física do Fingo.
A nova partida oferece **10 bolas**, com prêmio total de **2×** por quina.
Cartelas antigas conservam suas 30 bolas e pagamentos.

## Roleta bônus do Circus

Cada giro pago carrega as duas barras. No décimo, uma rodada com prêmio real
abre a roleta. O prêmio-base pertence àquela rodada; a roleta credita somente a
diferença entre o total multiplicado e a base já confirmada.

O sorteio, a aplicação visual e o fechamento são etapas recuperáveis. A mesma
operação não credita duas vezes, inclusive em outro aparelho. Reabrir uma roleta
já sorteada apresenta o mesmo multiplicador. Falha de animação não desfaz crédito.

**Prévia01/12 — cena inteira e transição no estilo dos vilões:** a roleta fica
em `document.body`, fixa em todo o viewport, com o fundo teatral no mesmo elemento.
Não herda escala/recorte do palco453px. O símbolo sai do contador e cobre a diagonal
antes de revelar a cena (1,3s + revelação curta). Na volta, o disco do resultado
cresce até cobrir os cantos, troca o fundo por baixo e encolhe até o win; o gabinete
mantém transform/posição. Movimento reduzido usa dissolução sem zoom amplo.
A cor sorteada acompanha o disco; fechamento/contador/voo financeiro não mudam.
Cena/zoom/marcadores/inert/observador são limpos ao terminar ou sair da página.
`tests/wheel_scene_browser.py` mede a cobertura e a chegada, inclusive fullscreen
nativo; `preview_motion_browser.py` confere o saldo sem crédito visual duplicado.

**Histórico da apresentação anterior (não reaplicar à prévia atual):**
Na versão oficial, a apresentação conserva o líquido sincronizado com o pulso,
a união das roletas, o multiplicador viajando ao prêmio e as moedas ao saldo.
Na prévia de 04/11, a roleta substitui a máquina no próprio palco: cabos e travessa
suspendem o conjunto, mantendo HUD e cenário. Não há modal, véu ou desfoque.
Atualização da prévia em 05/11: cordas descem por 2 s, assentam por 0,5 s e
só então suspendem o conjunto em 3,6 s. Resultado exposto por 3,6 s e retorno
automático em 2,4 s. Sem confetes nessa sequência. Roletinhas só travam acesas
ao atingir o vermelho, pulsando como na chegada da carga até o içamento.
Com movimento reduzido, mantêm luz constante sem pulsar. Não há botão Aplicar: a máquina desce antes
do multiplicador atingir o mostrador. Erro de rede oferece Tentar novamente;
reabrir o resultado salvo também segue automaticamente, sem novo sorteio.
`ui/park/wheel-transition.js` controla apenas apresentação, sem alterar crédito.
A cena é recuperada ao recarregar; movimento reduzido troca as peças sem içamento. O fundo normal
do Circus e da Home usa o parque diurno em `assets/scenes/circus-daylight-v1.webp`.
A máquina usa peças separadas para visor, barras, base e rolos, com montagem em
`ui/park/cabinet.css`. Os três rolos usam fitas contínuas; os nove resultados
numéricos não são nove animações independentes. A janela conserva as nove posições
visíveis e uma curva suave nas linhas externas.

Spin, auto e turbo compartilham aro fixo e face rígida. O spin é vinho como a barra de aposta, com aro/letras dourados e pulso radial
na mesma paleta; as barras continuam arco-íris. Auto e turbo mantêm seu azul. O spin aprovado mede 373 × 88 na cena de referência 453 × 802.
A roleta aceita botão e gesto e compartilha sua paleta arco-íris com as roletas
pequenas das barras. O multiplicador viaja em dourado até o prêmio antes das
moedas irem ao saldo. Detalhes de geometria e estados no
[Design System](../DESIGN-SYSTEM.md); peças ativas e tentativas anteriores no
[registro da máquina](../assets/machine/README.md).

## Persistência e publicação

`cloud/park.cjs` implementa as transições. `cloud/store.mjs` grava carteira,
registro do parque e operação imutável na mesma transação Firestore. As regras
validam a relação entre esses registros. O registro imutável valida o envelope
completo uma vez; carteira e parque exigem sua criação na mesma transação e
rejeitam um ID já existente. Não há Cloud Functions nem plano Blaze.

`ui/park/` contém somente a apresentação integrada ao cliente Google/Firestore.
As moedas de teste e o servidor da prévia não fazem parte do build publicado.

Verificações relevantes: `tests/integration.mjs`, `tests/adapters.test.cjs`,
`tests/build.test.mjs`, `tests/reel-tape.test.cjs` e `tests/park_browser.py`. O navegador usa os emuladores;
`KING_RICO_TEST_URL` seleciona o Hosting local. Gere produção após essa validação,
e confirme os jobs do workflow existente antes de considerar a entrega publicada.


Na v54, o parque foi simplificado: título e ingressos identificados, custo da
partida numa linha, quatro cards com assets dos jogos e JOGAR/CONTINUAR, recarga
separada abaixo. Sem cenários repetidos ou frases promocionais. A aparência fica
em `ui/park/park-home.css`; economia e confirmação da entrada continuam iguais.

## Prévia: animações e modo de movimento reduzido (04/11/2026)

`build:preview` inclui uma única interface do parque no cliente de teste; remove
o script nativo duplicado das páginas geradas. Isso evita duas sequências de
enchimento e controladores concorrentes para a roleta. O build de produção
continua carregando sua interface nativa normalmente.

Os movimentos que explicam o resultado permanecem perceptíveis quando o aparelho
pede redução de movimento: líquido sobe sem oscilar em 450 ms, ingresso viaja
em linha reta sem giro em 450 ms e a roleta faz no máximo uma volta em 900 ms.
Confetes, saltos do líquido e a grande transição de entrada ficam suprimidos.
No modo normal, a apresentação original é preservada. Falha de áudio/animação
não desfaz recebimento confirmado.

Regressão focada: após `npm run build:preview` e servidor estático local,
`KING_RICO_TEST_URL=http://127.0.0.1:4178 python3 tests/preview_motion_browser.py`.
O teste recusa carteira real, executa giros pelo botão e cobre os dois modos.

Prévia 05/11: a descida é feedback essencial também com movimento reduzido:
1,1 s em linha reta, sem balanço, antes da viagem do multiplicador. No modo
normal mantém 2,4 s. Não restaurar a máquina instantaneamente nesse modo.

Prévia 05/11: roleta de 374 px no palco nativo. Ao sortear, multiplicador pulsa
no centro. O valor fica destacado no mesmo ponto durante a descida da máquina
e viaja dali ao prêmio; reduzido usa trajeto reto de 650 ms, sem saltos.

Revisão mais recente da prévia (05/11): centro com a cor da casa sorteada cresce para cobrir o
disco; topo com elefante/nuvem e prêmio volta primeiro. O disco com o número
viaja até o prêmio e só após o impacto/contagem voltam as demais peças.
Esse retorno em etapas substitui a descida do conjunto inteiro antes do voo.

Prévia mais recente (05/11): disco segue para a direita e a máquina completa
entra pronta por esse lado, terminando no encontro do multiplicador com o prêmio.
Essa troca lateral (1,9 s normal/0,9 s reduzido) substitui a volta separada
de topo e rolos. Ingressos mantêm notas/contato e sequência um por vez, agora
em 620/400 ms por voo para encurtar levemente o intervalo das chegadas.

## Proposta visual do parque · 05/11/2026

Na prévia, o parque reutiliza a geometria/arte do HUD compartilhado dos jogos:
saldo à esquerda, Home e menu à direita, com alvos de 44 px. O cabeçalho rola
com a página; só o banner fica fixo. O menu se identifica como Parque.
As quatro capas compartilham o cenário diurno e a moldura; usam os personagens
atuais e a família `kr-button` em Jogar/Continuar. Pênalti usa
`clown-keeper-v3.webp` e bola de futebol. Fingo conserva plinko e cinco bolas.
Carteira, preço, ingressos, presentes e recarga mantêm os mesmos fluxos.
Plano e critérios em [PLANO-PARQUE.md](PLANO-PARQUE.md). Proposta ainda sem
aprovação estética e sem publicação oficial.


## Prévia: três atrações e continuidade das partidas (05/11/2026)

O parque da prévia reúne somente **Clown, Pênalti e Flying Clown**, em placas
horizontais maiores. O Fingo saiu do catálogo do parque; a rota e partidas salvas
continuam preservadas. Saldo/Home/menu mantêm o cabeçalho compartilhado.

A escolha de entrada aparece na primeira abertura de cada atração. Depois da
confirmação, terminar as dez bolas do Clown, errar no Pênalti, cair no Flying ou
receber um prêmio permite iniciar outra partida sem repetir o modal. Ao começar
a próxima, usa **1 ingresso**, se houver; caso contrário, **25 moedas**. Não há
nova cobrança entre jogadas da mesma partida. Sem ingresso e sem saldo suficiente,
a ação falha com aviso; não começa partida grátis nem fica tentando automaticamente.
A primeira tela informa a cobrança automática das partidas seguintes.

`ui/park/entry-flow.js` compartilha essa autorização entre prévia e cliente real.
A autorização não desconta: a transação original da primeira jogada é quem cobra,
com os mesmos IDs de operação e recuperação. Um passe ainda não utilizado ou
uma rodada já paga são retomados sem outra confirmação/cobrança. A autorização
da visita fica apenas em memória, sem importar qualquer saldo local.

Corrigido `cloud/store.mjs` no Flying para respeitar o débito zero da entrada
por ingresso, como as regras Firestore já exigiam. Prêmios, probabilidades e
validação das regras continuam iguais.

Regressão: `tests/park-entry.test.mjs`, `tests/park_repeat_browser.py`, teste de
Flying por ingresso em `tests/store.test.mjs` e `tests/integration.mjs`.


## Prévia: anúncio no alto e navegação compartilhada (05/11/2026)

O botão **+1.000 moedas / Ver anúncio de 30s** fica logo após o cabeçalho,
antes do título e das atrações. Simulação, confirmação do crédito e viagem de
moedas continuam no mesmo fluxo.

O cabeçalho compartilhado inclui **Home · Parque · configurações**, nessa ordem.
O novo atalho usa ícone de tenda e aponta para `/park` em todas as telas com HUD.
É fixo como opção de navegação; na página do parque o cabeçalho continua rolando
normalmente, deixando apenas o banner preso ao alto.

Clown, Pênalti, Flying e a rota preservada do Fingo mostram um contador de
ingressos logo abaixo do saldo de moedas. O contador acompanha o estado confirmado
do parque e destaca a mudança sem atrasar ou simular a cobrança. No Circus,
permanece o contador original, sincronizado com a viagem/som dos ingressos.

Os três botões conservam alvos de 44 px. Se o saldo longo ocupar o espaço dos
botões em uma tela estreita, eles passam juntos para a linha inferior; os
números não encolhem. Navegação não cancela nem reembolsa rodadas salvas.


Prévia 05/11, refinamento após feedback: o contador das atrações ficou maior,
com margens internas e intervalo entre ícone/valor ampliados. Parque passa a
usar controle de videogame sobre a moldura original de Home, com tamanho,
escala e pressionamento iguais. Casinha de Home preservada. A tenda anterior
é uma tentativa substituída. Não muda cobranças nem navegação.


## Catálogo e Bounce reativado (05/11/2026)

Autorizado pelo dono: guardar Clown, criar três cards Em breve e reativar o Bounce
preservado. Não foram criados jogos de basquete, bolhas ou cavalos nesta entrega.
As quatro novas ilustrações são vetores geométricos leves em `ui/park/covers/`.

Bounce conserva Three.js local, física, sons, plataformas e multiplicadores.
Recebe o cabeçalho compartilhado, contador e entrada do parque: 1 ingresso ou
25 moedas. O passe é autorizado primeiro e consumido atomicamente no início;
land/collect/fall não cobram nova entrada. Repetir o pedido ou recarregar não
paga/cobra duas vezes; rodadas antigas mantêm aposta original. A confirmação
se repete apenas ao abrir uma nova visita, como nas outras atrações.

Publicação confirmada: workflow 42062162492 (verificar/publicar aprovados),
regras REST e Hosting. Conferência no site oficial: projeto king-rico sem
emuladores, catálogo correto, Bounce 3D carregado, Clown 404 e assets 200.

### Referências da revisão do voo (08/11/2026 · prévia)
Aviator: página da SPRIBE (https://www.spribe.co/games/aviator), referência de
curva crescente; imagens públicas da interface e gameplay mobile listado em
https://vimeo.com/672791246. Fortune Tiger: ficha oficial da PG Soft
(https://www.pgsoft.com/uploads/Games/Pdf/Fortune_Tiger_Gameinformation_EN.pdf)
e imagem https://gamblerid.com/storage/files/shares/slots/fortune-tiger/big-win.jpg.
Aplicação: trajetória visual contínua e prêmio central único em ouro, iluminação
radial subordinada ao número. Não foi localizada a gravação antiga do dono;
imagens/resultados públicos consultados, sem afirmar que o vídeo foi assistido.
Nenhum asset ou código dessas referências foi incorporado ao produto; avião e
King continuam os nossos. A cena revela pagamento confirmado, sem crash/aposta extra.

### Hélice em voo — prévia (08/11/2026)
Pás originais de `bonus-plane.webp` renderizadas em camada independente,
com `plane-propeller-mask.svg`; `plane-body-mask.svg` retira as pás das duas
camadas fixas sem alterar o arquivo-fonte. Giro de 110 ms no eixo do motor,
cópia defasada e disco translúcido sugerem desfoque; cubo dourado fixo à frente.
Todo o conjunto acompanha posição/rotação/escala do avião. Movimento reduzido
usa disco/pás difusas estáticos. Sem novo som, trajetória ou pagamento.

### Economia v3 nesta entrega (08/11)
Perfil compartilhado `cloud/circus-profile.cjs`: tabela em docs/ECONOMIA.md.
Novos giros da produção e da prévia usam slotVersion 3. Store/regras
aceitam recibos v3, preservando v1/v2. Happeach v3: chance 0,005 por
posição e especial mínima 20× na aposta média guardada. Dez giros/roleta e
quantidade de ingressos preservados; sem RTP global anunciado.
Voo apenas a partir de 20×, Mega em 35× e Super em 50×. Aposta de referência
é passada explicitamente à apresentação e à animação do número; não comparar
especial com a aposta atual do jogador. Demos continuam 20× e 200×: o espaço
agora usa tela cheia de nuvens (2,5 × 8 × 10), não tenda da tabela antiga.

### Estabilidade do voo espacial (08/11)
Fundo recortado por overflow, sem máscara de opacidade no contêiner inteiro;
camadas de céu/espaço isoladas e opacas durante a contagem. Arte decodificada
antes de usar. Hélice mantém o giro com transformação 2D; círculo luminoso
oscila suavemente entre 78% e 100%, sem filtro variável sobre o prêmio inteiro.
Destaque mantido sem pulsar grandes áreas de brilho sobre o fundo escuro.

## Tony Tiger — prévia v4 (09/11/2026)

Apenas a prévia pede slotVersion 4. Produção continua pedindo v3; não promover
sem avaliação do dono. Tony é exclusivo: três rostos em uma das oito linhas,
sem moedas, ingressos, Happeach ou especial junto. Não ocorre no décimo giro.
Chance de 1% em giros elegíveis, independente de ganhos anteriores; exige
saldo pós-aposta suficiente para três parcelas de pelo menos um centavo.
Roubo adicional = mínimo entre uma aposta e 5% do saldo após apostar, em
centavos inteiros. Total é salvo atomicamente no recibo do giro uma única vez.

Apresentação: linha/círculos vermelhos, 700 ms de antecipação, três contatos
separados por 1550 ms. Contato dispara três cortes pretos maiores, som, háptico, balanço
curto e redução animada no saldo. O fundo dos rolos recebe desfoque breve;
saldo e mostrador do prêmio continuam nítidos. Cada parcela aparece em vermelho
no mostrador original do prêmio aos pés do King, sem cartão extra. Movimento reduzido elimina o balanço.
Modal após o terceiro impacto mostra somente o total roubado e Continuar.
Auto é interrompido. Erro de animação, recarga ou repetição de requisição não
altera o desconto confirmado; recarga mostra o saldo real sem nova cobrança.

Demo exclusiva da carteira fictícia: `/circus?demo=tony`, primeiro giro por toque.
Core e regras já preparados para v4, mas regras NÃO publicadas nesta entrega.

## Tucker Toucan — demonstração visual (09/11/2026)

Prévia explícita `/circus?demo=tucker`, sem sorteio natural. Arte v1 provisória;
dono pediu testar mesmo sem gostar ainda. Trinca na linha central, sinalização
vermelha; ave pousa na alça, bate asas separadas do corpo e leva uma cópia da
cesta com seus itens/contador. Original fica invisível, deixando o espaço vazio
por 700 ms após a saída. Modal informa perda; Continuar restaura a cesta com
contagem atualizada. O modal reaproveita a apresentação aprovada do Tony.

Amostra: prepara 3 Happeach só uma vez, leva até 1 e preserva a proporção da banca
de apostas dos restantes. Cobra apenas a aposta normal, sem roubar moedas ou
ingressos. Recibo idempotente e restauração da carteira fictícia testados.
Persistência dessa demonstração existe só em prototypes/circus-preview;
cliente real, regras, geração natural e economia oficial permanecem iguais.

Ajuste Tucker (09/11): com zero Happeach, a trinca e a sequência completa
continuam disponíveis; roubo/contagem/banca permanecem zero, sem divisão por
zero. Modal informa que nenhum Happeach foi perdido. Pose de preensão v2 usa
ambos os pés juntos e ancora o centro das garras no topo da alça, sem deslocar
o personagem para a esquerda apenas para enquadrar a ponta da asa.

## Ray Raccoon — histórico da demonstração (09/11/2026)

`/circus?demo=ray`, primeiro giro por toque. Trinca diagonal com sinalização
vermelha; guaxinim de máscara aparece diretamente atrás do contador e foge
à esquerda levando o asset completo da placa. Sem passos ou bilhete avulso.
O lugar fica vazio até o modal/Continuar; a placa volta com até 1 ingresso a
menos. A contagem anterior acompanha a placa durante a fuga. Zero ingressos não bloqueia a cena.
Arte e quantidade em avaliação. Recibo salvo/deduplicado só na carteira
fictícia; sem alteração de Firestore/cliente real ou sorteio natural. Ver
[RAY-RACCOON.md](RAY-RACCOON.md). Registro histórico substituído pela v6
validada e autorizada em 17/11: Ray rouba trevos; recibos também no Firestore real.

## Fundo do Circus — imagem enviada 151169 (09/11/2026)

Escolha confirmada pela imagem enviada 151169.jpg: jardim diurno com tenda
vermelha maior à esquerda, pavilhão azul à direita e gramado aberto,
sem caminhos. Integrada na prévia como circus-garden-lawn-v1.webp, com preload
no manifesto do Circus. A imagem antiga permanece disponível para o parque;
a revisão não troca os cenários dos demais jogos nem reposiciona controles.

Prévia 09/11: preenchimento do centro e disco viajante usam a mesma cor da
casa sorteada (índice na paleta), inclusive em resultados retomados após recarga.
Casas com multiplicadores iguais podem ter cores diferentes; não derivar a cor
do valor. Geometria, tempos e pagamento permanecem iguais.

Integração 09/11: publicação completa autorizada da prévia: fundo
circus-garden-lawn-v1.webp (imagem 151169), spin vinho/dourado no contorno
aprovado, Tony/Tucker/Ray, centro/voo da roleta da cor sorteada. Cenas dos
vilões partem de recibos reais, sem débito pela animação. Tucker/Ray carregam
a cesta/placa, que retorna após Continuar. Zero mantém a cena sem perda.
Economia/limites versionados em ECONOMIA.md.

Correção 10/11: todas as oito linhas premiadas ficam acima das células/sombras.
Moedas usam coordenadas da origem e do saldo visíveis, incluindo vitórias verticais;
renderer 2D pode inicializar sob demanda. Fita visual inclui os três vilões na
passagem, sem alterar os símbolos finais confirmados ou a chance de roubo.

Som da roleta de bônus (10/11): ui/park/wheel-sound.js usa o timbre de Wheel.tick
(Triangle 620–1040 Hz + Sine 170–260 Hz), pelo barramento de volume do Circus.
Passagens de casas no ângulo renderizado acionam os cliques, com limite de 35 ms.
Botão e swipe usam o mesmo caminho; som termina ao parar/errar/sair. Não é um
arquivo MP3. Alterações visuais não devem retirar esse feedback aprovado.

## Celebrações e suspense — prévia de 15/11/2026

Trincas de trevo recebem fundo/linha dourados e festa própria. Havendo roletas,
suas músicas/voos vêm primeiro; a festa do trevo e a contagem em moedas esperam.
Cada roleta dá duas voltas em 2,3s e chega ao contador em 2,77s, junto do fim da
melodia original. Intervalo de 3,3s entre roletas; sem jingle de linha sobreposto.

Grades comuns podem mostrar 1/2 vilões, sem ataque nem roubo. A decoração usa
apenas casas de símbolos pagantes que não participam de prêmio: jamais substitui
linhas vencedoras, trevos, roletas ou controles. Chances de ataque preservadas;
trinca real ainda depende do evento financeiro. A defesa pode deixar dois vilões
na grade final sem roubo. Contadores usam asset acima da quantidade, com respiro.

Essas mudanças estão na carteira fictícia da prévia. O formato novo da defesa e
a decoração avulsa precisam de validação Firestore antes de integrar ao oficial.

## Trevos cheios — prévia de 16/11/2026

Se o estoque **já era 5** e sai nova trinca, a rodada preserva seus prêmios e
salva **um giro grátis**, da mesma aposta, em `cloverFreeBetUnits/cloverFreeSpinId`.
Não converte a defesa excedente em moedas. Se o estoque era4, apenas completa5.
Várias linhas no mesmo giro concedem um único giro grátis. Uma nova trinca com
estoque cheio durante o grátis pode renová-lo.

O giro começa quando um trevo da trinca voa e bate no botão de spin, usando
os handlers normais de clique/som/háptico. A viagem espera as celebrações/roleta/modal, inclusive
após recarregar; não exige saldo para pagar a aposta. É uma operação própria
com débito zero e token vinculado ao recibo que concedeu o benefício. Repetição
do mesmo request devolve o recibo; token já consumido em outro aparelho é
rejeitado, sem virar aposta paga. Uma tentativa antiga não recria o benefício.
A aposta fica travada no valor que gerou o grátis. O ledger soma zero em apostas
nesse giro, mas contabiliza todos os prêmios e roubos.

Contadores agora68×64, asset30px acima e número18px abaixo, próximos do prêmio
e com a mesma base/paleta. Defesa: arco contínuo de1,1s e giro suave, antecipação
de0,5s, anel de impacto e pulso do símbolo substituto. Good Luck volta ao clique
automático do botão e drena o líquido, sem SVGs de raio.

Somente carteira fictícia da prévia. Além dos bloqueios Firestore anteriores,
validar os campos de benefício/token e o débito zero antes de promover main.

### Sincronia visual — 16/11/2026

O voo do grátis dura1,05s (350ms com movimento reduzido), sai do trevo central
da linha premiada e aterrissa no centro do spin. Só depois do impacto o clique
inicia a requisição gratuita. Na retomada, sem grade original, usa o contador
como origem. Token salvo continua dono da gratuidade; falha na animação não
perde o benefício. Não há balão +1 nem balão de defesa.

Linhas/halos só aparecem se a combinação ainda confere com a grade visível
(pagante ou trevo especial confirmado). Clique/confirmando limpam o destaque
anterior, incluindo modo automático. Estado antigo não deve fazer a primeira
linha piscar sobre uma grade sem prêmio.

Tanto o intervalo do grátis quanto chamadas diretas de spin/doSpin do automático
passam pela autorização do impacto. Ao retomar a página, terminar o presente
diário antes do voo; não iniciar por trás da raspadinha. Se o token mudar no
caminho, abortar a apresentação sem iniciar aposta paga.

## Good Luck com resultados pequenos — 16/11/2026

V6 não tem mais piso artificial de20×. Paga exatamente as linhas da grade
final; a linha mínima assegurada no quinto giro continua0,4×. Chance de travar
um símbolo por casa aberta passa de0,18 para0,29 na v6, mantendo média auditada
próxima90% e permitindo tanto cinco giros com prêmio baixo quanto tela cheia.
PAYS, vilões, contribuição da roleta e barra aleatória preservados. Versões
anteriores mantêm o piso contratado; recibos confirmados não são recalculados.

Prêmios abaixo20× contam no painel da máquina e voam normalmente ao saldo, sem
Big Win/modal de grande vitória. A interface não aplica seu antigo mínimo10×
a recibos confirmados; soma o prêmio inicial e o bônus exatos. Mantém a rodada
bloqueada até completar a contagem/viagem, evitando sobrepor outro giro.

No fim, o líquido **fica vazio**. `_parkFeatureFill=0` segura a apresentação
mesmo que o ledger ainda marque10 até o próximo giro. Não mudar `park.spins`
para corrigir visual. Só `_parkChargeConfirmed` do giro seguinte libera a
retenção e começa a dose roxa do novo ciclo. Recarregar preserva o vazio.

Asset `/assets/machine/goodluck-bolt-v1.svg`: vetor iridescente com contorno
dourado claro, caindo verticalmente sobre o spin; contato sincroniza clique e
início do giro. A drenagem permanece650ms; sem flash de tela inteira e sem os
feixes antigos que saíam dos tubos.

### Amostra23/11 — dado dos vilões

Dado Three.js/Cannon lançado por swipe, faces0–5; valor pertence ao recibo.
Ver [VILOES-DADO.md](VILOES-DADO.md) para limites, testes e bloqueio de publicação.

## Prévia24/11 — Royal Rico, roletas e estoque dos vilões

O contador de roletas sob+ abre “Suas roletas”, no mesmo modal dos escudos:
guarde até5; ao completar abre a roleta bônus. Toque, Enter e espaço funcionam.
Dados novos usam as seis faces versionadas conforme docs/VILOES-DADO.md;
estoque zero não abre dado e Tucker vazio não gasta defesa. A perda real é
confirmada uma única vez no store e no banco, inclusive em replay/refresh.

Royal Rico paga10× em moedas sobre a aposta do GIRO QUE O ABRIU. A trinca de
controles cria `park.royal` com id/aposta/resultado/plano de jogadas confirmados.
A conclusão `royalComplete` consome esse estado uma vez e registra o prêmio no
ledger v6; desistir ou perder paga0. Recarregar retoma a partida pendente; mudar
a aposta não muda seu prêmio. O store não aceita valor nem vitória declarados
pelo cliente. A probabilidade/plano já existente migrou para a rodada persistida.
O jogo aguarda outras celebrações e desliga auto quando o convite é confirmado.

Saíram ganho de cedro, contador local, casa transformada e feitiço. Módulos
preservados em archive/ui/park/, sem import em execução, opção de estoque cheio
ou endpoint de crédito arbitrário na prévia. O nome interno legado `park.cedros`
continua significando ESCUDOS0…5; não apagar esse estoque por confundir com o
antigo cetro/feitiço do Royal Rico. Asset do cetro/arte do King preservados.

Regras dividem checagens entre os mesmos documentos atômicos, sem retirar
identidade, aposta original, estoque ou prêmio. A expressão de bônus de símbolo
único é equivalente à anterior (60 mil casos); o helper de dados também tem
prova de equivalência de41.160 casos. Corrigido lookup secundário que tinha só
10 apostas, embora motor/índices já permitissem13: agora vai até10.000.
A prévia usa carteira fictícia; regras novas testadas no emulador, não publicadas
no Firebase nesta tarefa. Não levar à main sem solicitação do dono.
> Saldo da roleta,24/11: a base da roleta v6 não é um crédito. Manter pendente
> o prêmio normal do giro mais o extra confirmado da roleta; só liberar a soma
> na chegada das moedas. Não atualizar o saldo visível no resultado/na multiplicação.

Tabela de pagamentos24/11: controles de aposta e contadores inferiores ficam
ocultos enquanto a tabela está aberta. Power-ups aparecem só como assets, sem
legendas. Tucker indica roleta por silhueta; Ray indica escudo por silhueta.

Anúncio24/11: medalhão circular lateral ("bolinha") à direita da tela, centrado
abaixo do botão de configurações (`⚙`), com aro dourado, interior roxo radial,
ícone de vídeo (`▶`) + moeda e pílula inferior `+1.000` (alvo66×72 no palco, sem
sobrepor o alvo de44px do menu nem o saldo; acompanha `.has-wide-wallet`).
Mantém simulação30s, cancelamento, recibo, crédito idempotente e voo já existentes;
sem serviço novo de anúncios.

Escudo24/11 (prévia): centro circular dourado inspirado na roleta, divisórias
radiais douradas e12 setores de cores. Substitui a coroa interna. Caminho legado
shield-defense-rainbow-gold-v1 mantido; PNG fonte e WebP512 atualizados juntos.
Não altera defesa, estoque ou pagamentos. Arte anterior em archive/assets/symbols.

Proporção do escudo nos rolos24/11: fundo86%86% na caixa já compensada do
atlas103,874×124. Não usar contain no símbolo5: a compressão do gabinete deixa
o escudo achatado. Mesma regra em data-park-clover e park-tape-symbol5; outros
consumidores (contador/modal/voos) mantêm a proporção natural da imagem.

Ajuste24/11: bloco King/nuvem/prêmio usa --park-hero-drop:7px; placa top165,
mascote top−7, sem separar valor e placa. Vídeo usa --park-ad-drop:30px além
da posição anterior, também no saldo largo. Pulso mede moldura e face do botão
via effectBox (retângulo real → coordenadas locais do fxRef); não usar left/top
computados ignorando transformações. Recriar bitmap apenas se a dimensão mudar.
Seletor: Escudo/Escudos cheios e nomes completos dos vilões. 1 roleta adiciona
só1 ao estoque; Completar5 roletas mantém o preset que prepara o bônus.

Tamanho visual24/11: escudo ocupa95,5% de sua textura. Nos rolos,86%86%
reduz uniformemente14% e deixa altura útil82,1%, próxima de moeda/diamante/circo.
Preserva proporção e centralização; não reduzir só a altura nem voltar a contain.

Padronização24/11: a regra ativa de TODOS os símbolos de rolo agora fica em
ui/park/reel-symbols.css, gerada por scripts/reel-symbols.py. Substitui o ajuste
isolado86% do escudo: envelope90%W ×82%H, proporção natural, centro de alfa.
Aplica às9 casas, à fita e ao estado travado. Detalhes em SIMBOLOS-ROLOS.md.

### Resultado dos roubos — 24/11/2026 (prévia)

Os três modais exibem só o rosto do vilão, `−valor` e CONTINUAR. Tony usa
o formato de moedas; Tucker e Ray mostram quantidades inteiras. Sem título
ou legenda visível; rótulos acessíveis preservados.

Quando nada é roubado, os três modais mostram `0`, sem sinal nem decimais.

### Escudo: acabamento da roleta — 27/11/2026 (prévia)

Setores com cores uniformes, sem raios dourados nem faixas brancas de reflexo.
Borda exterior e centro dourados preservados. O símbolo mantém envelope óptico
com 82% de altura; arquivos ativos seguem em
`assets/symbols/shield-defense-rainbow-gold-v1.png/.webp`. Fonte anterior em
`archive/assets/shield-spokes-2026-11-27/`.

### Sequência visual dos prêmios — 27/11/2026 (prévia)

Sem alterar valores ou chances, os IDs pagos existentes chamam estas artes:

| ID legado | Arte atual | Multiplicador existente |
|---|---|---|
| 10 | Capa (atlas, tile 0) | 0,4× |
| 2 | Moeda (atlas, tile 6) | 0,8× |
| 0 | Diamante (atlas, tile 8) | 1,2× |
| 6 | Coroa (atlas, tile 7) | 2,5× |
| 8 | Baú vermelho/prata (`assets/symbols/treasure-chest-v2.webp`, fonte `treasure-chest-v3-final.png`) | 5× |
| 7 | Rosto King Rico (`assets/king-rico/head-v1.webp`) | 10× |

Os nomes internos legados do motor NÃO são nomes dos assets. O gerador de
material dos rolos, a tabela e o seletor seguem esse mapping visual. Não trocar
PAYS/WEIGHTS, probabilidades ou regras para fazer a arte coincidir com o ID.

28/11/2026 (prévia): aplicado o baú vermelho/prata final (`treasure-chest-v3-final.png` → `treasure-chest-v2.webp`): coroa inclinada integrada ao tesouro, moedas proporcionais com coroa gravada, vãos preenchidos, moeda extra à frente e traço removido. Versão anterior arquivada em `archive/assets/chest-red-v2-2026-11-28/`. Mesmo ID 8, caminho ativo e pagamento 5×.

### Encaixe máquina e controles — prévia30/11

`--park-game-lift:10px` em spin-v7.css sobe o gabinete inteiro (efeitos inclusos),
spin, +/− e contadores sem mover herói/prêmio/saldo. Mantém o vão máquina→spin.
As caixas prêmio/máquina sobrepõem5,25 unidades por causa do recorte transparente
do prêmio; bordas visíveis encostam. Validado em três celulares e no pulso dinâmico.

### Mina Real · fase 1 da Linha de peças
Codex concentrou o refinamento WebGL na primeira rota, sem adicionar fases. Na primeira visita após a atualização, mineSeen seleciona a mina uma vez e conserva a produção. Depois vale a escolha salva. A alternativa Canvas mantém a apresentação simplificada. Em crown-motion.mjs, ajustar contatos junto com os sons de game.mjs. A bandeja empurra até 39% do ciclo, rolos recebem aos 81%, garra fecha antes de subir. Em crown-line.mjs, as lâmpadas contam as barras. O destino da peça em scene.mjs corresponde à posição ocupada no vagão. Oito entradas produzem uma peça após esvaziar a linha. Testar estoque parcial, troca de rota e retorno à Factory. Validar em celular físico o ritmo, a leitura do minério escuro na bandeja e a fluidez antes de aplicar às demais rotas.
