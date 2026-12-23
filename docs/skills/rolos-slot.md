# Rolos do Circus

Decisão do dono (04/11/2026): ficam os rolos da versão PUBLICADA (3 fitas). Não mexer sem pedido explícito.

Testado e rejeitado (branch codex/penalty-clown-preview):
- 9 tambores 3D independentes: viciam (9 paradas/hápticos) mas visual de grade.
- Híbrido 3 fitas + 9 paradas com faixa clara entre fileiras.
- Fita de ouro com brilho na linha premiada.

Se um dia retomar: casas sem curva própria + luz/sombra por coluna + emenda de 1–2 px; ver docs/HANDOFF.md (prévia).

## Padrão24/11: arte compartilhada
Usar scripts/reel-symbols.py e ui/park/reel-symbols.css; não corrigir cada
posição por um background-size avulso. Caixa óptica90%W ×82%H, centralizada pelo
alfa. Testar12 símbolos ×9 posições, parado/fita/travado, com
circus_symbols_browser.py. Uma única camada/material e câmera por linha;
normalização por porcentagem não muda desenhos ou mecânicas. Ver SIMBOLOS-ROLOS.md.

27/11: sequência nova feita pelo mapping de arte. Em 28/11 (`slotVersion: 7`, prévia): 5 símbolos pagantes ativos (**10/capa 0,2 · 2/moeda 0,5 · 0/diamante 1,5 · 6/coroa 2,5 · 8/tesouro 5,0**) + multiplicador por direção (**coluna ×1 · linha ×2 · diagonal ×3**, RTP **98% (atualizado 08/12/2026)**); ID 7 fica inativo nos rolos/fita (11 artes ativas em `scripts/reel-symbols.py`, arte `head-v1` preservada no disco e recibos `v1–v6` intactos). Ver PARQUE.md e ECONOMIA.md.

06/12: pedido explícito amplia3 fitas para5 posições visíveis por fita:3 válidas centrais + meia acima/abaixo. Não criar15 casas financeiras; grid continua9. HEIGHT512, margem64 e vizinhos consistentes entre repouso/fita. Geometria, overlays e paylines devem seguir janela ampliada; stage960 mantém controles visíveis sem banner.

06/12: metades devem usar a mesma curvatura/célula da fita, sem salto na parada. Nos giros parciais, clipar a fita/blur somente nas casas móveis e não esconder a metade de uma ponta travada. Papel é da coluna inteira: não restaurar retângulos de fundo por casa para esconder filme passando atrás dos símbolos fixos. Ver SIMBOLOS-ROLOS.md.

Direção posterior06/12 (prevalece): FITA LISA. Curva dos assets rejeitada; perspectiva visual desativada por CSS em repouso, movimento, metades e travas. Papel contínuo plano. Mantidos clips de giros parciais, três fitas,3 linhas premiáveis+2 metades e desfoque. Não recuperar a curva da nota anterior.

07/12 — decisão mais recente: CINCO posições visíveis rejeitado. Voltar a3 posições completas por fita (3×3 visível). Não mostrar metades das pontas nem escurecê-las como se fizessem parte do layout. Preservar fita plana, largura, altura física e controles atuais; buffer512 apenas interno de animação.

08/12: direção nova: retirar só moldura lateral e deixar papel branco sangrar cerca2px além das bordas da tela. Topo/fundo dourados e divisórias preservados. Expandir papel E colunas de efeitos via shell-0/2; não esticar arte, mover símbolos ou mudar altura/controles. A contenção lateral antiga no teste layout foi substituída pelo bleed explícito; máscaras continuam seguindo os papéis.

08/12: expandir só papel não cobriu transparências nas pontas do aro rasterizado. A base park-reel-window-back também deve ser opaca, quadrada, sangrar horizontalmente e cobrir a altura total da moldura; preservar registro de arte e efeitos.

08/12, ensaio solicitado pelo dono: esconder só o aro dourado inferior na prévia, mantendo topo/divisórias e registro da máquina. Aguardar avaliação, não tratar como aprovação do oficial.

08/12: dono pediu retirar também aro superior e usar sombra discreta para apoiar a máquina. Tirar a pintura da moldura, mantendo seu elemento geométrico como âncora do pulso; sombra curta na base branca. Não voltar ao aro externo sem nova orientação.

08/12: após tirar moldura e ampliar fundo branco, máscaras escura/ouro não podem continuar só no retângulo antigo do papel: devem cobrir toda a base branca, inclusive padding superior/inferior. Teste compara Y/altura à base, não apenas ao papel. Reforçar sombra suave nas pontas sem voltar a deformar artes ou expor posições extras.

09/12: base branca maior que os papéis foi rejeitada como quadrado atrás dos rolos. Sem aro externo, tirar todo padding herdado da moldura: base e máscaras devem terminar nos próprios papéis, inclusive nas laterais em paisagem. Preservar sombra/volume sem painel extra.

09/12: importante — sangrar além do palco453 NÃO garante chegar à tela quando fit usa a altura (celular com barra do navegador). Em retrato móvel usar largura da viewport convertida pela escala real do palco e ampliar também clip horizontal/máscaras/base. Validar pixels em393×700 e após resize, em claro e apagado; preservar clip vertical e dimensões de arte.

09/12: fitas laterais alargadas isoladamente foram rejeitadas. Três papéis/células/fitas/FX têm126 unidades iguais; largura total adaptável via escalaX do conjunto, com compensação0,95/scaleX nas artes. Não esticar símbolos. vw deve ser retornado por renderVals para alimentar --park-view-width; não basta existir em state.

09/12: com primeira célula2px fora da tela, captura de trava usa clips fixos da viewport (sem scrollIntoView de locator). Recorte parcial também na superfície filtrada além do host; guardar comparação de pixels com limite0,1. Não desativar a regressão de blur sobre linhas travadas.

09/12: igualdade geométrica não basta se a fita central tem inset em ambos os lados e as laterais só em um. Remover insets assimétricos; usar apenas sombra nos vãos4px em160,333/290,333. Não alargar as laterais novamente. Gradiente vertical comum ancora as três faces sem linhas douradas.

09/12 revisão: sombra estreita no antigo vão ainda parecia filete. Ocultar divisórias e colocar gradientes de24 unidades na camada FX acima dos papéis. Cobrir vãos também com máscaras escura/ouro (2px a mais de cada lado). Sombra atrás dos papéis é ocultada e deixa filete claro. Células, papéis e fitas continuam126; não alterar símbolos ou geometria para corrigir acabamento do vão.

09/12: gradiente amplo24px também rejeitado como curva. Próximo ensaio usa separação reta6px, miolo escuro constante em toda a altura; sem dividir com ouro ou alterar larguras. Preparado, não publicado até fechar lote.

09/12: sombras amplas POR COLUNA no alto/baixo rejeitadas como rolos empilhados. Pintar um único gradiente de contato reto na janela386×384, posição34,333/283,5 no espaço dos rolos, com fade curto10/12px; desativar fundo do pseudo de cada coluna. Não voltar a arredondar/apagar20% de cada extremidade.

09/12 diagnóstico complementar: park-reel-frame:after ainda pintava a sombra de um aro arredondado com inset4/5px mesmo após esconder border-image. Desativar esse pseudo na máquina sem moldura: a âncora invisível do pulso não pode pintar outra superfície dentro dos rolos.

## Prévia10/12/2026 — trinca de roletas e ausência do controle
`slotVersion:8`: `wheelLines` + um centro em `res.peach`,1 crédito por trinca.
Fita corrente não contém15. Não alterar o grid confirmado da carteira para
cumprir limites antigos de avulsas; usar cópia da grade no renderer. Restaurar
todos os três sprites em conclusão/interrupção da animação. Som único por trio.
Rejeitado10/12: roleta avulsa premiando, controle nos sorteios, apresentador
subindo/descendo e nuvem que desaparece com o personagem. King reativo permanente.

Giro comum em Fortune Circus.dc.html com partida a cada 85 ms, encaixes espaçados em 305 ms e recuo de 10 px para passo de 128 px. Apenas o diamante (0) e o Tiger/Tony (12) em camada sincronizada no mesmo recorte de ui/park/reel-tape.js. Preservar o mesmo índice e destino em ambas as camadas. O pulso pertence a .park-reel-frame e acompanha o zoom. Evitar outro disparo no pointerdown do botão.

Câmera da slot em spin-v7.css. Scale e translate independentes do transform de layout. Respeitar movimento reduzido, manter os comandos fora de kr-cabinet-impact e sincronizar o personagem pelo número de casas ainda girando.

O giro usa setRolling na trilha. Manter separado do duck dos vilões e preservar os controles individuais de música e efeitos.

18/12: trinca de roletas — cada roleta gira na PRÓPRIA casa; só a do centro voa ao
contador (igual ao escudo: mostra que soma 1, não 3). Rejeitado: as duas laterais
convergirem para a casa do meio. Teste em tests/wheel_trio_browser.py.

O pulso começa no centro inferior da moldura. As duas luzes percorrem o contorno por dentro. Manter o recorte no próprio quadro ao ajustar o tamanho do brilho.

As paradas acionam KingRico.reelStop junto com reelLatch. O olhar segue a coluna seguinte. Manter os dois arquivos KingRico sincronizados. As fitas de detalhe compartilham o deslocamento, com menos desfoque no diamante do que no Tiger. O bitmap da V-8 inclui 34 px de margem para o halo. Medir o recorte pelo host, que pertence à moldura.

Atualização do giro. TRAVEL só fornece peças intermediárias, com dois diamantes a cada onze posições. ORDER continua definindo os vizinhos das extremidades. Desfoque vertical máximo de 9 px, diamante sem blur. O pulso do giro usa duas camadas. O anel parte do centro medido de .park-spin-face, na camada de efeitos. A luz da moldura pertence a .park-reel-frame para acompanhar o zoom. O teste de layout verifica os dois alinhamentos.

A referência para o Unity está em docs/unity/README.md. Há três posições por rolo. As meias posições antigas foram retiradas do DOM. Verifique a grade e os arquivos com `node scripts/unity-reference.cjs --check`.

### Antecipação da terceira fita no King Rico Web

A grade é numerada de 0 a 8 por linha. Ao parar a segunda fita, compare os pares (0,1), (3,4), (6,7), (0,4) e (6,4). Um par igual permite antecipação, exceto a roleta 11. O curinga legado 9 também combina com símbolos diferentes de 11. Se algum par igual for Tony 12, Tucker 13 ou Ray 14, mostre X vermelhos. Nos demais pares elegíveis, mostre estrelas douradas. O resultado da terceira fita não participa dessa escolha. Sem par elegível, não mostre o efeito.

Durante a antecipação, use somente a área da terceira fita. Sem movimento, os sinais continuam visíveis. Encerre ao parar a terceira fita. A referência é o estado antic em Fortune Circus.dc.html, a classe is-villain-antic em ui/park/circus-aaa-fx.js e a camada park-antic-fx em ui/park/spin-v7.css. Não alterar a carteira nem o sorteio.

Para comparar o Web com o porte, abra /Preview/?demo=tony e /Preview/?demo=bigwin em sessões novas e dê um giro. Confira X e estrelas, respectivamente. Teste local com servidor na porta 4178 e python3 tests/reel_cue_browser.py. O teste cobre posição, símbolo e remoção da camada.

## Experimento Web de cascatas · 21/12/2026

Padrão em /Preview/ no computador e celular. Use /Preview/?cascata=0 para comparar com a versão anterior. Mantém as OITO linhas do Circus. Horizontais ×2, verticais ×1 e diagonais ×3. Cada linha paga separadamente e a união das casas desaparece uma vez. Uma casa repetida vale ×2, ×4, ×8 (teto). Usar a maior marca da linha. Marcas duram um giro. No fim aplicar uma vez o fator inferior ×1/2/5/10. Só entram símbolos de dinheiro na reposição. Oito linhas e IDs vêm do engine. Não inferir prêmios pelo DOM.

Garantido custa cinco apostas de teste e garante combinação monetária, sem garantir lucro. Ataques, abertura Good Luck e defesa têm apresentação própria. Demonstrações forçadas ignoram o garantido. Uma trinca de balas soma uma munição. A quinta abre o cofre. O campo interno wheel guarda os disparos. Cada um dos quatro primeiros revela parte do prêmio, creditado inteiro no quinto. Não reabrir a roleta nessa variante. Usar node --test tests/cascade.test.mjs. Sem alteração no Firestore, no perfil oficial ou no Unity.

## Diretor da prévia · 22/12/2026

Decisão do dono: na prévia não há meta de RTP. O diretor (`prototypes/circus-preview/director.mjs`) escolhe a cena e depois procura uma rodada verdadeira que a cumpra. Nunca trocar grade, prêmio ou saldo por fora das regras. O número da tela é sempre o creditado.

- Onda: o saldo sobe até o topo (35% do ponto de partida ou 40 apostas, o menor), desce até perto do começo e recomeça.
- Seca máxima de 3 giros na subida, 5 na descida e 6 sem rede. Se o saldo cair na subida, ajuda.
- Vilão a cada 18 a 30 giros, nunca colado em outro. Na subida o Tony só vem se houver escudo.
- Bala, escudo e festa têm intervalo próprio (`EVERY`). Os prêmios de cada cena estão em `PRIZE` e os pesos em `MOOD`.
- Aposta maior que 1/12 do ponto de partida joga sem rede (`livre`). Sem isso, apostar alto virava ganho certo.
- Garantido não muda a seca e não chama vilão. O seletor 🎯 não passa pelo diretor.
- Memória em `park.director`. Recarga e saldo editado mudam o ponto de partida.

Testar com `node --test tests/director.test.mjs`. Ao mexer nos números, simular jogadores separados (saldo final, seca, vilões, quem zera), não uma média de milhões de giros. Somente moedas de teste.

(Trocada em 23/12: a peça 11 agora é a joia de troca, assets/symbols/gem-swap-emerald-v1.webp, na grade, fita, contador, voo e tabela; a bola ficou só no canhão.) Antes: na prévia com cascata, a bala 11 era uma bola de circo vermelha e amarela com coroa em campo azul. Usar assets/symbols/royal-shot.webp na grade, fita, contador, seletor e canhão. O visor fica entre os rolos e a tecla principal. O valor à direita é parcial até TOTAL. A chave Garantido fica entre os contadores, com custo total em moedas. Em royal-ui.mjs o destaque sem turbo dura cerca de 1215 ms (1485 ms com mais de uma linha), quebra 345 ms, queda 520 ms e pausa 320 ms. Preservar a leitura das trincas mesmo com movimento reduzido.

## Fileiras inclinadas no giro · 22/12/2026

Pedido do dono com print da referência: durante o giro as artes das três fitas não podem ficar na mesma altura. Cada fita roda 42% de casa acima da anterior (inclinação de uns 22°), no giro normal, no turbo e no Good Luck. O atraso de largada sai da distância (`128 × 2,42 / velocidade`), nunca de um tempo fixo: os 85 ms antigos davam 0,2 casa no normal e 3 casas exatas no turbo, ou seja, tudo alinhado. A parada continua reta e nos mesmos horários. `reel_motion_browser.py` mede a diferença.

## Roleta do multiplicador · 22/12/2026

Pedido do dono: a roleta que já existia fica atrás do King, metade à vista e metade escondida pela slot, e é ela o multiplicador do giro. `prototypes/circus-preview/royal-wheel.mjs` usa o aro, as luzes, o ponteiro e as cores da roleta antiga, sem arte nova. Doze vãos: ×1 (6), ×2 (3), ×5 (2) e ×10 (1).

- Gira em todo giro comum, também com vilão. Parada, ela entregaria a surpresa. No Good Luck fica quieta.
- Para no `spinX` já confirmado pela carteira. O vão é só apresentação e não sorteia prêmio.
- Começa a frear quando só falta a última fita. Com trinca, a contagem espera a roleta parar. Sem trinca, ela freia sozinha e não segura o próximo giro.
- Acima de ×1, o vão pulsa e o número salta para o visor antes do total. O visor não repete mais o fator.
- O King desce 26 unidades para a coroa não cobrir o número. Ao mexer nele, conferir o número sob o ponteiro.
- As luzes do aro ficam acesas sem animação, para não pesar no celular.

## Proporções com roleta na prévia

Em royal-ui.mjs, reduzir o gabinete em ambos os eixos pelo mesmo fator relativo à base de spin-v7.css. Limitar --park-reel-x em telas baixas para preservar as casas. Mover o botão inteiro para manter toque e arte juntos. Conferir o ×10 com a coroa na comemoração.

O prêmio numérico fica abaixo do giro. Na chave do Garantido, preservar aria-label dinâmico e preço de 5× no giro ativo. Reservar altura para a coroa nas cascatas.

### Web · Good Luck por trincas
Na prévia de cascata, chargeLuck em cascade.mjs conta as linhas da rodada aceita, inclusive cruzamentos, cascatas e linhas especiais de escudo, controle e bala. Meta 50. A interface usa 0 a 10 internamente, com 0,2 por trinca. O excedente mantém o valor da aposta em luckCarry. Se houver cofre simultâneo, reservar a última carga até a próxima trinca disponível. O seletor de demonstrações forçadas mantém sua simulação. Não aplicar a mudança à Web oficial sem autorização. Testar com node --test tests/cascade.test.mjs tests/director.test.mjs tests/circus-trigger-prize.test.cjs.

## Trinca, moeda e salvamento da prévia · 22/12/2026

- Trinca (`royal-trio.mjs`, estudo em `docs/ESTUDO-VFX-TRINCA.md`): as três peças acendem no mesmo instante, com clarão, anel que abre, contorno de luz, confete e um pulso correndo na linha. O contraste vem do medalhão de lona de circo rosa vivo, com lâmpadas no aro, atrás de cada peça premiada; as outras casas nunca escurecem. O dono achou o medalhão roxo escuro demais: manter festivo e claro. A ignição corre em tempo real, sem o fator do turbo. Som em `trio()` de `royal-coins.mjs`: sinos e pancada grave 120 ms depois. Destaque de 900 ms no turbo (1100 ms com mais de uma linha). Não voltar aos raios girando nem ao salto em sequência: o dono não gostou.
- Multiplicador (`fly` em `royal-wheel.mjs`): salta da roleta, para enorme no meio dos rolos na cor da casa e mergulha no visor. Cerca de 1 s no ×2, 1,2 s no ×5 e 1,5 s no ×10 (`HOLD`), sempre em tempo real, sem o fator do turbo. O dono reclamou de 0,3 s: rápido, mas dá para ver. Depois que bate no visor, luz, som e moedas continuam imediatos.
- Prêmio, em um só instante: o multiplicador bate no visor e, junto, aparecem o total, uma única batida de todas as luzes com clarão atrás da máquina, o impacto grave e as moedas saindo do visor. Pedido do dono: rápido e sobreposto, sem espera entre um efeito e outro. Tudo parte de `strike` em `royal-ui.mjs`. Medido: moeda 16 a 29 ms depois da luz, última moeda em 0,8 s, giro livre em 0,95 s. O Good Luck mantém as piscadas antigas.
- Moeda: arte 3D em `art-source/king-rico-coin`, voo e som em `royal-coins.mjs`. O som é metal sintetizado em escala pentatônica subindo, no máximo uma batida a cada 42 ms, com acorde e impacto na última. Não voltar com o contador antigo por cima.
- Salvamento: a carteira local guarda só os 40 recibos mais recentes (`KEEP` em `model.mjs`). Guardar todos custava 0,8 KB por giro e travava o jogo ao encher o celular. Qualquer lista nova no salvamento precisa de limite.
- Camada da frente (`.kr-front`): os rolos têm recorte e a moldura passa por cima deles, por isso qualquer luz desenhada lá dentro é cortada nas casas de canto. A trinca desenha a luz e uma cópia da peça depois da moldura, sem recorte, e esconde a peça da casa com `kr-out` até a próxima chegar. Todo efeito novo que ultrapasse a casa vai nessa camada.
- Visor do prêmio: é imagem, não CSS (pedido do dono, que achou a versão em código feia). `royal-win.webp` calmo, `royal-win-lit.webp` no total e `royal-digits.webp` com os algarismos, tudo do Blender em `art-source/king-rico-visor`. O dono aprovou o fundo rosa e o tamanho; rejeitou a borda larga com safiras: usar só um filete fino, para sobrar espaço aos contadores. O texto continua no `output` para leitor de tela. O giro e as teclas de aposta ficam 16 px mais baixos para abrir espaço.
- Tamanho do medalhão: 124 px, grande (o dono achou 108 px pequeno demais). Quem abre espaço para a borda dourada é a máquina: `--kr-room` em `royal.css` cresce moldura, papel e recorte em volta dos rolos, sem mudar peças, casas ou fitas. Se a borda voltar a encostar na moldura, aumentar a folga, nunca encolher o medalhão. Há teste para isso.
- Rolos sem sombra em cima e embaixo (pedido do dono).
- Pico da trinca: medalhão, anel e clarão usam 124 px e nunca passam de 102%. As casas distam 128 na vertical, e os vizinhos de uma linha acendem juntos; acima disso um aro cobre o outro (achado do GPT na V-68). O salto fica na peça, que vai a 112%, e no clarão. Quem quiser mais impacto mexe em luz ou som, não no tamanho.
- Sure Win: a arte não muda, mas a área de toque tem no mínimo 48 px reais em qualquer tela (`.kr-sure:before`). Cresce para baixo e para os lados, nunca por cima do SPIN.
- O espaço vertical entre casas é uns 9% menor que o horizontal (no Fortune Tiger, uns 5%). Avaliado e mantido: abrir as linhas cobre mais a roleta e aperta os celulares baixos. Só mudar com pedido do dono.
- Tamanho das artes: `--kr-big` por símbolo, em `royal.css`, multiplica só a arte. Peça leve cresce mais: diamante, escudo, coroa, tucano e guaxinim 1,08; baú e demais 1,07; moeda, capa, tigre e controle 1,06; joia de troca 1,05. A mesma regra vale na casa parada, na fita e na cascata, e o medalhão lê a escala da peça. Para mudar o tamanho, mexer só nesses números, nunca nas casas, fitas, `--kr-room` ou `reel-symbols.css`. Medido a 390 px: largura média da peça em relação à coluna foi de 70% para 75%. No Fortune Tiger é cerca de 78%, então ainda cabe crescer um pouco se o dono pedir.
- `tests/royal_lines_browser.py` acende as oito linhas em quatro telas e reprova se medalhão, anel, clarão ou peça sair da janela, se algo cortar a luz ou se a peça mudar de tamanho ao girar. Também acende os nove medalhões juntos e reprova se dois se encostarem, e mede o toque do Sure Win. `KING_RICO_LINE_SHOTS=1` salva as fotos em `work/`.
- Padrão único das trincas: moeda, escudo e bola acendem o mesmo medalhão, com confete, linha e som iguais. No estouro, escudo e bola voam para o contador com o mesmo voo (`flyToCounter` em `ui/park/motion.js`). O escudo fica na casa; as outras peças dão lugar às próximas. Trinca de escudo é comemorada antes das cascatas.
- Escudo ativo: `shield-defense-blue-cross-v1.webp`. Ao trocar a arte de um símbolo, mudar o caminho em `scripts/reel-symbols.py` e rodar o script para recalcular tamanho e recorte na fita. O script também acrescenta o preload do controle, que não existe nos rolos da prévia: retirar essa linha.

- Grade em pixels físicos (`royal-grid.mjs`): três áreas úteis com a mesma largura inteira, duas divisórias iguais, sobra só na lateral da moldura, máquina no eixo da tela. A conta usa devicePixelRatio e todas as escalas (palco, gabinete, rolos e zoom da câmera). Não posicionar casa, fita, divisória ou moldura por `left`/`margin` fracionário: o Chrome arredonda para o pixel local antes da escala e as colunas saem desiguais. Peça da coluna usa `left` inteiro + `translate:var(--kr-x0|1|2)`; efeito novo da trinca usa a mesma variável (ver `piece` em `royal-trio.mjs`).
- A sombra da moldura fica atrás do papel (`.kr-grid-back`): dentro da janela ela sujava só as colunas de fora e roubava largura delas. O brilho do prêmio também sai só para fora.
- Validar largura pelos pixels de screenshot, com papel puro e com régua frouxa (`tests/royal_grid_browser.py`, 6 telas × DPR 1, 2 e 3). CSS e getBoundingClientRect não mostram o arredondamento. Rejeitado: comparar só a largura nominal (V-71) e distribuir folga por margem (c33f157, ainda sobrava 1 a 4 px).

- Barra de prêmio do Circus: medir o centro dos dois textos e dos ícones com o prêmio. Em royal.css manter a barra em quartos e mover todo o grupo de comandos por --kr-spin-top. A chapa antiga avançava abaixo dos contadores. Rejeitado (23/12): brilho desfocado (`box-shadow`/`drop-shadow` amarelo borrado) nas bordas do mostrador de win na hora do prêmio (`[data-paid]`) — deixa as bordas embaçadas; manter o contorno nítido.
