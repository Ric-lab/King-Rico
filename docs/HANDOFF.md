## Nomes das versões

**King Rico Web** (ou **Web**) é o jogo original anterior ao Unity. A prévia fica na branch `preview`.

**King Rico Unity** (ou **Unity**) é a nova versão feita no Unity, na branch `lab/unity-preflight-01`. Mesmo aberta no navegador, ela continua sendo King Rico Unity.

WebGL é uma tecnologia. Use os nomes acima para identificar o jogo em pedidos, tarefas, links e entregas. Se “WebGL” vier sem contexto, confirme a versão antes de editar.

## Unity V2 · ponto de retomada para Claude, Gemini e Codex

- **Factory · Fábrica de Prata (Codex, 21/12)** — [Direção de jogo e instruções de arte](FACTORY-PRATA.md). Para a nova linha, a prata vai do minério à barra, vira moedas no vagão e paga brinquedos no Parque. As esmeraldas financiam a fase e as melhorias permanentes. O texto separa as observações da fase 5 das propostas para teste. O lançador móvel e a recarga têm tempos independentes.
- Minérios na branch `codex/factory-prata-01`, revisão `1a0464a`. Quatro modelos cumulativos e o 05 de rocha roxa com esmeraldas incrustadas (67074a0) em Assets/Models. O 01 tem prata, o 02 acrescenta vidro azul opaco, o 03 acrescenta veios dourados e o 04 acrescenta pontos verdes. Validados no Blender. Piloto ainda usa o 01. Falta validar o brilho no jogo e no Android. Sem alteração da economia ou publicação.
- Prata limpa (52b6d81) · CleanOre, CleanOre02 e CleanOre03 alternam no próximo build da linha. Gerar com KR_CLEAN_ONLY=1 no goods.py e testar com KR_CLEAN_VARIANT=1, 2 ou 3 no check_silver.py. FBXs validados no Blender. Conferir bandeja e garra no Unity antes da barra.
- Esmeralda (672517f) · EmeraldShard.fbx isolado, mesmo material verde do bruto 05. Gerar com KR_EMERALD_ONLY=1 no goods.py. Validado no Blender. Sem ligação com a economia.
- Barra e esmeralda lapidada (7d83ebc) · KR_FINISHED_ONLY=1 blender -b -P game/Art/goods.py. Bar.fbx substitui a barra no próximo build, com pivô na base. CutEmerald.fbx é isolada. FBXs reimportados no Blender. Conferir no Unity.
- Gravações (287b6b7) · Coroa original restaurada na barra de prata. Esmeralda lapidada aprovada com a coroa verde. Ambas verificadas no Blender, sem teste no Unity.
- Moeda de prata (9673cb1) · SilverCoin.fbx isolada, coroa e K em relevo, aro duplo e 48 ranhuras. Gerar com KR_COIN_ONLY=1 blender -b -P game/Art/goods.py. FBX verificado no Blender. Integrar na prensa, preservando Coin.fbx do piloto.
- Canhão Real 02 (26dcff9) · Após FactoryBuild, abrir ?spawner=1 ou ?spawner=1&close=1. Teste isolado sem progresso, parede e trilho fixos. FBXs validados. Falta rodar no editor Unity e avaliar escala, som e queda antes de montar a mesa.
- Esteira (e19e72b) · Primeiro andar em ?esteira=1, detalhe com &close=1. Canhão fixo, lava lateral visual, saída livre para o próximo andar. Teste anterior ?spawner=1 preservado. Validar no editor após FactoryBuild.
- Esteira (b290a16) · Guias alinhadas à largura total da plataforma e sete frisos em V apontando para a saída. Passo de 0,27. Geometria verificada no Blender.
- Empurrador (74f9386) · Segundo andar em ?esteira=1, detalhe com &close=1. A queda aciona a placa. FBX e tempos validados. Testar no Unity após FactoryBuild.
- Triplo (c17ffb5) · Terceiro andar em ?esteira=1. Detalhe das placas com &close=1. Conferir as três pistas no Unity após FactoryBuild. Sem build publicado.
- Triplo lateral (f60787f) · Placas telescópicas saem da parede esquerda. Saída à direita, perpendicular à mesa clássica. Geometria verificada no Blender. Validar no Unity após FactoryBuild.
- Triplo lateral (d78f901) · Cada pista agora usa uma placa lisa contínua que recolhe na parede. FBX validado em três posições. Conferir no Unity com ?esteira=1&close=1 após FactoryBuild.
- Carrossel (bbb18a0) · Quarto andar em ?esteira=1. O giro escolhe a saída pelo berço no momento da queda. Validar áudio e trajetórias no editor Unity.

- [Jogar a V2](https://ric-lab.github.io/King-Rico/Unity/) · [Guia de build e testes](../lab/README.md) · [Referência web congelada](https://github.com/Ric-lab/King-Rico/tree/bdad647/docs/unity).
- Branch de integração `lab/unity-preflight-01`. A entrega publicada corresponde a `aab172d`, com WebGL de `b5e3137` ([execução 50347877683](https://github.com/Ric-lab/King-Rico/actions/runs/50347877683)). Atualize a branch preservando o trabalho posterior. A prévia clássica e a produção seguem separadas.
- Réplica da prévia web V-23 (Claude, 18/12, pedido do dono: "replicar exatamente o que temos na versão web", sem recortes da página): as teclas 3D do Codex (`Keys.cs`, `Enamel.shader`) foram substituídas pela arte da web desenhada por `lab/bake.py` a partir dos SVG/webp e do CSS. Giro, vitória, céu e visitantes seguem os tempos e as fórmulas de `Fortune Circus.dc.html`, `reel-tape.js` e `circus-aaa-fx.js`. Comparação feita quadro a quadro com capturas da V-23 a 390×844. WebGL da [execução 50381245840](https://github.com/Ric-lab/King-Rico/actions/runs/50381245840), testado no Chromium (giro, parada e aposta +). `Web.data` com 22,8 MB (era 5,9 MB). Sem aprovação visual do dono registrada.
- Plataforma (dono, 19/12): "Primeiro o jogo é 100% android". Android primeiro, iPhone fora por ora (App Store cara e complicada). Testes e ajustes de toque, som e vibração miram o Chrome do Android; o que já existe para iOS no `Rico.jslib` fica, sem novos esforços.
- Unity AAA (dono, 20/12: "tudo Unity, sem assets falsos, sem letras falsas, nada levado do que tínhamos... AAA, tipo um estúdio de verdade"). Decisões do dono: manter as regras do jogo (economia v9 pode ser portada), app Android + link de teste, personagens 3D em espera até ele decidir a rota (Meshy já foi pago e não agradou). Projeto novo em `game/` (Unity 6000.3.0f1, URP 17.3, só pacotes embutidos, abre offline). Primeira etapa: prova de visual em `game/Assets/Editor/LookTest.cs` (`-executeMethod LookTest.Run`, grava `/output/look.png` 1080×2340). Tudo é gerado no Unity: geometria por código (`Assets/Scripts/Procedural/ShapeKit.cs`: torno, extrusão, lapidação brilhante, caixa arredondada, tubo), título em letras 3D extrudadas do contorno TrueType (`FontMesh.cs`), materiais PBR, luz de estúdio e reflexo por cubemap renderizado pela câmera (o bake de reflection probe do editor sai preto no URP em batch). Fonte: Baloo 2 instanciada em peso 800 do `assets/fonts/baloo2-latin.woff2` com sobreposições fundidas (fontTools + skia-pathops). Atenção: projeto Unity novo sem `ProjectVersion.txt` faz o Unity trocar o manifesto pelo padrão e pedir pacotes da internet. Ordem: aprovação do visual, base técnica (Android no CI), tela da slot completa com as regras atuais, personagens pela rota que o dono escolher.
- Unity AAA, nova direção (20/12): a slot realista (`LookTest`) e a primeira prova de moedas (`CoinLook`, removida) foram reprovadas ("horrorosa", "mt fraco"). Alvo do dono: Coins Clicker: Idle Collector e Coin Station: Idle Pusher (Play Store; vídeos na pasta "Fortune tiger" do Drive). Pipeline atual, no padrão de estúdio: (1) modelagem no Blender por script, `game/Art/factory.py`, rodado com Blender 5.3 como módulo Python (`pip install bpy==5.3.1` num venv; `KR_FAST=1` para bake rápido). Gera `Assets/Models/Factory.fbx` (diorama: blocos, bandejas de chevrons, esteira, pinos, canhão de circo, carrinho GOLD em trilhos, parede listrada, piso de ladrilhos) e `Coin.fbx`. A oclusão de cada peça é calculada no Cycles e gravada na cor de vértice (R = oclusão, G = altura dentro da peça). Marcadores (empties `Drop_*`, `Label_*`, `CamFrom`, `CamTarget`, `KeyFrom`, `Muzzle`) dizem ao Unity onde soltar moedas, pôr etiquetas, câmera e luz, sem conta de eixo. (2) No Unity, `Assets/Shaders/Toy.shader` (luz dirigida: lado claro quente, sombra colorida fria, gradiente, brilho de contorno, sombra projetada) e `Glow.shader` (rastros e brilhos aditivos). (3) `Assets/Editor/FactoryLook.cs` (`-executeMethod FactoryLook.Run`, grava `/output/factory.png`) importa os FBX, aplica a paleta única, assenta ~100 moedas com física e monta etiquetas e HUD. Testado e descartado: lightmap do Unity (o roxo das paredes rebate e suja tudo). Guia de arte usado: plugin público da Unity (`unity-technologies/unity-agent-plugin`, skill `craft-game-floors`: art-direction, scene-lighting, visual-scorecard). Em aberto com o dono: a máquina de moedas fica junto com a slot ou a substitui. Canal com o GPT/Codex sobre a Factory (pedido do dono, 20/12): PR https://github.com/Ric-lab/King-Rico/pull/29 (não fazer merge; regras em `docs/CANAL-FACTORY.md` na branch `claude/canal-factory`). Retorno do dono à fábrica jogável (20/12): automático vinha ligado (corrigido: AUTO é compra, o botão RÁPIDO virou AUTO); pediu estética no padrão King Rico e montagem de fases/percurso melhores (próximo: kit de peças no Blender e fases montadas no Unity). Fábrica jogável (dono, 20/12: "Quero jogar essa q fez" e "mantenha tudo anotado"): o dono escolheu jogar esta fábrica, não portar a Factory da Web (que segue na branch `preview` como referência de desenho: 36 fases, rotas, Sacudir). Link: https://ric-lab.github.io/King-Rico/Unity/Build/Fabrica/ (`?novo=1` começa do zero; `?ritmo=N` acelera o relógio só para testes). Como funciona: o canhão dispara moedas que seguem uma rota roteirizada, sem física solta (regra de 17/12): marcadores `Path_00..11` em `factory.py` (canhão, bandeja A, beirada, esteira B, pinos D nos vãos da grade de .4625, beirada, carrinho). O saldo é creditado no instante em que a moeda passa pela beirada de A, pelo fim da esteira B, pela beirada de D e quando cai no carrinho, com "+$" no lugar. Economia: moeda vale VALOR (1, +1 por compra; preço 50 x 1,75^n); cada máquina comprada paga nível x valor por moeda (D 8 x 1,55^n, B 20 x 1,6^n, A 30 x 1,6^n, tocar na etiqueta); E ($ 80, uma vez) dobra tudo; RÁPIDO aumenta o disparo automático (0,6 + 0,35/nível moedas/s, até 12 níveis; 75 x 1,7^n); SOLTAR (ou tocar na cena) dispara na hora, segurar mantém disparando. Fases: meta 120 x 2,4^(n-1) do que entra na fase; ao bater, faixa "Fase N!", fanfarra, vibração e chuva de 10 moedas grátis. C é decorativa. Moedas fictícias, salvas no aparelho (PlayerPrefs). Código: `game/Assets/Scripts/Factory/` (`FactoryGame.cs` jogo e economia, `FactoryHud.cs` tela, `FactorySound.cs` sons sintetizados no código, `HoldButton.cs`, `FactoryPalette.cs` paleta única, usada também pelo `FactoryLook`), `game/Assets/Plugins/Fabrica.jslib` (pronto e vibração Android), `game/Assets/Editor/FactoryBuild.cs` (`-executeMethod FactoryBuild.Run`: salva materiais, fonte SDF, ambiente e pós em `Assets/Factory/`, assenta as moedas de enfeite uma vez com física e as congela, grava `Assets/Scenes/Factory.unity` e faz o WebGL em `/output/Web`, gzip com descompressão no navegador como na slot; `KR_NOBUILD=1` só a cena). Publicação: a página própria (`lab/Build/Fabrica/index.html`, "Carregando a fábrica…", nada da página da slot) e os 4 arquivos de `Web/Build` vão para `lab/Build/Fabrica/Build/` na `lab/unity-preflight-01`; o `preview-pages.yml` já copia `lab/Build` inteiro para `/Unity/`. Testado no Chromium sem GPU (SwiftShader, 3 quadros/s, por isso o `?ritmo`): carrega em ~7 s, moedas pagam, compra de D e VALOR, fase 2 e recarga com saldo salvo. Não conferido: desempenho e toque num Android de verdade. Próximos passos sugeridos: música, partículas de compra mais ricas, C entrar na rota, decidir junto com o dono se fica ao lado da slot ou a substitui.
- Fábrica v2, fases e estética King Rico (20/12, retorno do dono "montagem das fases… percurso da moeda" e "mais no padrão king rico"): `game/Art/factory.py` virou um kit de módulos. Cada máquina é um bloco creme com friso dourado e a máquina em cima, num referencial local em que a moeda corre em +Y, com seus pontos de rota (entrada, internos, saída). Máquinas: bandeja com empurrador (`pusher`), esteira inclinada (`belt`), tambor de circo que arremessa (`drum`), pinos (`pins`); canhão num mastro listrado de circo; baú do tesouro no fim (o carrinho "GOLD" saiu, parecia demais com o Coin Station). Fases em `STAGES`: 1 empurrador → esteira → tambor (a fase piloto que o GPT sugeriu), 2 esteira → pinos → tambor, 3 tambor → empurrador → pinos → esteira; da fase 4 em diante repete o ciclo. Cada fase é uma escada que desce rumo à câmera, alternando direita e esquerda. Marcadores: `S<k>_P<ii>_<modo>_<paga>` (modo f queda, b arremesso do tambor, s/k deslize/pinos, r esteira, p empurrão, e baú; paga `M<j>` ou `C`), `S<k>_Label_M<j>`, `S<k>_Cam`, `S<k>_Drop_Chest`. O FBX sai plano (hierarquia aninhada quebra os eixos no export): o grupo vem no nome (`S1_M2_belt__BeltCleat`) e o `FactoryBuild.Regroup` remonta a árvore. Parque em volta: gramado com faixas de corte, morros, árvores redondas, arbustos, lona de circo, nuvens e ciclorama de céu (`Assets/Shaders/Sky.shader`). `KR_PREVIEW=<fase>` renderiza a fase no Cycles e sai (conferência rápida, sem Unity). No Unity: pagamento no contato (a máquina paga quando a moeda que ela soltou toca o módulo seguinte ou o baú), movimento em quatro tempos (empurrão, voo, contato com achatamento e faísca, acomodação com pulinho), troca de fase com montagem (módulos afundam no gramado e os novos sobem um a um), níveis de máquina por fase (preço base 8/20/35/55 do baú para trás x 1,6^n x 2,4^(fase-1); paga nível x VALOR x 2^(fase-1)), VALOR e AUTO continuam. Save `kr.fabrica.v2`, migra saldo, fase, VALOR e AUTO do v1. HUD no padrão da slot: painéis creme com moldura dourada e texto marrom, moeda com coroa, SOLTAR roxo sobre base dourada, VALOR e AUTO azuis. O builder funde as peças de cada módulo por material (`Assets/Factory/Meshes/`, gerado e fora do Git) e `KR_SHOT=1` grava uma foto de cada fase. Testado no Chromium (SwiftShader): carrega sem erro, moedas percorrem a rota, compra do tambor (+1 por moeda) paga no contato, fase 2 monta sozinha. Não conferido: Android de verdade e o equilíbrio da economia além da fase 2.
- **Fábrica v2.1 (20/12):** pilha do baú cresce com a meta da fase (moedas assentadas por física no builder, ordenadas de baixo para cima, `PileTag`); cada chegada no baú balança o topo (pedido do GPT na #31). Divisão combinada na #31: GPT = ritmo, economia, sons; Claude = modelo, cena, C#.
- **Fábrica v2.2 (20/12):** ganho offline (GPT: 25% do rendimento do AUTO, até 2 h, só com AUTO; banner "+$" e a fase só sobe depois do banner; `?fora=N` simula N minutos fora). Baú oco com interior vinho e ouro envelhecido (`KR_ChestGold`), moeda com face clara e borda âmbar (`KR_CoinEdge`), brilho só na moeda que chega, listras da grama mais suaves (direção de arte do GPT na #31). Módulos enterrados ficam desativados (sombra sumia mal na troca de fase).
- **Fábrica v2.3 (20/12):** SACUDIR (GPT: impulso 0,35 s amortecido, moedas em trânsito 1,5× por 2 s, recarga 12 s; não cria moeda nem paga), botão redondo dourado acima do AUTO com fatia de recarga. Baú começa a fase vazio (`PileMin=0`); moedas presas na parede são descartadas no builder; moedas fundas usam `KR_Coin*Deep` (oclusão). SOLTAR mais escuro, texto 74, sombra de contato na grama.
- **Linha de peças piloto (20/12, `?linha=1`):** receita do Ricardo e do GPT (#31). Toque → 1 bruto no britador → 1 limpo na bandeja (12) → garra leva 2 para a lava → 1 barra no teto do forno (4) → forno-molde faz 1 peça → pintura → caixa do estoque (Roda n/4). Ciclo único de 810 ms com os tempos de contato do GPT. Regras em `LineSim.cs`, visual em `LineGame.cs`, máquinas em `factory.py` (`build_line`), bens em `goods.py`. Salva em `kr.linha.v1`, separado da carteira. Teste Chromium: 7 toques = 3 barras + 1 limpo; 8º = 1 peça; 17 rápidos = 2 peças + 1 limpo; recarregar mantém. Não conferido: Android e sons no ouvido (sons sintetizados provisórios, GPT pode ajustar).
- **Parque na linha (20/12):** roda-gigante no gramado ao lado da linha, mesma regra da Web: custa 1 peça de cada cor e não rende moedas. Terreno com 4 encaixes coloridos que brilham quando a peça está no estoque; com as 4, aparece o botão dourado CONSTRUIR (o do Sacudir, maior), as peças voam para os encaixes, a roda sobe e gira com as cabines em pé. Salva `built` em `kr.linha.v1`. Câmera da linha a 41 m. Teste Chromium: 32 toques = 1 de cada; construir zera o estoque; recarregar mantém a roda. Rendimento da roda fica para o GPT (economia).
- **Linha de peças, segunda passagem (GPT, #31, 20/12)** — [Abrir Linha](https://ric-lab.github.io/King-Rico/Unity/Build/Fabrica/?linha=1). O primeiro toque ocioso inicia imediatamente o ciclo de 810 ms. O canhão reage também durante a fila. Garra e aterrissagem recuperam o contato se um quadro pular o fim do ciclo. Barras entram uma de cada vez, com som ascendente na chegada ao trilho. HUD mostra a etapa e a fila. A roda segue sem renda. O campo opcional `order` em `kr.linha.v1` guarda o sorteio de cada grupo de quatro peças. Saves antigos terminam o grupo na ordem antiga. `?linha=1&novo=1` apaga somente a Linha. Não usar em partidas reais.
- **Compilação da Factory** — projeto `game/`, método `FactoryBuild.Run`. O teste `CheckLine` confere a produção com 1, 7, 8, 17, 32, 40 e 99 toques e recargas intermediárias antes de gerar o WebGL. O artefato `king-rico-factory` contém `Web/Build/`. Publicar só os quatro arquivos em `lab/Build/Fabrica/Build/`, preservando o index e o resto da Unity. Para Claude e Gemini, próximos pontos são substituir o canhão pelo braço da escavadeira no Blender, revisar a silhueta dos pedestais e validar som e toque em Android. A arte ainda depende de aprovação de Ricardo.
- **Oficina da Linha (GPT, 21/12, d4f2a4f)** — `?linha=1` ganha alimentação automática de 1,80 s quando a fila está livre. Segurar SOLTAR repete o toque. Cinco entradas manuais geram uma ficha azul para o vagão, independente da carteira de moedas. Dinamite começa com 4 brutos e 24 s de recarga. Auto e dinamite não dão fichas. Ritmo temporário reduz 0,12 s por nível. Motor permanente reduz 0,07 s por nível. Intervalo mínimo 0,85 s. Demais melhorias permanentes afetam lote, recarga e valor da ficha. Todos têm cinco níveis. Valores experimentais. `LineWorkshop.cs` cuida de HUD, trilhos e coleta. `LineSim.Workshop` em `kr.linha.v1` salva o progresso, inclusive fichas a caminho. Fase 2 após a roda, depois a cada grupo de quatro peças produzidas além das quatro iniciais. Por enquanto são metas na mesma planta. O estoque extra permanece. A garra usa uma guia curta, os bins viajam no vagão. Construção segue consumindo uma de cada cor.
- **Referências** — Coins Clicker 1.0.14 para separação espacial das máquinas, coleta e ritmo. Coin Station pelas imagens da fase 9 do Ricardo para separar o painel de melhorias dos controles durante a produção. APK local do Station é 0.2. Não assumir que representa a 0.3. Nenhum recurso externo foi importado para o jogo. Pendem avaliação do dono, modelos Blender e validação Android.
- Regra de arte do Unity (dono, 20/12: "se for usar assets use os originais, sem gambiarras"): o Unity recebe só arquivos originais do repositório, sem recorte, máscara, desfoque, redimensionamento ou texto pintado por fora; o que a web faz com eles (máscara, clip-path, blur, degradê, sombra de texto) é feito pelo Unity em tempo real, com shaders, RawImage e TextMeshPro. Originais em `lab/Assets/Originals` pelo `lab/Tools/originals.py` (só .webp vira .png com os mesmos pixels). O voo do grande prêmio já segue a regra; o resto da tela da slot ainda usa peças do `lab/Tools/bake.py` e será convertido por partes.
- Slot · Grande prêmio, parte 1 (Claude, 20/12, item 4 de 6, parte 4a; o acabamento vem na 4b): o voo de avião de `ui/park/bigwin-flight.js`, `king-boarding.js` e `bigwin-flight.css`, em `RicoFlight`. Prêmio de 20 apostas ou mais (35 MEGA, 50 SUPER, como `cloud/prize-tier.cjs`), fora das rodadas de vilão, chama o voo depois do mesmo atraso da web (,57 s; com trinca de roletas ,25 + 3,21 + 3,3 por roleta extra + ,45 s; +1,35 s com linha de escudos; ,95 s no fim do Boa Sorte). O avião entra pela esquerda, o King sai do topo e dança (`celebrationPose`), pula para a cabine em arco com giro (som `Jump`, vibração 40,30,60) e vira o piloto de lado (`pilotSide`); a cena cobre a tela com céu, jardim que desce, céu alto, espaço com estrelas e nuvens em faixas, todos com os arquivos originais do repositório, sem recorte nem edição, em `lab/Assets/Originals` (mesmo caminho do repositório; `lab/Tools/originals.py` só converte .webp em .png com os mesmos pixels, conferidos um a um, porque o Unity não lê .webp). O que a página faz com esses arquivos o Unity faz em tempo real: o avião inteiro aparece pelas regiões das máscaras SVG originais (`plane-body-mask.svg`, `plane-propeller-mask.svg`, lidas pelo builder), a frente é a mesma imagem cortada em 47% pelo clip-path, as pás são a imagem inteira desfocada pelo shader `Rico/UISoft` (1,4 e 1 px do tamanho do avião), o disco da hélice e o degradê do céu alto são `Rico/UIGradient` (os degradês do CSS), o gramado some no topo pelo `Rico/UISoft`, céu e espaço são as metades do atlas e as estrelas são os círculos do SVG original desenhados um a um. Subida de 4,4 s + 1,8 s × altitude (log2 do prêmio sobre 5 apostas, até 100), resultado 2,6 s depois da decolagem, volta em 2,1 s e saída em ,8 s; o contador sobe em 16 batidas (pulso 1,14 em 260 ms) e o valor final pulsa 1,035. O rótulo do nível e o valor são texto do Unity (TextMeshPro com contorno, as sombras do CSS como cópias deslocadas e os brilhos `text-shadow` e `drop-shadow` desenhados numa RenderTexture e desfocados pelo shader `Hidden/RicoTextGlow`). Hélice com rotor, fantasma e disco, porque a máscara do corpo tira as pás paradas. Som do voo inteiro (motor de ruído marrom em passa-banda com picote, decolagem, 16 batidas com sinos, acorde no topo e inclinação na saída) sintetizado em `RicoSynth.Flight` enquanto o avião se aproxima; vibrações da web na decolagem (120,40,170) e no topo (80,40,160). Os halos e linhas do prêmio ficam acesos durante o voo e até o selo do pouso sumir; o selo mostra o valor inteiro sem contar; o automático, a barra do Boa Sorte e o SPIN esperam o pouso. Conferido contra a prévia web com o relógio do Playwright parado aos 700, 2000, 4400 e 8243 ms do voo: mesmo caminho do avião, dança e pulo do King, piloto, céu, nuvens, rótulo e tamanho do valor. Fica para a 4b: rastro e área do avião, riscos de velocidade, halo e raios cônicos atrás do valor, explosão de moedas, sombra do avião e sombra e desfoque das nuvens. Lacuna antiga, de todos os prêmios: as moedas voando para a carteira (`coinFly` e `balPending` da web) ainda não existem no Unity. Probe: prêmio de 24 apostas com quadros `flyin`, `board`, `climb`, `top` e `landed`, saldo pago, SPIN ignorado no voo e faixa do som checada.
- Slot · Boa Sorte, parte 2 (Claude, 19/12, item 3 de 6, parte 3b-2): o raio de cada carga, como `strike` de `ui/park/goodluck-energy.js` com o acabamento de `.park-gl-*` em `park.css`, em `RicoStorm`. Na cor que sai da barra (`colorAt(nível antes da carga / 10)`, rosa na primeira carga), a tela inteira escurece num degradê elíptico de 170 px × 115% centrado sobre o SPIN (opacidade 0 → 1 em 45%, 1 até 760 ms, 0 em 1,16 s, ease-out), oito nuvens caem do topo (150 a 320 px, 340 ms cada, 22 ms entre elas, cubic-bezier(.2,.8,.3,1)) e o raio desce do topo até o centro da tampa do SPIN (195, 647,4) com os três sprites 9:16 do repositório (`assets/machine/goodluck-bolt-1..3.webp`, canal vermelho em `Art/bolt0..2.png` pelo `bake.py`) trocados a cada 48 ms e o envelope da web (cintila 360 ms antes, falha, cheio até 70 ms depois do impacto e some em 260 ms). O shader `Rico/UIBolt` refaz o tingimento do canvas (halo na cor com pow(l, .65) × 1,12, núcleo branco acima de .78, somados e em modo screen sobre a página); `Rico/UIGlow` faz os degradês do CSS em espaço pré-multiplicado, com brightness e saturate para as nuvens acesas. No impacto (640 ms): clarão branco .85 em 240 ms, nuvens acesas 110 ms (brightness 2,4, saturate 1,35), 14 faíscas de 8 px com brilho na cor (`Shapes/gl_spark`), lançadas 70 a 180 px em 420 a 640 ms, e o palco inteiro treme 260 ms (−3 2, 3 −2, −2 1). Som `sfxLightning(.64)` sintetizado em `RicoSynth.Lightning`. Conferido contra a prévia web com o relógio do Playwright parado aos 450 e 720 ms da carga: mesmas cores, raio, clarão e faíscas. Diferença deliberada: o brilho colorido em volta do SPIN da web não entra, porque o CSS dele (`rgb(255,21,94)cc`) é inválido e o navegador nunca o mostra. Probe: quadros `bolt` e `flash` na primeira carga.
- Slot · Boa Sorte, parte 1 (Claude, 19/12, item 3 de 6, parte 3b-1; o raio e a tempestade vêm na 3b-2): como `startPeachFeature`, `startFeature`, `respin` e `endFeature` de `Fortune Circus.dc.html` com as cargas de `ui/park/goodluck-energy.js`, em `RicoLuck`, a partir do recibo que a economia já liquidou (uma aposta, cinco rodadas já sorteadas). Com a barra em 10, o giro não roda os rolos: a grade base aparece na hora (`_parkBeginGoodLuck`), com sfxWin grande, vibração 'feature' e tremor de .5 s nos rolos (`fcShake`); 300 ms depois o cartaz rosa "GOOD LUCK!" (155 × 103 px de palco, #ff6aa2 → #c2185b, borda #ffd257 de 4 px, raio 20, sombras 0 10px 30px e 0 0 40px geradas no builder, Baloo 800 32 px, 1,6 s em cubic-bezier(.3,.8,.3,1) com os quadros-chave da web); 1,3 s depois a grade fica vazia com sfxFeature e outro tremor; 900 ms depois a primeira carga: a barra sob o SPIN escoa 2 de 10 em 650 ms, 640 ms depois aperta o SPIN (vibração 'impact') e o solta 220 ms depois, quando saem os giros só das casas abertas (todas as colunas juntas, a k-ésima para em 1400 + 520 k ms, 60% no turbo; freio ease-out-back de `reelStop` sem atraso por coluna). Casas que batem travam ao parar a coluna (vibração 'lock'): papel por cima da fita como `data-held`, cobrindo também 4 px das vizinhas abertas (`movingWindows`), e o anel verde `.park-lock-fx` (5 quadros do `parkReelLock` gerados pelo `lab/Tools/bake.py`, `lockfx0..4`); as vazias brilham (`fcShimmer` 1,8 s, `luck_empty`). Nova carga 500 ms depois de cada giro (225 ms no turbo), até gastar as cinco ou encher a grade; o prêmio sai 700 ms depois com o recibo inteiro (linha da grade base incluída) sobre a grade do Boa Sorte, ainda com as vazias, pela apresentação normal de prêmio; prêmio grande é 20 apostas do Boa Sorte. 1,87 + 1,8 s depois as vazias ganham símbolos sorteados só para enfeite (`engine.pick`) e o automático segue 600 ms depois. Som: cada giro tem sua faixa (zumbido sem travas, catraca, pluck da coluna e sino quando trava, fim 260 ms após a última coluna), renderizada enquanto a rodada abre. SPIN não gira nem para o automático durante a rodada. Corrigido junto: a barra Good Luck do SPIN dividia por 20 (resto da economia antiga); agora 10 giros a enchem, como na web. Probe: quadros `luck`, `respin`, `locked` e `luckwin`, grade base sem giro, grade vazia, giro só depois da carga, travas, cinco giros, pagamento igual ao recibo e nenhuma casa vazia no fim. Diferença: o prêmio conta logo no fim da rodada (a web espera 650 ms para a contagem).
- Slot · giro grátis do trevo (Claude, 19/12, item 3 de 6 pedidos pelo dono, parte 3a; Boa Sorte é a 3b): como `ui/park/clover-free-spin.js`, em `RicoClover`. Com o contador de escudos cheio e uma linha de escudos, o próximo giro é grátis na mesma aposta (a economia já fazia; as teclas de aposta já ficavam a 45%). Agora, com o jogo parado (sem giro, prêmio, cena, Menu ou anúncio), um escudo de 56 px sai da casa do meio da linha de escudos (ou do contador, depois de recarregar a página) e voa até o centro do SPIN em 1,05 s, cubic-bezier(.25,.1,.5,1), numa curva 55 px acima da partida, crescendo .75 → 1, girando −10° → 10°, com brilho #ffd85d de 9 px (`Shapes/shield_glow.png`, gerado no builder); no contato aperta o SPIN como um dedo (pressão, clique, vibração 40, soltura 100 ms depois), some e encolhe a .35 em 180 ms, e o giro sai 280 ms depois com o pulso dourado. Tocar no SPIN com o giro grátis pendente chama o voo em vez de girar; uma tentativa que não começa espera 3 s. Diferença deliberada: no automático a web para o auto no contato e voa de novo 3 s depois; aqui o giro grátis entra na sequência do automático. Outra: as teclas de aposta seguem travadas e a 45% com o giro grátis pendente (já era assim no Unity); na web elas mudam o número mostrado, mas o giro grátis sai com a aposta que o gerou. Voo medido na prévia web (`?demo=full-clover`): sai do centro da casa 1 (195, 247) e chega ao centro de `[data-spin-btn]` (195, 677,54). Probe: quadro `free`, giro 1,35 s depois da decolagem, sem custo e contado pela economia. WebGL no Chromium sem erros; o voo em si só foi conferido no probe (no navegador o giro grátis depende do sorteio).
- Slot · saldo salvo e +1.000 (Claude, 19/12, item 5 de 6 pedidos pelo dono, parte 1; o presente diário vem depois): o saldo e o estado do parque (escudos, roletas, banco de roletas, barra Good Luck, giro grátis do trevo, controle de retorno e número de recargas) ficam salvos no aparelho (`PlayerPrefs` chave `rico.player`, IndexedDB no navegador) depois de cada rodada e de cada recarga; ao abrir, o jogo continua de onde parou (`RicoEconomy.Save`/`Restore`, formato `rico1` com 16 campos, leitura recusa dado inválido). O probe, com economia semeada, nunca lê nem grava. O +1.000 do HUD (tecla `RicoKey.Reward`, área do selo `ad`) segue `ui/park/recharge.js`, `ui/reward-ad.js` e `ui/reward-receipt.js` em `RicoReward`: só abre fora do giro e do prêmio, toca o clique e para o automático; tela preta de "SIMULAÇÃO DE ANÚNCIO" com ✕, relógio de 200 px (anel #292319, arco #ffd257 com pontas redondas que encolhe no sentido horário), segundos 76 px, "Aguarde para ganhar", "+1.000 MOEDAS", parágrafo em Baloo 2 SemiBold (600, instância da fonte variável da web, `BalooSemi.ttf`) e rodapé "Tela de teste • nenhum anúncio real é exibido"; os 30 s contam só com o jogo rodando (aba escondida não conta). ✕ sai sem moedas. Ao fim, as 1.000 moedas são salvas (como `Cloud.recharge('home')`) com o saldo mostrado ainda parado; "Você ganhou!" (painel roxo #8a35c4 → #3d105f com aro #f0b41f, moeda de 110 px com sombra, 1.000 moedas, OK verde); OK solta 12 moedas da moeda do recibo até a carteira (720 ms cada, 34 ms entre elas, subida de 22%, giro e encolhimento a .42), o saldo sobe Math.round(1000 × pousadas / 12) a cada uma e a carteira pisca brightness 1 → 1,5 → 1 em 400 ms (plate e moeda com `Rico/UIFilter`, valor multiplicado). SPIN, aposta e automático esperam. O texto do Menu voltou ao da web: "Saldo e ajustes salvos neste aparelho.". Probe: quadros `ad`, `receipt` e `coins`, SPIN bloqueado no anúncio, pagamento aos 30 s antes do recibo, saldo subindo com as moedas e igual ao salvo no fim, ✕ sem moedas e leitura de volta do estado salvo. Testado no WebGL do Chromium: 5.050 → ✕ (5.050) → anúncio → recibo → 6.050 → giro 6.040 → recarregar a página mantém 6.040, sem erros. Diferença conhecida: sem o brilho `drop-shadow(0 0 12px #ffd25718)` do relógio (quase invisível) e sem a tela "Confirmando suas moedas…", que na web só aparece enquanto a nuvem responde.
- Slot · vilões, parte 2b (Claude, 19/12, item 2 de 6 pedidos pelo dono): o que o vilão leva depois do dado, como `ui/park/tony.js`, `tucker.js`, `ray.js` e o modal de `index.js` com o acabamento de `park.css`, em `RicoVillain`. Tony: uma patada por ponto do dado (cada uma leva uma aposta; a última leva o resto), a primeira 0,7 s depois do dado e as outras a cada 1,55 s, com véu vermelho #ff45187a desfocado em 4 px por 1,25 s (transição de 0,16 s), três garras pretas do SVG da web (`Shapes/tony_claws.png`, rasterizado no builder) rasgando da esquerda em 1,15 s, o palco tremendo 330 ms, a carteira em vermelho (#ffcfcc, contorno 3 px #ec3046, valor #ac1128), o saldo caindo a cada patada, `sfxClaw` e vibração de 70 ms. O resultado abre 1,6 s depois da última patada (0,3 s sem patada); Tucker e Ray abrem o deles 0,25 s depois do dado, com os contadores já atualizados. Modal medido na web a 390 × 844: sombra #100319 a 85,5% desfocada em 5 px, painel creme de 358 × 319 px centrado, retrato de 125 px com sombra, total vermelho #c22036 (−75,00, −2 ou 0) e CONTINUAR azul de 308 × 56 px. O jogo fica parado até o CONTINUAR (SPIN, aposta e automático não andam); no Tony o CONTINUAR toca o clique e `sfxCoinsLose`; o King volta ao normal ao fechar (Tucker 0,7 s e Ray 0,2 s depois). O desfoque é o shader `Rico/UIBlur` (GrabPass em duas passadas gaussianas, Canvas em Screen Space Camera). Ray e Tucker só mostram 0 quando não há o que levar; com escudos ou roletas jogam o dado e mostram −N (o probe testa o Ray com 3 escudos tirando 2). Probe: poses `claw`, `result` e `ray`, conferência do saldo a cada patada, do tempo do resultado (5,45 s com 3 patadas) e de que o SPIN não gira com o resultado aberto. Testado no WebGL do Chromium com um build local que força o Tony no primeiro giro (descartado): véu desfocado, carteira vermelha, saldo 5.040 → 5.030 → 5.020, modal −20,00 até o CONTINUAR, vibrações [70] [70], sem erros.
- Slot · Hápticos, música no celular, pulso dourado, rolos sem véu e contadores centrados (Claude, 19/12, pedido do dono: "senti falta dos hápticos, da música, do efeito de pulso dourado, o escurecimento da slot pode tirar, contador de escudo e de roleta mal centralizado"). Hápticos: a tabela `HAPTIC` da web inteira em `RicoSound.Hap` (SPIN 40/16, +/− e engrenagem 35, toque de menu 22, nível de vibração 35, segurar para auto `winMid`, contato de cada fita `reelStop`/`lastStop` fora do auto e do giro grátis, suspense forte `tease`, prêmio `win`/`winMid` (4 apostas)/`winBig` (20)/`jackpot` (grade cheia), trinca de roletas `peachLand` e `danceLand` 890 ms depois, chegada ao contador `basketIn`, saldo insuficiente `error`), pulsos simples a menos de 35 ms do anterior caem, como `hap()`; no iPhone (sem `navigator.vibrate`) os toques usam o interruptor escondido que o iOS 18 responde com o tique do sistema (`RicoVibrate` no `Rico.jslib`). Música: no Chromium ela já tocava após o primeiro toque, no mesmo volume da web (RMS medido igual); a Unity só retoma o AudioContext em `mousedown`/`touchstart`, e o Safari do iPhone exige `touchend`/`click`, então `RicoReady` agora retoma o contexto em `touchend`, `pointerup`, `click`, `keydown` e na volta da aba. Pulso dourado (`spinFx`): `RicoPulse` com a onda que cresce do SPIN, os dois cometas que contornam a moldura, as 8 faíscas e o halo da moldura (no grupo dos rolos, segue a câmera); o giro apertado dispara 280 ms antes dos rolos, o automático usa a versão curta. Bitmaps gerados no builder (`pulse_wave`, `pulse_comet`, `pulse_star`, `pulse_halo` 9-slice). O véu lilás dos rolos parados saiu (diferença deliberada da web, a pedido do dono). Ícone e "0/5" dos medalhões subiram 7 px (`RicoLayout.CounterLift`) e ficaram no centro da face; os voos ao contador acompanham. Probe: quadros `pulse` e `pulse2`, log `RICO_HAPTIC`. Testado no Chromium: pulsos `[35] [40] [34,18,16] [34,18,16] [48,22,28]` num giro, contexto de áudio `running` e música tocando após o toque com autoplay bloqueado, halo e cometas na tela. Vibração real, tique do iPhone e música no iPhone não conferidos em aparelho físico.
- Slot · Menu da engrenagem e tabela de pagamentos (Claude, 19/12, pedido do dono: "o botão de configuração não abre, faz o 2x"): a engrenagem estava ligada ao turbo (x2) por engano; agora abre o Menu da web V-26 (`ui/menu.js` com o acabamento de `park.css`): sombra radial, painel roxo de 358 px a 72 px do topo, "Menu" e ✕ vermelho, "Fortune Circus", Tela cheia (só quando o navegador tem a API, `RicoCanFullscreen`), Música, Efeitos sonoros e Vibração em OFF/50%/100%, Tabela de pagamentos e "Seu progresso". Com o Menu ou a tabela abertos o jogo pausa (`Time.timeScale` 0 e `AudioListener.pause`, como `pauseGame`); toque fora ou ✕ fecha. Níveis como a web: música 0/.12/.24, efeitos .9 × 0/.35/1, vibração `vib()` (50% corta o pulso pela metade, mínimo 15 ms) via `navigator.vibrate` (`RicoVibrate` no `Rico.jslib`); salvos no aparelho (`PlayerPrefs`). A tabela (`pays` de `Fortune Circus.dc.html`): prêmios x0,3 a x1,5, coluna/linha/diagonal ×1/×2/×3, power-ups, vilões e OK; toque volta ao Menu. Diferenças deliberadas: sem a linha "Prévia: escolher próximos giros" (ferramenta da prévia web) nem o selo de versão; o texto diz "Ajustes salvos neste aparelho." porque o saldo da Unity ainda não persiste; o turbo saiu da engrenagem (a web V-26 também não tem botão de turbo). Fontes novas: Baloo 2 Regular (400) para os parágrafos e DejaVu Sans Bold cortada em ♪ ♫ ≈ ◇ ✕ (ícones que a web tira da fonte do sistema). `UIPlate` ganhou `_Ring` (borda só por fora de face translúcida) e `_Radial` 2 (elipse do radial-gradient do CSS). Probe: quadros `menu` e `pays`, engrenagem não liga turbo, pausa e volta. Testado no Chromium: abrir, mudar vibração, recarregar (nível mantido), tabela, fechar e girar. Vibração real e tela cheia não conferidas em celular físico.
- Slot · vilões e dado 3D, parte 2a (Claude, 19/12, item 2 de 6 pedidos pelo dono): quando o recibo traz `Villain` sem `Defense`, `RicoGame.Pay` para o automático, põe o King em surpresa, toca `sfxVillain` (sintetizado em `RicoSynth.Villain`) e `RicoSpecials.Mark` desenha a linha vermelha da web (elipses .45 w × .43 h com traço #e82839 e preenchimento #ff354410, polilinha #ed3041, brilho #ffb3a5). Com dado (`Receipt.Dice`), `RicoDice` faz a cena de `ui/park/villain-dice.js`: o retrato cresce da casa do meio até cobrir a tela (1,3 s, cubic-bezier(.45,.05,.3,1)), a mesa entra a partir de 780 ms, "Preparando o dado…" vira "Deslize para jogar", JOGAR DADO fica a 45% até pronto; deslizar (≥ 12 px, amostra de 35 ms) ou tocar no botão lança; o número aparece (.2 → 1 em 350 ms), cresce 22× após 1,15 s e a mesa some. A mesa é 3D de verdade numa câmera própria (camada 30) desenhada numa RenderTexture: feltro com relevo na cor do vilão, trilho dourado extrudado, base, dado arredondado com as faces de `games/villain-dice` (`lab/Tools/bake_dice.py`), luz principal com sombra suave e luz de preenchimento; o lance é simulado uma vez com PhysX numa cena de física separada (`RicoDiceRoll`, gravidade, atrito, restituição, arrasto e força para dentro de `roll.mjs`) e reproduzido com a face do recibo virada para cima (correção nos primeiros 0,14 s no ar); batidas usam os cortes de madeira da web (`Assets/Audio/dice0..8.wav`); a música abaixa para 28%. Pagamento depois do dado; o King termina em repouso, nunca triste. Cuidados: materiais em `Standard (Specular setup)` com 4% de reflexo (o metálico em espaço Gamma reflete 22% e acinzenta) e câmera da mesa a 150 unidades (o Standard calcula a direção de visão pela posição da câmera mesmo em ortográfica; perto, a face da frente pegava Fresnel rasante). Letras da fonte entram num segundo atlas de `Baloo SDF.asset`, sem mexer nos dígitos. Probe: quadros line, dice, roll e rolled, com face = valor do recibo e saldo − aposta − 3 × 2.500. Parte 2b: patadas do Tony e modais de resultado.
- Slot · defesa do escudo (Claude, 19/12, item 1 de 6 pedidos pelo dono): quando o recibo traz `Defense`, os rolos param na grade de antes (`Defense.Before`, com o vilão na linha) e `RicoSpecials.Defend` roda a cena da web (`defendWithShield` de `ui/park/motion.js`): anéis vermelhos nas casas dos vilões da linha atacada e a barra de aviso entre elas, som `Warn`, que somem em 0,18 s no impacto; o escudo sai do contador de escudos em arco (sobe 65, gira −12° → 12°, cresce até 1,15×, 1,1 s em cubic-bezier(.3,0,.3,1), halo dourado) e atinge o vilão em 1,6 s com anel de impacto dourado (164 px, 0,5 s), sino `Ward` e pulso no contador, que só desce no impacto; o vilão vira o símbolo de troca com brilho 2 → 1,2 → 1 e escala .65 → 1,08 → 1 (460 ms); em 2,15 s a rodada é paga com a grade final (linha transversal quando houver). Anéis e barra (`red_ring`, `red_bar`, `gold_ring`) gerados pelo `RicoBuilder` a partir do CSS. Correção junto: o véu lilás agora sobe durante a trinca, a linha de escudos e a defesa, como o `busy`/`isCeleb()` da web (antes ficava baixado e escurecia os especiais). Probe com quadros `warning` e `strike` e checagem do escudo gasto. Próximo: Tony, Tucker e Ray com o dado 3D.
- Slot · especiais, parte 1 (Claude, 19/12): trinca de roletas e linha de escudos, com a ordem e os tempos da web. `RicoSpecials` lê o recibo da `RicoEconomy`. Trinca (`dance` de `Fortune Circus.dc.html`): 250 ms após o último rolo, cada roleta gira na própria casa por 2,3 s (.85 → 1,22 → 1,14 → 1, 720°) sobre brilho dourado, com 7 estrelas; a do centro voa em arco ao contador de roletas (520 ms, sobe 65, gira 360°), que brilha, pulsa 1,22× e toca sino; o contador só sobe na chegada. Linha de escudos (`celebrateClover` e `flyTickets` de `ui/park/motion.js`): os escudos giram 360° com o anel dourado por 1,2 s depois do áudio da trinca, e cada escudo ganho voa ao contador de escudos, um após o outro, depois da contagem do prêmio quando houver. King fica feliz com especial sem prêmio. O automático espera os especiais (3,91 s da trinca, +1,35 s com escudo). Sons novos no `RicoSynth`: `Dance` (sfxDance), `Land` (chegada ao contador) e `Clover`. Brilhos (`radial-gradient` do CSS) e estrelas (`starUrls`) gerados pelo `RicoBuilder`. Probe com 4 quadros novos (trinca, fly, clover, shield) e checagem dos contadores. Pendente nos especiais: defesa do escudo, Tony/Tucker/Ray com dado, giro grátis do trevo, Boa Sorte e vilões de suspense.
- Slot · economia v9 em C# (Claude, 19/12, pedido do dono: "Tudo 100% unity, tudo funcionando como no modelo web"): `lab/Assets/Scripts/RicoEconomy.cs` porta número a número `cloud/park.cjs` (spinV6, spinCost, bonus), `cloud/engine.cjs` (slot, evaluate e a rodada Boa Sorte da versão 9), `cloud/circus-control-v6.cjs` (Tony, Tucker e Ray, defesa do escudo, controle de retorno 980‰) e `cloud/villain-dice.cjs`, com os mesmos sorteios na mesma ordem. O recibo traz tudo que a apresentação vai precisar (vilão, dado, roubo em três garras, defesa com a grade de antes, escudos ganhos, trinca de roletas, giro grátis do trevo, Boa Sorte rodada a rodada, roleta). `RicoGame` liquida cada rodada com ele antes de girar, no editor e no WebGL; a ponte JS (`RicoRound` no `Rico.jslib` e `round.js` no `index.html`) saiu. Conferido com o gerador compartilhado do `lab/verify.cjs`: 800 mil rodadas em 4 sementes idênticas campo a campo ao motor web (`bash lab/Tools/economy/check.sh [rodadas] [semente]`, precisa de node e docker), e o probe compara 20 mil rodadas por impressão digital na CI. `lab/round.js`, `round.cjs` e `verify.cjs` ficam sem uso: o workflow da `preview` ainda exige `lab/round.js` para publicar /Unity/; retirar quando esse workflow for ajustado. Saldo não persiste entre recargas (igual antes). A roleta ainda é paga na hora, sem tela (a tela da roleta vem depois da slot).
- Slot · sons e música (Claude, 19/12, etapa 2 da tela da slot): os efeitos e a música da web são sintetizados no próprio Unity, sem arquivo de áudio. `RicoSynth` (C# puro) refaz amostra a amostra as vozes de `Fortune Circus.dc.html` (tone, bell FM, burst, pluck, click, whirr com catraca e travas, antecipação, prêmio, moedas, contagem) e de `ui/park/circus-music.js` (128 BPM, 32 compassos, 60 s em loop), com os filtros biquad nas fórmulas do Web Audio, a automação dos AudioParams e o compressor do bus (−16 dB, joelho 24, razão 4, ganho de compensação do Chromium). Conferido contra o Chromium (OfflineAudioContext com o código da web copiado): envelope com correlação 0,997 a 1,000 nos sons fixos, nível dentro de ±0,55 dB, música com RMS 0,0568 contra 0,0554. `RicoSound` gera os AudioClips: os seis planos de giro possíveis (turbo × suspense, em `RicoTape`, extraído de `RicoReels`) são renderizados nos primeiros segundos, e o giro só dispara o clipe, sem travar. A música entra em .12 e cai para 52% enquanto os rolos giram. O probe confere a trilha do giro (travas 4 a 5× acima do zumbido, pico 0,13) e o nível da música. `Web.data` 6,1 MB, sem acréscimo. Pendente: menu de volume (a web tem efeitos e música em 0/50/100%) e vibração; especiais nos rolos, grande prêmio com avião, +1.000 e presente diário, economia v9 em C#.
- Slot · sensação do giro (Claude, 19/12, etapa 1 da tela da slot, pedido do dono: "foque em terminar a tela da slot"): SPIN gira ao soltar, 280 ms depois, como na web; segurar 650 ms liga o automático com o contorno do botão se desenhando (`RicoStroke` + shader `UIStroke`), tocar desliga; no automático as teclas de aposta ficam a 45% e o próximo giro sai 600 ms depois do prêmio (480 + 600 ms na perda). Rolos com o plano por coluna do `reelStop` da web: parada rápida, suspense suave no giro manual e suspense grande no automático quando os pares (0,1), (3,4), (6,7), (0,4) ou (6,4) combinam (`RicoRules.Anticipates`), com a camada da terceira fita em estrelas douradas ou X vermelhos de vilão (shader `UIAntic`, sinais gerados no editor a partir do código do canvas de `circus-aaa-fx.js`). Câmera dos rolos: zoom sorteado por giro (still, small, medium, large) e max nos prêmios de 20 apostas, medido na web (centro 195, 237,5). King com os humores de `KingRico.dc.html` (olhar segue a próxima coluna e acena a cada parada, mão levantada no prêmio, tristeza na perda, comemoração no grande prêmio), dissolvendo entre desenhos; poses cheerRise, cheerFall e land acrescentadas. Probe com 11 quadros (antic, villain, hold e auto novos) e checagens de humor, antecipação e automático; WebGL testado no Chromium (toque, segurar, automático, parar), sem erros. `Web.data` 6,1 MB. Pendente nesta tela: sons, especiais nos rolos, grande prêmio com avião, +1.000 e presente diário, economia v9 em C#.
- Carregamento leve (Claude, 19/12, fase 4, pedido do dono): download do Unity de 33,5 MB para 8,8 MB. ASTC nas texturas do WebGL, sem mipmaps, build gzip com descompressão no carregador, stripping alto, sem splash do Unity e sem fonte/emojis de exemplo do TMP. Visual igual a olho (diferença média 2,2 por canal contra a fase 3, comprimido contra sem perda). WebGL testado no Chromium em 390 × 844 e 360 × 740 com x2, +, giro e prêmio, sem erros. Próximo: roleta e rodadas grátis (contadores 5/5).
- Unity UI de verdade (Claude, 18/12, fase 3, pedido do dono: "aquele visual mas em unity sem gambiarras"): o desenho por código a cada quadro (`RicoPainter`, `RicoArt.asset`, `Sprite.shader`, TextMesh com contorno de 8 cópias) saiu. Agora a tela é um Canvas com o prefab `Assets/Prefabs/Slot.prefab`: Images, RectMask2D e Mask, TextMeshPro (Baloo SDF), toques pelo EventSystem (`RicoKey`) e shaders de UI. Os 7 quadros do probe ficaram iguais aos da fase 2 a olho (diferença média 0,4 a 0,5 por canal, só antisserrilhado de texto). WebGL testado no Chromium em 390 × 844 e 360 × 740: x2, +, giro e perda, sem erros. Próximo: atlas de sprites com compressão (Web.data 22 MB), economia v9 em C# e sons como assets.
- Componentes e cena versionada (Claude, 18/12, fase 2 aprovada pelo dono): o `RicoSlot.cs` de 700 linhas virou oito scripts em `lab/Assets/Scripts` (jogo, regras, geometria, pintor, céu, HUD, rolos, efeitos), montados em `Assets/Scenes/Main.unity`. A arte saiu de Resources para `Assets/Art`, `Fonts` e `Shaders`, ligada pelo `Assets/Data/RicoArt.asset`. `RicoBuilder` gera cena, asset e materiais. Os 7 quadros do probe saíram idênticos byte a byte aos de antes da mudança. Próximo: textos em TextMeshPro e economia v9 em C#.
- Projeto autossuficiente (Claude, 18/12, pedido do dono: "tudo Unity, sem gambiarra"): arte, fonte, shaders, ProjectSettings e `.meta` versionados em `lab/`. O CI não roda mais Python nem ImageMagick. `bake.py` e o antigo `prepare.sh` viraram ferramentas de arte em `lab/Tools/` (`bake-art.sh`), usadas só quando a arte-fonte muda. O Unity roda nas VMs dos assistentes com a imagem Docker do CI (comando em lab/README.md). Próximas fases: cena e prefabs versionados com TextMeshPro, economia v9 em C#.
- Validado em Chromium com toque emulado a 390×844 e 360×740. O + passou de 10 para 25, o giro respondeu e o − voltou a 10 depois do redimensionamento. Falta confirmar em celular físico. O carregador agora abre quando o Unity chama `ricoReady` no primeiro quadro desenhado com toque ativo (≈2,6 s no Chromium local), com limite de 6 s para builds antigos. Branch `claude/modest-ride-28qxim`, WebGL da [execução 50351404083](https://github.com/Ric-lab/King-Rico/actions/runs/50351404083). O CI do laboratório também roda em `claude/**` e `codex/**`.
- Interface oficial (Claude, 18/12): saldo, engrenagem de velocidade, contadores, selo e halo de prêmio, céu com árvores e textos em Baloo 2 feitos no próprio Unity (shader `lab/Plate.shader` + TextMesh), com cores e medidas do CSS da prévia V-19. Proibido usar recortes da página. Park e anúncio ficam para quando esses recursos forem portados. WebGL da execução 50365143076.
- Testes distintos. O editor conferiu 91 valores base. A ponte WebGL conferiu 25 mil rodadas locais contra o motor JS v9. Ainda falta apresentar dado, roleta e avião. Os efeitos financeiros já entram no resultado local. Ao animar, evite aplicar o mesmo crédito ou débito duas vezes. Menu, anúncios, Park e áudio completo seguem pendentes.
- O laboratório não exige Unity instalado para testar a cópia versionada. O link público fica no GitHub Pages, em /Unity/, e se atualiza quando esta branch muda o Build ou o carregador (`unity-pages.yml` pede a republicação ao workflow da `preview`). O site do GPT foi aposentado.

## Histórico anterior · laboratório Godot encerrado


- Preview apenas em `/Godot/`. Abrir com a barra final. A prévia clássica continua em `/Preview`. Carteira local independente. Em `prototypes/godot-slot/README.md` estão os passos e limites do porte parcial. Não promover para produção.
- Conferidos no Chromium móvel giro com suspense, pausa e dois giros seguidos com três impactos cada. Falta avaliação no aparelho do dono.

## ⚠️ Branch da prévia renomeada para `preview` — Claude, 18/12/2026 (pedido do dono)

- A prévia agora sai **só** da branch `preview` (workflow `preview-pages.yml`). O link do dono não muda: https://ric-lab.github.io/King-Rico/Preview
- `codex/penalty-clown-preview` está aposentada: push nela não publica e dispara o alerta "Branch antiga da prévia (aposentada)" no Actions.
- Quem tinha trabalho local na antiga: `git fetch origin preview && git merge origin/preview` e depois `git push origin HEAD:preview`.
- Painel (`scripts/todo.mjs` e site/todo) já lê `preview`. Próximo passo, com aval do dono: arquivar a antiga como tag `archive/codex-penalty-clown-preview`.

## Prévia • pulso de giro

Restaurada a sequência original do giro. O anel segue a face do botão e o brilho segue o zoom do quadro. Removida a onda da V-14 que atravessava os símbolos. Dado e desfoque preservados.

## Prévia • leitura dos rolos e áudio do dado

O diamante passa sem desfoque a cada cinco ou seis símbolos intermediários. A onda usa a base interna da moldura e respeita movimento reduzido. O dado usa gravações CC0 de Wuzzy agrupadas em assets/sfx/dice-wood.wav. Créditos em assets/sfx/CREDITS.md. Nenhuma mudança de sorteio, carteira ou física.

## Prévia • reação às paradas

Restaurados os bitmaps da V-8 dentro da moldura. O King acompanha os impactos e ergue a mão uma vez no prêmio comum. Menos desfoque no diamante que no Tiger. Dado com amostras sintetizadas e reutilizadas por superfície. Sem mudanças de economia.

## Prévia: Tiger após testes e trinca de roletas — Claude, 18/12/2026

- Giros forçados pelo seletor (inclusive o botão do Tiger, que gravava ganho falso de 100× a aposta) não entram mais no histórico que regula o Tiger. Antes, depois de usar o seletor, o Tiger subia para ~17–30% dos giros.
- Trinca de roletas: cada roleta gira na sua casa; só a do centro voa ao contador. Regra em docs/skills/rolos-slot.md.
## Prévia • dado e pulso

O dado rebate na base das bordas durante o movimento. Removida a interpolação depois do repouso. Cada impacto informa velocidade e material ao áudio. O teste rápido usa a rota demo do vilão. Pulso ampliado com duas luzes que contornam os rolos por dentro. Destaques e economia preservados.

## Circus v9 na prévia (economia) — Claude, 18/12/2026

- Feito: `slotVersion:9` na prévia. Trio de símbolos por giro, prêmios 0,3/0,5/0,7/1/1,5 (capa/moeda/diamante/coroa/baú), ataques ≈1 a cada 50 giros e enfeite ≈1 a cada 7. RTP 98,00% em 7M giros + estresse. Detalhes em docs/ECONOMIA.md.
- Testes de grade forçada usam `?slot=8`; cenários do seletor da prévia também sorteiam pela v8 (grade com 5 símbolos não cabe no trio). `pages_preview_browser.py` espera v9.
- Falha pré-existente, não desta mudança: `tests/king-reactions.test.cjs` ("idle is still…") já falhava em 97c61d0.
- Próximo: dono avalia na prévia. Para o oficial, faltam regras Firestore e testes de transação da v9.

## Prévia • pulso e voo

Destaques fixos no diamante e no Tiger. Pulso preso à moldura. Voo com uma chuva de moedas e sem clarão de tela inteira. Ver [estudo de ritmo, imagem e som](ESTUDO-FORTUNE-TIGER.md).

## Circus • câmera e áudio do giro

Somente prévia. O estado data-camera acompanha as fitas ainda em movimento e o prêmio confirmado. A câmera volta na segunda parada, o olhar acompanha as três colunas e a luz da vitória pulsa com o King. Saldo e comandos ficam fora do impacto. Testados reel_motion, king_reactions, circus_layout e redução de movimento. Nenhuma mudança na Factory ou economia.

## Revert da física livre `cannon-es` na Factory (`0863b0a`) — Antigravity/Gemini, 17/12/2026

- Revertido `0863b0a` após rejeição do dono: a física solta gerava minérios sem toque, desincronizava lingotes do contador real e vazava peças fora das máquinas (especialmente Portais, Carrossel e Resfriamento).
- Restaurada a Factory 3D limpa e sincronizada de `be9124e` (36 fases, escavadeira articulada, SFX calibrados e botão Sacudir).

## Prévia V-2 • Giro do Circus

Partida em onda, frenagem e retorno curto nas fitas comuns, coroa com menos desfoque, som mecânico e pulso de prêmio de 580 ms. Mantidas as regras e as rodadas especiais. Conferir com tests/reel_motion_browser.py. Avaliação somente na prévia.

## Prévia V-1

Factory abre direto com setas e seletor de fase, Parque bloqueado na barra e Jogar removido. Versão automática ao lado do título Menu pelo histórico da branch após 1786cd4. A cada envio, informar ao dono o número calculado pelo build e distinguir envio de publicação.

## Factory • acabamento e som

Prévia. Novo kit GLB gerado pelo build, torres arredondadas, trilhos, forno com luz e resfriamento da prata, portais com pulsos e painel separado da encosta. SFX originais sintetizados em buffers reutilizados no barramento do Circus. Conferidos Triturador e Portais localmente a 390×844, sequência de áudio em OfflineAudioContext. Falta avaliar no alto-falante do celular. Sem mudança de progressão ou saldo.

## Factory • materiais e impactos na prévia

Torres marfim, pistas coloridas, percurso da caçamba ajustado. O módulo factory-timing.mjs sincroniza as quedas com os sons de minério e metal. Preservados Sacudir, fases e economia. Conferidos Chromium 390×844 e síntese Web Audio local.

## Estudo local da Factory, sem publicação

Vídeos do Drive, pasta Fortune Tiger. Aos 15 e 31 s do primeiro, observar os degraus sombreados, a ferramenta conectada e o vagão. Aos 4–6 s do segundo, acompanhar a queda e o trampolim. Aplicados receptores de sombra do Three.js e sombras de contato, haste retrátil, carga escalonada, trilhos, mola e portais. Verificado no Chromium em 390×844 e 320×568 e nas três fases. A passagem pela prensa ainda usa ocultação da carga. Antes de publicar, avaliar o encaixe lateral da alimentação e desempenho no celular. Sem mudança na carteira.

## Factory 3D na prévia: botão Sacudir, faíscas de coleta, celebração de fase e fundos por percurso — Antigravity/Gemini, 16/12/2026

- **Integrado sobre a Factory de 36 fases com escavadeira articulada (`588f915`, `prototypes/circus-preview/factory-three.mjs`, `factory.mjs`, `destinations.css`):**
  - **Botão Sacudir (Shake):** botão redondo flutuante (recarga de 3 s) inspirado no *Coins Clicker: Idle Collector* que aplica tremor físico na câmera 3D, carrega até 2 raias da caçamba, adianta o ciclo em 32% e toca alerta sonoro.
  - **SFX próprios da Factory (`prototypes/circus-preview/factory-sfx.mjs`):** sintetizados em Web Audio no bus `fc.out` (respeitando volume/mudo do menu) calibrados pelos vídeos do Drive (*Coins Clicker* e *Coin Station*): batida tátil grave + estalo metálico no toque, assinatura sonora por máquina (Triturador, Salto duplo, Portais, Cascata/Plinko, Carrossel, Resfriamento), cascata pentatônica na coleta no vagão, tremor no Sacudir, acorde de upgrade e fanfarra de fase.
  - **Faíscas na coleta + celebração de fase:** 8 partículas douradas/ciano saltando do vagão quando barras são produzidas e banner dourado + fanfarra curta ao avançar naturalmente de fase.
  - **Fundos listrados por percurso (rotas 1–6):** preserva roxo (rota 1) e azul-petróleo (rota 3) e adiciona azul-marinho (Salto duplo), índigo (Cascata), púrpura (Carrossel) e verde-esmeralda (Resfriamento).
- **Próximo passo:** avaliação do dono em https://ric-lab.github.io/King-Rico/Preview (abrir Park → Factory e testar as 36 fases no seletor + botão Sacudir).
- Desfazer: `git revert` deste commit.

## Factory 3D na prévia

A aba Factory carrega Three.js sob demanda. O build gera `dist/ui/park/forge-kit.glb` com os modelos de `prototypes/circus-preview/factory-assets.mjs`. O arquivo `factory-three.mjs` controla a câmera, os materiais, as sombras e o movimento. A versão 2D continua disponível se a inicialização 3D falhar. Ambas usam as mesmas regras em `forge.mjs`.

## Menos Tony e vilões no Circus v8 + promoção da prévia para oficial (`main`) — Antigravity/Gemini, 16/12/2026

- **Ritmo mais leve e divertido no Circus v8 (`cloud/circus-profile.cjs`, `cloud/circus-control-v6.cjs`, `cloud/engine.cjs`):**
  - `WEIGHTS_V8` recalibrado (`Capa 78→70`, `Moeda 15→17`), baixando o bruto de ~109,1% para ~102,3% e mantendo a taxa de acerto em **64,3%** com mais variedade de moedas.
  - **Tony (Tiger):** curva suavizada em dois níveis (`1,2%–8,2%` no jogo normal, sem rajadas de 50% após prêmios; sobe só em excessos extremos `>60×` para segurar `armor-farm`). Frequência real caiu de **4,73% → 1,85%** (~2,6× menos).
  - **Tucker e Ray:** reduzidos de `2,5%` para **`0,9%`** cada (**0,90%** e **0,91%** reais). Total de ataques de vilões caiu de **9,70% → 3,66%** (quase 3× menos interrupções).
  - **Vilões avulsos (suspense nos rolos):** reduzidos de `35%` para **`18%`** na v8 (`16,8%` efetivos contra `30,3%` antes).
  - **Compatibilidade:** `v1–v7`, tabela de pagamentos (`PAYS_V7`) e `firestore.rules` 100% intactos; auditoria `v8` (11M giros) cravada em **97,994%** (`tenth-high` 97,746%, `armor-farm` 98,159%, `alternating` 97,939%, `armor:true` 98,011%).
- **Sincronização de testes pré-existentes para liberação na `main`:** espelhado o script de `KingRico.dc.html` em `King Rico.dc.html` (`tests/king-reactions.test.cjs`) e atualizada a expectativa da pose inicial do embarque de `crouch2` para `land` (`tests/bigwin-flight.test.mjs`).
- **Promoção:** publicar e confirmar `Prévia no GitHub Pages` verde primeiro, depois fast-forward do mesmo commit em `main` e confirmar `Publicar King Rico no Firebase`.
- Desfazer: `git revert` deste commit.

## Acesso ao Park na prévia

King Rico abre na slot. O balão Park fica à esquerda, espelhado ao +1.000. Escudo e roleta ficam abaixo de − e +. As abas no topo dão acesso à Factory, ao Parque e ao Bubble Rico livre. Com a Factory aberta, a esteira recebe minério a cada ciclo. Toques extras adicionam minério e aceleram a esteira quando o lote está cheio. A prensa produz ferro. Produção e velocidade usam moedas de teste. A fase muda com 30 e 90 barras produzidas no total. Construir a roda-gigante consome 30 barras do estoque e preserva a fase. O seletor antigo ainda permite testar a compra direta por moedas. A Factory salva o progresso localmente e pausa ao sair. A roda-gigante continua acumulando moedas fora da tela. Valores provisórios em `prototypes/circus-preview/forge.mjs`. A seta retorna à mesma partida. Arquivos em `prototypes/circus-preview/destinations.*` e `ui/park/bubble.js`. Teste em `tests/park_ride_browser.py`.

## Nuvens alternadas na prévia

As duas camadas compartilham o avanço e ficam separadas por meio intervalo. A altura, o tamanho e a transparência continuam variando. Verificação em Chromium e 7.201 posições do ciclo com um centro de nuvem em cada metade do palco.

## Tony atrás da folhagem na prévia

O Tony para no centro do arbusto esquerdo, com os pés abaixo do gramado. Uma extensão baixa da folhagem cobre a entrada e a saída. Conferido em cinco fases pelo seletor em 390 × 844.

## Pouso do Tucker na prévia · 15/12/2026

Tucker com largura 45 na escala da cena. Pousa no topo da árvore esquerda, mantém as asas abertas até apoiar os pés e decola abaixo do saldo. Conferido no Chromium em 390 × 844 pelo seletor de aparições.

## Aplicação da revisão geral · 15/12/2026

Somente prévia. A suíte Firestore passou 105/105 incluindo v7 com quatro créditos de 10, v8 com o quinto de 25, base 13 e coleta concorrente após reabrir. O primeiro ensaio do novo teste disparou antes dos 700 ms permitidos. O teste agora respeita o intervalo. Nenhuma mudança nas regras ou pagamentos.

Abertura local do Circus em Chromium 320 × 568 após presente diário caiu de 20.917.946 para 17.783.718 bytes descomprimidos sem carregar Babel em páginas JS. Pacote local de 190 para 173 MiB, mantendo as artes-fonte no Git. Sem medição de velocidade em aparelho físico. Testes de layout e parque locais passaram. Ver PARQUE.md para os limites da roda-gigante e parâmetros de teste. Penalty continua direto para compatibilidade.

## Revisão geral de 15/12/2026

[Dez recomendações priorizadas](REVISAO-GERAL.md) com medições locais e critérios de verificação. Painel t-revisao-geral-1512. Apenas documentação. Nenhuma promoção ou alteração no jogo.

## Tucker: recorte do bico e ação no pouso —15/12/2026
Correção pontual em `ui/park/circus-aaa-fx.js`, só prévia. O objeto junto ao
bico era uma ponta da asa que sobrava na camada do corpo quando a asa girava.
Máscara refeita contornando o bico e incluindo todas as penas, sem alterar o
asset original usado no ataque. Amostra ampliada conferida sem o fragmento.
Tucker agora pousa, se acomoda, dá um pequeno salto lateral, ajusta uma asa e
parte para cima; duração4,8s. Tony/Ray,3botões imediatos, retirada ao girar,
reduced-motion e carteira preservados. Build da prévia e teste Chromium do
botão real:5fases, término limpo, sem erro de página. Evidências locais em
`work/tucker-mask-new.png` e `work/tucker-cameo-*.png`. Publicação pelo workflow
normal da branch de prévia; main intocada. Avaliação estética ainda do dono.

## Refazer corpo e cenas após rejeição dos dois —15/12/2026
Dono respondeu Ambos: corpo do Tony e aparições ruins. Execução49433807391
(commit50d744c) cancelada antes de publicar; não apresentar aquela amostra como
aprovada. V1 preservada como rejeitada. Nova proposta: corpo-v2 baseado no
rosto original e proporções do Ray, colete vermelho, sem a barriga redonda.
Mestre/source e README em art-source/tony/forest-body-v2; rosto dos rolos intacto.

- Eliminada subida vertical do corpo inteiro. Tony e Ray fazem uma entrada
curta pelo canto com pernas articuladas em máscaras separadas e contato no
mesmo nível do chão, param perto da vegetação e recuam. Tony64n,Ray58n; a
frequência continua rara. As plantas de primeiro plano são assets próprios
com alfa e permanecem no cenário, evitando cortes poligonais sobre os corpos.
- Tucker54n entra com asas articuladas, pousa no ramo, recolhe as asas e parte.
Não comprimir a imagem inteira. Sua base usa a copa existente para ocultar os
dedos no contato. Corpos originais Ray/Tucker preservados; derivadas256px só
para cameo reduzem memória de decodificação, mantendo proporção/polígonos.
- Três botões APARIÇÕES NO CENÁRIO preservados, acionamento imediato sem mudar
preset, saldo ou sorteio. Duração local4,4s(Tony/Ray)/3,8s(Tucker); saída rápida
ao girar. Uma animação por vez; menu/ataque/prêmio respeitados. Só prévia.
- Capturas e fluxo local conferidos em390/320. Fontes/corpo/folhagem continuam
candidatos para avaliação do dono, nunca alegar aprovação estética por teste.

## Três aparições no primeiro plano + testes imediatos —15/12/2026
Dono viu Tony longe atrás das tendas; pediu3personagens,3botões e corpo completo
para Tony. Novo `assets/tony/body-v1.webp`512px/~59KB com alfa; mestre e origem
em `art-source/tony/forest-body-v1/`. Gerado com referência do rosto atual, sem
alterar cabeça dos rolos/ataque. Ray/Tucker reaproveitam os corpos existentes.

- Canvas de aparições separado, z0, antes do grupo do King; paisagem continua
z−1. Não desenhar personagens novamente no canvas do céu(z−2), que os escondia
atrás das tendas. Canvas2× com largura453/altura260nativas, mesmo RAF existente.
- Tony46n de largura à esquerda e Ray43n à direita aparecem na vegetação da
frente; base recortada antes da máquina. Folhas locais são repintadas da MESMA
paisagem/projeção, sem trocar cenário. Tucker42n pousa no ramo esquerdo; asas
recortadas e rotacionadas em partes usando os polígonos já usados no ataque,
sem comprimir o corpo todo. Um ator por vez,3,3s; intervalos18–30/60–100s.
- Seletor da prévia: seção APARIÇÕES NO CENÁRIO com Tony/Ray/Tucker, nomes
acessíveis `Testar [nome] no cenário`. Fecha menu e dispara imediatamente;
não troca preset de sorteio nem usa carteira/API. Espera jogada ativa; respeita
redução de movimento e informa isso no controle. Ataques reais preservados.
- Conferência: seis capturas reais(3×390/320), acionamento pelo menu real, troca
imediata, preset/saldo intactos e recolhimento no giro PASS, sem erros de página.
Build da prévia PASS. Mudança só na prévia, sem matemática/regra/som alterados.

## Easter egg discreto: primeiro Tony espiando —14/12/2026
Dono rejeitou as travessias e aprovou aparições pequenas/discretas, começando
pelo Tony. Substituídas as3travessias por1peek ancorado na vegetação esquerda:
26 unidades nativas de largura (~22px em390), x36, baseY150, subida24,
revelação0,55s/pausa1,35s/recolhimento0,7s. Leve inclinação única da cabeça;
sem corpo deslizando, deformação de asas, som ou moedas.
Primeira aparição depois de18–30s ociosos, seguintes60–100s. Espera durante
jogada, prêmio, ataques, roleta, menu/tabela e bônus diário; se o giro começar,
recolhe em até180ms. Usa o canvas/RAF existente e a oclusão real do foreground;
sem timer/loop extra, sem imagens novas. Ray/Tucker retirados deste teste.
Arte dos3vilões e ataques reais preservados. Só prévia, nenhuma regra alterada.
Capturas390/320 e recolhimento ao iniciar giro conferidos localmente.

## Easter egg dos vilões na floresta do fundo (Ray e Tony nos arbustos + Tucker voando nas árvores) (`/Preview`) — Antigravity/Gemini, 14/12/2026

- **Cameos periódicos na floresta (`ui/park/circus-aaa-fx.js`):** a cada 11–18 s (primeiro em 6,5 s), um dos três vilões cruza discretamente a floresta atrás da camada frontal de arbustos e árvores (`.park-aaa-park-fg`), ficando naturalmente meio escondido na folhagem:
  - **Ray Raccoon (`assets/ray/body-v1.webp`):** caminha na ponta dos pés com o saco nas costas, dando uma paradinha suspeita entre os arbustos.
  - **Tony Tiger (`assets/tony/head.webp`):** espia sorrateiramente subindo e descendo atrás dos arbustos.
  - **Tucker Toucan (`assets/tucker/body.webp`):** sobrevoa as copas das árvores em voo ondulado batendo as asas.
- Desativa automaticamente enquanto algum ataque real de vilão está em andamento (`_tonyPlaying/_tuckerPlaying/_rayPlaying`) e respeita `prefers-reduced-motion` / pausa.
- Desfazer: `git revert` deste commit.

## Música de fundo animada (128 BPM) + som dos dados bem audível no celular (`/Preview`) — Antigravity/Gemini, 14/12/2026

- **Música animada (`ui/park/circus-music.js`):** substituída a valsa lenta (108 BPM em 3/4 com volta sem melodia) por tema alegre e saltitante em 4/4 a **128 BPM** com swing leve (7%), 16 compassos (seção A + B em Dó maior, sempre com melodia): marimba brilhante de madeira, sininho na oitava de cima no refrão/seção B, acordes estilo ukulele no contratempo, baixo pizzicato saltitante e groove leve (bumbo fofo, rimshot em 2/4 e chocalho). Níveis calibrados para `[0, 0.24, 0.44]` mantendo volume próprio no menu (`OFF/50%/100%`), ducking durante o dado e pausa automática.
- **Som dos dados nítido e audível (`ui/park/circus-sfx.js`):** `sfxDiceThrow` (`K=2.8`: sopro encorpado + chacoalhada seca antes de soltar), `sfxDiceHit(n)` (`K=2.8`: corpo médio-grave 260→95 Hz que aparece bem no alto-falante do celular + estalo crocante de dado de acrílico em 1,48/2,38/3,65 kHz com decaimento natural `0.78^n`, piso `0.32`) e `sfxDiceSettle` (`K=2.6`: duplo toque seco ao parar na face final).
- Desfazer: `git revert` deste commit.

## Remoção do prejuízo do Tony no antigo mostrador WIN + 3 correções de auditoria de código (`/Preview`) — Antigravity/Gemini, 13/12/2026

- **Sem prejuízo do Tony no antigo espaço do WIN (`ui/park/spin-v7.css`):** ocultado também `.park-prize-value.is-tony-loss > span` e o brilho vermelho residual (mantendo o texto no DOM para `tony_browser.py` e o modal final do Tony intacto).
- **Correções de auditoria de código:**
  1. `Fortune Circus.dc.html`: `pressUp` agora limpa `_autoStoppedOnDown` via `setTimeout(0)` — antes, se o jogador tocasse para parar o Auto e deslizasse o dedo para fora (`pointercancel`), a flag ficava presa em `true` e engolia o próximo giro manual.
  2. `Fortune Circus.dc.html`: `endFree()` e o fim da feature agora guardam o agendamento em `_autoTimer` e revalidam `this.state.auto`, impedindo um giro automático extra se o Auto for desligado no fim de giros grátis/feature.
  3. `ui/park/circus-aaa-fx.js`: removida variável morta `rayAngle`, pausado `renderSky` quando `document.hidden || fc._paused` (economia de bateria) e limpos o balão/partículas de prêmio ao iniciar ataque de vilões (`_tonyPlaying/_tuckerPlaying/_rayPlaying`).
- Desfazer: `git revert` deste commit.

## Som do dado dos vilões + música de fundo do Circus com volume próprio no menu (`/Preview`) — Claude, 14/12/2026

- **Som do dado (`ui/park/circus-sfx.js`, `ui/park/villain-dice.js`):** novos `fc.sfxDiceThrow` (sopro no arremesso, no lugar do clique de botão), `fc.sfxDiceHit(n)` (pancada no feltro + estalo do dado a cada quique, cada vez mais fraco e com afinação variando) e `fc.sfxDiceSettle` (assentamento antes do aviso de resultado). Tudo pelo bus `fc.out` e respeitando Efeitos sonoros OFF/50%/100%.
- **Música de fundo (`ui/park/circus-music.js`, novo):** valsa de carrossel em Fá maior (108 bpm, 16 compassos) gerada por Web Audio, sem arquivo de áudio; alterna caixinha de música, calíope, volta só com acompanhamento e caixinha uma oitava acima. Usa o mesmo `fc._ac`, então pausa com menu/tabela/aba escondida; abaixa durante o dado (`fc.musicDuck`).
- **Menu (`ui/menu.js`):** linha opcional **Música OFF/50%/100%** (`musLvl`/`onMus`), só aparece no Circus; padrão 50%. Preferência salva só no aparelho (`fortuneCircus.music.v1`), de propósito fora de `cloud.settings` para não esbarrar nas regras do Firestore.
- **Validação:** `npm run build:preview` ok; giro com dado do Tony no navegador: arremesso, 5 quiques, assentamento e ducking disparados, sem erro de página. `npm test`: 314 ok, 2 falhas já existentes em poses do King Rico (`crouch2` → `land`, `bigwin-flight.test.mjs` e `king-reactions.test.cjs`), sem relação com este commit.
- Desfazer: `git revert` deste commit.

## Remoção da luz dourada atrás do King Rico + limpeza do vão branco entre cetro e orelha (`/Preview`) — Antigravity/Gemini, 13/12/2026

- **Sem luz dourada sobrando atrás do King Rico (`ui/park/spin-v7.css`, `ui/park/circus-aaa-fx.js`):** removidos o halo radial amarelo `.park-mascot::before` e os raios giratórios no canvas do céu, mantendo apenas sombra natural suave atrás do personagem.
- **Vão entre cetro e orelha transparente (`assets/king-rico/violet-v3/*.webp`):** removidos os bolsões brancos fechados entre o cetro, a orelha e a capa nos 11 frames ativos com suavização de borda.
- Desfazer: `git revert` deste commit.

## Nuvens no céu atrás das árvores e tendas (3 camadas de profundidade real) (`/Preview`) — Antigravity/Gemini, 13/12/2026

- **Recorte do horizonte em primeiro plano (`assets/circus/park-horizon-fg-v1.webp`, `ui/park/circus-aaa-fx.js`, `ui/park/spin-v7.css`):** separadas as colinas verdes, árvores 3D e tendas de circo em camada transparente própria (`.park-aaa-park-fg`, `z-index: -1`) sobre o canvas das nuvens giratórias e visitantes 3D (`.park-aaa-ambient-canvas`, `z-index: -2`) e o fundo do céu (`.park-aaa-sky-backdrop`, `z-index: -3`). Agora as nuvens e aviões/foguetes/discos passam **por trás** das árvores e tendas, dentro do céu.
- Desfazer: `git revert` deste commit.

## Transições fluidas no King Rico: corpo 100% travado nas expressões faciais + squash-and-stretch (`KingRico.dc.html`, `violet-v3/`) (`/Preview`) — Antigravity/Gemini, 13/12/2026

- **Zero mudança de corpo/orelha/capa nas expressões (`assets/king-rico/violet-v3/{blink,wink,look,sad}.webp`):** recompostas apenas a região facial (máscara oval suavizada) diretamente sobre `master.webp`, zerando o deslocamento fora do rosto (`0 px`), e alinhado `surprised.webp` ao broche azul da capa (`-1, +4 px`).
- **Movimento orgânico sem corte seco (`KingRico.dc.html`):** adicionada interpolação suave de `scale(sx, sy)` (squash-and-stretch), inclinação leve ao acompanhar os rolos (`root`), salto elástico em `happy`/`surprise`/`cheer` e crossfade de `180ms ease-in-out` entre poses de braço/corpo (mantendo `35ms` para piscadas).
- Desfazer: `git revert` deste commit.

## Registro subpixel dos 11 frames do King Rico (zero salto entre poses) (`/Preview`) — Antigravity/Gemini, 13/12/2026

- **Causa do "pulo":** no passo anterior, cada pose tinha sido ajustada ao `getbbox()` individual dos arquivos antigos (que variava de `x=0` a `x=33` por pixels quase transparentes na borda), deslocando o corpo 11–23 px para o lado ao piscar/olhar/sorrir.
- **Correção (`assets/king-rico/violet-v3/*.webp`):** re-exportados todos os 11 frames ativos com **escala única fixa** (`0.7928`) e âncora travada no centro da esfera superior da coroa (`orb_top=16`, `orb_cx=255.6±0.2px` em `512×512`), eliminando qualquer salto horizontal ou de escala nas transições (`master`, `blink`, `wink`, `look`, `happy`, `sad`, `surprised`, `land`, `cheerRise`, `cheer`, `cheerFall`).
- Desfazer: `git revert` deste commit.

## King Rico texturizado e vibrante no padrão Pixar dos vilões (11 poses ativas em `violet-v3/`) (`/Preview`) — Antigravity/Gemini, 13/12/2026

- **Textura tátil + cor vibrante (`assets/king-rico/violet-v3/*.webp`):** aplicados pelúcia/pele aveludada de elefante, capa em veludo vermelho vivo com borda dourada e coroa/cetro em ouro escovado mantendo 100% do desenho, proporções e cores saturadas (`Color 1.26`, `Contrast 1.05`) alinhadas a Tony Tiger e Tucker Toucan em todos os 11 frames ativos (`master`, `blink`, `wink`, `look`, `happy`, `sad`, `surprised`, `land`, `cheerRise`, `cheer`, `cheerFall`), com recorte de fundo sem halo branco e alinhamento exato de `bbox` `512×512`.
- **Validação local:** `npm run build:preview`, `check-preview-build.mjs`, `tests/king_reactions_browser.py` PASS e inspeção visual em repouso, vitória e vilão.
- Desfazer: `git revert` deste commit.

## Céu/parque travado ao palco (tela cheia, barra de navegador e desktop) + conceito texturizado do King Rico (`/Preview`) — Antigravity/Gemini, 13/12/2026

- **Fundo superior consistente fora da tela cheia (`ui/park/circus-aaa-fx.js`, `ui/park/spin-v7.css`):** movido o horizonte de parque/tendas de `.park-circus-ambient::after` (que usava `%` da altura da janela e desalinhava com barra de endereço) para `.park-aaa-sky-backdrop` dentro de `.park-circus-stage` (`top: -160px; height: 366px`, travado exatamente atrás da barra dourada `y=204`), com suavização lateral em desktop (`>=601px`). Conferido visualmente em `390×844` (tela cheia), `390×660` (celular com barra do navegador) e `1100×720` (desktop).
- **Conceito texturizado do King Rico:** gerado conceito de textura Pixar (pele de elefante aveludada, capa de veludo com bordado dourado e ouro escovado na coroa/cetro, mantendo 100% do desenho `violet-v3`) aguardando aprovação do dono antes de aplicar nos frames de `violet-v3/`.
- Desfazer: `git revert` deste commit.

## Polimento AAA final no topo e moldura (parque mais visível, halo + raios de sol giratórios no King Rico, frisos 3D nos rolos e corredor livre para visitantes do céu) (`/Preview`) — Antigravity/Gemini, 13/12/2026

- **Horizonte do parque elevado (`ui/park/spin-v7.css`):** `.park-circus-ambient::after` ajustado (`height: 24.8%`, `background-position: 50% 88%`) para as tendas de circo, árvores 3D e colinas verdes aparecerem com mais destaque nas laterais do King Rico.
- **Halo solar + raios volumétricos giratórios + partículas de luz (`ui/park/spin-v7.css`, `ui/park/circus-aaa-fx.js`):** adicionados halo dourado pulsante suave atrás do King Rico (`.park-mascot::before`, sincronizado com `krKingBreathe`), 10 raios solares lentos girando no céu e 8 pontos suaves de luz flutuando ao sol; visitantes 3D (avião/disco/foguete) deslocados para `y = 76..118` para passarem limpos abaixo do saldo `5.000`.
- **Acabamento 3D na moldura e tambores (`ui/park/spin-v7.css`):** barras superior (`9px`) e inferior (`8px`) em ouro 3D escovado com sombra projetada real sobre o gramado, divisórias douradas 3D de `5px` entre os rolos e sombreamento cilíndrico quente nas bordas dos tambores.
- Desfazer: `git revert` deste commit.

## Cenário AAA diurno de parque de circo + nuvens retina sem dupla camada + barra dourada 3D + respiração do King Rico (`/Preview`) — Antigravity/Gemini, 13/12/2026

- **Céu diurno AAA com horizonte de parque ([sky-horizon-aaa-v1.webp](file:///home/antigravity/Ric-lab/King-Rico/assets/circus/sky-horizon-aaa-v1.webp), [spin-v7.css](file:///home/antigravity/Ric-lab/King-Rico/ui/park/spin-v7.css)):** trocado o pôr-do-sol com nuvens fixas por um céu aberto de meio-dia ensolarado (mesma luz do gramado verde abaixo), com árvores 3D e tendas reais de circo ao longe no horizonte nas laterais — eliminando o conflito de nuvens estáticas por baixo das giratórias.
- **Nuvens giratórias em resolução retina ([circus-aaa-fx.js](file:///home/antigravity/Ric-lab/King-Rico/ui/park/circus-aaa-fx.js), [spin-v7.css](file:///home/antigravity/Ric-lab/King-Rico/ui/park/spin-v7.css)):** sprites pré-escalados em 2× (`480×248`), sem filtro sépia, passando mais altas no céu azul aberto acima das árvores/tendas.
- **Barra dourada 3D escovada + King Rico vivo ([spin-v7.css](file:///home/antigravity/Ric-lab/King-Rico/ui/park/spin-v7.css)):** barra superior do quadro elevada de 4px chapados para 8px cilíndricos com brilho e sombra de contato, e respiração suave contínua (`krKingBreathe`, 3,4s, respeitando `prefers-reduced-motion`) no King Rico (`violet-v3` preservado) para tirar o aspecto estático de adesivo.
- Desfazer: `git revert` deste commit.

## Harmonização estética do céu Pixar + iluminação e enquadramento do King Rico (`/Preview`) — Antigravity/Gemini, 13/12/2026

- **Novo céu Pixar quente (`assets/circus/sky-horizon-aaa-v1.webp`, `ui/park/spin-v7.css`):** substituído o fundo azul-ciano chapado (`sky-clean.webp`) por um céu Pixar em hora dourada (azul-real no topo descendo para lavanda suave e brilho solar dourado no horizonte com raios quentes atrás do King Rico), integrando-se à paleta dourada/roxa/verde-esmeralda da máquina, dos símbolos e do gramado.
- **Nuvens giratórias aquecidas (`ui/park/spin-v7.css`, `ui/park/circus-aaa-fx.js`):** aplicadas leve gradação quente (`sepia(.16) saturate(1.16) brightness(1.02)`) no canvas das nuvens giratórias e opacidade levemente mais suave (`0.78–0.86`) na roda frontal para fundir com os raios de sol.
- **Integração e enquadramento do King Rico (`ui/park/spin-v7.css`):** mantida a arte oficial `violet-v3` intacta; ajustado o enquadramento (`top: 12px`, `scale(1.38)`, `translateY(-14px)`) para dar respiro na coroa sem cortar o trevo no meio, e adicionados brilho dourado de contraluz + sombra projetada suave (`drop-shadow` + `saturate(1.06) contrast(1.04)`) para tirar o aspecto "colado" e casar com o acabamento 3D do resto da tela.
- Desfazer: `git revert` deste commit.

## Lote de 6 correções do dono no Circus (nuvem sem corte, máquina/botões mais altos, pulso mais visível, parar Auto fácil, seletor limpo, King Rico sem cara brava) (`/Preview`) — Antigravity/Gemini, 12/12/2026

- **Sem barra azul cortando a nuvem (`ui/park/circus-aaa-fx.js`, `ui/park/spin-v7.css`):** `SKY_H` e `.park-aaa-ambient-canvas` subiram de `216px` para `260px` (`z-index: -1`), fazendo as nuvens encaixarem por trás da borda superior da máquina sem recorte horizontal.
- **Balão WIN fixo no lugar + slot e botões mais altos (`ui/park/spin-v7.css`, `ui/park/circus-aaa-fx.js`):** o balão `.park-aaa-win-pop` não viaja mais para o antigo espaço do WIN (conta e segura ~1,55–1,8 s sobre os rolos e some suavemente); máquina (`.park-cabinet-body`), botões (`--park-game-lift: -21px`) e mascote (`top: 6px`) subiram 28px (e 12px no mascote).
- **Pulso mais visível (`Fortune Circus.dc.html`, `ui/park/spin-v7.css`, `ui/park/circus-aaa-fx.js`):** onda `wave` mais densa e longa (`D + 220ms`), halo do quadro mais espesso (`20/12/5.5`), cometas `58×58`, `.park-spin-rim-pulse` com `stroke-width: 8` e duplo anel dourado centralizado no toque.
- **Parar o Automático no primeiro toque (`Fortune Circus.dc.html`):** `spinEvents` permanece `'auto'` enquanto `s.auto` está ligado (antes ficava `'none'` durante giro/celebração, bloqueando o toque), `pressSpin` chama `stopAuto()` imediatamente no `pointerdown` cancelando `_autoTimer`, e a pausa entre giros automáticos subiu de `300ms` para `600ms`.
- **Seletor da prévia organizado (`prototypes/circus-preview/browser-wallet.mjs`):** removidos os 3 botões duplicados de vilões (`Dado do Tony/Tucker/Ray`), mantendo 1× cada vilão e agrupando `Escudo` ao lado de `Escudos cheios` e `Trinca de roletas` ao lado de `Completar 5 roletas`.
- **King Rico sem frame bravo ao comemorar (`KingRico.dc.html`, `ui/park/king-boarding.js`):** substituído o frame `crouch2` (sobrancelhas franzidas) por `land` (sorrindo) nos modos `cheer`/`dance` e embarque.
- Desfazer: `git revert` deste commit.

## Nuvens em círculo gigante giratório + balão de prêmio fixo que ocupa o espaço do WIN (sem mostrador WIN fixo) (`/Preview`) — Antigravity/Gemini, 12/12/2026

- **Nuvens em círculo gigante invisível (`ui/park/circus-aaa-fx.js`, `ui/park/spin-v7.css`):** desativados os pseudo-elementos estáticos `.park-circus-stage::before/::after`; o céu agora gira dois círculos gigantes invisíveis (`backWheel` R=1055 atrás dos visitantes 3D e `frontWheel` R=955 com 12 nuvens grandes de `central.webp` + `left-center.webp` na frente), onde apenas o arco superior atravessa continuamente a tela em loop suave (desenha 1 frame estático em `prefers-reduced-motion`).
- **Balão de prêmio fixo sem pulsar + encaixe no espaço do WIN (`ui/park/circus-aaa-fx.js`, `ui/park/spin-v7.css`):** `.park-aaa-win-pop` agora nasce uma única vez por vitória (chaveado por `winAmount + winCells`, sem reiniciar nem pulsar a cada tick do `countUp`), atualiza o número subindo no lugar (`tabular-nums`), segura mais tempo na tela (~1,15–1,35 s após finalizar a contagem) e depois desliza suavemente até o espaço do mostrador WIN (`226.5, 206`, classe `.is-docked`), permanece ali ~1,45 s e desaparece.
- **Mostrador WIN fixo removido visualmente (`ui/park/spin-v7.css`):** `.park-part-prize` e `.park-prize-value:not(.is-tony-loss)>span` ocultos via `opacity: 0` (mantendo geometria para `circus_layout_browser.py` e perda vermelha do Tony `.is-tony-loss`).
- Desfazer: `git revert` deste commit.

## Correções do dono: pulso centralizado, SPIN maior e iluminado, −/+ centralizados e nuvens em movimento (`/Preview`) — Antigravity/Gemini, 12/12/2026

- **Pulso torto:** `spinFx` em `Fortune Circus.dc.html` media a tampa inclinada (`.park-spin-face`); agora ancora no `[data-spin-btn]` (centro X real, Y = topo + 52) e os cometas 46×46 usam meio-tamanho correto (−23, antes −17). Removidos os anéis extras de `circus-aaa-fx.js` que nasciam fora de centro (y fixo 762); as faíscas medem o botão ao vivo.
- **Número do SPIN:** `betSize` 46/38 → 56/44 px; preenchimento creme com contorno roxo e brilho dourado interno (`text-shadow` curto, para não pesar no toque — raios grandes atrasavam o afundar no teste `spin_press_browser.py`).
- **−/+:** sem `rotateZ`, centralizados no topo da tecla (`left` 26,5/33,5 px, `top` 23,5 px).
- **Nuvens:** as nuvens da frente (`::before/::after`) agora deslizam ±22–26 px em 9–11 s; além disso, 3 nuvens pintadas (recorte de `cloud-win/central.webp`, pré-escalado uma vez em canvas 210×107) atravessam o céu no canvas de fundo. Desligado em `prefers-reduced-motion`.
- Desfazer: `git revert` deste commit.

## Lote completo de 8 ajustes do dono no Circus (botões no topo 3D, céu 3D Pixar, vilão vermelho+X, moedas 3D, pulso forte, Big Win tela cheia, sem 2,5 e tabela original) (`/Preview`) — Antigravity/Gemini, 12/12/2026
Base `98acdb7` consumida. Todos os 8 itens pedidos pelo dono implementados e validados:
1. **Valor do `SPIN` e `−`/`+` deitados no topo dos botões (`ui/park/spin-v7.css`):** perspectiva 3D (`rotateX(36deg)` / `rotateX(34deg)`) com `inset: 4px 24px 12px` no `.park-spin-label` (mantendo `labelInside: true` e relevo gravado/debossed) e `−`/`+` inclinados e gravados no topo das teclas azuis.
2. **Céu animado no padrão 3D do jogo (`ui/park/spin-v7.css`, `ui/park/circus-aaa-fx.js`, `assets/circus/sky-{rocket,ufo}-v1.webp`):** nuvens grandes pintadas da frente (`.park-circus-stage::before/::after`) animadas suavemente; removidos desenhos infantis em canvas; visitantes do céu usam o asset real do avião do Big Win (`/assets/circus/bonus-plane.webp`) + novos assets 3D Pixar (`sky-rocket-v1.webp`, `sky-ufo-v1.webp`).
3. **Antecipação da última fita diferenciada para vilão (`ui/park/circus-aaa-fx.js`, `ui/park/spin-v7.css`):** quando duas colunas armam vilão (IDs `12–14`), o feixe fica vermelho perigo (`.is-villain-antic`) e sobem `✕` vermelhos; para prêmios normais, mantém dourado com estrelas Gemini `✦`.
4. **Moedas 3D reais + etiqueta legível + premiação original preservada (`ui/park/circus-aaa-fx.js`, `ui/park/spin-v7.css`):** removida sobreposição `.park-win-fx` para manter intacta a premiação original; jorro na linha usa moedas 3D reais (`sym-coin.webp`) girando + etiqueta pílula roxo-ouro atrás do valor (`+X,XX`).
5. **Pulso mais forte e marcante (`Fortune Circus.dc.html`, `ui/park/spin-v7.css`, `ui/park/circus-aaa-fx.js`):** wave/glow/cometas de `spinFx`, `.park-spin-rim-pulse` (`stroke-width: 5.5`) e dupla onda dourada no toque do `SPIN` reforçados (preservando `PAD=34` e geometria exata).
6. **Big Win / Super Win em tela cheia (`ui/park/bigwin-flight.css`):** `.park-bigwin-sky` alterado de `inset: 120px 0 0` para `inset: 0`, eliminando a faixa da tela anterior no topo.
7. **Sem aposta `2,5` no Circus (`Fortune Circus.dc.html`):** `incBet`/`decBet` saltam direto `1 ↔ 5` (índice `0 ↔ 2`) e sessões legadas em `1` normalizam para `2`, mantendo `cloud/engine.cjs` e `firestore.rules` 100% compatíveis.
8. **Tabela de pagamentos restaurada (`ui/park/spin-v7.css`):** removidas todas as sobreposições de `[data-overlay="pays"]`, voltando exatamente ao desenho original do dono.
- **Validação local:** `npm run build:preview`, `check-preview-build.mjs`, inspeção visual real (`390×844` repouso, vitória, tabela restaurada, antecipação vermelha com `✕` + avião 3D e Super Win tela cheia), verificação `BET_STEPS: ['10','5','1','5','10']`, e 4/4 suítes Playwright PASS (`circus_layout_browser.py`, `spin_press_browser.py`, `bigwin_flight_browser.py`, `preview_motion_browser.py`).
- **Skills lidas:** `docs/skills/README.md`, `00-sempre.md`, `visual.md`, `assets.md`, `rolos-slot.md`, `publicar.md`.
- **Próximo passo:** dono testar em `https://ric-lab.github.io/King-Rico/Preview`.

## Ajustes de direção do dono no Circus (sem barroco, SPIN gravado, estrelas Gemini e céu vivo) (`/Preview`) — Antigravity/Gemini, 12/12/2026
Base `51be3aa` consumida. Ajustes diretos ao feedback do dono (100% reversíveis):
- **Sem barroco na placa `WIN` nem nos rolos (`ui/park/spin-v7.css`):** restaurada a placa `WIN` limpa (`prize-v2.webp`) com profundidade de estúdio; removidos os assets barrocos rejeitados (`prize-aaa-v1.webp`, `rail-gold-aaa-v1.webp`) e aplicados filetes dourados lisos e limpos (4px / 4.5px) no topo e base dos rolos.
- **Valor da aposta esculpido/gravado no botão `SPIN` (`ui/park/spin-v7.css`):** `.park-spin-label` e `.park-spin-label-lit` agora usam relevo cavado (debossed) na tampa roxa 3D (sulco ametista escuro com sombra interna superior e quina inferior iluminada em lilás especular), integrado ao botão em vez de branco colado por cima.
- **Estrelas de 4 pontas (estilo Gemini `✦`) na 3ª fita e vitórias (`ui/park/circus-aaa-fx.js`):** partículas da antecipação na última fita e explosões de vitória agora desenham a estrela côncava de 4 pontas em ouro vibrante com brilho central.
- **Fundo de céu animado sem partículas soltas no alto (`ui/park/circus-aaa-fx.js`):** removidos os raios/pontinhos do céu; canvas leve em meia resolução (`226×108`, atrás do King Rico e dos rolos) anima nuvens fofas em paralaxe e visitantes ocasionais cruzando o céu (aviãozinho com rastro, disco voador e foguetinho retrô).
- **Documentação atualizada:** decisão estética registrada em `docs/skills/visual.md`.
- **Validação local:** `npm run build:preview`, `check-preview-build.mjs`, inspeção visual real em `390×844` (repouso, vitória, céu animado e 3ª fita com estrelas Gemini) e 3/3 suítes Playwright PASS (`circus_layout_browser.py`, `spin_press_browser.py`, `reel_fit_browser.py`).
- **Skills lidas:** `docs/skills/README.md`, `00-sempre.md`, `visual.md`, `assets.md`, `rolos-slot.md`, `publicar.md`.
- **Próximo passo:** dono conferir na prévia `https://ric-lab.github.io/King-Rico/Preview`.

## Salto visual AAA 3D no King Rico Circus (assets 3D, palco vivo, VFX de vitória e cache-busting CSS) (`/Preview`) — Antigravity/Gemini, 12/12/2026
Base `11e8363` consumida (tag local de rollback `backup/pre-circus-aaa-v3-20261212`; todos os assets novos são aditivos com sufixo `-aaa-v1`, sem sobrescrever nada existente):
- **Arte 3D esculpida na tela principal (`assets/machine/*-aaa-v1.*`, `ui/park/spin-v7.css`):**
  - Placa `WIN` barroca 3D em ouro 24k e pérola (`prize-aaa-v1.webp`) via pseudo-elemento mantendo a caixa exata `240×48` de `.park-part-prize`.
  - Frisos reais barrocos 3D em ouro 24k (`rail-gold-aaa-v1.webp`) selando topo (`10px`) e base (`11px`) dos rolos sem moldura lateral grossa.
  - Botão `SPIN` 3D permanente (em repouso e em ação): base ouro 24k escovado (`spin-base-aaa-v1.svg`), tampa ametista vítrea 3D (`spin-cap-gloss-aaa-v1.svg`) e lateral cilíndrica (`spin-side-gloss-aaa-v1.svg`) em camada dupla preservando os SVGs originais e o curso mecânico exato.
  - Teclas `−`/`+` em safira cristal 3D, barra de saldo com aro dourado 3D e medalhões `0/5` pérola-ouro.
- **Palco vivo + espetáculo de vitórias (`ui/park/circus-aaa-fx.js`, conectado em `ui/park/index.js`):**
  - Canvas ambiente atrás da máquina (`z-index: -1`) com raios solares dourados atrás do King Rico e 22 partículas/estrelas flutuantes no céu e gramado (sem tocar pixels dos rolos; respeita `prefers-reduced-motion`).
  - Em cada vitória: popup 3D dourado flutuante (`+X,XX`) subindo direto da linha premiada + explosão de estrelas, mini-moedas girando e anel dourado de impacto; faíscas elétricas na antecipação do 3º rolo e micro-brilho no toque do `SPIN`.
- **Correção definitiva do cache de CSS na prévia (`scripts/build-preview.mjs`):** hash SHA-256 `?v=` aplicado agora em `.css` além de `.js` em `dist/*.html`, eliminando o cache antigo de 10 minutos no celular ao abrir `/Preview`.
- **Validação local:** `npm run build:preview`, `check-preview-build.mjs`, conferência visual real (`390×844` repouso/vitória e `768×1024`), e **6/6 suítes Playwright PASS** (`circus_layout_browser.py`, `spin_press_browser.py`, `reel_fit_browser.py` com erro `0.000`, `preview_motion_browser.py`, `bigwin_flight_browser.py`, `tony_browser.py`).
- **Skills lidas:** `docs/skills/README.md`, `00-sempre.md`, `visual.md`, `assets.md`, `rolos-slot.md`, `publicar.md`.
- **Próximo passo:** dono testar em `https://ric-lab.github.io/King-Rico/Preview` (reversível via `git revert <commit>` ou volta para `backup/pre-circus-aaa-v3-20261212` / `backup/pre-circus-polish-20261211`).

## Polimento visual AAA Prime (fase 2 — telas secundárias, vitórias e Big Win) no King Rico Circus (`/Preview`) — Antigravity/Gemini, 11/12/2026
Base `ecb1720` consumida (100% CSS, 100% reversível em bloco único e via rápida no Pages; apenas `ui/park/spin-v7.css`, `ui/park/park.css` e `ui/park/bigwin-flight.css`):
- **Menu `⚙` nível jogo nativo (`ui/park/park.css`):** borda dupla dourada 3D, cabeçalho veludo radial, botão fechar rubi-ouro 3D, seletores `OFF / 50% / 100%` com pílulas douradas 3D em trilho rebaixado, cartão embutido em "Seu progresso" e botões de conta biselados.
- **Tabela de pagamentos AAA (`ui/park/spin-v7.css`):** palco roxo real profundo, cartões 3D com foco radial atrás de cada símbolo, sombra projetada na arte, multiplicadores dourados luminosos e botão `OK` 3D dourado glossy (mantendo `[data-pay-specials]` sem legendas e `.park-pay-wheel` intactos).
- **Placa `WIN` viva + espetáculo de antecipação e vitórias (`ui/park/spin-v7.css`):** halo dourado quente na placa `WIN` quando ativa (e alerta carmim no golpe do Tony), feixe elétrico dourado na antecipação do 3º rolo (`.park-antic-fx`), brilho radial rico nas casas vencedoras (`.park-win-fx`) e linhas premiadas mais luminosas.
- **Big/Super Win, Roleta Bônus, Dado 3D e Toast (`ui/park/bigwin-flight.css`, `ui/park/park.css`):** extrusão ouro 24k, halo suave sem borda circular e raios solares mais ricos no voo do Big/Super Win (suavizando também o preenchimento vertical sob o avião); LEDs com bloom, cúpula de vidro e botão verde-ouro 3D na Roleta Bônus; botão 3D marfim-ouro no Dado dos Vilões; toast dourado 3D.
- **Validação local:** `npm run build:preview`, `check-preview-build.mjs`, inspeção visual real (vitória, tabela, menu `⚙`, Roleta Bônus e Big/Super Win no espaço) e 4/4 suítes Playwright PASS (`circus_layout_browser.py` em 4 celulares, `spin_press_browser.py`, `bigwin_flight_browser.py` em 4 cenários e `preview_motion_browser.py` em `no-preference` + `reduce`).
- **Skills lidas:** `docs/skills/README.md`, `00-sempre.md`, `visual.md`, `assets.md`, `rolos-slot.md`, `publicar.md`.
- **Próximo passo:** dono testar a fase 2 em `https://ric-lab.github.io/King-Rico/Preview` (reversível via `git revert <commit>` ou volta para `backup/pre-circus-polish-20261211`).

## Polimento visual AAA reversível no King Rico Circus (`/Preview`) — Antigravity/Gemini, 11/12/2026
Base `d90c8c4` consumida (tag local de rollback `backup/pre-circus-polish-20261211`). Passada 100% CSS e 100% reversível em bloco único (apenas `ui/park/spin-v7.css` e `ui/park/park.css`, preservando geometria, matemática, regras, áudios, JS e via rápida de publicação):
- **Filetes dourados 24k no topo e na base dos rolos (`ui/park/spin-v7.css`):** `.park-reel-frame::before` (`top:-10px`, `4.2px`) e `::after` (`bottom:-10px`, `4.8px`, `left/right:-12.5px`) selam a transição céu → rolos → gramado sem moldura lateral grossa, alinhados no subpixel em mobile (`390×844`) e tablet (`768×1024`).
- **Divisórias champanhe + sombra quente + repouso teatral:** fios verticais dourado-champanhe em `.park-reel-effects::before/::after`, vinheta âmbar quente nas bordas e véu de repouso veludo-lilás mais luminoso em `.park-grid-shade` (mantendo `[255,249,236]` exato aceso e `max(RGB) < 220` em repouso).
- **Profundidade 3D no deck e HUD:** sombra de estúdio na placa WIN e saldo, brilho vítreo 3D estático no `SPIN` (zero repintura contínua de CPU) e nas teclas `−`/`+`, barra Good Luck e raio mais legíveis, e medalhões `0/5` em acabamento 3D pérola e ouro.
- **Modais mais limpos (`ui/park/park.css`):** ocultada scrollbar desktop feia em `.kr-menu-dialog` e polido `.park-tony-result` (cartão, retrato e botão pill glossy).
- **Validação local:** `npm run build:preview`, `node scripts/check-preview-build.mjs`, inspeção visual real em `390×844` e `768×1024`, e 4/4 testes Playwright PASS (`circus_layout_browser.py`, `reel_fit_browser.py`, `tony_browser.py`, `spin_press_browser.py` em `no-preference` e `reduce`).
- **Skills lidas:** `docs/skills/README.md`, `00-sempre.md`, `visual.md`, `assets.md`, `rolos-slot.md`, `publicar.md`.
- **Próximo passo:** dono avaliar em `https://ric-lab.github.io/King-Rico/Preview` (reversão instantânea via `git revert <commit>` ou remoção do bloco marcado `AAA Polish Pass`).

## Axo Treasure v5 Ultimate — Poses do Axo Rex, Ataques Físicos, Dado Arredondado, Botões 3D e Cena de Ascensão (`/Axo-Treasure`) — Antigravity/Gemini, 11/12/2026
Base `ec6c30b` consumida. Pacote completo de polimento AAA em `antigravity-edition/`:
- **Axo Rex vivo com 3 poses reais (`hero-axo.webp`, `hero-axo-happy.webp`, `hero-axo-alert.webp`):** troca suave por crossfade entre neutro, comemoração (erguendo o tridente) e alerta/susto em vilões; recortes limpos sem furos verdes internos.
- **Botões `−` e `+` 3D safira-ouro (`btn-bet.webp`) + sheen no `SPIN`:** deck de controles 100% 3D esculpido na mesma linguagem da moldura e do botão `SPIN`, com brilho especular diagonal periódico convidando ao toque.
- **Dado 3D arredondado em Three.js (`RoundedBoxGeometry`):** corpo dourado chanfrado arredondado com 6 faces 512×512 embutidas e rotações `TOP_ROTATIONS` provadas matematicamente para todas as 6 faces pousarem 100% em pé para a câmera.
- **Ataques físicos dos 3 vilões + Ascensão Big/Super Win:** Krag, Vex e Jawz surgem fisicamente no palco executando cada golpe; Big/Super Win sobe do oceano à superfície solar com correntes de bolhas em paralaxe e Axo Rex comemorando.
- **Jogo vivo (`?v=5`):** tela de abertura/preload de todos os 16 assets WebP, trilha ambiente aquática suave (desliga no mudo) e vibração háptica no Android.
- **Validação local:** testado em `390×844` (zero erros console/WebGL/imagens, splash, botões 3D, Super Win `250,00`, Dado 3D arredondado do Vex); corrigidos buracos verdes nos sprites do Axo e orientação exata das 6 faces do dado; `npm run build:preview` e `check-preview-build.mjs` PASS.
- **Skills lidas:** `docs/skills/README.md`, `00-sempre.md`, `jogo-novo.md`, `visual.md`, `assets.md`, `rolos-slot.md`, `publicar.md`.
- **Próximo passo:** dono testar a v5 Ultimate em `https://ric-lab.github.io/King-Rico/Axo-Treasure`.

## Axo Treasure v4 Prime — Dado 3D PBR em Three.js, Roleta Show AAA e Modal Atlântida (`/Axo-Treasure`) — Antigravity/Gemini, 11/12/2026
Base `cb4e811` consumida. Elevação de todas as telas secundárias ao nível Prime:
- **Dado 3D real em Three.js (`dice-scene.js` + `vendor/three-mini.js`):** substitui o cubo CSS por WebGL PBR sem frestas, câmera a ~48°, feltro vivo com fibras + emblema do vilão, aro dourado contínuo chanfrado (`ExtrudeGeometry`), sombra projetada real (`PCFSoftShadowMap`), texturas 512×512 com os ícones 3D reais e face `0 SALVO!`, todas as 6 faces pousando em pé (`YXZ`).
- **Roda de Atlântida Prime (`wheel-scene.js`):** fatias lapidadas com faceta de gema, 24 LEDs dourados correndo no aro, faíscas douradas saindo do ponteiro a cada tique, explosão de confetes no prêmio e botão 3D rubi-ouro no centro (`btn-spin.webp`).
- **Modal Atlântida + Cache-busting (`?v=4`):** visual de livro real com vidro fosco e borda dourada; todos os 9 símbolos ajustados sem clipping na moldura 3D.
- **Validação local:** testado no navegador `390×844` (zero erros console/WebGL/imagens, tela principal sem clipping, Dado 3D Three.js do Vex rolando e pousando, Roda de Atlântida `15×` com 24 LEDs e coleta); `npm run build:preview` e `check-preview-build.mjs` PASS.
- **Skills lidas:** `docs/skills/README.md`, `00-sempre.md`, `jogo-novo.md`, `visual.md`, `assets.md`, `rolos-slot.md`, `publicar.md`.
- **Próximo passo:** dono testar a v4 Prime em `https://ric-lab.github.io/King-Rico/Axo-Treasure`.

## Axo Treasure v3 — UI 3D esculpida (moldura, placa WIN e botão SPIN) (`/Axo-Treasure`) — Antigravity/Gemini, 11/12/2026
Base `d4809c4` consumida. Novo salto de estética premium em `antigravity-edition/`:
- **UI 3D esculpida em ouro 24k (`assets/{frame-cabinet,plaque-win,btn-spin}.webp`):** moldura ornamental de Atlântida com conchas, tridentes e 4 gemas turquesa nos cantos sobreposta aos rolos; placa `WIN` 3D de ouro e pérola; botão circular `SPIN` 3D de gema rubi-coral com aro de pérolas.
- **Polimento fino nos rolos e roleta:** dimmer suave nas casas não-vencedoras para a linha premiada saltar, popup flutuante de valor (`+15,00`) sobre a linha vencedora, vilões com aura radial suave (sem caixa quadrada) e 24 LEDs dourados piscando em sequência na Roda de Atlântida.
- **Validação local:** testado em `390×844` (zero erros no console, zero imagens quebradas, alinhamento conferido e ajustado `max-height: 92%` nos símbolos para eliminar leve corte inferior na última fileira); `npm run build:preview` e `check-preview-build.mjs` PASS.
- **Skills lidas:** `docs/skills/README.md`, `00-sempre.md`, `jogo-novo.md`, `visual.md`, `assets.md`, `rolos-slot.md`, `publicar.md`.
- **Próximo passo:** dono avaliar a v3 em `https://ric-lab.github.io/King-Rico/Axo-Treasure`.

## Axo Treasure v2 — salto de estética AAA e polimento (`/Axo-Treasure`) — Antigravity/Gemini, 11/12/2026
Base `6221464` consumida. Evolução completa de estética premium e game feel em `antigravity-edition/` após feedback do dono:
- **Arte 3D coesa em 100% dos rolos:** gerados e recortados em WebP transparente os 7 símbolos 3D glossy estilo Pixar/Supercell (`assets/sym-{pearl,coin,crystal,crown,chest,shield,wheel}.webp`), alinhados ao acabamento do Axo Rex e dos 3 vilões.
- **Gabinete largo + HUD tátil sem poluição textual:** máquina expandida de borda a borda com gemas nos cantos; power-ups (Escudos 3D + Roda 3D `0/5`) deslocados para barra limpa abaixo da máquina; removida barra narrativa de texto; botões `−` / `SPIN` (com brilho vítreo e anel circular de Auto-Spin) / `+`.
- **Game feel e regras corrigidas:** blur vertical proporcional à velocidade real por rolo, feixe de antecipação na coluna 3 + riser sonoro, voos físicos em curva Bézier (escudo, roleta e defesa), defesa que reavalia a grade e paga linha transversal, roleta pela média das 5 apostas + prêmio garantido na 5ª, dado 3D com intro de zoom do vilão + face `0` (`SALVO!`) + 1 golpe do Krag por unidade sorteada, celebração progressiva `WIN → BIG WIN → SUPER WIN` com Axo Rex e áudio com compressor master + reverb sintético.
- **Validação local:** testado em `390×844` (zero erros no console, zero imagens quebradas, Super Win `250,00`, defesa com voo do escudo + linha transversal de Cristal `7,50`, dado 3D com face `0..25` e retorno limpo); `npm run build:preview` e `check-preview-build.mjs` PASS.
- **Skills lidas:** `docs/skills/README.md`, `00-sempre.md`, `jogo-novo.md`, `visual.md`, `assets.md`, `rolos-slot.md`, `publicar.md`.
- **Próximo passo:** dono avaliar a v2 em `https://ric-lab.github.io/King-Rico/Axo-Treasure`.

## Axo Treasure — versão autoral em `antigravity-edition/` (`/Axo-Treasure`) — Antigravity/Gemini, 11/12/2026
Base `857e006` consumida. Pedido explícito do dono: criar pasta própria com versão autoral do jogo mantendo a dinâmica do Circus v7 (slot 3×3, 3 vilões, dados 3D, roleta, escudo, Win/Big Win/Super Win) e publicar na prévia em `https://ric-lab.github.io/King-Rico/Axo-Treasure`.
- **Pasta fonte:** `antigravity-edition/` (`index.html`, `styles.css`, `app.js`, `engine.js`, `symbols.js`, `sfx.js`, `vfx.js`, `dice-scene.js`, `wheel-scene.js`, `README.md`, `assets/{bg-atlantis,hero-axo,villain-krag,villain-vex,villain-jawz}.webp`).
- **Rota na prévia (`scripts/build-preview.mjs`):** copia `antigravity-edition/` para `dist/Axo-Treasure/` somente no build de prévia (sem alterar Circus, `/Preview`, `main` ou produção Firebase).
- **Validação local:** testado em navegador real `390×844` (tela inicial, Big Win, defesa por escudo contra Krag, dado 3D do Vex e do Krag, Roda de Atlântida, zero erros no console); `npm run build:preview` e `node scripts/check-preview-build.mjs` PASS.
- **Skills lidas:** `docs/skills/README.md`, `00-sempre.md`, `jogo-novo.md`, `visual.md`, `assets.md`, `rolos-slot.md`, `publicar.md`.
- **Próximo passo:** dono testar em `https://ric-lab.github.io/King-Rico/Axo-Treasure` e dar feedback.

## King e placa4 unidades acima —10/12/2026
Dono apontou leve sobreposição do conjunto na máquina. Ambos sobem4 unidades
nativas, preservando distância entre eles: King top22→18, placa translateY6→2.
Base da placa alinhada ao topo do papel, sem cobrir o rolo. Só CSS; nuvens,
reações, sons e valores intactos. Conferência visual em3 tamanhos de celular.
Impacto anterior2218415 publicado: Pages48638057502 SUCCESS.

## Impacto da roleta no contador igual ao escudo —10/12/2026
Retirada a condição que silenciava bell1760/.4/.07/.04 + pluck880/.06/.25
na chegada de trinca. Mesmos parâmetros do impacto do escudo em motion.js,
no mesmo callback do contato/bump/háptico,1 vez por trio. Jingle de voo,
pulsos, carteira e tempos intactos. Teste focado mede1impacto, notas exatas e
sincronia com basketIn, mantendo1crédito e pulso nas3casas. Só prévia.
Correção anterior d3ef8ba publicada: Pages48591428099 SUCCESS.

## Pulso da roleta central após coleta —10/12/2026
Correção pequena na apresentação: `_peachLand` retirava apenas o centro de
`winCells`, deixando as outras duas roletas pulsando quando os sprites voltavam.
Para trinca, preserva as três casas até o próximo giro; avulsas legadas mantêm
seu comportamento. Sem mudar crédito, som, tempos ou pagamento. Teste focado
confere3 pulsos `fcBeat` ativos/sincronizados após o voo,1 crédito e1 som.
Prévia somente; main intacta. A correção anterior de contato da placa3f1c529
foi publicada com sucesso pelo Pages48590362450.

## Contato da placa e tromba livre —10/12/2026
Ajuste posterior ao268b2a8, só CSS: King sobe8 unidades nativas (top30→22),
placa inteira desce6 por translate, preservando altura48, texto e alvo do prêmio.
Borda dourada visível encosta no papel da máquina com pequena sobreposição,
sem faixa azul; referência é o papel visível, não só a moldura invisível.
Capturas390×844,320×740 e393×700 conferidas, tromba liberada. Nuvens,
reações, rolos e economia intactos. Publicação desta correção: confirmar Pages.

## King permanente, saldo de teste e roleta em trinca —10/12/2026
Base5b686f8 publicada. Pedido do dono: retirar apresentador que sobe/desce,
restaurar King reativo, nuvens permanentes/sem fragmento, saldo editável no
seletor, roleta por trinca com som único e remover controle. Trabalho só na
prévia; não promover main nem publicar regras oficiais.

1. Visual concluído: postura `violet-v3`, reações existentes (pisca/olha/gira/
festeja/lamenta/assusta/avião), sempre presente. Nuvem central no palco e nuvem
esquerda mascarada independentemente do prêmio. Placa `prize-v2`240×48 fixa,
texto32/28/26 dourado, vazia no zero; preservada exceção de perda Tony. Assets
anteriores preservados como histórico. Layout4 celulares e reações passaram.
2. Saldo concluído: seletor ⚙→🎯 tem input e APLICAR SALDO; usa carteira local,
revisão/ID/replay/persistência e atualiza HUD junto. Bloqueia rodada pendente.
Navegador1.000/100.000 + reload e testes de valor inválido/rodada passaram.
Produção rejeita esse endpoint. Query `?saldo=` continua compatível.
3. Trincas/controle: `slotVersion:8`, pesos v7 com15=0. Uma ocorrência bruta de
roleta vira uma única trinca real entre8 direções; exatamente3 símbolos/1crédito,
centro em `res.peach`, linha em `wheelLines`. Banco guarda1aposta por crédito.
Coleção reúne3sprites,1jingle/1voo; cleanup restaura3originais. Corrigido limite
legado da tela que cortava a3ª roleta e alterava recibo por referência: alvo é
cópia, cap antigo só no fallback sem carteira. Controle saiu de picker/tabela/
preload/fita/sorteio; código de recuperação Royal/Bubble pago mantido.

Economia:7M apostas fixas em97,99396%,4M estresse em97,9600–98,4234%; nenhuma
escala de pagamento alterada, todos<100%. Relatórios v8 em docs/. Reexecutadas
v4/v5/v6/v7: resultados numericamente idênticos, hashes atualizados. Regras v8
validam trio/centro/banco/sem15; singleton/crédito falso/controle rejeitados.
Validação da feature só no ledger da operação vinculada para respeitar teto1000
expressões do Spark, mantendo tamanho9/símbolo/grade/pagamento exatos. Não
relaxar regras nem alterar termos legados. Testes de bônus/replay8direções e
v6tenth passaram; suíte final de regras104/104 PASS. Navegadores saldo/trinca,
layout4 celulares, reações, rolos, v6, especiais e transição da roleta PASS.
Publicado268b2a8: Pages48571132843 concluído com build/deploy SUCCESS;
bateria completa de navegadores, subdiretório e checagem HTTP do Pages PASS.

Publicação confirmada em https://ric-lab.github.io/King-Rico/Preview . Painel em
preview, com tarefa por etapa e commit268b2a8. Main não alterada. Este checkpoint
posterior só registra a confirmação; não é outra publicação do jogo.

## Placa mais alta, conjunto maior e piscadas —10/12/2026
Basefaeabbc publicada. Dono pediu placa menos estreita na altura, conjunto um pouco maior e King piscando enquanto segura.
- Fonte blink-v3 com dois estados de olhos na mesma folha. Runtime252×168, grupo252×44 (vs240×32); fonte32/30/28. Cabeça/placa ligeiramente maiores e interior com mais respiro. Base no recorte230. Para caber abaixo do saldo, gabinete e controles descem juntos37 nativas, mantendo rolos/ícones/vãos. Contadores cabem também em393×700.
- Wrapper único sobe; imagem fechada mascarada só nos olhos impede qualquer mudança no corpo/placa. CSS3,8s, sem timer, primeira piscada~0,84s; encerra ao sair. Redução de movimento desativa subida e conserva piscada. API/recibos/valor fantasma/Tony preservados.
- Fonte/exportador/manifesto em art-source/king-rico/win-presenter/blink-v3, dois WebPs em assets/king-rico/win-presenter/blink-v3. Uma geração; mestre/arquivos antigos preservados.
- Build, layout4 celulares/pulso e roleta normal/reduzida PASS. Capturas aberto/fechado/valor longo, entrada/oclusão, alvo fixo, interrupção, ausência de número fantasma e contadores393×700 conferidos. Só prévia; confirmar Pages antes de anunciar.

## King maior/feliz, placa na máquina e sem valor fantasma —09/12/2026
Base9e64525 publicada. Dono pediu King maior, reação/subida feliz, base encostada e corrigir valor que voltava à nuvem depois da saída.
- Novo candidato happy-v2 (uma edição do apresentador): sorriso aberto e placa mais rasa; runtime240×135 vs195×130, rosto maior, sem invadir o topo. Grupo107/168/240×32 e recorte fixo193 ancoram a base na máquina. Entrada520ms,148px com acomodação3px; imagem e texto juntos, alvo de voos fixo; movimento reduzido sem animação. Sem loop/timer novo.
- Causa do número fantasma: queued/feature desativavam apresentador enquanto displayWin ainda continha recibo. CSS agora oculta texto fora da apresentação; EXCETO is-tony-loss, mantendo roubos. Nenhum valor financeiro apagado.
- Fonte/exportador/manifesto em art-source/king-rico/win-presenter/happy-v2, runtime happy-sign.webp. Mestre/assets anteriores intactos. Fontes28/26/24 conforme comprimento.
- Build, layout4 celulares, roleta normal/reduzida e Tony PASS. Capturas reais valor250 e16.832.051,74, subida0/260/520, alvo imóvel, recorte/pixels, interrupção/número oculto, exceção Tony e movimento reduzido conferidos. Só prévia; confirmar Pages antes de anunciar.

## Sombras contínuas e entrada do King por trás da máquina —09/12/2026
Base0eb85e4 publicada. Dono rejeitou sombra superior/inferior como rolo sobre outro; pediu King subindo por trás da slot na win.
- Encontrada também sombra legada em park-reel-frame:after: pintava um retângulo arredondado dentro do quadro invisível, criando a aparência de segundo rolo. Esse pseudo agora não pinta. Removido sombreado por coluna; um único gradiente horizontal estreito na janela inteira (10/12px) e sombra inferior de contato curta. Sem alterar símbolos, altura, brilho do pulso ou divisórias.
- Imagem/valor sobem juntos132px/360ms, sem fade. Recorte fixo na borda esconde tudo abaixo da máquina (inclusive2px da coroa que escapavam por composição), com alvo DOM de prêmio imóvel para voos. Zero/fila/giro interrompem; movimento reduzido entra parado. Nuvem esquerda agora é pseudo do palco fora do recorte, preservando posição no céu.
- Sem arte nova, regra ou pagamento. Teste de layout espera fim da entrada antes de medir texto. Capturas0/180/360ms, comparação de pixels comprova rolos idênticos no início (King atrás), alvo fixo, interrupção e redução de movimento conferidos. Build/layout4 celulares e roleta normal/reduzida PASS. Só prévia; confirmar Pages antes de anunciar.

## Pulso mais visível e King apresenta o prêmio —09/12/2026
Base449b627 publicada. Pedido posterior: mais brilho no pulso e King com plaquinha só quando ganha, peito acima/quase parado, mantendo tela limpa no restante. Integrado no mesmo mostrador real/data-park-prize; não existe nova página.
- data-win-present deriva de displayWin>0 e ausência de spinning/queued/feature; sem timer/contador paralelo. Só um asset de cabeça/peito/placa vazia, valor DOM dourado30/26/22 conforme tamanho; entrada180ms sem loop, redução de movimento respeitada. API/avião e carteira preservados. Cenário esquerdo não se move com a troca.
- Pulso pré-renderizado em bitmap continua medindo o gabinete; núcleo agora3px para DENTRO da viewport, três passadas7/4/2px ouro→marfim e pico0,85 mais legível por800ms. Sem partículas/loops extras ou rasterização por frame.
- Fonte/exportador/manifesto em art-source/king-rico/win-presenter; runtime assets/king-rico/win-presenter/holding-sign.webp. Arte candidata para avaliação, mestre original não alterado.
- Build, layout4 celulares/pulso, giro real com apresentação, roleta normal/reduzida PASS. Capturas reais idle/250/16.832.051,74/pulso conferidas, valor longo cabe. Nenhum pagamento/regra/RTP alterado. Somente prévia; confirmar Pages antes de anunciar.

## Composição aprovada para prévia: nuvens e win dourado —09/12/2026
Dono aprovou I com escrito dourado e pediu publicar. Integrada em spin-v7.css, sem rota/página nova: King oculto na tela principal, win real na nuvem central arredondada, esquerda fora40px, direita/vestígio removidos do céu. Fonte real/DOM e alvo de moedas/multiplicador preservados. Texto32px dourado #9d5e16; perdas Tony continuam vermelhas (text-fill específico).
- Geometria F: gabineteY1,11, translação−79, controleslift−12. Símbolos fixos/em giro/travados recebem a mesma compensaçãoY0,80. Pulso/máscaras continuam medidos no gabinete real. Separação reta6px já preparada entra no mesmo lote.
- Três WebPs em assets/circus/cloud-win, exportador determinístico + hashes em art-source/king-rico/header-study-2026-12-09/export-runtime.py/runtime-manifest.json. Só céu editado sobreposto com máscara; tendas/gramado original intactos.
- Regressões atualizadas para win central na nuvem e mascote oculto, mantendo API das reações e personagem do avião. Nenhuma regra/saldo/RTP alterado. Build + layout4 celulares, encaixe5 formatos/travas, roleta (normal/reduzido), voo (incluindo falha de imagem) e API de reações PASS. Captura do pacote final com valor longo dourado conferida. Somente prévia, não main. Próximo: confirmar Pages antes de anunciar URL atualizada.

## Estudo I: melhorar central/base/texto —09/12/2026
Dono pediu melhorar parte inferior da nuvem e número. Nova central com volumes inferiores suaves, sem faixa azul chapada/pontas; fonte em sky-cloud-center-refined.png. CSS/captura I-cloud-refined.* no estudo compartilhado; esquerda original e céu H intactos. Texto32px violeta com filete branco fino, apenas valor. Rolos/controles intactos. Captura390×844, limites393×700 e console conferidos. Uma geração e conferência local; sem publicação, Preview permanece f09949e.

## Estudo H: tirar direita e sobras, esquerda mais fora —09/12/2026
Pedido do dono atendido no estudo H-cloud-cleanup.css/png. Céu original editado uma vez para remover direita/antiga esquerda; aplicação somente sobre céu com máscara, preservando cenário inferior original. Camada de nuvens G reaproveitada: esquerda40 unidades fora, centro fixo separado por máscara suave (clip duro cortava sua borda e foi descartado). Restinho acima da slot removido. Captura real390×844 e limites393×700 conferidos, sem erros. Não publicado; Preview continua f09949e.

## Estudo G: nuvens integradas ao cenário —09/12/2026
Dono pediu remover PRÊMIO e fazer nuvens esquerda/central acompanhando a direita existente. G-scenery-clouds.css/png e sky-clouds-left-center.png em art-source/king-rico/header-study-2026-12-09. Um derivado transparente referenciado no fundo circus-garden-lawn-v2; fundo/direita preservados, valor real em DOM sem rótulo. Rolos/controles F intactos. Capturas/console e contadores2 celulares conferidos. NÃO publicado; segue estudo local.

## Estudo F: rolos menos compridos e respiro para nuvem —09/12/2026
Dono pediu diminuir um pouco E e melhorar formato/folga da nuvem. F-cloud-balanced.css/png em art-source/king-rico/header-study-2026-12-09: Y1,11 em vez de1,20, ícones compensados, controles16 unidades acima de E; nuvem v3 com extremidades redondas e área central limpa. Faixa de céu separa nuvem/máquina. Captura real390×844, limites393×700 e console conferidos. Um asset novo, sem builds/testes completos. Ainda estudo local; Preview publicada permanece f09949e.

## Estudo E: reduzir vazio inferior —09/12/2026
Feedback do dono: sobra espaço abaixo no estudo da nuvem D. E-cloud-taller.css/png em art-source/king-rico/header-study-2026-12-09: rolos mais altos, controles abaixo, símbolos contracompensados para não deformar. Nuve/valor preservados. Captura real390×844 e limites dos contadores393×700 conferidos; sem build/suíte repetida. Ainda estudo local, NÃO Preview atualizada; antes de publicar integrar override à geometria e conferir pulso/giro/retorno.

## Revisão D do win na nuvem —09/12/2026
Dono rejeitou C por nuvem/texto malfeitos. Nova silhueta assimétrica de cenário, PRÊMIO pequeno e número sólido maior/escuro, sem efeito vazado. Fonte/CSS/captura em art-source/king-rico/header-study-2026-12-09/D-cloud-v2.* e win-cloud-v2.png. Uma geração, captura real390×844 com valor longo, console sem erro. Não publicado; segue estudo de composição, não novo layout aprovado.

## Opção C: win dentro de nuvem —09/12/2026
Dono pediu opção no céu, nuvem mais cheia/redonda/limpa. Novo PNG transparente e CSS de estudo em art-source/king-rico/header-study-2026-12-09/C-cloud.*, win-cloud.png. Composição A sem King, valor violeta dentro da nuvem, sem ouro. Captura real390×844, valor16.832.051,74 e console conferidos. Só estudo local; Preview publicada continua f09949e. Fonte/PNG preservados para Claude/Gemini; sem nova implantação/testes extensos.

## Estudo menor/sem King e divisão reta —09/12/2026
- Última publicação confirmada f09949e (Pages48316002613 sucesso). Dono rejeitou tamanho/centralidade do King, win pequeno/deslocado e aspecto de flutuar. Considera retirar personagem; não presumir decisão final.
- Preparado em fonte: sombras verticais6px de miolo escuro constante, em vez de sombra ampla24px com aspecto curvo. Grade, larguras e lógica preservadas. Ainda NÃO publicado.
- Duas composições locais reais em art-source/king-rico/header-study-2026-12-09 (CSS+capturas+instruções). A sem King, win maior central, conjunto60px acima. B King menor1,35, win maior e apoio fino. Nenhuma foi aplicada permanentemente; aguarda preferência do dono. Não anunciar Preview atualizada com estes estudos.

## Ajuste da regressão do voo para win fora do centro —09/12/2026
802f690 não publicou: Pages48313390829 falhou somente em preview_motion_browser.py; demais navegadores passaram. Teste antigo esperava X central no meio do voo, antes invisível porque win também era central. Verificação agora exige pausa central nos keyframes, trajeto entre origem e alvo e chegada exata no centro real da plaqueta, inclusive movimento reduzido. Nenhum tempo, pagamento ou código da animação alterado. Regressão local preview_motion_browser.py PASS nos dois modos; demais verificações do lote802f690 passaram no CI.

## Revisão do apoio e win superior —09/12/2026
- Dono rejeitou corpo frontal/apoio no vazio de leaning-v4. Novo candidato leaning-v5 mais de lado, mesma família de seis reações, fonte/manifesto/exportador preservados. Master canônico intacto.
- Win volta no alto à direita (245/182,202×38 nativas), sob o braço; usa mesmo DOM/valor/driver de luz. Saldo intacto. King24 unidades à esquerda. Plaqueta vem antes do personagem no DOM para mão cobrir borda; máquina vem depois, cobrindo corpo. Evitar z-index do King acima dos rolos.
- Divisórias ocultas; sombras24px nascem na camada FX acima dos papéis. Máscaras escura/ouro cobrem os antigos vãos4px para não reaparecer filete claro. Larguras126/arte/pagamentos intactos. Somente prévia.
- Build,3 testes Node e layout4 celulares (win visível, alinhamento, claro/apagado/resize) e reações PASS. Próximo: publicação Pages e avaliação do dono da composição/contato; não promover main automaticamente.

## King apoiado e fitas com sombras iguais — 09/12/2026
Somente prévia. Base4766112 já publicada; main intacta.
- Removidas divisórias douradas e sombras internas assimétricas. Três papéis126 iguais mantidos; separação agora é sombra suave nos dois vãos4px. Gradientes superior/inferior e contato inferior reforçados, sem alterar símbolos ou grade9.
- Novo derivado leaning-v4: King em três quartos, braço direito da imagem apoiado na máquina; escala1,85 e bloco6 unidades abaixo. Saldo/anúncio livres; win central permanece oculto.
- Seis expressões512px (master/blink/wink/look/happy/sad) empacotadas da mesma folha; API e tempos de reação preservados. Surpresa/salto/pouso/piloto reutilizam violeta-v3 em pé. Prop posture seleciona o derivado só no herói; referência aprovada não é substituída.
- Fonte, manifesto com hashes e exportador em art-source/king-rico/leaning-v4 e scripts/characters/export-king-rico-leaning-v4.py. Geração é candidata à avaliação do dono, não garantia de identidade por prompt.
- Captura390×844 conferida: mão toca topo, sem sobrepor HUD; base/papel alinhados também em paisagem. Build e9 testes Node PASS; layout4 celulares, reações, encaixe5 formatos e símbolos11×9 PASS.

## Complemento do cabeçalho/fitas: recorte das travas —09/12/2026
75d4510 NÃO publicou: Pages48213179415 falhou só em reel_fit_browser.py (diferença1,035 nos pixels da célula travada320×740); demais24 navegadores PASS. Não promover esse checkpoint isolado.
- reel-tape.js aplica o mesmo clip de regiões parciais também à superfície que recebe o blur, além do host. Evita composição da fita filtrada invadindo linhas retidas em renderizadores Chrome.
- Teste mantém limite0,1 e compara os mesmos pixels VISÍVEIS por clips fixos da viewport; células externas agora passam2px da tela, então locator.screenshot podia tentar scrollIntoView entre capturas. Verifica igualdade dos clips host/superfície e salva pares PNG se voltar a falhar. Não relaxa limiar nem apaga o teste.
- Local: build, reel_motion_browser.py, reel_fit_browser.py5 formatos e testes/reel-tape.test.cjs PASS. Segue todo o conjunto do lote75d4510 (saldo normal, win oculto, King maior, fitas iguais). Próximo: publicar HEAD completo e confirmar Pages; main intacta.

## Saldo normal, King maior, win oculto e fitas iguais —09/12/2026
Base4931b69 consumida (Pages confirmado). Correção do dono: iluminação era para o mostrador de WIN, não saldo. Pediu também ocultar win central enquanto decide posição, aumentar King e equalizar fitas.
- Removida máscara do saldo e seu vínculo no renderVals. Mesmo driver de luz agora aponta para park-prize-block; ele fica visibility:hidden/pointer-events:none, mantendo DOM e valores usados pelos recibos/animações. Nenhum mostrador novo inventado. Tony continua com patadas/modal/valor lógico corretos; teste lê textContent do campo temporariamente oculto.
- King: registration1,50→1,75, sem recorte inferior fixo34%; os rolos opacos, posteriores no empilhamento, escondem naturalmente o tronco. Crown/orelhas/arte/poses preservadas, saldo e anúncio continuam livres. Sombras e subida suave dos controles mantidas.
- Três papéis, células, fitas móveis e FX com126 unidades nativas iguais. EscalaX compartilhada dos rolos passa a derivar da largura real da viewport em celular retrato; divisão em3 permanece uniforme em vez de alargar só as pontas. Centro do conjunto corrigido na translação(−0,833×scaleX), dimensões das artes compensadas por0,95/scaleX (Y0,906122449 intacto), sem deformar ou redimensionar visualmente símbolos. Divisórias/linhas seguem o mesmo espaço lógico. Base exata, sem quadro extra; âncora invisível do pulso segue largura efetiva, com0,25px de margem da viewport para captura segura.
- A largura vw precisa sair explicitamente no renderVals para o template --park-view-width (estar só no state não basta). fit já atualiza vw/scale no resize, nenhum observer/timer novo. Paisagem/tablet mantêm escala padrão0,95 e três126 iguais.
- Local: fontes finais build+layout4 celulares (normal/compacto, claro/apagado, resize, win oculto/saldo sem máscara, igualdade de larguras) e encaixe5 formatos/travas PASS. Normalização11×9 das artes, reações do King e roubo/Tony/replay também conferidos; CI normal revalida o conjunto final. Capturas390×844 bright/dim conferidas. Contabilidade, RTP98%, grid9 e recibos intactos.
- Próximo: confirmar Pages e dono avaliar novo cabeçalho. Win continua sem posição aprovada; não promover à main automaticamente.

## Botões um pouco acima, sombra e luz do saldo —09/12/2026
Base8ce134a consumida (Pages confirmado). Só prévia.
- Spin, +/− e contadores sobem juntos5 unidades nativas (~4px em390px). Vãos internos do grupo, hit targets e máquina/King/win/header preservados.
- Gradiente de volume mantém posições0/3/8/18% e simetria; alfas das pontas66/38/17→75/45/1f (leve aumento, sem faixa ou deformar arte).
- O renderVals já existente copia frameOff/frameOffT dos rolos para CSS vars do mostrador de saldo. Pseudo-elemento arredondado cobre aro, moeda e números, com a MESMA máscara, sentido, opacidade0,42 e transição. Sem timer novo, nova flag, filtro global ou alteração do saldo/recibos; pointer-events:none preserva interação.
- Local: build preview e layout4 celulares/pulso/máscaras/pintura nas bordas PASS; teste compara posição da máscara do saldo à dos rolos em claro/apagado após resize700→851. Capturas bright/dim390×844 conferidas. Limite mínimo do vão dos botões ajustado45→40 para subida solicitada, demais verificações preservadas.
- Próximo: confirmar Pages normal e dono avaliar. Main não recebe automaticamente.

## Sangria lateral pela tela, inclusive em celular baixo —09/12/2026
Baseb54e00b consumida (Pages confirmado). Reproduzida a causa da fresta: em393×700 o fit reduz o palco453×960 pela altura; papel começava emx29,553px e pixel externo era cenárioRGB118/198/253, embora ultrapassasse o próprio palco.
- Fortune Circus.dc.html expõe a escala real já calculada por fit em --park-view-scale. CSS, só em retrato≤600px, converte a largura da viewport nessa escala e amplia papéis externos, base e colunas de efeitos até2px além de cada borda da TELA. Recorte horizontal dos contêineres acompanha essa ampliação; recorte vertical dos3 símbolos permanece283,5..667,5. Nenhum símbolo, divisor, controle ou altura é redimensionado. Paisagem/tablet mantêm composição centrada.
- Base segue exatamente a altura dos papéis, sem recuperar padding/quad branco, aro dourado ou alterar RTP. Ajuste responde automaticamente à mudança de altura/entrada em fullscreen através de fit, sem observer/loop novo.
- Teste de layout inclui393×700 e valida pintura dos pixels de borda em claro/apagado, além dos retângulos. Também redimensiona a mesma página700→851 sem recarregar; fresta de cenário ou faixa branca sem escurecer deve falhar. Manter teste de pixels: bbox sozinho não detectava o clip horizontal antigo.
- Local: build preview PASS; layout4 celulares/pulso/máscaras PASS (incluindo393×700 e pintura clara/apagada após resize700→851), encaixe5 formatos/travas PASS. Screenshot compacto conferido.
- Próximo: confirmar Pages normal e dono conferir no celular. Só prévia neste lote.

## Remove sobra branca atrás dos rolos —09/12/2026
Basec10185d consumida (Pages confirmado). O dono rejeitou o quadrado branco maior que os rolos: era a base que ainda guardava o padding da antiga moldura.
- Só CSS: base top219,5/height402,09424084, left37,86738/width377,26524, exatamente na área visível dos três papéis (mesmo bleed lateral). Sem faixas brancas além deles nem asas em paisagem. Escuro/ouro voltam ao clip comum283,5..667,5 e top283,5/height384, acompanhando a nova base exata. Gradiente de volume e sombra curta preservados; nenhum aro externo retorna.
- Local: build preview PASS; layout3 celulares/pulso/máscaras PASS; comparação de retângulos base/papéis em390×844 e844×390 (erro<0,02px), capturas bright/dim conferidas. Sem mudar arte, registro dos9 símbolos, altura útil dos rolos, controles, giro ou RTP.
- Próximo: publicar prévia pelo caminho CSS e dono conferir. Main intacta nesta iteração.

## Escurecimento alinhado e volume nas pontas —08/12/2026
Basef064921 consumida (Pages confirmado). Dono apontou máscara de escurecimento deslocada e pediu melhorar volume no alto/baixo.
- CSS: efeitos passam a cobrir a base branca inteira, antes seguiam só o papel e deixavam faixas claras de6/7,5 unidades nativas. Clip de park-reel-effects277,77..674,6625; fx-column top277,77/height396,8925. Com scaleY1,047120418875 + translação/origem existentes, corresponde exatamente à base top213,5/height415,59424084. Máscaras de escuro e ouro e sombra contínua acompanham essa área.
- Sombra das extremidades reforçada com degradê gradual0/3/8/18% e simétrico embaixo; centro claro. Volume por iluminação, sem entortar/esticar símbolos, reintroduzir metades, mudar9 posições, pulso ou tempos de jogo. Divisórias, borda externa removida, controles e RTP98% intactos.
- Local: build preview PASS; circus_layout_browser.py PASS3 celulares com escuro/ouro cobrindo exatamente a base branca; reel_fit_browser.py PASS5 formatos com still/movingError0 e heldError0. Teste de layout conserva alinhamento horizontal papel/FX, agora valida Y/altura pelo painel completo e máscaras por seu contêiner. Capturas bright/dim em390×844 para conferir o conjunto.
- Próximo: confirmar Pages normal e dono avaliar sombreamento. Somente prévia nesta iteração.

## Slot sem aro externo, com sombra de contato —08/12/2026
Base1e2263d consumida (Pages confirmado). Dono pediu retirar também o dourado superior e dar só profundidade. CSS remove a pintura da park-reel-frame (border-image-source:none), preservando o elemento/retângulo usado pelo pulso; base branca recebe sombra curta0/4/7/−2#25180c59. Divisórias, fundo opaco até as laterais, posições, alturas, controles e regras intactos. Build e screenshot390×844 conferidos. Só prévia; próximo: dono avaliar este acabamento.

## Teste sem aro dourado inferior —08/12/2026
Base91c8987 consumida (Pages confirmado). Pedido do dono: ocultar só a borda dourada de baixo para testar. CSS recorta os10px inferiores da imagem da moldura (clip inset0/−3/10); fundo branco, topo dourado, divisórias, geometria, efeitos e controles intactos. Ensaio só na prévia; não é aprovação de promoção. Próximo: dono avaliar antes de mudar mais.

## Fecha o filete de cenário nas laterais —08/12/2026
Base2021bfe consumida (Pages confirmado). Dono ainda via fundo no filete externo.
- Só CSS: park-reel-window-back agora é uma base opaca#fff9ec, sem raio/sombra, left30/width393, alinhada ao topo/altura total da moldura (213,5/415,59424084). O papel já ultrapassava a tela; faltava cobrir os pixels transparentes da lip rasterizada entre papel e aro, sobretudo nas pontas externas do topo/fundo. Base sangra fora da tela por trás, sem esticar arte ou mudar geometrias dos efeitos.
- Conferência visual e pixels em390×844/DPR1,393×851/DPR2,75,360×800/DPR3 e412×915/DPR2,75; camada opaca remove cenário nas pontas (direita390: y198 antesRGB96/155/213, depois229/216/203; y542 antes57/90/129, depois245/233/211). Laterais do papel seguem255/249/236. Layout/símbolos/RTP intactos.
- Próximo: publicar pelo caminho rápido CSS e dono conferir ausência de filete. Main permanece na base promovida pelo Gemini.

## Rolos até a borda, sem moldura lateral —08/12/2026
Base4deb0a6 consumida, incluindo correções de regras/paridade do Gemini. Esta iteração só na prévia.
- Só CSS em spin-v7: border-image-width10px0 mantém moldura no topo/fundo e retira os lados. Papel/efeitos externos crescem até−2,5/+2,5 unidades nativas (~1,7–2,3px nos celulares320–412); sem sombra na margem externa. Bordas internas e divisórias originais preservadas.
- Não muda posições/escala de símbolos, altura, máquina/controles/King/win, giro, física ou RTP98%. Shell-0 left28,77/width131,563; shell-2 width131,561. Máscaras acompanham as mesmas classes. Sem alterar asset.
- Local: build preview PASS, reel_fit_browser.py PASS5 formatos/travas (diferença de tape0); screenshot390×844 conferido. Teste de layout PASS3 celulares (320/390/412), atualizado somente para o novo requisito de bleed lateral, preservando assertivas de pulso/apagado e demais controles.
- Próximo: confirmar Pages e dono avaliar branco contínuo até a borda. Main não recebe esta iteração automaticamente.

## Promoção oficial do lote atual da prévia (`7e17ab6`) — Antigravity/Gemini, 08/12/2026
Pedido explícito do dono (`7e17ab6. Foi feito / Publiquei na versão oficial`): promover o lote aprovado da prévia (`99be039..7e17ab6`, com `Prévia no GitHub Pages` `48161202870` `success`) para o oficial (`main`).
- **Escopo promovido (`99be039..7e17ab6`)**: Circus `slotVersion: 7` (5 símbolos: Capa `0,2` · Moeda `0,5` · Diamante `1,5` · Coroa `2,5` · Tesouro `5,0`; trinca por direção coluna `×1` / linha `×2` / diagonal `×3` / tela cheia `150×`; RTP `98%` auditado em 11M giros), baú v3 + escudo roleta sem divisórias e ouro suave, mostrador `win` de aro dourado fino (`prize-v2.webp`), King Rico violeta sem nuvem, rolos planos com 3 posições completas e rastro vertical de giro, retirada do banner, tela cheia no Android (`manifest.webmanifest` + `ui/app-shell.js`), roleta em tela inteira com transição circular e feltros vivos dos dados com aro dourado contínuo chanfrado.
- **Correção incluída antes da promoção (`firestore.rules`)**: equivalência estrita de orçamento de expressões (listas literais no lugar de `.split(',')`, reuso de `version`/`slotVersion`/`parkBefore`/`x`, eliminação de `v6Prize` e simplificação de `v6Defense`, `resourceVillain`, `circusBank`, `legacyCircusCap`, `spinSettings` e `operationLedgers`), mantendo todas as validações e resolvendo os estouros de 1.000 expressões em `L1193`/`L1203` (spin Circus legado), `L1200` (v5 Ray em `resourceVillain`) e `L1210` (defesa `v7`).
- **Validação antes da promoção**: `npm run test:integration` (`102/102` PASS — regras/transações incluindo spin legado, entrada ticket do Bounce, controle v5 Ray/Tucker/Tony, defesa v7 e RTP 98% — + `tests/circus_live_browser.py` na carteira real emulada `realEmulatedWallet: true`, print `work/circus-live-wallet.png` conferido), `npm test` (`311/311` PASS após a edição final das regras) e `npm run build:production` (OK).
- **Paridade**: correção + registros publicados primeiro no `Prévia no GitHub Pages` (`codex/penalty-clown-preview`) e promovidos em fast-forward idêntico na `main` (`Publicar King Rico no Firebase`), confirmando regras Firestore e arquivos servidos nos dois ambientes. `p-king-face-position`, `p-king-v2-game-poses` e `p-king-rico-pose-editor` permanecem em `preview` no painel (`docs/todo.json`); 11 itens promovidos movidos para `done`.
- **Skills lidas:** `docs/skills/README.md`, `00-sempre.md`, `publicar.md`, `jogo-novo.md`, `visual.md`, `rolos-slot.md`.
Painel: https://ric-lab.github.io/King-Rico/todo/
Prévia: https://ric-lab.github.io/King-Rico/Preview
Oficial: https://king-rico.web.app

## Moldura dourada da mesa do dado —08/12/2026
Base1274063 consumida (Pages confirmado). Dono rejeitou bordas douradas. Só prévia.
- table.js: quatro barras com juntas substituídas por um aro contínuo chanfrado (Shape/furo/ExtrudeGeometry); parte superior mais larga e perímetro originais mantidos. Dourado quente#f5ae2b com ambiente procedural256×128, reflexos largos e sem manchas escuras do metal sem ambiente. Textura de madeira gerada e nunca usada removida; liberar geometria/material/reflexão ao fechar.
- Sem mudança no roll.mjs, impulso, amortecimento, câmera, marcas, cores de feltro, RTP98% ou pagamentos. Ensaio de estreitar topo foi descartado por afetar planos de repouso; não reativar.
- Local: build preview, cenas dos três vilões com swipe/face/modal PASS; física original PASS em tests/dice-roll.test.mjs. Conferido dourado nos screenshots reais; smoke final integrado após recompor a física original. Guias VILOES-DADO/visual e painel atualizados.
- Próximo: confirmar workflow normal no Pages e dono avaliar moldura na Preview. Main permanece intacta; pendências anteriores de regras continuam registradas no lote1274063.

## Dados com cores vivas e RTP98% —08/12/2026
Basef9e8ca7 consumida. Só prévia; oficial/main e regras ativas de produção intactos.
- Feltro Tony#ff7a12, Ray#08ba66, Tucker#168eff, mesma paleta no Three.js/clearColor/fallback. Roughness0,86/sheen0,35/bump0,055 preservam fibras sem cinza dominante. Gesto, física, câmera, bordas e faces intactos. Guia VILOES-DADO atualizado.
- TARGET_RTP_V7=0,98; controlador usa a constante compartilhada e Firestore o equivalente inteiro980/1000. Tabela de pagamentos, pesos e direções não mudaram. v1–v6 preservados.
- Auditoria v7:11M giros seed472831; sete apostas fixas97,9896%; quatro estresses97,9214–98,0259%. Sem retorno≥100%. Relatórios completos em circus-economy-v7-{audit,stress}.json; reprodução em ECONOMIA.md. Legados v4/v5/v6 reexecutados por causa dos hashes compartilhados: valores numéricos iguais (datas/hashes atualizados, sem relaxar gates).
- Local: build preview PASS, história integrada dos três vilões/swipe/recibo/retorno ao modal PASS e screenshots dos três feltros conferidos. npm test:59/60 arquivos passaram; único fail foi spawnSync EPERM na sandbox em preview-ci-path; rerun desse arquivo com permissões adequadas PASS3/3. O build de produção também passou via tests/build.test.mjs. Node local24.19; CI usa22.23.3 conforme .nvmrc.
- Diagnóstico adicional: suíte completa de regras98/101; falhas preexistentes no spin Circus legado (limite1000 expressões), entrada ticket do Bounce e defesa v7 (limite1000). Defesa v7 reproduzida com firestore.rules originalf9e8ca7, antes de chegar à parte de orçamento; não causada pela meta980. Não anunciar suíte completa PASS nem promover ao oficial sem resolver isso. Novo teste financeiro dedicado PASS: verifica orçamento98%, débito real, replay único e rejeição de roubo forjado a97%.
- Próximo: confirmar publicação normal no Pages deste lote e dono avaliar cores. Main fica intacta; antes de qualquer promoção tratar as falhas preexistentes de regras acima.

## Painel alinhado à decisão de três posições —07/12/2026
Complemento do lote39c76c6: tarefa de cinco posições renomeada no painel para três completas, com rejeição do ensaio anterior explícita; nota de encaixe atualizada para fita plana/três posições. Só metadados e comentário CSS, sem comportamento adicional. Publicar esse complemento após confirmação do workflow39c76c6 para que o painel remoto também reflita a decisão. Próximo: dono testar3 posições na Preview; não reativar5 por ler tarefas antigas.

## Volta para três posições visíveis —07/12/2026
Baseb075529 consumida. Dono rejeitou5 posições e pediu voltar3. Apresentação ativa:3 fitas contínuas ×3 símbolos completos, sem pontas cortadas ou faixas escuras de não participantes.
- Mantidos largura até a borda, altura atual da máquina, posição dos controles/contadores/King/win, arte plana, proporções e tamanho visual dos símbolos, velocidade/desfoque, áudio e pagamentos. Três casas distribuídas na mesma janela física; grid/recibos continuam9.
- CSS: janela nativa283,5..667,5 (384 unidades); fitas/efeitosY1,047120418875 (=0,8376963351×480/384), compensação de origem67,015706808; papel/efeitos top283,5/height384. Compensação de arteY0,906122449 preserva aparência anterior. `.park-reel-edge` invisível; buffer lógico512 permanece só para animação, não reativar as pontas antigas. Sombra forte das pontas removida, apenas lip suave da moldura.
- Local: build PASS; runner integrado com servidor efêmero: circus_layout_browser.py PASS3 celulares/pulso/apagado; circus_symbols_browser.py PASS11×9; reel_fit_browser.py PASS5 formatos; circus_columns_browser.py PASS (linha/coluna/marcador/crédito). Screenshots work/preview-reel-fit-*.png conferidos. Testes de visibilidade atualizados para0 pontas visíveis, sem retirar verificações de casas travadas.
- Próximo: confirmar workflow normal desta versão e dono avaliar3 posições. Main intacta. Cinco posições foi tentativa rejeitada, não direção futura.

## Controles um pouco mais altos —07/12/2026
Base38f60c7 consumida (Pages confirmado). Dono achou o vão grande após baixar a máquina e pediu subir um pouco os botões. Só CSS: spin, +/− e contadores sobem20 unidades nativas juntos (~17,2px em390px); máquina/King/win/header permanecem exatamente iguais. Vão físico em390×844 passa de~57,9 para40,7px. Essa revisão substitui a orientação anterior de deixar controles imóveis. Conferido por comparação de retângulos e screenshot work/preview-controls-raised.png. Publicar só prévia pelo caminho rápido; main intacta. Próximo: dono avaliar respiro intermediário.

## Respiro acima dos controles: altura da linha vermelha —06/12/2026
Base79c7324 consumida (Pages confirmado). Dono marcou linha vermelha no print: encurtar máquina até perto dela e abrir espaço para botões inferiores. Controles DEVEM ficar onde estão.
- GabineteY1,11→0,98 (~11,7% mais baixo, cerca46px em390px), topo e larguraX1,214 preservados. Moldura termina perto da marca do print, sem deslocar King/win/carteira/engrenagem, spin, +/− e contadores.
- Para não achatar a arte, símbolos estáticos/móveis/metades/travados recebem scaleY1,1326530612 (=1,11/0,98) com origem central. Distância entre linhas diminui, tamanho/proporção visual dos símbolos preservados; alpha cabe na célula. Não alterar arquivos de imagem nem premiação.
- Clips de giros parciais usam4px do respiro interno (antes2) para impedir franja do blur em screenshots/escala menor. Janelas lógicas/PITCH, velocidade, áudio e recibos intactos.
- Local: build PASS; circus_symbols_browser.py PASS11×9, erro máximo0,0022; circus_layout_browser.py PASS3 celulares/pulso/apagado (faixa de vão atual45–85 unidades nativas no teste); reel_fit_browser.py PASS5 formatos, recortes≤0,001 e travas0. Screenshot work/preview-reel-fit-390-844.png conferido com o print do dono. Controles mantidos nos anchors anteriores.
- Próximo: confirmar workflow normal desta versão na prévia e dono avaliar respiro; main intacta. Não subir botões junto da máquina: justamente o objetivo agora é aumentar o vão.

## Moldura realmente encostada na tela —06/12/2026
Basec74f2ee consumida (Pages confirmado). Dono pediu zero fresta lateral. Só CSS: border-image-outset horizontal3px na moldura para compensar transparência interna da arte e arredondamento subpixel; pintura dourada alcança as bordas reais da tela. Não mexe no tamanho/posição de fitas, símbolos, altura, controles ou pulso. Conferido390×844: pixel0 e389 na lateral média são dourados RGB249/176/14 e202/130/10; screenshot work/preview-reel-frame-edge.png. Publicar só prévia pelo caminho rápido, main intacta. Próximo: dono avaliar união lateral.

## Janela mais baixa, pontas menores e largura até a tela —06/12/2026
Basecaa2239 consumida. Pedido: reduzir altura mostrando menos das linhas externas1/5 e expandir lateral até a borda.
- Só apresentação: gabineteX1,214/Y1,11; moldura em390px com~0,29px de margem, inteira visível. Janela útil480 em vez de512; recorta16 em cada ponta, expondo48/128 (3/8) de cada símbolo externo, mantém3 posições válidas completas e escala das artes.
- Âncora superior da moldura preservada; fitas/efeitos sobem13,40314136 unidades antes da escala para compensar recorte superior. Papel/efeitos têm top235,5 e altura480; fita física permanece512 e clips lógicos de travas intactos. Recorte externo comum de235,5 a715,5. Gradiente contínuo original preservado com pseudo512 deslocado−16. Altura da moldura415,59424084 e fundo408,09424084; spin/+/−/contadores sobem29,755 para manter vão.
- Local: screenshot natural390/320 conferido,9 símbolos dentro, laterais não cortadas. Build PASS; circus_layout_browser.py PASS3 celulares/pulso/apagado; reel_fit_browser.py PASS5 formatos, recortes/fita erro≤0,005 e travas0. Apenas faixa de alcance do spin no teste ajustada para65–80% da tela, pois a máquina menor sobe controles; não alterar regra de jogo.
- Próximo: publicar na prévia pelo workflow normal e confirmar sucesso antes de mandar link; dono avaliar recorte/largura. Main intacta, sem mudanças financeiras ou áudio.

## Fitas mais largas —06/12/2026
Based2f3f5d consumida. Só CSS: gabinete scaleX1,19→1,20 (Y1,11 mantido); fitas e colunas de efeitos scaleX0,936→0,95 (Y0,8376963351 mantido), compensaçãoX−0,791667 para centrar dentro da moldura. Em390px cada fita120,70→123,53px, sem mudar altura; moldura com~2,53px de margem externa. Sombra, metades, símbolos e efeitos acompanham a mesma transformação. Conferência local de largura/altura, contenção na moldura e alinhamento papel/efeitos PASS; screenshot work/preview-reel-wider.png conferido. Publicar só prévia pelo caminho rápido; main intacta. Próximo: dono avaliar largura.

## Pontas mais escuras, transição suave preservada —06/12/2026
Baseeeafa5c consumida. Pedido: escurecer mais. Só opacidades no mesmo degradê0/5/10/13/16% espelhado; extremo35→55%, restante proporcional, centro transparente. Sem recuperar corte marcado. Conferido no screenshot local work/preview-reel-edge-shade-darker.png. Publicar apenas prévia pelo caminho rápido, main intacta. Próximo: dono avaliar intensidade.

## Sombra das metades suavizada —06/12/2026
Base335de66 consumida (Pages confirmado). Dono aprovou escurecer as pontas, rejeitou a divisão marcada. Só CSS: reduz opacidade máxima de48% para35% e troca o corte11→12,5% por degradê contínuo em0/5/10/13/16%, espelhado embaixo. Desaparece gradualmente, sem faixa ou fronteira visível; centro claro. Conferido por screenshot local work/preview-reel-edge-shade-soft.png. Prévia pelo caminho rápido; main intacta. Próximo: dono avaliar suavidade, preservar fita lisa.

## Metades fora da trinca escurecidas —06/12/2026
Basebb9eccb consumida (Pages confirmado). Só CSS: sombra nas primeiras/últimas64 unidades de cada fita (12,5% de512), com transição curta terminando na borda das3 casas válidas. Não escurece o centro; vale igualmente no repouso/giro/travas porque fica na coluna fixa de efeitos. Fita continua lisa. Conferência visual390×844 por CSS aplicado na prévia local; screenshot work/preview-reel-edge-shade.png. Publicar caminho rápido na prévia; main intacta. Próximo: dono conferir distinção das metades e3 posições premiáveis.

## Direção corrigida: fita lisa —06/12/2026
Baseba6d1de consumida (Pages confirmado). Dono rejeitou o ensaio de curva: os assets não acompanhavam o rolo, prefere fita lisa.
- Somente CSS: sem perspectiva/rotação/scaleY nas células paradas, móveis, metades e travadas; animação de prêmio da própria arte preservada. Papel contínuo creme plano, sem sombra de cilindro ou máscara arredondada nos efeitos; pequenas sombras de encaixe junto à moldura.
- Mantidos tamanho aprovado,5 posições (3 válidas+2 metades), normalização das artes, recorte das casas travadas, velocidade/desfoque de giro, som e matemática. Curvas legadas ficam visualmente desativadas pelo CSS; não reativar por engano em nova geração.
- Verificações locais: build; comparação11 artes×9 posições; fit/redução dos cortes em3 celulares, paisagem e tablet. Prints em work/preview-reel-fit-*.png. Publicar apenas prévia pelo caminho rápido, confirmar Pages antes de anunciar. Main intacta.
- Próximo: dono avaliar a fita plana no celular; polir só o feedback, sem voltar ao cilindro anterior. Remoção do código legado de curva pode ficar para um lote técnico posterior se essa direção for mantida.

## Complemento visual: coroa da grade de abertura —06/12/2026
O grid inicial ainda contém ID7 legado, fora das11 artes sorteadas atuais; sua arte aparecia sem normalização e maior que a coroa6. Compatibilidade só em spin-v7.css aplica o mesmo material/tamanho/clipe da coroa6 ao7 dessa abertura. Não muda grid, recibos, PAYS ou chances, nem reativa7 nas fitas. Fonte inicial preservada. Comparação no navegador: background/size/position/clip/dimensões idênticos entre6/7; screenshot work/preview-reel-fit-opening-crown.png conferido. Publicar CSS pelo caminho rápido após sucesso do lote principal71c8ef6. Próximo: dono revisar a prévia final; main intacta.

## Encaixe dos rolos em todas as posições/visualizações —06/12/2026
Basec725370 consumida; pedido de revisão do rolo parado, giro, recortes e modos de visualização, sem mudar tamanho aprovado/matemática.
- Diagnóstico Codex: metades estáticas sem a curvatura da fita causavam mudança de geometria; preview inferior usava spin da casa superior; filme ocupava a coluna inteira mesmo quando só uma casa girava; células travadas cobriam isso com papel antigo por casa, gerando remendos retangulares.
- Corrigido: metades com tile126×128, arte deslocada2px, curvatura±15°/scale0,96 e recorte64 igual à fita; preview inferior depende da própria casa inferior. CSS:has esconde somente a ponta realmente pertencente à fita móvel. Sombra contínua nas colunas de efeito serve repouso/giro/trava.
- `movingWindows` calcula união das faixas móveis por coluna, incluindo só as metades das pontas móveis. ClipPath aplicado ao host DEPOIS do blur impede vazamento sobre casas travadas; usa2px do respiro interno nas fronteiras para evitar franjas de antialias. Removido papel por casa travada; material da coluna permanece contínuo, sem alterar efeitos de prêmio/defesa.
- Local: build PASS, unidade de fita PASS (todos os subconjuntos de linhas); circus_symbols_browser.py PASS11 artes×9 posições, pixel máximo0,18 no comparativo de símbolos. Novo reel_fit_browser.py compara recortes/fita e casas travadas em320×740,390×844,412×915,844×390 e768×1024; screenshots work/preview-reel-fit-* inspecionados. Fixture fixa a iluminação para não medir a transição da introdução; recortes/fita com erro≤0,082/255 e casas travadas com erro0 nos5 formatos (limites1,5/0,1 respectivamente).
- CI47694898280: todos os testes existentes passaram; teste novo não iniciou por PIL ausente no runner. Corrigido somente o teste para comparar PNGs via Canvas nativo, como a auditoria compartilhada, sem instalar dependências nem alterar limites. Nova publicação normal após essa correção.
- Próximo: confirmar workflow Pages deste commit e dono revisar no celular; main intacta. Forma/tamanho da máquina, velocidade, áudio, grid9 e pagamentos preservados. Referência e testes compartilhados em SIMBOLOS-ROLOS/skill/painel; não recolocar os retalhos de papel antigos.

## Giro mais cheio e desfoque vertical —06/12/2026
Base3dcfec7 consumida (Pages anterior confirmado). Dono pediu giro próximo ao Fortune Tiger: fita girava pouco e cada posição permanecia legível demais.
- Referências: print do Fortune Tiger já fornecido pelo dono e descrição pública de giro→desfoque→parada https://askspinner.com/ph/casino-games/fortune-tiger-pg-soft (seção Ordinary Spin). Vídeo oficial https://www.youtube.com/watch?v=EdBYVZRUtZY localizado, mas inacessível nesta sessão; não afirmar análise quadro a quadro. Não importar arte/som externo.
- Movimento: velocidade cruzeiro1,24→3,35px/ms, aceleração650→180ms; turbo conserva fator1,35 e spT0,6. Os horários solicitados de parada, callbacks, resultado/recibo e áudio continuam os existentes. Primeiro/último rolo passam26/59 símbolos (turbo21/48), sem prolongar artificialmente a rodada.
- Desfoque direcional via SVG feGaussianBlur (horizontal0,35; vertical proporcional à velocidade, teto20). Janela intermediária recortada126×512 filtra apenas os símbolos visíveis, evitando textura GPU da fita inteira; moldura/papel/King/controles nunca filtrados. Nitidez volta progressivamente ao desacelerar, abaixo0,25px/ms filtro desligado. SVG/host removidos ao parar/interromper. Sem rastros novos no repouso ou halo em volta da máquina.
- Local: build PASS, reel-tape.test.cjs PASS; novo reel_motion_browser.py PASS normal+turbo, giro real, deslocamento≥12 símbolos, filtro apenas nas3 janelas, grid final igual ao confirmado,9 casas, limpeza integral e zero erros. Prints work/preview-reel-{streak,crisp}-{0,1}.png inspecionados. Novo teste incluído no workflow normal; não rodar auditoria financeira, pois não houve mudança financeira.
- Próximo: confirmar publicação Pages deste commit e dono avaliar sensação em movimento no celular. Main intacta. Não confundir inspiração de motion com alteração de chances/pagamentos ou reprodução exata do vídeo não acessível.

## Ajuste de proporção da máquina —06/12/2026
Basec080ef8 (Pages confirmado com sucesso). Dono pediu mais largura e um pouco menos de altura: somente CSS, gabinete scale(1.19,1.11) em vez de1.17 uniforme; âncora superior preservada e spin/+/−/contadores sobem26,55 unidades para manter o vão. Mantém3 linhas completas e2 metades. Margem em390px passa de~7px para~4px; altura reduz~5%. Sem mudança de regra/fit/símbolos. Publicar só prévia pelo caminho rápido. Próximo: dono avaliar proporção; main intacta.

## Máquina ampliada sem banner, três linhas + duas meias posições —06/12/2026
Base2a4bd46 consumida; somente prévia, main intacta. Pedido: retirar banner, máquina quase nas laterais e5 posições por rolo, sendo3 válidas e2 cortadas ao meio.
- Banner desativado em ui/banner.js: não cria placeholder nem reserva60px; KingRicoViewport usa altura integral. Script/arquivo mantidos por compatibilidade das rotas.
- Palco Circus453×960 (antes802); fit e área segura usam altura nova. Gabinete escala1,17, moldura mais alta e controles/contadores reposicionados juntos. Em390px, margens laterais~7px. Win/King preservam âncoras nativas; quadro cabe em320×740,390×844 e412×915.
- Cada fita contínua tem viewport512/PITCH128: meia posição em cima, três completas centrais, meia embaixo. Somente as9 casas centrais continuam no grid/recibo/pagamentos. Prévias vizinhas decorativas usam o mesmo mapping/arte, sem data-sym/halo ou prêmio. Identidades das pontas concordam na fita e no repouso; -1 de casas vazias permanece vazio, ID inicial legado7 tem vizinho válido. Papel, escurecimento/dourado, antecipação, divisórias e linhas acompanhando a extensão; pulso já mede moldura real.
- Local: build:preview PASS; reel-tape.test.cjs PASS incluindo vizinhos; circus_layout_browser.py PASS3 celulares com pulso/apagado; circus_symbols_browser.py PASS11 artes×9 posições, parado/giro/travado, erro máximo0,21px. Giro real3 fitas/retorno às9 casas conferido. Screenshots work/reels-{before,after,moving}.png e preview-layout-*.
- Próximo: confirmar Pages normal deste commit e dono avaliar layout no celular. Sem mudança financeira/RTP/chances. Não aplicar na main sem pedido.

## Mostrador win: troca autorizada na prévia —01/12/2026
Substituído somente o conteúdo de assets/machine/prize-v2.webp pela arte de aro fino aprovada (prize-thin-draft.png), nas mesmas dimensões2172×724. Referências, CSS, tamanho e posição intactos. Pedido explícito: sem testes locais; publicação Pages pelo caminho rápido normal. Main intacta. Próximo: dono conferir a arte aplicada na Preview; confirmar sucesso do workflow antes de anunciar publicação.

## Mostrador win: borda fina — proposta 01/12/2026
Pedido: mesma placa atual, só borda dourada mais fina. Fonte prize-v2.webp; candidato assets/machine/prize-thin-draft.png gerado e mostrado no chat, centro creme/formato mantidos e aro reduzido. Não aplicado no jogo nem publicado; aguardar avaliação da arte. Próximo: se aprovado, exportar WebP e substituir referência preservando encaixe atual.

## Roleta: viewport inteiro e transição tipo vilões —01/12/2026
Base c3566d0 consumida (inclui ajustes do Claude na roleta e no dado, preservados). Pedido: roleta ainda não preenche tela cheia; ida/volta devem seguir linguagem dos vilões.
- Feito: região park-wheel-scene em portal no body, fixed/inset0, fundo teatral interno cobrindo mesmo viewport, layout responsivo retrato/paisagem e ResizeObserver pelo tamanho real. Não há fundo separado atrás do jogo nem painel preso à escala453px.
- Entrada: ícone da roleta cresce do contador até cobrir diagonal×1,4 (sem giro extra), depois revela cena. Volta: disco da cor sorteada cobre diagonal×1,25; troca de cenário ocorre sob cobertura, depois disco encolhe até o win real. Uma cronologia substitui o trecho duplicado improvisado em index.js. Gabinete retorna só por opacidade, preserva transform original; alvo não é mais medido fora da tela por translate(-920px). Movimento reduzido usa dissolução/voo curto sem zoom amplo.
- Estado/limpeza: jogo fica inert enquanto cena ativa; contadores recebem marcador de visibilidade independente de hierarquia, sem deslocar coordenadas. Imagens/observer/animações/marcadores/inert removidos na saída/pagehide; foco anterior preservado. Raiz da roleta é reconhecida como área de jogo pela tela cheia Android (primeiro toque real também funciona ao retomar bônus).
- Testes locais PASS: wheel_scene_browser.py em320×740,390×844 com fullscreen nativo e844×390 reduzido; cobre todo viewport, troca sob círculo opaco, chegada ao win<1px e nenhuma sobra/inert. preview_motion_browser.py normal+reduzido PASS: entrada, swipe/giro, recebimento/voos, saldo retido até voo final e crédito uma vez. wheel_color_browser.py PASS (rosa/verde/azul); fullscreen.test.cjs5/5. Build PASS, screenshots work/preview-wheel-fullscreen-{320,390,844}.png conferidos. Os testes atualizados removem expectativas antigas de deslizar para a direita e largura fixa374; não alteram regra financeira.
- CI inicial46557462617: todos os navegadores passaram salvo circus_v6_browser.py, que limpava localStorage e tentava clicar no picker atrás da roleta ainda aberta. Corrigido só o teste: reload+ready após limpar fixture, antes do picker. Regressão v6 local PASS sem erros/404; nova publicação normal com a correção.
- Sem mudança de RTP, chances, pagamentos, ordem de crédito ou arquivos cloud. Fontes/decisões/testes compartilhados; painel atualizado. Publicar via workflow normal deste commit, confirmar Actions antes de mandar Preview. Main intacta.
- Próximo exato: dono avaliar no celular a cobertura/entrada/volta desta versão; ajustar só feedback visual. Não reintroduzir cordas, pan lateral ou fundo separado como se fossem direção atual. Pendência do King novo/tromba continua separada.

## Saldo e engrenagem mais baixos em tela cheia —30/11
Dono achou saldo/engrenagem altos após esconder barra do Android. Somente essas duas peças recebem translateY18 unidades nativas em spin-v7.css, escopado ao Circus. Herói, win, máquina, controles e medalhão de vídeo mantêm posição. Conferido no Chromium com UA Android após entrada real em fullscreen: saldo/engrenagem descem15,50px físicos em390px de largura; King, win, máquina e vídeo deslocam0px. Screenshot local conferido. Build PASS; ajuste CSS para publicar pelo caminho rápido, main intacta.
Próximo: dono conferir respiro do cabeçalho na Preview. Animação do novo King/tromba ao olhar moeda continua tarefa separada.

## Android sem barra de hora/bateria —30/11
Pedido: comportamento de jogo em tela cheia no celular. Produto atual é PWA/site, não APK.
- Manifesto agora fullscreen + fallback standalone. App-shell reconhece lançamento fullscreen como instalado, sem confundir tela cheia de uma aba com instalação. Primeiro clique REAL na área do jogo Android pede requestFullscreen({navigationUI:'hide'}); sem toque sintético, sem interceptar login/links/diálogos/cabeçalho/menu. Saída respeitada, sem reentrada repetida; rejeição não quebra jogo e menu permite tentativa explícita também na PWA antiga.
- Achado: build:preview substituía app-shell por arquivo vazio. Agora usa fonte real com KING_RICO_PREVIEW_APP=true; sem instalar e sem service worker, carteira fictícia preservada. URL do módulo leva revisão por hash para furar cache do stub antigo.
- Validação local: cinco testes do shell PASS (gesto, recusa, saída, standalone antiga, ausência de SW/install na prévia), navegador real com UA Android PASS usando API nativa do Chromium e gesto confiável. Build PASS. Expectativas do manifesto no teste legado atualizadas; teste mobile incluído no workflow Pages. Não alegar inspeção da barra física de um Android: a verificação local comprova API/fluxo, não screenshot do SO.
- Documentação: ANDROID.md e INSTALAR-NO-CELULAR.md. Publicar via workflow normal da prévia deste commit e confirmar sucesso antes de mandar link. Main/oficial não alterados.
- Publicação f4fd198 confirmada: Pages46331973147 SUCCESS, incluindo testes e verificação pública de deploy. Checkpoint seguinte preserva o estado instalado quando uma PWA antiga entra na API fullscreen (display-mode deixa de ser standalone); cinco testes unitários PASS. Esse pequeno ajuste de classificação fica compartilhado para o próximo lote, sem repetir deploy; não muda o comportamento de tela cheia já disponível na prévia. Main intacta.
- Próximo: dono abrir Preview no Android e tocar no jogo; confirmar sumiço da barra. Em instalação antiga, primeiro clique ou opção Tela cheia; novas instalações pedem fullscreen ao abrir. Pendência de animação do King/tromba é separada.

## Máquina e controles mais altos, herói fica — 30/11
Pedido mais recente substitui descer herói: subir máquina e botões para encostar visualmente no bloco de win/King. `--park-game-lift:10px` em spin-v7.css move gabinete inteiro (inclui rolos, linhas, sombras/pulso), spin, +/− e contadores juntos. King, win, saldo e vídeo mantidos. Mesmo vão máquina→spin. Transparência da arte do prêmio exige pequena sobreposição das caixas para encostar as bordas visíveis.
Conferido: teste circus_layout_browser.py PASS em320×740,390×844 e412×915, incluindo pulso que segue frame real, apagado e alinhamento dos rolos. Build PASS; screenshot visual conferido. Publicação pelo workflow normal deste commit; main intacta. Próximo: dono avaliar o encaixe na Preview; pendência de animação do novo King/tromba ao olhar moeda continua separada.

## Direção corrigida: novo King, movimento oficial; teste sem nuvem — 29/11
Dono esclareceu: a tromba desalinha QUANDO OLHA PARA A MOEDA NA MÃO. Quer as animações corretas COM O KING NOVO; as oficiais são referência de movimento, não pedido para substituir a identidade pelo antigo. Pedido imediato e separado: só tirar a nuvem atrás do personagem para testar.
- Desativado o checkpoint de restauração638985e ANTES de publicar; runtime retorna exatamente à base publicada2875573 (v3), preservando ajuste do colega em games/villain-dice/roll.mjs. O acervo oficial99be039 e seus hashes continuam como referência em official-animation-restoration/manifest.json e no Git. Não confundir referência/ensaio com personagem ativo.
- Feito neste lote: apenas camada sym-candy.webp dentro de .park-mascot oculta por CSS. Runtime do King novo e posições preservados. Conferência local por navegador; publicar caminho visual rápido e confirmar Actions antes de mandar link.
- Depois do teste da nuvem: refazer movimento do NOVO King com a cabeça acompanhando o olhar, usando a sequência oficial coinHold→coinToss→coinLook→coinLowerA e hope→look como estudo. Localizar salto de tromba ao olhar a moeda, sem reeditar todo o herói nem prometer que só mudar olhos reproduz movimento da cabeça.

## King Rico violeta v3 animado no jogo — 29/11/2026
Código de animação: commit9a4bcc9. Aceite do dono: “E é esse cara msm kk. Anima ele pro jogo”, sobre `reference-violet-v3/turnaround-three-views-profile-tusk.png`. Derivados para avaliar movimento; main permanece intacta.
- Feito: 12 poses frontais + piloto de perfil, fontes `art-source/king-rico/poses-v3/`, sprites512 em `assets/king-rico/violet-v3/` (~678KiB total), exportador reproduzível e hashes referência→folhas→WebP. Sem sobrescrever fw6/v2.
- Ambos os consumidores KingRico/King Rico usam mesma animação desenhada/dissolução opaca, neutro imóvel, 2 piscadas+wink, olhar baixo até último rolo, alegria curta+hold até moedas/especiais terminarem, lamento480ms, alerta sustentado na cena dos vilões. Novo giro troca reação sem esperar; sem timer de idle roubando outra cena. Redução de movimento respeitada, aba oculta pausa apresentação.
- Retirada a imagem parada de teste em spin-v7.css; escala1,50 fica no registro externo, movimento separado na camada interna. Avião usa mesma família nos cues de embarque existentes, piloto voltado ao nariz; pagamentos e sons não alterados.
- Teste focado `tests/king_reactions_browser.py` PASS no navegador real (giro aceito, revelação de prêmio, alerta sem corte após3,6s, interrupção, duas piscadas+wink). Testes unitários do player PASS; build e sintaxe PASS. Regressão completa do avião PASS:390/320/redução/erro de imagem e voo espacial. Primeiro ensaio foi interrompido por build simultâneo (evitar repetir isso), nova execução completa passou. npm test303/303 PASS. Script do navegador incluído na suíte Pages.
- Documentação atual: docs/personagens/king-rico/README.md; painel p-king-v2-game-poses atualizado. Publicado na prévia: workflow Pages46317405337 SUCCESS, código9a4bcc916c774e191dc9232973850ceee2ffe704. Todos os navegadores do runner e as verificações públicas do deploy passaram. Acesso HTTP direto adicional desta VM foi bloqueado pelo proxy403; confirmação pública vem do job de deploy, que verificou rotas e HTML do mesmo commit. Oficial/main intactos.
- Próximo passo exato: avaliar no celular a estética/ritmo das novas reações pelo link único Preview, ajustar somente derivações rejeitadas e seus tempos. Não promover para main sem pedido. Cada modelo deve ler este registro e preservar a referência aceita; geração não promete anatomia/cores100% idênticas em poses novas.

## Presa de perfil voltada para frente
A pedido do dono, gerada revisão localizada da presa no perfil: `art-source/king-rico/reference-violet-v3/turnaround-three-views-profile-tusk.png`. Ponta projeta na direção do rosto, com curva suave para cima. Mostrada para avaliação, sem aplicação no jogo. Próximo: consumir feedback desta revisão.

## Três vistas regeneradas a pedido do dono
Dono ainda viu roxo na menor joia direita e pediu gerar as três vistas novamente. Nova prancha `art-source/king-rico/reference-violet-v3/turnaround-three-views-regenerated.png`, usando frontal, prancha da coroa e cetro ampliado como referências; mostrada sem aplicação no jogo. Aguardando avaliação, sem declarar consistência aprovada. Próximo: consumir feedback desta nova prancha.

## Joia rosa inferior corrigida e conferida
Gerado primeiro cetro ampliado correto (`reference-violet-v3/scepter-gems-color-reference.png`) e usado como referência na geração das três vistas (`turnaround-front-profile-back.png`). Conferência ampliada: inferior direita rosa na frente e costas; esquerda segue roxa. RGB de controle: frente rosa (219,16,181), costas rosa (221,21,130), frente roxa (175,21,215). Sem edição manual de pixels. Composição mostrada, ainda sujeita à aprovação do dono; sem alteração no jogo. Próximo: consumir feedback e congelar referências aceitas para kit fixo.

## Consistência das joias do cetro
Dono apontou joia inferior da coluna rosa indevidamente roxa. Regra no manifesto: coluna esquerda toda roxa, centro verde, direita toda rosa inclusive menor inferior. Nova tentativa localizada exibida em `reference-violet-v3/turnaround-front-profile-back.png`; conferir em ampliação antes de aprovar, sem presumir fidelidade automática do gerador. Original preservado com sufixo before-pink-fix. Nenhuma mudança no jogo.

## King Rico: frente, perfil e costas
Dono aprovou a prancha de coroa `crown-turnaround-study.png`. Gerada e exibida `art-source/king-rico/reference-violet-v3/turnaround-front-profile-back.png` usando frente, corpos laterais/traseiro e coroa como referências. A nova composição ainda aguarda avaliação; conferir detalhes da coroa e paleta antes de congelar como modelo. Nenhuma aplicação no jogo. Próximo: consumir feedback das três vistas.

## Estudo de coroa: frente, perfil e costas
Após rejeição das coroas aplicadas, dono pediu resolver só o objeto. Prancha `art-source/king-rico/reference-violet-v3/crown-turnaround-study.png`, baseada na frontal `front.png`, exibida e aguardando avaliação. Nenhuma aplicação no personagem/jogo. Próximo: consumir feedback da prancha; não tratar versões anteriores como geometria aprovada.

## Coroa traseira aplicada ao turnaround
Dono aprovou o estudo isolado `crown-rear-study.png` e pediu colocá-lo na cabeça. `art-source/king-rico/reference-violet-v3/turnaround.png` atualizado e exibido; composição aguardando avaliação. Anterior preservado como `turnaround-rear-crown-v3.png`. Nenhuma alteração no jogo. Próximo: consumir feedback do turnaround e continuar o kit de partes fixas.

## Estudo isolado da coroa traseira
Dono rejeitou novamente a coroa no turnaround. `art-source/king-rico/reference-violet-v3/crown-rear-study.png` mostra apenas a coroa: duas pontas próximas e três do arco distante, cinco ao total. Exibido para avaliação, ainda não aprovado nem aplicado. Próximo: consumir feedback antes de atualizar o turnaround.

## Coroa traseira: revisão de espaçamento pendente
Nova imagem em `art-source/king-rico/reference-violet-v3/turnaround.png`; anterior preservada como `turnaround-rear-crown-v2.png`. Dono rejeitou duas pontas muito separadas e três agrupadas. Nova tentativa exibida, ainda sem aprovação; conferir leitura de 2 pontas traseiras e 3 dianteiras antes de congelar geometria. Nenhuma alteração no jogo. Próximo passo: consumir feedback da arte.

## Referências violeta v3: laterais/costas e coroa de 5 pontas
Frente com pose/presas v8 e cores corrigidas aceita; fonte front.png em art-source/king-rico/reference-violet-v3. Dono disse que laterais/costas estão corretas, exceto coroa: 5 pontas ao total, 3 na frente e 2 atrás. turnaround.png mostra correção só na coroa traseira; original preservado como turnaround-rear-crown-v1.png, hashes no manifesto. Correção final de coroa ainda sujeita ao feedback, sem aplicar ao jogo/editor. Próximo: consumir feedback e usar essas referências para continuar kit fixo, não gerar novamente personagem por pose.

## Editor de boca/presas: o dono posiciona manualmente — Codex, 29/11/2026
Base bf30525. Pedido: arte frontal original com controles arrastáveis para boca e presas. Fonte PRIMEIRA frontal (rejected-tusks-v1, nome histórico preservado), não a v10; caminho/hash explícitos. Nenhuma troca no jogo/mestre.
- Fontes em art-source/king-rico/face-position; Canvas2D com recortes fixos, pele reparada por clean plate só nas pegadas antigas; tromba fixa, presas em primeiro plano. Arrastar mouse/toque, separar presas, afastamento, números, tamanho/ângulo, undo/reset/original, zoom. JSON salva/restaura/importa com hashes/limites e copia para chat; PNG alfa sem pontos.
- Rota autoral /king-rico-2d/rosto/ pelo build:preview; pacote autossuficiente. Link no estúdio anterior. Workflow confirma HEAD e revisão pública exata após deploy, sem mudar produção.
- Testes focados PASS, também na rota empacotada: fonte idêntica em zero, mouse/toque/teclado, presas independentes, undo, persistência/JSON, rejeição de outra arte e PNG alfa. Build e checker de66 scripts PASS. Relatório em browser-report.json; conferir workflow antes de dizer publicado. Movimentos grandes podem precisar retoque de sombras; é estudo manual de posições, NÃO kit corporal final nem nova anatomia aprovada.
- Próximo exato: dono ajustar e enviar JSON/valores; qualquer colega importa no MESMO editor/fontes e exporta. Não regenerar personagem para aplicar posições. Só depois de fechar anatomia continuar kit/expressões do plano.

## Neutro v10: presas quase na tromba e boca mais baixa
Pedido MAIS RECENTE substitui afastamento lateral: quase encostar presas na tromba, deixando pequena folga; descer um pouco linha da boca. Candidato cheek-tusks-v10.png mostrado no chat, fonte/hash em neutral-front-draft. Tromba preservada. Ainda em avaliação; não aplicar ao jogo nem chamar de kit pronto. Próximo: feedback da anatomia v10 e retomada do kit após fechar base.

## Neutro: encaixe lateral das presas v9 — Codex, 29/11/2026
Dono pediu mover mais para o lado o ENCAIXE das presas. Candidato cheek-tusks-v9.png deriva de v8 com raízes mais laterais; tromba anterior curva para o lado preservada. Fonte/hash no neutral-front-draft; em avaliação, não aplicado/aprovado. Kit fixo segue pendente de fechar anatomia. Próximo: feedback do encaixe v9.

## Correção do dono: curva FRONTAL é das presas, não da tromba — v8
Dono corrigiu a própria mensagem: tromba anterior (v6, curva para o lado) estava certa. Não centralizar tromba como v7. Presas devem ser CURVAS vistas de frente e cada uma poucos pixels mais para fora. cheek-tusks-v8.png usa v6 como referência; candidata mostrada, em avaliação. Fonte/hash no neutral-front-draft. Nenhuma troca no jogo. Próximo: feedback desta anatomia antes de retomar kit fixo pendente.

## Neutro: simetria das presas e tromba frontal (v7) — Codex, 29/11/2026
Dono percebeu presa direita mais próxima da tromba e esclareceu: tromba curvada, mas VISTA DE FRENTE. Candidato cheek-tusks-v7.png com presas alinhadas e ponta da tromba centralizada em perspectiva frontal; fonte/hash compartilhados em neutral-front-draft. Em avaliação, não aprovado/aplicado. Próximo: feedback da anatomia; só após fechar base continuar kit fixo, ainda pendente.

## Neutro: presas retas para frente (v6) — Codex, 29/11/2026
Dono esclareceu que as presas devem apontar RETAS PARA FRENTE, não curvar para cima. Candidato cheek-tusks-v6.png com encurtamento em perspectiva frontal; fonte/hash em neutral-front-draft. Em avaliação, não aprovado/aplicado. Próximo: feedback da projeção e retomada do kit de peças após fechar a base; ainda não há kit final nem novas expressões prontas.

## Neutro: presas v5 — Codex, 29/11/2026
Dono corrigiu v3 (muito para fora), depois pediu poucos pixels para cima/dentro e presas projetadas mais para frente. Fontes v4/v5 e hashes em art-source/king-rico/neutral-front-draft; atual cheek-tusks-v5.png, EM AVALIAÇÃO. Não aplicar ao jogo nem promover a mestre por silêncio. Kit de peças fixas continua objetivo ativo após resolver anatomia; ainda não produzido. Próximo: consumir feedback desta v5 e então continuar montagem fixa neutra antes de gerar expressões.

## King Rico: neutro frontal em revisão anatômica — Codex, 29/11/2026
Objetivo ativo do dono: preparar kit de peças fixas/cores/posições para Claude e Gemini continuarem sem redesenho a cada pose. A pose neutra precisava ser definida primeiro.
- Primeira frente rejeitada: posição/encaixe das presas. v2 aproximou presas da boca, mas dono corrigiu: devem ficar MAIS ALTAS e MAIS PARA FORA, na maçã do rosto. v3 mostrada no chat em art-source/king-rico/neutral-front-draft/cheek-tusks-v3.png; versões anteriores e hashes preservados.
- v3 é candidata EM AVALIAÇÃO, não mestre aprovada. Não substituir approved-master-v2, editor ou arte atualmente no jogo por silêncio. Nenhuma alteração de runtime/publicação.
- Etapa de produção de expressões foi interrompida pelo dono enquanto ajustava presas; chamadas de blink/watch abortadas não geraram arquivos locais. Não anunciar olhos/pálpebras/bocas/kit prontos: ainda NÃO estão preparados.
- Próximo exato: consumir feedback do encaixe v3; manter posição neutra frontal/pequeno sorriso. Quando a anatomia estiver resolvida, preparar máscaras/peças fixas de corpo/capa/coroa/cetro/face e demonstrar montagem neutra reprodutível; só então variantes de olhos/bocas e animações do PLANO-REACOES. Fidelidade por reutilização de fontes fixas, nunca prometer 100% por novas gerações.

## King Rico: plano de reações ligadas ao jogo — Codex, 29/11/2026
Base 2e162d3. Dono pediu pensar nos tempos antes de produzir animações. Plano em docs/personagens/king-rico/PLANO-REACOES.md: repouso com 2 piscadas + wink, olhar para rolos durante giro, alegria proporcional, lamento breve, susto de vilão e continuidade no avião.
- Inspecionados gatilhos reais e tempos atuais: retorno idle independente 2200/3400ms pode concorrer com nova reação; avião usa 1500ms aproximação +1100ms embarque. Plano propõe controle único e cancelamento por rodada/cena, dirigido por eventos visíveis.
- Não alterou runtime, arte, sons, pagamentos ou prévia. Tempos propostos, ainda sem prova em movimento.
- Próximo exato: começar pela etapa 1 (neutro/piscada/wink/olhar baixo e interrupção por spin); validar consistência antes de produzir comemorações e perfil. Manter proposta estática/escala atuais até integrar a nova etapa.

## Folga lateral e King em +50% — Codex, 29/11/2026
Base 1ff4ca6, preservando mudanças dos colegas na prévia. Pedido do dono: saldo levemente afastado da esquerda (4→8px nativos); King com escala 1,50 em vez de 1,55. Altura intermediária do saldo, deslocamento vertical do King e restante da tela mantidos. Só CSS na prévia; confirmar Actions antes de anunciar. Próximo: dono avaliar espaçamento; oficial intacto.

## Prévia: saldo por link `?saldo=` — Antigravity/Gemini, 28/11/2026
Pedido do dono: saldo 999.999.999,99 na prévia. A carteira da prévia é local (localStorage), então foi criado
`/Preview?saldo=999999999.99` (aceita `999.999.999,99`): aplica uma vez por carregamento e persiste. `/Preview` agora repassa
a query para o Circus. Arquivos: `prototypes/circus-preview/{browser-wallet,model}.mjs`, `scripts/build-preview.mjs`, `docs/PARQUE.md`.
Conferido local: aplica e persiste após recarregar sem parâmetro. Sem efeito em produção/Firestore/matemática. Main intacta.

## Saldo: altura intermediária — Codex, 29/11/2026
Base 9ef15c2. Dono achou 29px fino demais: altura passa para 32,5px (meio entre 29 e 36); moeda 28,5px. Mantidos left 4px, texto e posições da tela. Só CSS na prévia; conferir publicação. Próximo: dono avaliar proporção. Oficial intacto.

## Saldo mais fino e à esquerda no Circus — Codex, 29/11/2026
Base 3daa61a. Dono não quer descer King ou tela; pediu diminuir altura do balão e aproximá-lo da borda esquerda para liberar a ponta da coroa.
- Override CSS só no Circus: left 18→4px, altura 36→29px, moeda 32→25px e padding lateral menor. Fonte/tamanho dos números e valor completo preservados. King, nuvem, prêmio, máquina e botões não mudam de posição. Header das outras telas intacto.
- Conferência 390/320 com 10.000.000,10, 100.000.000,10 e saldo curto. Publicar na prévia e confirmar workflow antes de anunciar URL. Main intacta.
- Próximo: dono avaliar folga da coroa com saldo longo; proposta estática do King continua temporária.

## King Rico: mais presença acima da máquina — Codex, 29/11/2026
Base 3b5b6ab. Dono pediu aumentar a proposta parada, usando Fortune Tiger como referência de presença.
- Só CSS no override temporário: escala 1,55x, origem superior explícita e deslocamento -20px; recorte inferior fica atrás do mostrador. Saldo, máquina, botão e nuvem não foram reposicionados. Fonte/mestre e biblioteca animada intactas.
- Conferência móvel 390/320; publicar só na prévia e confirmar Actions. Próximo: dono avaliar proporção; continua amostra estática, NÃO promover esse override para main.

## King Rico violeta vivo — amostra PARADA na prévia — Codex, 29/11/2026
Base 350d0f4. Dono pediu aplicar rapidamente a proposta simpática para ver o conjunto, sem produzir animações.
- Fonte em art-source/king-rico/direction-violet-warm/friendly-candidate.png; WebP 512px em assets/king-rico/royal-violet-friendly-preview.webp, alinhado no canvas usual.
- Override TEMPORÁRIO no fim de ui/park/spin-v7.css: mostra nova arte como fundo do body do mascote, oculta desenhos/moeda/sombra/anel, congela transformação. Biblioteca animada/master/editor preservados. Não é nova mestre aprovada.
- Só prévia. NÃO promover esse override para main como animação final. Próximo: feedback do dono sobre estética em contexto; se rejeitar, retirar somente o bloco CSS e preservar o candidato como histórico. Se aprovar, definir biblioteca derivada antes de voltar animações.
- Conferir workflow após push antes de anunciar URL atualizada. Oficial/Firebase intactos.

## Escudo: dourado padronizado com a roleta — Codex, 29/11/2026
Base 9107ecd, preservando ajustes dos colegas no dado. Dono apontou reflexos brancos localizados na borda do escudo que destoavam da roleta.
- Edição do PNG com referência direta wheel-symbol-v1: ouro contínuo, menos pontos de luz, centro ocre como na roleta. Caminhos ativos PNG/WebP mantidos; WebP RGBA 512px. Sem alteração de código, regras, layout, áudio ou fonte da roleta. Original em archive/assets/shield-gold-glints-2026-11-29/.
- Conferência visual nas 9 casas e circus_symbols_browser.py PASS (11 símbolos, escala, repouso/giro, máscara e efeitos). Troca visual na prévia; conferir o workflow do commit antes de anunciar. Não publicar main/Firebase. Próximo: dono avaliar escudo junto da roleta no jogo.
- Animações King Rico do commit d52aeb3 confirmadas publicadas: Pages run 46201855898 SUCCESS. Novas poses derivadas aguardam avaliação do dono; mestre intacta.

## King Rico v2 — animações do jogo adaptadas — Codex, 28/11/2026
Base `e24fe32`. Pedido: estudar as animações reais e refazê-las com o novo King Rico aprovado.
- Método confirmado: desenhos completos, poses alinhadas, dissolução opaca de 110ms e movimento global. Mantidos players/timings/sons do Circus e embarque do avião; não substituídos pelo rig de malha do editor.
- 24 poses frontais + piloto de perfil em `art-source/king-rico/poses-v2/`, derivados por GPT Image do mestre aprovado. PNG mestre/editor intactos. Estas NOVAS poses precisam de avaliação visual; o aceite do mestre não é aceite automático de cada desenho gerado nem garantia de reprodução 100%.
- Exportador com recorte/alinhamento/transparência/WebP; manifesto de fontes/hashes/aliases. Preservado caminho fw6 por compatibilidade; originais e piloto anterior em archive/characters/king-rico/fw6-before-approved-v2/. 43 nomes não significam 43 desenhos: intermediários reutilizam chaves declaradas no manifesto.
- Retarget da moeda nos DOIS players, contato e saída no mesmo ciclo; neutro registrado pelos pés desenhados (PNG tem margem transparente inferior). Cenas/sons/pagamentos intactos.
- Teste focado PASS: nove estados no Circus real, múltiplas fases de salto/aceno/dança, todas as imagens 1024px, zero erros JS/assets ausentes. Build e checker de 66 scripts PASS; regressão bigwin_flight_browser.py PASS (céu/espaço, embarque, retorno e contingência). Vídeo em poses-v2/motion-proof.mp4. Conferir workflow Pages deste commit antes de anunciar publicação. Main/Firebase não publicados nesta tarefa.
- Próximo exato: dono avaliar novos movimentos na /Preview, especialmente identidade/coroa/joias e passagem das poses; ajustes só na biblioteca derivada, não redesenhar o mestre aprovado. Fontes e documentação compartilhados para Claude/Gemini.

## Editor de poses manual + rota Pages — Codex, 28/11/2026
Base `e8df38e`; dono quer montar poses e abrir HTML no celular. Código/testes locais concluídos; push sem [skip ci] inicia publicação, CONFERIR Actions antes de declarar URL disponível.
- Rota separada `https://ric-lab.github.io/King-Rico/king-rico-2d/`; build-preview empacota HTML completo com PNG embutido. Produção/Firebase/main intactos. Workflow existente mantém toda bateria e verifica HTTP + revisão do HTML público do editor após deploy.
- `editor.js`: controles arrastáveis por mouse/toque, seleção e ângulo, posição/inclinação/escala do corpo, limites contra malha invertida, undo/redo/reset, PNG transparente sem pontos e JSON salvo/importável (SHA, limites, esquema, tamanho validados). Até 20 poses locais; arquivo baixado permite levar para outro aparelho.
- Arte v2 congelada intacta. Não gera novos desenhos ou partes ocultas. Movimentos frontais leves, sem perfil/braços elevados; piscada ruim removida. Nova seleção manual é visível, não só presets automáticos.
- Testes PASS: mouse/teclado/toque CDP, desfazer/refazer/reset, export alfa, JSON round-trip e negativos, animar/parar, viewport 390 sem overflow, zero erros JS/WebGL, repouso geométrico. Build-preview + base /King-Rico + checker de sintaxe e teste da rota final PASS. Relatório junto do editor.
- Próximo: usuário testar URL após workflow verde; refinar controles conforme feedback. Para poses maiores, criar peças ocultas/expressões aprovadas. Não tocar no oficial nesta tarefa.

## King Rico mestre 2D v2 APROVADO — Codex, 28/11/2026
Base `b16d48e`. Dono confirmou “Agora pronto, é esse”. Não gerar outra versão da arte.
- Fonte exata renomeada para `art-source/king-rico/rig2d/approved-master-v2.png`, 1189×1323 RGBA; SHA-256 `a1f293d49232a87126776bc66463eae1f596dd35b312871b1ea83a1a6d0fe3be`. Mestre v1 preservada como histórico.
- Manifesto, paleta medida, ficha canônica e referência HTML atualizados. Cor A azulada e coroa seguindo fw6 aprovadas; não voltar a glossy/olhos vítreos/joia gigante.
- Prova 2D agora usa v2; pivôs/máscaras retargetados e centros dos olhos medidos nesta fonte. Seletor compara atual vs v1 histórica. HTML empacotado e vídeo atualizados; nenhum redesenho do PNG.
- Testes focados: integridade da fonte/pixels/paleta, sintaxe JS, navegador (UV repouso, faces não invertidas, erros, layout móvel, troca de arte e pausa). Servidor efêmero nos scripts evita depender de processo antigo.
- Próximo: refinar movimentos frontais/expressões/partes ocultas conforme necessidade. Arte aprovada; não pedir novo aceite da mesma imagem. Não há integração/publicação no oficial, só fonte compartilhada [skip ci].

## King Rico A — coroa refeita a partir do asset do jogo — Codex, 28/11/2026
Dono rejeitou coroa com joia excessiva/forma alterada. Reconfirmado em Fortune Circus.dc.html que a arte ativa usa `assets/king-rico/fw6/master.webp`; usada como referência direta de coroa na geração.
Nova proposta `art-source/king-rico/rig2d/option-a-ingame-crown-candidate.png`, hash no manifesto, mostrada no chat e em avaliação. Não aplicada ao mestre, demo/rig ou jogo.
Próximo: feedback desta coroa; sem novos builds/testes de jogo para simples fonte de arte. Checkpoint [skip ci], main intacta.

## King Rico — A aceito com ressalva da coroa — Codex, 28/11/2026
Dono disse “É esse!” para o desenho/cor A, pedindo joia azul da coroa maior e bolas menores.
Proposta isolada em `art-source/king-rico/rig2d/option-a-crown-adjusted-candidate.png`, hash no manifesto; ajuste da coroa ainda em avaliação.
Não substituir fonte do rig ou mestre automaticamente. Sem deploy/main, checkpoint [skip ci]. Próximo: feedback da coroa antes de congelar nova fonte/pivôs.

## King Rico — cor A escolhida, roxinha corrigida — Codex, 28/11/2026
Dono escolheu A da comparação (roxo mais azulado), com correção da pequena joia inferior esquerda do cetro.
Board ABC e PNG isolado corrigido salvos em `art-source/king-rico/rig2d/`; caminhos/hash no manifesto.
Escolha de cor A confirmada; nova imagem corrigida mostrada no chat e ainda sujeita a feedback. Não promover a aprovada toda geometria de uma nova geração por silêncio.
PNG mestre anterior, controles do rig e jogo permanecem sem troca. Próximo: avaliar PNG corrigido antes de atualizar fonte/pivôs da prova 2D. Checkpoint [skip ci], sem deploy/main.

## King Rico — coroa menor e acabamento cartoon suave — Codex, 28/11/2026
Dono rejeitou proposta glossy anterior: coroa grande e vale da estranheza.
Nova arte mostrada no chat em `art-source/king-rico/rig2d/soft-cartoon-candidate.png`, hash no manifesto; ainda em avaliação.
Coroa reduzida, olhos/reflexos simplificados e acabamento suave, com fw6 como âncora de estilo. PNG mestre aprovado permanece intacto.
Nenhuma troca de fonte no rig/demo ou no jogo; a opção glossy da prova 2D ainda é a tentativa anterior, NÃO esta nova imagem.
Próximo: consumir feedback visual antes de trocar fonte/ajustar pivôs. Só fonte e docs [skip ci]; sem deploy/main, sem repetir testes do rig.

## King Rico — prova 2D e acabamento liso — Codex, 28/11/2026
Base `78fe2eb`, preservando edição do colega em KingRico.dc.html. Dono esclareceu que busca identidade consistente em animação 2D, sem precisar de 3D. Rota 3D deixa de ser o trabalho ativo.
- `art-source/king-rico/rig2d/`: prova funcional no navegador com UMA textura RGBA original e malha plana/pivôs/pesos fixos. Respiração, salto frontal leve, comemoração discreta e piscada por deformação; não é biblioteca de poses arbitrárias/peças ocultas/expressões desenhadas.
- Arte aprovada intacta (hash verificado). Candidato `glossy-candidate.png`: acabamento liso/plástico brilhante pedido pelo dono, usando master atual e fw6 como referência material; em avaliação. Seletor permite comparar; não chamar nova arte de aprovada por silêncio.
- `scripts/characters/package-king-rico-2d.py` gera HTML único com imagens embutidas; prova via HTTP local, Chromium da VM bloqueia file://. Não anunciar URL Pages atualizada. Fontes compartilhadas, nenhum deploy/runtime/main.
- `verify-king-rico-2d.py`: repouso/UV, tolerância pequena do render (alfa/interpolação), faces não invertidas, WebGL/console, duas artes, viewport 390px, pausa/retomada. Relatório junto da prova, prints em work/, vídeo MP4 de demonstração.
- Próximo exato: dono avaliar o acabamento e movimentos; fixar nova arte só após aceite, então preparar peças ocultas/expressões adicionais se quiser poses maiores. Não prometer fidelidade 100% por prompt ou mesmo screenshot idêntico entre GPUs.

## King Rico — procedural REJEITADO, buscar conversão gratuita — Codex, 28/11/2026
Base `a7577a0`. Dono rejeitou a reconstrução procedural (“Mds que coisa horrorosa”); sem identidade e encaixes ruins. Arquivados fonte/render/Blend em `archive/characters/king-rico/procedural-rejected-2026-11-28/`; script histórico requer --reproduce-rejected. NÃO tratar como mestre, avanço aprovado ou base final.
- Mestre 2D aprovado permanece idêntico. Estúdio/sockets anteriores preservados; não são personagem final.
- Dono NÃO tem mais Meshy e recusa custo de outra assinatura/API paga. Pesquisa atual em [IMAGEM-PARA-3D](personagens/king-rico/IMAGEM-PARA-3D.md), com fontes oficiais e teste mínimo.
- Demos públicos oficiais encontrados: Microsoft TRELLIS.2 e Tencent Hunyuan3D-2.1 no Hugging Face. Tentativa de acessar config de ambos via rede normal da VM falhou com proxy HTTP 403; nenhuma imagem enviada/geração criada/crédito gasto. Não contornar o bloqueio. GPU local ausente: não instalar TRELLIS.2 (mínimo oficial 24GB NVIDIA).
- Próximo passo exato: acesso normal/autorizado a um demo gratuito; uma conversão do PNG aprovado, conferir primeiro rosto/silhueta e importar GLB no estúdio. Se serviço cobrar, parar. Não fazer auto-rig/texturas ou repetir geometria procedural rejeitada.
- Checkpoint de documentação/fontes [skip ci], sem deploy/main. Conferidos JSON/hash/links/diff e sintaxe do script arquivado. Nenhuma nova tentativa de arte ou modelo durante a pesquisa.

## Estúdio compartilhado com capa/coroa/cetro — Codex, 28/11/2026
Base `94fbfe6`; fontes na branch compartilhada, sem dependência de uma sessão/VM exclusiva.
- `.blend` em `art-source/king-rico/studio/`, gerador atualizado e módulo `scripts/characters/king-rico-accessories.py`: acessórios separados, sockets provisórios de cabeça/mão/ombro e controle global. Coroa e cetro são rígidos; capa tem malha/espessura e shape key de movimento secundário.
- Timeline 1–30 demonstra pequeno salto RÍGIDO e balanço atrasado da capa. Prova 256px/15fps + relatório em studio/; gerador `king-rico-motion-proof.py` confere vínculos, movimento/repouso e nove studs verdes. Não é rig corporal, mocap ou tecido físico.
- Acessórios são blockouts para trabalho, corpo segue malha antiga com divergências. Não aplicar ao jogo ou anunciar personagem fiel/final. Próximo: reconstrução das formas do corpo/rosto e refinamento acessórios sob mestre; migrar sockets para ossos do futuro rig.
- Claude/Gemini podem baixar e reconstruir mesmos arquivos em ambiente com Blender; isso não cria acesso automático à mesma VM. Instruções no README do estúdio, todos os fontes compartilhados.
- Reabertura/prova de movimento, quatro vistas 512px, referência aprovada e diff conferidos. Estúdio fora de assets/build; sem deploy/main. Checkpoint [skip ci].

## Estúdio Blender real e inspeção cinza — Codex, 28/11/2026
Base `a3d5ee9` (preservadas mudanças dos colegas). Executado Blender 4.3.2 na VM sem serviço pago.
- Fontes: `art-source/king-rico/studio/king-rico-clay-inspection.blend`, quatro vistas PNG/relatório e `scripts/characters/king-rico-studio.py`. Referência aprovada embutida no viewport; clay real, câmeras ortográficas, três luzes, CPU, seed/config fixados. Ver README local e index.html.
- Inspeção visual: GLB antigo não tem coroa/capa/cetro; rosto/presas/tromba diferem, boca com defeitos. Variante toy também diverge. 378.804 triângulos, uma malha, sem rig: NÃO é novo modelo aprovado nem pronto para animar.
- Próximo passo exato: reconstruir/retopologizar corpo/cabeça e acessórios separados conforme mestre, conferir clay comparável; só então materiais/rig. Não gerar poses independentes ou tratar malha antiga como fiel. Nenhum rig novo foi feito nesta etapa.
- Leveza: `.blend` e provas fora de assets (build copia assets inteiro); nenhum arquivo novo de estúdio vai ao celular. Planejar exports 256–384px e medir memória decodificada, não só KB WebP.
- Testado: script executa, salva .blend, renderiza quatro vistas em CPU; inspeção visual e reabertura da cena, referência/hash, relatórios e diff. Não executar bateria de jogos: sem alterações de runtime ou finanças. Checkpoint [skip ci], sem deploy/main.

## King Rico — referência APROVADA e congelada — Codex, 28/11/2026
Base `43efa7e`, preservando trabalho paralelo da economia v7. Dono aprovou última imagem com presas corrigidas (“é isso”).
- Fonte definitiva desta revisão: `assets/king-rico/model-sheet/approved-front-v1.png`, original exato 1218×1292 RGBA. SHA-256 `4385857d4d2aac6c7981ee20ff0cb8835ad49559f38ce8e22f851ce40dfe8d4b`.
- `docs/personagens/king-rico/README.md` agora é ficha canônica; histórico separado. `reference.html` mostra imagem/paleta. Manifesto guarda aceite, tamanho, hashes de arquivo/pixels; `verify-master.py` verifica fonte e paleta sem alterar arte.
- Todas as cores atuais devem vir desta fonte aprovada. Paleta sRGB amostrada com coordenadas reproduzíveis, não albedo recuperado. Não voltar aos alvos inventados ou PNGs candidatos antigos.
- Próximo passo para qualquer colega: vistas e modelo neutro comparáveis à referência congelada; então rig específico e prova sorriso/piscada/salto. NENHUM `.blend` novo/rig produzido nesta etapa; não prometer que prompts repetem identidade ou que hash valida poses novas.
- Verificações: integridade PNG, hash/pixels/alfa/dimensões/paleta, amostragem repetível, links e diff. Sem testes do jogo, deploy ou main. Checkpoint [skip ci].

## Circus `slotVersion: 7` na prévia: 5 símbolos, pagamento por direção e RTP 96,3% — Antigravity/Gemini, 28/11/2026
Base `1ad31f2`; somente prévia (`codex/penalty-clown-preview`), `main` intacta em `slotVersion: 6` e recibos/auditorias `v1–v6` preservados bit a bit.
- **5 símbolos pagantes ativos (`PAYS_V7` / `WEIGHTS_V7`):** `10` Capa `0,2` (`w=78`), `2` Moeda `0,5` (`w=15`), `0` Diamante `1,5` (`w=9`), `6` Coroa `2,5` (`w=7`), `8` Tesouro `5,0` (`w=5`); controle `15` (`w=4`), escudo `5` (`CEDAR_P=0,12`) e roleta `11` (`PEACH_P_V6=0,015`) inalterados. ID `7` (King Rico) desativado nos rolos/fita/seletor da `v7` (`pay=0, w=0, active=false`, 11 artes ativas em `scripts/reel-symbols.py`; `assets/king-rico/head-v1.{png,webp}` preservado no disco).
- **Pagamento por direção (`LINE_MULTS_V7 = [2,2,2,3,3,1,1,1]`):** trinca em **Coluna `×1`**, **Linha `×2`**, **Diagonal `×3`** e **Tela cheia `150× base`** (`30×` Capa até `750×` Tesouro). Sincronizado entre `cloud/engine.cjs`, `Fortune Circus.dc.html` (`evaluate`, `lineLabels` e 6º card visual sem texto `data-pay-directions` na grade `3×2` de `PRÊMIOS`), `ui/park/index.js`, `prototypes/circus-preview/` e `firestore.rules` (`v7Pay`, `v7Sum`, `v6Feature`, `v6Maximum`, `v6Defense`, dentro do teto de 1.000 expressões CEL).
- **Auditoria RTP 96,3% (11M giros, seed `472831`):** `docs/circus-economy-v7-audit.json` e `docs/circus-economy-v7-stress.json` — apostas fixas `1..10.000` em `96,30%–96,33%` e estresse (`tenth-high`, `armor-farm`, `alternating`, `armor: true`) em `96,23%–96,62%` (todos `< 100%`). Guias `docs/ECONOMIA.md`, `docs/PARQUE.md`, `docs/SIMBOLOS-ROLOS.md` e `docs/skills/rolos-slot.md` atualizados.
- **Próximo passo:** dono testar os novos pagamentos por direção e o ritmo de `96,3%` em https://ric-lab.github.io/King-Rico/Preview antes de eventual promoção à `main`.
- **Estado/transferência (28/11, 12:05):** commit + push na prévia sem deploy próprio; Claude continua daqui (revisar visual da tabela `PRÊMIOS` com o 6º card de direções, rodar `test:integration` após o rebase e publicar a prévia se aprovado). Skills lidas: README, 00-sempre, rolos-slot, assets, visual, jogo-novo, publicar.
Painel: https://ric-lab.github.io/King-Rico/todo/

## King Rico cetro v5 — Codex, 28/11/2026
Referência mais recente: `assets/king-rico/model-sheet/master-scepter-nine-v5.png`; PNG exato/hash no manifesto.
Removidas três pequenas roxas externas. Contagem visual: nove pequenas verdes em volta da central.
Consolidado feedback intermediário: esquerda roxa, centro e oval inferior verdes, direita rosa;
azuis em olhos/coroa/broche com corte definido; quatro folhas suaves sem caule no centro da barriga.
Nova imagem mostrada no chat, aguardando avaliação. Não dizer que o modelo/rig foi feito ou aprovado.
Próximo: fixar referência após feedback; depois vistas/modelo neutro. Sem deploy/main, checkpoint [skip ci].

## King Rico quatro folhas v4 — Codex, 28/11/2026
Última referência: `assets/king-rico/model-sheet/master-four-leaves-v4.png`, PNG exato/hash no manifesto.
Dono pediu remover caule, só quatro folhas claras e discretas. Mostrada no chat, aguardando avaliação.
Nenhum rig/modelo novo ou deploy. Não prometer reprodução idêntica por geração: arquivo exato para
2D; modelo/rig/materiais/render únicos para futuras poses. Paleta v2 é histórica.
Próximo: avaliação desta imagem e congelamento da referência antes de modelar. Checkpoint [skip ci].

## King Rico orelha v3 — Codex, 28/11/2026
Dono pediu borda superior da orelha fina/discreta, sem relevo tubular de chifre.
PNG exato `assets/king-rico/model-sheet/master-ear-v3.png`, hash e dimensões no manifesto;
imagem mostrada no chat, aguardando avaliação. Sem rig, integração ou deploy.
Próximo passo: consumir feedback da orelha; fixar referência antes de modelar.
Paleta anterior foi medida na v2; não chamar de nova medição. Checkpoint [skip ci].

## King Rico cor v2 — Codex, 28/11/2026
Base `1ad31f2`. Dono rejeitou a geração magenta; NÃO usar #8846C4 ou #8E3FBD como cor aprovada.
- Compartilhados PNG v2 em `assets/king-rico/model-sheet/master-color-v2.png`, comparação original (cor da DIREITA “TOQUE MAIS QUENTE”) e tentativa rejeitada identificada.
- V2 mostrada no chat e ainda em avaliação. Manifesto com hash/dimensões e paleta amostrada por script reproduzível. Ficha atualizada. Nada aplicado ao jogo; nenhum rig novo.
- Próximo passo: dono avaliar ESTA aplicação de cor; após aceite congelar o PNG/hash e produzir vistas/modelo neutro comparável. Não redesenhar cada pose. Não confundir referência de cor antiga com proporções atuais.
- Conferidos arquivo RGBA, hashes, repetibilidade da amostragem e diff; checkpoint [skip ci], sem deploy/main.

## King Rico mestre para animação — Codex, 28/11/2026
Base `4f537f7`; documentação/fontes apenas, sem aplicar no jogo nem publicar.
- Pacote compartilhado: [ficha mestre](personagens/king-rico/README.md), manifesto e inventário dos três GLBs antigos. Direção aprovada: versão do print retomado, somente ponta da tromba com aro mais grosso; ampliações de cabeça/orelhas/coroa descartadas.
- IMPORTANTE: o PNG exato da última imagem aprovada não ficou recuperável após troca do ambiente. Manifesto marca a ausência. Histórico preservado em `assets/king-rico/model-sheet/historical-before-trunk-edits.png` NÃO é a imagem final. Não substituir por aproximação sem avisar.
- Encontrados modelos sem rig e `king-rico-anim.glb` com 24 juntas/8 clipes; inspeção estrutural, sem aceite visual. Pipeline registra que auto-rig humano falhou: plano é modelo mestre com rig específico e renders 2D derivados, sem geração independente por pose.
- Próximo passo exato para qualquer colega: recuperar o PNG aprovado do chat e salvar no caminho do manifesto com SHA-256; depois ficha de vistas e prova neutra comparável. Nenhum `.blend` novo ou animação final produzido nesta etapa. Não gastar Meshy nem reativar o rig antigo sem revisão.
- Verificados links locais, hashes, JSON e diff; sem testes do jogo porque não há alteração de execução. Checkpoint `[skip ci]` na branch compartilhada; main intacta.

## Baú final (`treasure-chest-v3-final`) aplicado na prévia — Antigravity/Gemini, 28/11/2026
Base `39062a8`; consumido o PNG transparente deixado pelo Codex em `assets/symbols/treasure-chest-v3-final.png`.
- **Feito (somente prévia, `main` intacta):** versão anterior de `assets/symbols/treasure-chest-v2.{png,webp}` preservada em `archive/assets/chest-red-v2-2026-11-28/`; `treasure-chest-v3-final.png` (`1254×1254` RGBA) copiado para `assets/symbols/treasure-chest-v2.png` e exportado em `assets/symbols/treasure-chest-v2.webp` (`512×512` RGBA WebP, ~76 KB).
- **Encaixe e validação:** regenerados `ui/park/reel-symbols.css` e `ui/park/reel-symbols.json` via `scripts/reel-symbols.py` (envelope óptico `81,5%W × 82,0%H` centrado pelo alfa, compartilhado entre 9 casas, fita, travado, tabela e seletor; IDs, `PAYS`, chances e regras intactos). `npm run build:preview`, `circus_symbols_browser.py` (`PASS`, prints `work/preview-symbol-after-8.png` e `work/preview-symbol-sheet-after.png` conferidos) e `check-preview-build.mjs` (`OK`).
- **Próximo passo:** dono avaliar o baú final e a nova sequência visual em https://ric-lab.github.io/King-Rico/Preview antes de qualquer promoção para `main`.
Painel: https://ric-lab.github.io/King-Rico/todo/

## Imagem final do baú para Gemini aplicar — Codex, 28/11/2026
Pedido do dono: commit simples da imagem, SEM aplicar ou publicar.
Fonte final: assets/symbols/treasure-chest-v3-final.png (PNG transparente).
É a última arte mostrada: coroa inclinada integrada, moedas proporcionais com
coroa gravada, vãos preenchidos, moeda extra na frente e traço removido.
Próximo passo (Gemini): usar este PNG para substituir a arte ativa do baú,
preservar IDs/pagamentos/lógica, converter para WebP e conferir só o encaixe.
Nenhuma referência do jogo foi alterada neste checkpoint. Commit [skip ci].

## Baú vermelho aprovado — Codex, 27/11/2026
Somente arte, na prévia: troca do PNG/WebP do baú no caminho ativo existente.
Versão vermelha/prata com rosto gravado no fecho e RICO em vermelho na frente.
Antiga roxa arquivada em archive/assets/chest-purple-2026-11-27/.
Enquadramento do símbolo 8 regenerado pelo utilitário existente para preservar
proporção/altura padronizada. Sem lógica, tabela de pagamentos, chances ou regras.
Conferência visual focada; publicar Pages e dono avaliar Preview. Main intacta.

## Nova sequência visual dos rolos — Codex, 27/11/2026
Base 9b0800e. Escopo confirmado pelo dono: SÓ trocar as imagens chamadas.
Matemática, probabilidades, dados salvos, IDs, regras Firestore e testes
financeiros permanecem idênticos ao commit base. Não publicar na main.
Mapping visual por ID existente (multiplicadores já pagos):
10=Capa 0,4×; 2=Moeda 0,8×; 0=Diamante 1,2×; 6=Coroa 2,5×;
8=Baú 5×; 7=Rosto King Rico 10×. NÃO alterar PAYS para seguir a nova arte.
Baú aprovado: roxo-ameixa/prata com tesouro dourado; fonte e WebP em
assets/symbols/treasure-chest-v2.*. Cabeça em assets/king-rico/head-v1.*.
Material único gerado por scripts/reel-symbols.py atende repouso, fita e travado;
preloads, tabela de prêmios e seletor de teste usam as mesmas novas referências.
Artes antigas preservadas, sem sobrescrever atlas. Conferência visual focada nas
nove posições; build de prévia. Próximo: confirmar Pages e dono avaliar Preview.

## Baú e rosto do King Rico — artes em avaliação, Codex, 27/11/2026
Base db6a49b. Fontes PNG e WebP em assets/symbols/drafts/, guia README local.
Baú contém moedas/diamantes/coroa dos símbolos existentes. King é cabeça isolada
com coroa, enquadramento como os vilões e margem para não cortar as orelhas.
Sequência solicitada: Capa 0,4×; Moeda 0,8×; Diamante 1,2×; Coroa 2,5×;
Baú 5×; rosto King Rico 10×. Artes mostradas no chat, ainda em avaliação.
Este checkpoint NÃO muda jogo, atlas, pagamento ou site; não fazer deploy.
Próximo passo: consumir feedback do dono sobre as artes; na integração futura,
revisar tabela/identidades e auditar a economia antes de publicar pagamentos.

## Escudo sem raios internos, iluminação da roleta — Codex, 27/11/2026
Base 1a3c94e; pedido do dono para aplicar somente na prévia. Arte aprovada:
setores coloridos se encontram diretamente, sem divisórias douradas ou reflexos
brancos dentro das cores; borda externa e centro dourados preservados.
Substituídos PNG fonte e WebP ativo no mesmo caminho; original arquivado em
archive/assets/shield-spokes-2026-11-27/. Conversão para 512×512, ~32KB.
Recalculado só o enquadramento do símbolo 5 pelo gerador existente: mantém
82% de altura visível, proporção natural e centro nas nove casas/fita.
Sem alterações em lógica, som, economia ou main. Conferência local pelo teste
circus_symbols_browser.py. Próximo: dono avaliar o escudo em Preview após Pages.

## Direção do dono para uso das moedas: Quebra-Cabeça de Temas + 6 símbolos universais — Antigravity/Gemini, 27/11/2026
O dono chegou a um formato que cumpre todas as regras (100% opcional, mesma moeda, puro cosmético sem alterar jogabilidade/RTP):
- **Quebra-Cabeça na bolinha direita (abaixo do `+1.000`):** compra pacotes/peças com moedas (começando em `9` peças `3×3`, subindo preço e grade `3×4`, `4×4`... nos níveis seguintes). Completar libera o **Tema** daquela imagem (**fundo `941×1672` + cores CSS dos botões**; gabinete e King Rico na nuvem ficam fixos). Viabilidade técnica confirmada: **1 única imagem `.webp` por tema** fatiada em código por máscara SVG/Canvas de quebra-cabeça (zero recorte manual de peças e zero imagens novas de botão).
- **6 símbolos universais nos rolos (proposta do dono):** tirar *Ingresso* e *Tenda*, descer os 4 atuais e pôr *Baú de Tesouro* (`5×`) e *Rosto do King Rico* (`10×`) no topo (`0,4× Capa · 0,8× Moeda · 1,2× Diamante · 2,5× Coroa · 5× Baú · 10× King Rico`), mantendo os **6 fixos** em todos os temas sem alterar matemática/RTP.
- **Próximo passo exato:** dono bater o martelo nos 6 símbolos fixos e autorizar por onde começar na prévia (primeiro a troca dos símbolos universais ou o protótipo do 1º quebra-cabeça). Nada implementado em código ainda.
Painel: https://ric-lab.github.io/King-Rico/todo/

## Promoção oficial do lote atual da prévia (`acc5b34`) — Antigravity/Gemini, 24/11/2026
Pedido explícito do dono: pegar o commit mais recente da prévia (`acc5b34`, com Pages `45533173099` aprovado) e publicar no oficial (`main`).
- **Escopo promovido (`2d53fd1..acc5b34`)**: medalhão circular lateral de vídeo `+1.000` sob `⚙` com ajuste de altura (`--park-ad-drop` / `--park-hero-drop`); Bubble Rico + escolha por 2 cartas na trinca de controle; novo escudo estilo roleta com centro dourado e raios; padronização óptica dos 12 símbolos nas 9 casas e na fita (`ui/park/reel-symbols.css`); modais dos vilões simplificados e roubo zero sem sinal; Big/Super Win com linha dourada curva acompanhando o balanço do avião, riscos de velocidade, som de hélice e arpejo na decolagem.
- **Validação antes da promoção**: `test:integration` (`100/100` regras/transações + `circus_live_browser.py` na carteira real emulada, print `work/circus-live-wallet.png` conferido), testes unitários de build/fita/bigwin/auditoria (`79/79` PASS) e `npm run build:production`.
- **Paridade**: commit de sincronização de `HANDOFF.md` e `todo.json` publicado primeiro no caminho rápido de `Prévia no GitHub Pages` e promovido em fast-forward idêntico para `main`, confirmando `Publicar King Rico no Firebase` e os arquivos públicos servidos em ambos.
Painel: https://ric-lab.github.io/King-Rico/todo/
Prévia: https://ric-lab.github.io/King-Rico/Preview
Oficial: https://king-rico.web.app

## Roubo zero sem sinal — Codex, 24/11/2026
Base c6e01dc; só prévia. Nos três modais, nenhuma perda mostra exatamente 0,
sem sinal negativo nem casas decimais. Perdas reais mantêm −valor e formato
anterior. Teste de navegador ajustado para a distinção zero/perda; templates
conferidos em zero e valor positivo. Sem mudança financeira.
Próximo: dono avaliar em Preview após sucesso do Pages. Main não alterada.

## Modais de roubo simplificados — Codex, 24/11/2026
Base 2f94cd4; só prévia. Tony, Tucker e Ray mostram apenas retrato, −valor
(Tony em moedas; Tucker/Ray em quantidade inteira) e CONTINUAR. Sem título ou
legenda visível; nomes acessíveis dos diálogos preservados. Respiro de 24px antes
do botão. Não altera débito, dado, animações ou retomada. Conferência pelo fluxo
dos três vilões em villain_dice_browser.py, com screenshots dos modais.
Próximo: dono avaliar em Preview após sucesso do Pages. Main não alterada.

## Padronização dos 12 símbolos em 9 posições — Codex, 24/11/2026
Base 782523e; somente prévia, sem matemática/regras/sons novos.
Arte-fonte preservada. scripts/reel-symbols.py mede alfa>100 e gera
ui/park/reel-symbols.css/json + preloads HTML. Envelope óptico 90% largura × 82%
altura, centrado pela silhueta e respeitando formato. Clip por tile impede
vazamento de vizinhos do atlas. Campo data-reel-symbol compartilha material
entre 9 casas e fita. Camada composta comum evita mudança de nitidez ao parar.
Fita agora contém controle 15, além dos 11 símbolos anteriores. Células móveis
126 × 128 envolvem a arte, com a mesma curva de câmera das casas paradas. Removida
transição antiga de encaixe; símbolos travados mantêm posição/proporção com
origem central e sem dupla rotação. Não foram alteradas chances ou sequências
sorteadas; só a sequência visual transitória ganhou o controle.
Sete arquivos de arte pré-carregados/decodificados e mantidos no holder persistente.
Fallback de carregamento original mantido. Efeitos de prêmio/roubo semânticos
continuam próprios do resultado; geometria e material são compartilhados.
Validação: circus_symbols_browser PASS (12×9, normal/movimento/travado,
envelope/centro/alpha/proporção, pré-carregamento, dimming/efeitos válidos).
Comparação parado/fita com diferença média máxima < 0,01 em RGB 0…255 nesta VM.
Layout, columns e v6 browsers PASS; reel-tape Node PASS incluindo controle 15.
Folhas visuais antes/depois em work/preview-symbol-sheet-*.png; regeneráveis
pelo teste versionado. Guia docs/SIMBOLOS-ROLOS.md, resumo/hash em
docs/reel-symbol-audit.json. Build de produção também compilado, sem deploy.
Entrega: commit/push somente na prévia; acompanhar Pages antes de informar URL
atualizada. Próximo passo do dono: avaliar os símbolos em Preview. Sem main.

## Altura visual do escudo normalizada — Codex,24/11/2026
Basee9f81de; somente prévia. Medida alfa>100: escudo95,5% da imagem, contra
moeda79,9%, diamante79,5% e circo83%. Mantida correção proporcional dos rolos,
mas background-size agora86%86% (−14% em ambos os eixos, centrado). Altura útil
fica82,1%, coerente com os demais; sem achatar ou mudar fonte/contador/modal.
Mesma regra em data-park-clover e fita símbolo5. Conferidos giro e repouso,
com escudo/moeda/diamante na mesma linha; prints antes/depois. Próximo: confirmar
Pages e dono avaliar. Nenhuma mudança na main.

## Bloco superior, vídeo, pulso adaptativo e seletor — Codex,24/11/2026
Base15470f2; somente prévia. King+nuvem+placa/valor de win descem7 unidades
nativas juntos (--park-hero-drop). Medalhão de vídeo desce30 (--park-ad-drop),
inclusive com saldo largo; preserva alvo e eixo abaixo das configurações.
Pulso: reelFrameBox usa effectBox/getBoundingClientRect convertido ao espaço
local de fxRef, incluindo transformações dos pais. Cache do brilho identifica
largura/altura, refaz bitmaps só quando mudam, reutiliza nas outras jogadas.
Origem da onda/faíscas e caminho dos cometas usam face real do spin. Não desenha
retângulo luminoso do botão antigo sobre o botão atual; aro próprio preservado.
Seletor: Escudo/Escudos cheios, Tony Tiger/Tucker Toucan/Ray Raccoon; nova opção
1 roleta (wheel-one) sem fabricar4 no estoque, separada de Completar5 roletas.
IDs antigos continuam válidos. Painel com altura máxima/scroll para não cortar.
Sem mudanças em cloud/, regras, pagamentos ou sons. Testes layout validam3
larguras, reserva7/30, pulso após redimensionar gabinete, recriação do cache e
modo1 roleta; expectativas de rótulos atualizadas em v6/Tony/live.
Validação: layout e v6 browser PASS; reel-tape/preview-isolation2/2 PASS.
Prints do pulso e seletor conferidos. Próximo: publicar Pages e confirmar sucesso;
dono avaliar o lote em https://ric-lab.github.io/King-Rico/Preview. Sem main.

## Proporção do escudo nos rolos — Codex,24/11/2026
Base66bb41e, somente prévia. Dono apontou tamanho estranho no rolo. A janela
comprime verticalmente o gabinete; atlas já compensa isso, mas shield com
background-size:contain não compensava e ficava achatado. cabinet.css agora
usa100%100% na caixa corrigida103,874×124, tanto nas casas estáticas quanto na
fita móvel. Não altera PNG/WebP, contador, modal ou geometria dos rolos.
Conferido antes/depois no mesmo giro parado com3 escudos (390×844), sem corte.
Próximo passo: confirmar Pages e dono avaliar proporções em Preview. Sem main.

## Escudo com centro de roleta aplicado na prévia — Codex,24/11/2026
Base d75fa9a preservada (Bubble Rico e opções Gemini). O dono pediu aplicar
A ARTE MOSTRADA NO CHAT PELO CODEX: escudo com centro circular dourado, raios
dourados e12 setores coloridos; não é uma escolha das3 opções Gemini.
Exportada em PNG1254 e WebP512 nos caminhos ativos shield-defense-rainbow-gold-v1.
Nome legado mantido para todos os consumidores mudarem juntos, sem JS/regras.
Versão anterior COM coroa arquivada em archive/assets/symbols/shield-defense-
rainbow-crown-v1.{png,webp}. As3 propostas Gemini continuam guardadas em docs.
Próximo passo: confirmar Pages e avaliar escudo nos rolos/contador/modal/voos.
Somente prévia; oficial não alterado nem aprovado nesta tarefa.

## Três opções do escudo estilo roleta (aguardando escolha do dono) — Antigravity/Gemini, 24/11/2026
Base `fc83a05` puxada antes de gerar (preservado Bubble Rico do Claude). Pedido do dono: 3 imagens do escudo trocando a coroa central por bolinha dourada tipo o cubo da roleta, com raios dourados saindo do centro e dividindo o escudo em partes coloridas estilo roleta, para ele escolher antes de aplicar.
- **Artes compartilhadas (custo 0, WebGL2 `2508×2508` → `1254×1254` RGBA + `512×512` WebP sobre a moldura exata de `shield-defense-rainbow-gold-v1.png`)**: `docs/concepts/shield-wheel-options/01-roleta-12-fatias.*` (12 fatias + filetes finos), `02-roleta-8-partes.*` (8 partes largas + divisórias encorpadas) e `03-roleta-10-raios.*` (10 partes + raios cônicos), mais gerador `generate.py`.
- **Estado**: somente checkpoint `[skip ci]` em `codex/penalty-clown-preview`, sem alterar o escudo ativo em execução.
- **Próximo passo**: dono escolher entre **1**, **2** ou **3**; aplicar a escolhida ao escudo ativo (rolos, contador oval, modal, defesa, silhueta da tabela se aplicável) e publicar na prévia.
Painel: https://ric-lab.github.io/King-Rico/todo/
Prévia: https://ric-lab.github.io/King-Rico/Preview

## Botão de vídeo em bolinha lateral (referência Royal Smash) — Antigravity/Gemini, 24/11/2026
Base `2d53fd1` puxada antes de editar; entrega somente na prévia (`codex/penalty-clown-preview`) para avaliação do dono.
- **Formato em bolinha lateral**: `.kr-hud-ad` em `Fortune Circus.dc.html` e `ui/park/spin-v7.css` passa do cartão retangular largo para medalhão circular (`60×60px`, alvo `66×72px`, `right: 7.667px` centrado no mesmo eixo de `⚙` a `40.667px` da borda direita) com aro dourado metálico, fundo roxo radial com raios suaves, ícone 3D de vídeo (`▶`) + moeda (`sym-coin.webp`) no centro e pílula inferior `+1.000`, deixando a nuvem do King Rico livre.
- **Testes e guias**: atualizado `tests/circus_recharge_browser.py` para conferir alinhamento centralizado sob `Abrir menu`, folga de toque inclusive em 320px (`--kr-hud-px-scale`), disco circular, pílula `+1.000`, cancelamento sem crédito e +1.000 único após 30s com voo; conferidos `circus_layout_browser.py`, `tests/build.test.mjs` e prints em 320/390/412px. Atualizados `docs/PARQUE.md`, `docs/skills/visual.md` e `docs/todo.json`.
- **Próximo passo**: confirmar sucesso de `Prévia no GitHub Pages` neste commit e aguardar aprovação visual do dono em https://ric-lab.github.io/King-Rico/Preview antes de promover à `main`.
Painel: https://ric-lab.github.io/King-Rico/todo/
Prévia: https://ric-lab.github.io/King-Rico/Preview

## Botão de vídeo à direita (abaixo de Configurações) + promoção prévia e oficial — Antigravity/Gemini, 24/11/2026
Base: merge de `codex/penalty-clown-preview` (`98ef8de`) + `main` (`4e9c06b`), preservando o fundo v2 oficial e o lote completo da prévia (`a4912f2` paridade/Tony determinístico, `a889747` saldo retido da roleta até o voo final, `d1cf310` tabela de pagamentos limpa/silhuetas, `d5a4742` botão nativo roxo/dourado `+1.000 · Vídeo · 30s`).
- **Ajuste pedido pelo dono**: `.kr-hud-ad` em `ui/park/spin-v7.css` sai da esquerda sob o saldo e passa para a direita da tela, logo abaixo do botão de configurações (`right: 18px`, `top: max(66px, calc(34.5px + var(--kr-hit-side, 44px)/2 + 4px))`, e `122px` quando `.has-wide-wallet`), sem sobrepor o alvo de toque de 44px de `Abrir menu`, o saldo à esquerda nem a moldura da máquina.
- **Testes e guias**: atualizado `tests/circus_recharge_browser.py` para validar posicionamento à direita abaixo de `Abrir menu`, alvo acessível, cancelamento sem crédito e crédito único de +1.000 após 30s com voo; conferidos `circus_layout_browser.py` (320/390/412px), `npm test`, `npm run test:rules`, `npm run test:integration` e `npm run build:production`. Atualizados `docs/PARQUE.md`, `docs/skills/visual.md` e `docs/todo.json`.
- **Próximo passo**: confirmar sucesso de `Prévia no GitHub Pages` neste commit, promover o MESMO commit por fast-forward na `main`, confirmar `Publicar King Rico no Firebase` e conferir os arquivos públicos servidos em ambos.
Painel: https://ric-lab.github.io/King-Rico/todo/
Prévia: https://ric-lab.github.io/King-Rico/Preview
Oficial: https://king-rico.web.app

## Fundo v2 — aplicação oficial autorizada24/11/2026
Dono aprovou apenas a troca do fundo na prévia e no oficial. Base main69eae93.
Asset circus-garden-lawn-v2.webp: mesmas dimensões941×1672, bandeiras da tenda
vermelha agora vermelhas e uma nuvem suave alta à direita. park.css muda apenas
v1→v2; sem alterar enquadramento, controles, economia ou sons. Fonte idêntica à
arte aprovada/compartilhada da prévia. Não inclui o lote anterior de saldo/tabela/
anúncio que continua na sandbox. Próximo passo: confirmar workflow Firebase
após Pages com sucesso e verificar o arquivo servido no oficial.

## Fundo v2 aprovado para prévia e oficial —24/11/2026
Dono autorizou aplicar a arte nas duas versões; escopo restrito à imagem.
park.css aponta circus-garden-lawn-v2.webp; enquadramento/tamanho inalterados.
Main ainda69eae93, prévia677b1fd antes desta troca: não promover o lote anterior
bloqueado (saldo/tabela/anúncio) sob autorização que diz somente imagem.
Aplicar à main apenas asset v2+referência CSS, preservando demais fontes.
Próximo passo: confirmar Pages e depois workflow Firebase dessa troca isolada.

## Fundo: bandeiras vermelhas e nuvem alta à direita —24/11/2026
Arte v2 em assets/scenes/circus-garden-lawn-v2.webp, editada a partir da v1.
Duas bandeiras da tenda vermelha ficaram vermelhas; tenda azul mantém azul.
Uma nuvem suave no alto à direita preenche a área abaixo das configurações.
Imagem mostrada no chat; composição preservada. Uma geração de imagem2D,
sem Meshy. Somente arte nesta etapa: referência ativa segue v1; próximo passo
é validar a imagem com o dono e aplicar v2 quando ele pedir. Não alterar UI.
O bloqueio automático de promoção do lote anterior à main continua pendente.

## Estado de publicação e bloqueio automático —24/11/2026
As4 tarefas abaixo concluídas em commits separados a4912f2/a889747/d1cf310/
d5a4742. Pages d5a4742 SUCESSO: run45397489178 (todos os navegadores e HEAD
públicos do workflow). Main permanece69eae93. NÃO anunciar oficial atualizado.
A revisão automática BLOQUEOU o push direto do lote à main, alegando ausência
de autorização explícita para publicar este lote no oficial. Não contornar o
bloqueio por outra ferramenta. Pedir ao dono autorização para promover este
lote revisável; após resposta, fetch/preservar colegas, fast-forward do mesmo
commit da prévia para main e confirmar workflow Firebase e paridade.
GET direto de arquivos Pages pela VM falhou por proxy403; também indisponível
no conector web. Verificações públicas disponíveis são as HEAD do workflow.
Nenhuma regra/matemática alterada; deploy oficial não ocorreu nesta tarefa.

## Lote de paridade, saldo, pagamentos e anúncio — Codex,24/11/2026
Pedido do dono executado em4 tarefas separadas, cada qual com commit/teste:
1. Pages antigo: run45317680265 falhou por teste Tony aleatório, não por fontes
   divergentes. tony_browser agora força ataque com várias patadas para o cenário
   de interrupção; PASS normal/reduzido, sem mudar jogo ou excluir teste.
2. Roleta: saldo visível congelado pelo snapshot ao abrir; pendingCredit usa a
   diferença para o saldo confirmado. Não subtrair baseUnits v6 como se fosse
   crédito. Voo final libera todos os créditos retidos uma só vez; crédito real
   e idempotência intactos. preview_motion_browser PASS normal/reduzido/refresh,
   monitora estabilidade antes do voo e igualdade ao saldo confirmado no fim.
3. Tabela: +/− e contadores ocultos; especiais sem legendas; silhueta da roleta
   sob Tucker CONFIRMADA pelo dono, escudo sob Ray. circus_layout_browser PASS
   320/390/412px e print final conferido após fade.
4. Anúncio: botão nativo roxo/dourado sob o saldo, moeda+1.000 e Vídeo30s,
   alvo123×64. Mantido fluxo existente. circus_recharge_browser PASS: cancelar
   sem crédito;30s com1.000 uma única vez; voo e contador. Print conferido.
Sem mudança de matemática ou Firestore nesta tarefa. Guias PARQUE/publicar
atualizados; publicar.md exige Pages com sucesso ANTES de promover o mesmo
commit à main. Nunca afirmar paridade só pelos hashes no Git.
Próximo passo exato deste lote: build final após integração, push somente da
prévia, confirmar Pages e comparar artefatos; então fast-forward main para o
MESMO commit, conferir Firebase e ambos os arquivos públicos. Se qualquer teste
falhar, corrigir antes de avançar. Não deixar o oficial à frente da sandbox.

## Paridade da sandbox — Codex,24/11/2026
Tarefa1 do pedido atual. Ambas as fontes estavam em69eae93, mas Pages falhou
em tony_browser: o segundo giro aleatório não garantia Tony/patada. Oficial
publicou e Pages ficou4098fe5. Correção do teste força Tiger e RNG de ataque
não zero SOMENTE no teste que verifica interrupção entre patadas. Não altera
as regras nem ignora o resultado0 (coberto por villain_dice e testes do motor).
Regra permanente em publicar.md: Pages confirmado primeiro, main depois no
mesmo commit; nunca declarar paridade apenas pelo Git. Próximo passo: concluir
Pages, promover este mesmo commit à main e confirmar ambos. Depois tratar,
separadamente: saldo da roleta; tela de pagamentos; botão de anúncio.

## Saldo da roleta — tarefa2,Codex24/11/2026
Erro de apresentação: showWheel subtraía baseUnits (não creditada em v6), e
collect substituía o prêmio normal pendente pelo bônus. Isso antecipava parte
do ganho antes do voo final. Agora guarda prêmio normal+extraUnits; saldo real
continua confirmado uma única vez, voo libera a soma. Sem mudar motor/regras.
preview_motion_browser PASS monitora saldo entre giro e voo e compara o fim ao saldo
da carteira; cobre normal/reduzido e retomada da roleta. Próximo passo: concluir
esse teste e tratar separadamente a tela de pagamentos, depois anúncio.

## Tabela de pagamentos — tarefa3,Codex24/11/2026
Oculta +/− e contadores sob a tabela. Power-ups sem legendas. Tucker com
silhueta de roleta (confirmado pelo dono), Ray com silhueta de escudo. Máscaras
usam os assets reais, sem emoji nem detalhes internos. circus_layout_browser
PASS em320/390/412px; print final conferido após o fade. Próximo: botão anúncio.

## Contadores acompanham as cordas e promoção oficial — Codex,24/11/2026
Pedido do dono: corrigir escudo/roleta deixados no gramado e publicar no oficial.
Base: prévia4098fe5 (Pages confirmado); main1dff754. A promoção leva o lote
completo da prévia, incluindo Royal10×/dados por estoque/regras correspondentes.
Os contadores inferiores são irmãos do gabinete, não filhos. wheel-transition
inclui ambos no mesmo grupo de animação/inert, sem mudar posição. CSS os mantém
ocultos enquanto a roleta ocupa a cena; voltam junto com o jogo e recuperam clique.
Regressão de preview_motion_browser PASS cobre subida, ocultação, retorno e
cleanup nos modos normal e reduzido; prints da subida e retorno conferidos.
Sem alteração de matemática, assets ou áudio.
Próximo passo: confirmar Actions de Pages e Publicar King Rico no Firebase
para o commit deste lote e conferir os arquivos publicados no oficial.
Guias: docs/PARQUE.md. Nenhum arquivo essencial ficou só na VM.

## Royal10×, dados por estoque e ajuda da roleta — Codex,24/11/2026
Prévia: https://ric-lab.github.io/King-Rico/Preview — somente Pages, SEM main.
Base `1dff754` (lidas/preservadas alterações Gemini). Publicar sem [skip ci].

Feito: contador da roleta abre ajuda igual à dos escudos; teclado/toque.
Dados novos version2 `{value,faces,index}` em eventos version5: zero estoque
não abre, valor exatamente debitado; Tucker vazio não consome defesa. Faces
0…N equilibradas. Para3/4 itens, extras variam uniformemente entre rodadas
(divisão exata por6 é impossível); Tony mantém unidade aposta0…5 com teto/saldo.
Essas duas interpretações foram comunicadas ao dono, sem resposta contrária.
Presets de dados não criam estoque; UI diz Tirou N, sem multiplicação. Three
recebe faceIndex e valores repetidos; cache da cena versionado inventory-v2.
Física, som, madeira e câmera45° preservados; recibos antigos continuam legíveis.

Royal: trinca cria `park.royal` persistida com id/aposta/resultado/plano. Vencer
resgata10× a aposta de abertura em MOEDAS; perder/desistir0. Resgate consome a
rodada, registra ledger v6, usa operação idempotente e atualiza saldo após o
modal. Refresh retoma pendência; mudar aposta não muda prêmio. Nada de valor ou
vitória recebidos do cliente. Aguarda outras celebrações e pausa auto.
Cetro local, contador, feitiço e crédito arbitrário retirados; módulos em
archive/ui/park/. Campo legado park.cedros continua sendo ESCUDOS, sem migração.
Corrigido lookup secundário de apostas10→13 valores (até10.000, já aprovados no
motor). Não há alteração de PAYS, chances dos vilões ou roleta.

Regras: todas as verificações mantidas e distribuídas no mesmo lote atômico.
A revisão automática rejeitou propostas de reorganização ampla. A alternativa
aprovada reduz avaliação redundante do helper, sem mudar decisões ou argumentos
(prova executa corpos reais das regras em41.160 casos). Tipos, id, aposta
original, trinca de controles, prêmio10×, estoque e ledgers seguem obrigatórios.
Linhas dos controles reutilizam classificação já calculada; fórmula de feature
com símbolo único equivale à anterior/ao motor em60 mil casos válidos.

Validação: npm test293/293; focados finais55/55 (incluem prova do helper).
Rules95/95 completos +9/9 de Royal/fraude/estoques/máximo após ajuste do lookup.
Navegador: villain_dice_browser, royal_rewards_browser e circus_v6_browser PASS;
conferidos prints da ajuda e +100 moedas de aposta10, sem cetro. Build de produção
após integração, apenas conferência local; deploy desta tarefa é Pages.
Auditoria v6:1 milhão por aposta1/10/100/1000/2500/5000/10000, retorno89,977739%
(inclui Royal, roleta e roubos; sem recargas/presentes). Mais1 milhão por política:
tenth-high89,925024%; armor-farm90,119530%; alternada89,914204%; defesa fixa89,940365%.
Todos abaixo100%; PAYS `[1.2,0,.8,0,0,0,2.5,10,5,0,.4,0,0,0,0,0]` intactos.
Relatórios e hashes finais em circus-economy-v6-audit/stress.json; legado v4/v5
regenerado5 milhões por aposta requerida, ambos aprovados. High stakes gerados
pelo mesmo export auditV6({spins:1000000,bet}), sem outro modelo de simulação.
Painel atualizado: p-roleta-help, p-dice-inventory, i-pagam-escudos, i-cedro-sai,
t-se-tiver-0-roletas-o-t-69; apresentação do dado continua em avaliação visual.

Próximo passo exato: conferir sucesso do Pages no commit deste lote e testar
⚙→🎯→Controle (Royal), Ray/Toucan com estoques reais, e ajuda sob+. Se a
interpretação do dado para3/4 itens ou Tony mudar, reauditar antes de publicar.
Não integrar à main nem publicar regras/Hosting oficial nesta tarefa.
Guias: docs/PARQUE.md e docs/VILOES-DADO.md; ideias antigas em PLANO-V7 sinalizadas.

## Reequilíbrio Circus v6, apostas 2.500–10.000, roleta ×2..×10 e + embaixo de Configurações — Antigravity/Gemini,23/11/2026
Base `b65a2cd`. Preparado lote de promoção para `main`:
- **Reequilíbrio**: corrigida imunidade de vilões (`s.spins < 9` → `s.spins <= 9` em `cloud/park.cjs` e `prevSpins <= 9` em `firestore.rules`), corrigido `tenth-high` (de 95,95% para ~90,00%). Atualizado `tests/circus-trigger-prize.test.cjs` e `prototypes/circus-preview/browser-wallet.mjs`.
- **Apostas até 10.000**: adicionados `2500`, `5000`, `10000` em `cloud/engine.cjs`, `cloud/store.mjs`, `firestore.rules` (índices até 12 e teto de `peachBank`), `Fortune Circus.dc.html`, `ui/bridge-game.js` e `.dc.html`; fonte do botão de giro reduz para `38px` com `10.000`.
- **Roleta ×2, ×4, ×6, ×8, ×10**: nova sequência `[10,2,4,2,6,4,2,8,4,2,6,4,2]` para v6 em `cloud/park.cjs`, `prototypes/circus-preview/model.mjs`, `ui/park/wheel-palette.js` (`2` azul, `4` verde, `6` amarelo, `8` laranja, `10` rosa) e `firestore.rules`, com `WHEEL_SHARE_V6 = 0.20` (preservando roletas legadas `[1,2,3,5,10]`).
- **Botão `+` circular abaixo das Configurações**: `.kr-hud-ad` restaurado em `Fortune Circus.dc.html` e posicionado em `ui/park/spin-v7.css` logo abaixo de `.kr-menu-button` (`top: 67px`, `right: 23.667px`).
- **Verificações**: `npm test` (289/289 passaram); auditorias v6 (20M base ~89,999% + 4M estresse 89,73–90,01% + 2500/5000/10000 em 89,51–89,83%) e v4/v5 regeneradas; builds preview/produção e testes visuais de navegador validados. Próximo passo: acompanhar deploy oficial na `main` (`Publicar King Rico no Firebase`).

## Giro solto, resposta tátil e borda de madeira — Codex,23/11/2026
Base `8241316`. Encontrado backspin em roll.mjs: sinal do eixoX oposto ao
rolamento correto, freando no feltro. Corrigido; atrito0,12 e damping inicial
0,055/0,05 com arrasto progressivo. Lançamento padrão1,22→2,35 voltas totais.
Dado inclina/eleva no arrasto e conserva pose ao soltar. Hápticos6/16/8ms para
pegar/lançar/impactar; áudio intacto. Nova table.js gera quatro peças de madeira
com veios/polimento e base3D, abertura alinhada às paredes, geometria e feltro
ajustados no resize. Ângulo45° preservado. Sem mexer em resultado/economia.
Quatro testes físicos (incluindo sentido do giro e continuidade no release),
smoke integrado e print da mesa conferidos. Fontes completas no GitHub, sem
novo serviço nem imagem paga. Guia: docs/VILOES-DADO.md.
Próximo passo: confirmar o Pages deste commit e avaliar ⚙→🎯→Dado dos vilões
em https://ric-lab.github.io/King-Rico/Preview. Publicar somente prévia.

## Câmera intermediária do dado — Codex,23/11/2026
Base `2546b9e`. Pedido: meio-termo entre nível da mesa e vista do segundo andar.
Elevação45° substitui~72°; parâmetro compartilhado entre câmera, limites da
mesa e projeção do arrasto. Margem para a lateral visível do cubo e posição
inicial baixa. Só dois arquivos de execução alterados, sem mexer no visual dos
assets, áudio, resultado ou perdas. Dois testes físicos e smoke de lançamento
completo passaram; print da câmera conferido. Guia: docs/VILOES-DADO.md.
Próximo passo: confirmar workflow Pages deste commit e dono avaliar a câmera
em https://ric-lab.github.io/King-Rico/Preview (⚙→🎯→Dado do Tony/Tucker/Ray).
Prévia somente, sem integrar à main/oficial.

## Dado leve e mesa inteira — Codex,23/11/2026
Base `f003017`. Pedido: gesto tipo Pokébola, posição baixa e feltro realista.
Alterados só cena/gesto/material/testes do dado. Gravidade18, arrasto inicial
menor e progressivo no feltro; impulso final do dedo (110ms), arrasto visível,
retorno se cancelar ou tocar sem swipe. Câmera mais alta, dado menor no terço
inferior, paredes invisíveis adaptadas à tela inteira, sem sair por cima delas.
Tony usa patas, Ray escudos e Tucker roletas monocromáticas nas faces0–5.
Feltro procedural novo com fibras/relevo/sheen, gerador no Git (custo externo0).
Instrução separada do dado, sombra cobre a mesa inteira. Regras/valores de
roubo/recibos e produção intactos. Nenhuma correção de face depois da parada.
Seis testes de física/roubo passaram; navegador com os três vilões passou,
e repetição final com flick curto desde a posição real do dado também passou.
Prints conferidos. Guia atual: `docs/VILOES-DADO.md` (limpadas seções obsoletas
que ainda apontavam para demonstração isolada e dado marfim).
Próximo passo exato: confirmar sucesso do Pages deste commit e dono avaliar
⚙→🎯→Dado do Tony/Tucker/Ray em https://ric-lab.github.io/King-Rico/Preview.
Não levar a main: esta entrega é a prévia, com carteira fictícia.

## Caminho rápido do Pages — Codex,23/11/2026
Base `2b14ea1`. Escopo: workflow Pages, classificador, checagem estática e guias;
main/produção e jogo intactos. Regra compartilhada em `docs/skills/publicar.md`.
Comparação integral before→sha, todos os commits e renomes; [full ci], código,
base ausente e execução manual exigem completo. CSS/imagens/docs permitidos
usam build+JS/HTML check sem Playwright. Ambos publicam e conferem HEAD.
Testes cobrem push com vários commits, JS anterior ao CSS, renome, marcador,
base ausente e sintaxe quebrada no build/HTML inline.
Validação remota concluída: `e2c7b70` (contém JS/workflow) rodou TODA a
bateria e publicou com sucesso em9min28s: Actions45260092724.
`c4b4b87` mudou SOMENTE `ui/banner.css` (comentário, sem efeito visual):
publicou em1min08s, Actions45261867671. Build, ajuste Pages, sintaxe dos66
JS/MJS/CJS, parse HTML e HEAD passaram; os DOIS passos de navegador foram
pulados só nesse caminho rápido. Três testes locais do gate passaram.
Os dois commits foram enviados sem [skip ci]. Nenhuma alteração na main,
no workflow Firebase ou na lógica dos jogos. Painel `p-previa-ci-rapida`: feito.
Próximo passo exato: Claude/Gemini/Codex usar CSS para ajustes visuais quando
possível; conferir o caminho e a lista de arquivos no resumo Actions antes de
anunciar a prévia atualizada. Usar [full ci] se quiser regressão completa mesmo
em CSS. URLs dos runs: https://github.com/Ric-lab/King-Rico/actions/runs/45260092724
https://github.com/Ric-lab/King-Rico/actions/runs/45261867671

## Ajuste de pegada, feltro e parada do dado — Codex,23/11/2026
Base `2d097e7`, atualizado sobre `c3d2774` antes de enviar. Preservados raio e
novo número de patadas. Corrigido callback Array.from que lia terceiro argumento
inexistente e travava Tony. Prévia cancela CI antigo quando um novo commit o
substitui, mantendo todos os testes da versão nova.
Dado17% maior, posição inicial mais baixa; swipe aceita12px.
Feltro ganha textura tileável de fibras (`assets/materials/felt-grain-v1.webp`),
mapa de cor/relevo partilhado pelos três temas, gerado pelo script versionado.
Sai a orientação forçada após2,25s: `games/villain-dice/roll.mjs` simula o gesto
até o repouso e a cena reproduz a trajetória com uma simetria fixa escolhida
antes da exibição. Não muda textura, número ou orientação após parar.
Testes verificam gestos, repouso estável e face de cima realmente exibida.
Resultado, aposta, recibos e economia intactos. Próximo passo: dono conferir
posição, toque e parada na prévia habitual; publicar só Pages, não oficial.

## Coreografia literal dos vilões — Codex,23/11/2026
Base `e1e7785`. Pedido do dono: trinca → rosto central cresce além da tela →
mesa de feltro laranja/Tony, verde/Ray, azul/Tucker, rosto no centro → dado
SEMPRE vermelho por swipe → número ocupa a tela e cresce como transição →
Circus/modal da perda. Tony mantém suas três patadas antes do modal.
Implementado em `ui/park/villain-dice.js`, CSS e cena Three/Cannon existentes.
Saem o painel creme/cabeçalho e as animações extras de itens saindo do contador.
Mesma página, mesma rodada, mesmo resultado salvo; matemática não foi alterada.
Conferidos os três casos e as patadas; teste registra entering/ready/rolling/
result/returning/closed e a volta ao jogo. Sem refazer auditoria ou outros jogos.
Próximo passo: dono avaliar em https://ric-lab.github.io/King-Rico/Preview
(⚙→🎯→Dado do Tony/Tucker/Ray). Publicar somente a prévia normal; nunca isolada.

## Dado no Circus completo — Codex,23/11/2026
Base `e42e018`. Dono rejeitou página/demonstração separada e pediu avaliar no jogo.
Workflow isolado arquivado em `archive/workflows/dice-demo.yml`; o fluxo normal
Pages volta a construir a branch completa e `/Preview` abre o Circus habitual.
Dado: marfim com pontos, zero marcado, bandeja verde com aro dourado contínuo,
vilão/asset identificado e perda explícita antes de voltar ao jogo. Swipe real.
Saldo/estoques permanecem visualmente antes do roubo até a cena correspondente;
Tony mantém as três patadas. Tucker/Ray mostram os itens saindo do contador e
a quantidade baixando um a um. Mesmo recibo: nenhum novo débito ou sorteio.
Hold integrado no cliente real E em `prototypes/circus-preview/wallet-client.js`;
o build de prévia usa este cliente específico, não a parte superior de index.js.
Sem alterações novas na matemática. RTP por aposta variável continua bloqueando
LIVE; usuário autorizou avaliar o conjunto com a carteira fictícia da prévia.
CI52b713e: todos os navegadores passaram exceto uma amostra tardia do brilho
do spin (opacity0,786 em vez de>0,95). Teste ajustado para capturar no próprio
handler de press, mantendo o limiar e a regra, sem alterar o botão.
Todos os testes da prévia passaram entre a rodada completa e as correções
focadas; o smoke final conferiu Dado do Tucker pelo seletor, zoom e perda no
contador. Produção conferida após integração. Publicar só o Pages normal.
Próximo passo: dono validar no jogo em https://ric-lab.github.io/King-Rico/Preview
(⚙→🎯→Dado do Tony/Tucker/Ray). Não voltar à página separada. Oficial preservado.

## Link de avaliação do dado — Codex,23/11/2026
O dono precisa testar no celular, não apenas ler código. Nova demonstração
isolada em `prototypes/villain-dice-demo/`, usando as fontes reais Three/Cannon,
sem Firebase, carteira, apostas ou débitos. Face de teste explicitamente escolhida.
`tests/dice_demo_browser.py` passou com swipe, Three, face3 e zero chamadas à API.
Workflow `dice-demo.yml`: recompõe SOMENTE a prévia aprovada em `f7e8d185`
(run45094186274 bem-sucedido), acrescenta `/dice-demo/` e aponta `/Preview` a ela.
NÃO leva a matemática `cfefa81` aos jogos; os gates financeiros continuam intactos.
A prévia normal em `/circus/` e o oficial ficam nas versões aprovadas.
URL para o dono: https://ric-lab.github.io/King-Rico/Preview
Próximo passo: conferir workflow Demonstração isolada do dado e colher feedback.
A tentativa de novo destino Sites foi bloqueada por revisão automática antes
do envio de código/assets; o Sites criado está sem conteúdo publicado. Solução
adotada usa exclusivamente o GitHub Pages já autorizado para o projeto.

## Dado físico por swipe — Codex,23/11/2026
Base `bf53cd5`. Dono interrompeu o dado CSS e pediu Three.js: nova cena em
`games/villain-dice/scene.js`, física Cannon, lançamento pelo swipe ou botão,
quiques e seis faces0–5. Interface comum dos três vilões espera o gesto.
Face final salva no recibo, sem novo sorteio/débito durante animação.
Core/regras aceitam eventosv4; antigosv3 continuam compatíveis. Tucker0–5
roletas, Ray0–5 escudos (limitados ao estoque), Tony0–5 apostas (limitado ao
saldo/orçamento). Defesas atuais preservadas. Bubble Shooter registrado no TODO.
Conferidos swipe real, seis faces, teclado, fallback WebGL e cancelamento.
90 testes Firestore passaram; produção gerada após a integração.
Detalhes, testes e bloqueio financeiro: [VILOES-DADO.md](VILOES-DADO.md).
Auditoria:5 milhões por aposta fixa retornam89,9747%, mas estresse de aposta alta
perto do fim retorna95,9524%; NÃO publicar em live. Checkpoint sem deploy.
Próximo passo: dono validar gesto/arte; resolver a política de aposta variável
antes de publicar a matemática. Não foi feito ajuste silencioso na roleta.

## Escudo nos rolos + voos do escudo e da roleta aos contadores ovais — Antigravity, 21/11
Base `96d9960` puxada antes de editar; alteração só na prévia (`codex/penalty-clown-preview`).
- Célula 5 da slot machine trocada do trevo para `assets/symbols/shield-defense-rainbow-gold-v1.webp`:
  `ui/park/cabinet.css` (casas fixas e fitas giratórias), tabela `POWER-UPS` em
  `Fortune Circus.dc.html`, voo grátis em `ui/park/clover-free-spin.js` e
  miniaturas do seletor `🎯` em `prototypes/circus-preview/browser-wallet.mjs`.
- Voo do escudo (`ui/park/shield-wallet.js`, `ui/park/motion.js`, `ui/park/defense.js`,
  `ui/park/clover-free-spin.js`): `shieldTarget()` agora aponta para o contador
  oval visível sob `−` (`.park-key-count-shield img`), corrigindo o desvio de ~39px
  para cima da carteira oculta no HUD e pulsando o contador na chegada.
- Voo da roleta (`dance()` em `Fortune Circus.dc.html`): deixa de mirar a antiga
  `.park-basket` no topo direito (oculta) e voa em camada `z-index: 70` direto ao
  contador oval visível sob `+` (`.park-key-count-wheel img`) com brilho e pulso.
- Testes: `preview_motion_browser.py` e `special_feedback_browser.py`
  (`clover`, `wheel`, `defense`, `free`) passaram após `build:preview`; capturas
  conferidas visualmente (`work/special-clover-gold.png`,
  `work/preview-tickets-no-preference.png`, `work/special-clover-defense-flight.png`,
  `work/special-free-clover-flight.png`, `work/wheel-flight-{mid,land}.png`).
Painel: https://ric-lab.github.io/King-Rico/todo/
Prévia: https://ric-lab.github.io/King-Rico/Preview

## Escudo arco-íris com coroa dourada e joia azul — Antigravity, 21/11
Base `a69d719` puxada antes de editar; alteração só na prévia (`codex/penalty-clown-preview`).
- Gerado `assets/symbols/shield-defense-rainbow-gold-v1.{png,webp}` (1254×1254 /
  512×512 RGBA) mantendo silhueta e borda dourada originais, trocando o fundo
  verde por arco-íris contínuo no padrão da roleta/trevo e a coroa interna para
  ouro 3D com joia hexagonal azul-safira (`sym-crown.png`).
- Aplicado em `ui/park/index.js` (carteira oculta, contador redondo e modal
  *Seus escudos*), `ui/park/defense.js`, `ui/park/motion.js` e `ui/art-manifest.json`;
  testes `tests/shield_wallet_browser.py`, `tests/build.test.mjs` e
  `guidelines/asset-pipeline.md` / `DESIGN-SYSTEM.md` atualizados. Arquivo
  anterior `-green-crown-v1.*` preservado como histórico.
- Conferência visual nos prints `work/shield-wallet-{320,390}.png` e
  `work/special-clover-defense-flight.png`; `shield_wallet_browser.py`,
  `special_feedback_browser.py` (`defense`) e `tests/build.test.mjs` passaram.
Painel: https://ric-lab.github.io/King-Rico/todo/
Prévia: https://ric-lab.github.io/King-Rico/Preview

## Construção única da tecla azul — Codex,21/11
Base `64b11f2`. Refeito o encaixe como um corpo: tampa, extrusão e aro derivam
do MESMO contorno. Base dourada contorna o pé da extrusão com espessura uniforme,
sem a plataforma antiga maior e desencaixada. Altura azul9px, curso8px, sem
rotateX no clique. Formato externo reto/interno inclinado e posições preservados.
Teste focado e conferência visual passaram. Publicação na prévia solicitada pelo
dono após o checkpoint `af7f767`; este commit dispara o workflow Pages existente.
Próximo passo: dono validar na https://ric-lab.github.io/King-Rico/Preview
Oficial preservado.

## Junção tampa/lateral — Codex,21/11
Base `94a6d34`. Corrigida a lateral azul: agora deriva exatamente do path da
tampa, deslocado14px para baixo, em ambos os lados. A extrusão inclui a aresta
inclinada inteira; antes havia somente a frente, deixando o encontro truncado.
Teste focado spin_press_browser e inspeção visual. Checkpoint sem deploy.
Próximo passo: validar a amostra e agrupar publicação; URL pública ainda anterior.

## Contorno externo das teclas — Codex,21/11
Base `72f41cf`. Nova crítica do dono: ainda parece estranho. Corrigido o
paralelogramo: bordas externas verticais, somente a borda interna segue o spin.
Tampa e base redesenhadas juntas, extrusão vertical; símbolos recentralizados.
Teste local focado spin_press_browser e conferência visual. Checkpoint de fontes
com [skip ci] para evitar outro ciclo completo de deploy durante a iteração.
Próximo passo: dono validar a amostra; agrupar aprovação para atualizar a prévia.
A URL pública ainda não representa este checkpoint.

## Correção do encaixe azul — Codex,21/11
Base `b6fc55c`. Dono rejeitou a tampa torcida e o vão desigual entre frente e
fundo. Redesenhados os seis SVGs v2: arestas superiores/inferiores horizontais,
extrusão azul vertical (sem deslocamento lateral), perfil interno paralelo ao
spin na frente e atrás. Cores, posições, símbolos e mecânica preservados.
Teste focado: spin_press_browser. Próximo passo: validar o encaixe na prévia.

## Teclas laterais desenhadas para acompanhar o spin — Codex

Base `175697b`. O dono esclareceu que girar/inclinar o conjunto não resolve.
Seis SVGs `bet-key-{left,right}-{base,cap,side}-v2.svg` redesenham os contornos
internos para acompanhar as laterais do spin. Bases niveladas, símbolos retos,
sem rotação/skew do conjunto. Cada peça tem90px; esquerda14px, direita349px.
Mantidos ouro, azul claro, movimento de clique e funcionamento das apostas.
Conferência visual e teste spin_press_browser: toque, base fixa, aposta, auto e
cancelamento. Build de produção conferido após integração.
Próximo passo: dono validar o encaixe na prévia. Oficial sem alteração.
https://ric-lab.github.io/King-Rico/Preview

## Identidade King Rico na forma aprovada —20/11/2026 (Codex)

Base `2eaead6`. Dono aprovou FORMA/clique e pediu: ouro, roxo, fonte própria e
+/− azuis claros no mesmo estilo. Os paths do botão principal são idênticos aos
SVGs aprovados; somente as cores mudaram, com novos nomes para evitar cache.
- spin-king-base-gold-v1, cap-purple-v1 e side-purple-v1: base dourada/tampa roxa.
- Baloo 2, peso800, normal, só aposta. Sem itálico nem textos novos.
- Teclas laterais têm base dourada fixa, lateral azul e tampa azul-clara separada;
  afundam sem mover a base. Mesmo alvo/posição, símbolos e ação de aposta.
- Contorno de hold/auto, sons, escudos e regras mantidos. Passaram o teste focado
  de clique/auto/cancelamento/+/− e a conferência da paleta nos dois modos de movimento.
Próximo passo: dono conferir o acabamento na prévia; não publicar main sem pedido.
https://ric-lab.github.io/King-Rico/Preview

## Botão da referência + cinco escudos —20/11/2026, Codex

Base `e841597`. Pedido atual substitui a proposta coral/GIRAR: copiar a FORMA
Coin Master, só aposta na tampa, luz percorre a borda para ligar auto.
- Três SVGs editáveis spin-cm-{base,side,cap}-v1 em assets/machine, medidos pela
  gravação. Tampa achatada/arqueada, laterais inclinadas e base azul-cinza fixa.
  Sem GIRAR, moeda ou dica dentro do botão. Mesma posição/alvo na tela.
- Flash100ms no contato; path SVG percorre650ms e o auto usa o mesmo tempo.
  Percurso completo fica aceso no auto; cancelar/parar limpa. Native wager intact.
- + com duas linhas SVG centradas, espessura igual ao −; teste confere1 incremento.
- Cinco escudos em coluna abaixo do saldo, preenchidos de cima para baixo; vazios
  ficam apagados. Mesmo estoque salvo, sem contador numérico visível.
- Coleta voa ao slot que será preenchido; defesa sai do último cheio. O voo
  segura a chegada opaca antes da nota/contagem e só depois desaparece: evita
  nota após sumir quando o navegador atrasa quadros. Cadência nominal620/400ms.
  Ray copia e
  devolve o conjunto atualizado. paintShields concentra a apresentação do estoque.
Verificação local: shield_wallet, spin_press, special_feedback, Ray, Circus v6
e preview_motion passaram. Máscaras/voos chegam ao slot correto; notas individuais
antes do fade. A tolerância de relógio de parede admite quadros do compositor,
mas o teste mantém620/400ms nominais, um item visível e contato opaco.
Próximo passo: dono conferir a FORMA/clique na prévia; não levar à main sem pedido.
https://ric-lab.github.io/King-Rico/Preview

## Spin coral — refinamento livre pedido pelo dono,20/11/2026 (Codex)

Base `a1cbd43`. Proposta na prévia, ainda aguardando avaliação estética do dono.
Tampa vermelho-coral elevada sobre base dourada quente; lateral vinho conecta
os botões −/+. GIRAR é o destaque claro, com moeda+aposta em segunda linha.
A tampa começa no topo do botão, lateral26px; desce23px e inclina10° ao apertar,
deixando3px de lateral e uma cavidade menor. Mantém65/140/160ms e alvo original.

A paleta do pulso vem agora da variável CSS --park-spin-paint, inclusive ao
recomeçar o ciclo. Não pode retornar ao vinho antigo no primeiro giro.
Corrigido scroll horizontal interno da cena ao focar/capturar o controle3D:
container fixo usa overflow:clip; teste confere que a tela não desloca32px.
Passaram toque/auto/cancelamento e preview_motion (sons/pulso/bônus). Testes da
paleta e poses foram atualizados para a direção autorizada, sem mexer em regras.
Próximo passo: dono testar a aparência/sensação na prévia; oficial não alterado.
https://ric-lab.github.io/King-Rico/Preview

## Clique mecânico do spin —20/11/2026, Codex

Base `d2f4e32`; aplicada a referência real em guidelines/references/coin-master/.
Aro/base imóveis. Tampa e texto descem22px, com projeção rígida22° que encurta
sua superfície; a lateral frontal cai de25 para3px. A cavidade atrás é escura,
não um preenchimento dourado. Botão mantém vinho/dourado e geometria do layout.

Descida65ms; toque curto completa140ms de contato visual; retorno160ms.
Movimento reduzido usa pose imediata e mínimo80ms. Isso não atrasa aposta/rolos:
só a remoção de data-tactile-held é temporizada. Sons/hápticos preservados.
Regressão spin_press_browser cobre toque real, aro imóvel, texto na tampa,
automático, cancelamento e ausência de giro extra. Passaram localmente os testes
do clique e preview_motion_browser (inclui sons/pulso/bônus). Screenshots no CI.
Próximo passo: dono avaliar a sensação na prévia; não promover à main sem pedido.
https://ric-lab.github.io/King-Rico/Preview

## Vídeo do botão Coin Master compartilhado —20/11/2026, Codex

Referência organizada na main em `28510d0` e copiada integralmente nesta branch:
`guidelines/references/coin-master/` contém MP4 original de6,83 s, folha do clique
e README com análise visual/timings. SHA-256 preservado; fora de assets/runtime.
Próximo passo: usar a referência na próxima iteração do clique. O botão atual,
layout, sons e economia não foram modificados. Checkpoint de fontes, sem deploy.

## Ajuste de espaços e máscaras —20/11/2026, Codex

Base `716d60e`. Gap prêmio→máquina reduzido de23,5 para11,75 unidades (50%).
Gabinete sobe11,75; spin e −/+ sobem18,5. Gap máquina→spin passa de22,32 para
15,62 unidades (−30%). Valores nativos do palco453×802, escalados juntos.
Pulso dourado e apagado foram movidos para dentro de `.park-cabinet-body`:
antes ficavam fora do grupo e conservavam a geometria anterior. A regressão
confere os limites de cada máscara contra cada rolo em320/390/412px.
Passaram layout móvel e as oito linhas premiadas com voo de moedas.
Próximo passo: dono conferir a prévia. Continua sem alteração da economia/oficial.
https://ric-lab.github.io/King-Rico/Preview

## Wireframe do dono — alinhamento Circus v7 (20/11/2026, Codex)

Parti de `645c712`, mantendo a etapa do escudo e a economia existente.
- Mostrador branco e valor estão juntos em `.park-prize-block`, com posição única
  (158px no palco nativo); o número não pode subir separado da placa.
- Máquina em `.park-cabinet-body`: fundo, rolos, efeitos e aro recebem uma única
  transformação. Removida a chamada de `machine-scale.js`, que trocava a origem
  dos rolos por peça e deixava o papel sair por baixo do aro. Não reativar.
- Spin começa em620px nativos (antes694px). −/+ centralizados na mesma altura.
  Em390×844, o botão começa em573px: sobe64px e sobra cenário antes do banner.
- Contador de roleta oculto. Estado/recibos antigos continuam disponíveis até
  a migração de economia v7; nenhuma chance, pagamento ou som foi alterado.
- Conferência visual em320/390/412px e giro premiado real: valor cabe na placa,
  papéis dentro do aro, destaque/linha alinhados. Regressão própria no runner.
  Passaram circus_payout_browser (linhas/moedas), preview_motion_browser
  (roleta/subida/retorno) e special_feedback (contador oculto). A regressão
  legada do Tucker agora mede a âncora sem exigir que o contador reapareça;
  v6 lê o texto do contador oculto pelo DOM, não pelo texto visível.

Próximo passo: dono validar a composição no link único. Continuar o PLANO-V7
pela etapa3; decisão do Ray continua aberta. Oficial não foi alterado.
Prévia: https://ric-lab.github.io/King-Rico/Preview

## Continuação do Claude — escudo v7, etapa 2 (20/11/2026, Codex)

Base puxada: `86e1f66` (máquina 10% maior, giro/auto/botões v7). Preservado o
layout de Claude. Plano atual: docs/PLANO-V7.md; o topo antigo estava desatualizado.
- Arte do escudo aprovada guardada em PNG e WebP: assets/symbols/shield-defense-green-crown-v1.*
- Contador 0/5 no cabeçalho, abaixo do saldo, com botão de toque mínimo44px.
  Mesmo estoque/recibos salvos v6; sem novo saldo local de defesa.
- Defesa/coleta usam o escudo; origem e destino dos voos acompanham o novo lugar.
  Ray carrega a placa real e ela retorna com o estoque confirmado. Popup atualizado.
- Verificação: defesa Tony e consumo único, v6/coleta/defesas, Ray/reload;
  quatro larguras móveis e saldo100.000.000,65, com fonte preservada.
  Unitários de defesa e giro grátis passaram. A regressão dos contadores agora
  distingue o escudo horizontal no HUD da cesta vertical. Capturas em work/, sem erros JS/404.
- Só interface/arte: motor, chances, pagamentos e regras não alterados. Não publicar main.
- A regra nova do Ray está pendente do dono; enquanto isso, conserva o comportamento
  v6 (rouba o estoque). Royal Rico ainda paga cedros locais: não declarar a migração
  dos prêmios concluída. Bubble Rico e economia v7 continuam pendentes.

Próximo passo exato: dono validar escudo/contador e decidir Ray; seguir a etapa3
(tirar Happeach/Tucker/feitiço) do PLANO-V7, depois trevo na barriga e prêmios dos
minigames. O plano pede uma etapa de cada vez, sem promover o pacote incompleto.
Prévia compartilhada: https://ric-lab.github.io/King-Rico/Preview

## Artes para Claude — 17/11/2026 (Codex)

- Logo aprovado: `assets/brand/king-rico-wordmark-color-crown-v1.png`.
  KING sobre RICO, letras coloridas, losango no K e coroa padrão com pedra azul,
  sem tecido roxo. Guardado, sem aplicar à interface.
- Trevo para o bônus de trinca: `assets/symbols/clover-green-bonus-v1.webp`
  (512×512, transparente). Fonte: mesmo nome em PNG (1254×1254).
  TUDO verde: folhas, contornos e caule. A proposta verde com dourado foi
  rejeitada. Não substituir o trevo arco-íris normal sem pedido do dono.
- Apenas assets/documentação compartilhados; sem publicar prévia ou oficial,
  sem alterar regras, matemática ou animações.

Próximo passo: Claude pode usar o WebP verde no bônus de trinca; o logo aprovado
fica reservado até o dono indicar a aplicação. Catálogo: assets/brand/APPROVED-ART.md.

## Publicação oficial autorizada — 17/11/2026 (Codex)

Candidato baseado na prévia `dddc82b` inteira e nos três commits exclusivos
da main incorporados por merge sem regressão de código, preservando os assets,
sons, economia v6, personagens, Good Luck, roleta, trevo e raios aprovados.
Pedido do dono: levar ao oficial e retirar ferramentas de teste.

- Build de produção remove fisicamente o seletor de resultados do menu.
  Não carrega carteira fictícia, saldo local ou presets; config é king-rico.
  Acionador legado testFill removido. A prévia mantém seu seletor exclusivo.
- Bloqueio Firestore resolvido: as mesmas verificações atômicas ficam divididas
  entre carteira, estado e recibo, dentro do limite por avaliação. Histórico
  v1–v5 preservado; v6 valida avulsos, substituição da cabeça na defesa,
  prêmio exato, bônus e token de giro grátis. Ledgers conferidos na criação
  imutável do recibo; continuam obrigatórios no mesmo batch.
- Corrigida inicialização do ledger v5 quando ainda não existia. Nenhuma mudança
  em chances, PAYS, RNG, banco, roleta ou pagamentos do motor.
- Regras: 81/81, incluindo legado, falsificações e grátis concorrente/replay.
  Navegador real emulado: giro, ausência de presets, Google persistente,
  saldo/roletas após refresh, assets carregados, nenhum erro JS/404.
- `npm test`: 53/53 arquivos também na repetição final. Build de produção
  gerado após integração; pacote inspecionado sem seletor, testFill ou wallet
  fictícia. Giro grátis premiado adicional passou com saldo zero e dois aparelhos.
  O workflow de main deve confirmar a entrega.
- `npm run test:integration` agora usa circus_live_browser.py; o navegador
  antigo do parque permanece guardado, porque as atrações estão arquivadas.

Próximo passo: acompanhar Publicar King Rico no Firebase do commit desta
entrega e confirmar regras + Hosting. Não confundir commit com deploy concluído.
Oficial: https://king-rico.web.app
Prévia: https://ric-lab.github.io/King-Rico/Preview

## Trevo e raio arco-íris aprovados — 17/11/2026 (Codex)

Artes aprovadas pelo dono aplicadas somente à prévia: trevo dourado/arco-íris
nos rolos parados e em movimento, tabela POWER-UPS, contador, defesa e voo do
giro grátis. Dois raios dourados/arco-íris no topo das barras, com pulso e
iluminação existentes. Sprites novos em WebP separados; atlas antigo preservado.
Sons, energia Good Luck, pagamentos, Firestore e main não alterados.
Teste focado: reel-tape passou; special_feedback_browser (clover) passou,
com inspeção da captura móvel 390×844. Build de prévia concluído.
Teste preview_motion atualizado: antigas nuvens ausentes; dois raios carregados
no topo dos tubos, conforme o novo pedido aprovado.
Registro da etapa anterior: arte validada; bloqueio de regras resolvido na
entrega de 17/11 acima.
Prévia: https://ric-lab.github.io/King-Rico/Preview

## Good Luck: raio em 3 sprites 9:16 — 16/11/2026 (Antigravity)

Pedido na prévia (`codex/penalty-clown-preview`), sem mexer em tempestade,
clarão, onda, faíscas, som, vibração, tempo do impacto ou matemática/regras:
- Novos sprites `assets/machine/goodluck-bolt-1.webp`, `-2.webp` e `-3.webp`
  (540×960 em 9:16, branco e cinza claro sobre fundo `#000000`, zigue-zague com
  galhos, brilho largo e faíscas na ponta central inferior), pré-carregados no
  grupo `circus` em `ui/art-manifest.json` e registrados em
  `guidelines/asset-pipeline.md`.
- `ui/park/goodluck-energy.js` (`strike()` / `peachPress()`) + `ui/park/park.css`
  (`.park-gl-bolt` com dimensões exatas de `innerWidth × innerHeight` sem
  esticar `100vh` no celular e `mix-blend-mode: screen`): alterna entre os 3
  sprites nas piscadas, mira a ponta no centro visual de `.park-spin-face`
  (meio do botão **KING RICO**), remove o círculo colorido (`.park-gl-ring`) e
  o ponto parado antes do impacto (`fill: 'forwards'` nas 14 faíscas), troca o
  fundo escurecido quase preto por céu violeta-índigo colorido com `--gl-c` e
  dispara `fc.sfxLightning` sincronizado ao raio (`ui/park/circus-sfx.js`).
  Classe `.park-gl-bolt` preservada.
- Testes e inspeção visual: `npm test` (`276/276`) e navegador
  `tests/special_feedback_browser.py` passaram, com capturas
  `work/special-goodluck-bolt.png` e `work/special-goodluck-click.png` conferidas em `390×844`.
Painel: https://ric-lab.github.io/King-Rico/todo/
Prévia: https://ric-lab.github.io/King-Rico/Preview

## Good Luck: nem sempre Big Win, barra vazia e raio vertical —16/11/2026

Pedido atual executado na prévia, base719d5a5 puxada antes de editar.
- Motor v6: retirado piso20×; valor agora é exatamente o da grade.
  FEATURE_HIT_V6=0,29 mantém média com telas cheias ocasionais e muitos
  bônus pequenos de cinco giros. PAYS e demais chances preservados.
- Interface: não elevar recibo para mínimo10×. Bônus abaixo20× usa contagem
  normal/voo de moedas; hold até a coleta, sem modal Big Win ou crédito falso.
- Tubos gastos: hold visual0 persiste no fim e na recarga; ledger10 não
  repinta a barra. Somente próximo giro confirmado libera e recebe roxo.
- Novo asset geométrico `goodluck-bolt-v1.svg`: raio iridescente vertical,
  contato dispara clique e depois giro. Mantida drenagem, sem feixes laterais.

Auditoria5M por aposta (20M):
- 1: 89.990156%.
- 10: 89.989296%.
- 100: 89.989296%.
- 1000: 89.989296%.
175121/226894 bônus terminam cinco rodadas abaixo20×.
Quatro estresses1M passaram; relatórios/hashes atualizados. V4/v5 refeitas para
conferir caminhos históricos. Unitários de bônus pequeno e legado passaram.

Navegador focado já passou: cinco giros, bônus4 moedas para aposta10, sem
Big Win; barra continua0 em snapshots, recarga e só cresce no giro seguinte.
Raio e tubos gastos capturados/inspecionados. Navegador final passou após o
hold da contagem: saldo mostrado exatamente igual ao confirmado, oito moedas
no total (quatro iniciais + quatro de bônus), sem prêmio inventado.
Suíte npm test:53 arquivos passaram.

Regras: ajustada somente v6Feature para prêmio exato; rodada antiga continua
pelo recibo salvo. `test:rules` novamente67/80,13 falhas de expressão; não
publicar regras nem main. Legado/deploy REST preservados. Documentação atual
em PARQUE, DESIGN-SYSTEM, assets/machine/README e log do asset.

Fechado: npm test53 arquivos, navegadores special_feedback/Good Luck e
circus_v6 passaram; saldo mostrado confere com o confirmado. Build de produção
gerado após a integração. Próximo passo: commit/push compartilhado e conferir
Pages antes de entregar /Preview atualizado.
Painel: https://ric-lab.github.io/King-Rico/todo/
Prévia: https://ric-lab.github.io/King-Rico/Preview

## Complemento: automático também espera o trevo — 16/11/2026

`cc96f86` passou no Pages (Actions43792305548) e publicou as três correções.
Complemento do mesmo pedido: spin/doSpin agora exigem autorização do contato
do trevo quando há giro grátis pendente. Isso cobre chamadas diretas do auto,
não só o intervalo que inicia o voo. Token trocado/consumido durante o caminho
não vira aposta paga. A retomada espera a raspadinha terminar antes de voar.
Teste novo desliga o intervalo de250ms e chama doSpin diretamente: só pede o
grátis após o impacto, com aposta efetivamente debitada0. Grátis normal também
passou; sem alteração financeira. Próximo: commit/push desse complemento e
confirmar Pages no SHA final; manter link único /Preview.

## Trevo no spin e destaque sem fantasma — 16/11/2026 (Codex)

Base puxada: `fa8bc46`, já publicada com sucesso por Actions43784606880.
Pedido atual atendido só na apresentação, sem alterar matemática/recibos/regras:
- Giro grátis: trevo da trinca faz arco de1,05s até o centro do botão. Só no
  contato chama pressSpin/spin/pressUp nativos; antes disso não há nova
  requisição. Sem balão +1. Origem na retomada: contador, se faltar a grade.
- Defesa: retirados balão, CSS e hint “Trevo da sorte te protegeu”. Mantidos
  aviso sonoro, voo, contato e troca confirmada no recibo.
- Destaque: linhas/células precisam combinar com a grade atual (pagante ou
  trevo especial confirmado); não aceitar só winCells/winLines antigos.
  Queue/confirmação limpam imediatamente o destaque, inclusive no auto.

Testes focados de navegador passaram: grátis espera impacto e mantém débito0;
defesa sem legenda; estado antigo da primeira linha sobre grade perdedora não
produz halo/pulso, enquanto combinação válida continua dourada. Capturas do
voo e da grade perdedora inspecionadas. Node: colunas, grátis/replay e tinta
passaram. Suíte completa fica no workflow da prévia; não repetir auditoria
financeira para esta alteração visual. Build de produção passou após integração.

Próximo passo: commit/push do lote na branch compartilhada
e conferir sucesso do Pages antes de anunciar atualizado. Não promover main
(novo saldo v6 segue com bloqueio de regras descrito abaixo).
URL única: https://ric-lab.github.io/King-Rico/Preview
Painel: https://ric-lab.github.io/King-Rico/todo/

## Revisão de trevos/controles — 16/11/2026 (Codex) — só prévia

Pedido atual, quatro pontos:
1. Nova trinca quando já havia5 trevos salva um giro grátis da mesma aposta.
   `cloverFreeBetUnits/cloverFreeSpinId` persistem na carteira. Grátis é outra
   operação com débito zero; o token impede que uma tentativa em outro aparelho
   vire aposta paga. Replay antigo não recria o benefício. Pode renovar caso
   saia outra trinca com estoque cheio. Se havia4, apenas completa5.
   Prêmios da rodada inicial preservados. Ledger/RTP contam o custo real zero.
2. Defesa: antecipação0,5s, voo por arco contínuo1,1s, rotação suave; anel de
   contato e pulso na substituição, mantendo cálculo confirmado no recibo.
3. Power-ups68×64, asset30px acima e número18px abaixo, próximos do prêmio e
   alinhados na mesma base. Captura inspecionada em390×844.
4. Good Luck sem raios (código/SVG/CSS removidos); cinco consumos de líquido
   mantidos, com clique físico/sonoro do botão a cada giro.

Seletor 🎯 ganhou **Trevos cheios**, de uso único, para testar o bônus sem esperar
acumular. Grátis automático respeita celebrações, menu/modal e visibilidade.
Se recarregar, retoma a pendência salva; se a animação falhar, custo continua zero.

Verificado: testes específicos de motor/carteira/transação (32 testes store),
regressão special_feedback completa e circus_v6_browser; nova conferência de
free/token após atualizar ambos os clientes; preset também passou.
Auditorias v4/v5/v6 refeitas com hashes atuais. V6:5M por aposta, retornos:
- 1: **89.9993416%**, 84 grátis incluídos.
- 10: **89.9995217%**, 78 grátis incluídos.
- 100: **89.9994857%**, 81 grátis incluídos.
- 1000: **89.9994857%**, 81 grátis incluídos.
Quatro estresses de1M passaram: 90.0667%, 90.0073%, 89.9858%, 89.9943%.

Bloqueio oficial anterior preservado (última rules67/80;13 falhas de expressão).
Não alteradas regras/dispatcher; nova pendência de validar token/débito zero
registrada em CIRCUS-V6-VALIDACAO. Mudança mínima no store usa spinCost e valida
o token; preserva whitelist, aposta, replay/fingerprint e limites legados.
Nada deste lote deve ir à main sem os testes positivos de regras e integração.

Suíte Node final:52 arquivos passaram; build de produção gerado após integração.
Voo/contato da defesa reconferidos no navegador, com captura do arco inspecionada.
Próximo passo: publicar o lote na prévia Pages e
conferir Actions pelo SHA. Link único: https://ric-lab.github.io/King-Rico/Preview
Painel compartilhado: https://ric-lab.github.io/King-Rico/todo/

## Lista de especiais concluída — 16/11/2026 (Codex) — somente prévia

Seis etapas feitas uma por vez, com checkpoints compartilhados: `af64a3c`
(trevo dourado/festa), `58292a3` (música/voo de roletas), `4c6d904` (defesa com
troca central e possível prêmio), `2e5a945` (vilões avulsos/pares), `220f879`
(Good Luck direto/combustível/raios), `42a90f8` (contadores verticais).
O commit final reúne auditorias, guias e testes e dispara uma única prévia Pages.
URL única: https://ric-lab.github.io/King-Rico/Preview
Painel: https://ric-lab.github.io/King-Rico/todo/

- Trevo usa a linha/fundo dourados nativos e festa antes de viajar ao estoque.
- Música original de roleta intacta: dança 2,3s/duas voltas, chegada 2,77s;
  intervalo 3,3s entre roletas. Sem jingle de linha simultâneo. Se vier trevo,
  sua festa espera as roletas. Teste combinado passou sem sons sobrepostos.
- Defesa consome um trevo, avisa, voa à cabeça central e revela a troca do
  recibo; pode completar linha transversal. Uma aposta/um recibo, sem respin
  cobrado e sem roubo. Não é uma troca puramente cosmética.
- Avulsos/pares usam apenas casas sem prêmio; preservam linhas e especiais.
  Não geram ataque e não alteram as chances dos eventos reais. Seletor 🎯
  permite testar os dois casos.
- Good Luck entra antes do giro base visual; mantém o prêmio inicial na soma
  final. Cinco cargas gastam 8/6/4/2/0 com raios de cores distintas, sem clique
  manual. Nuvens dos tubos removidas. Mantida a saída antecipada por grade cheia.
- Contadores 86×90: asset44×44 acima e quantidade22px abaixo, com respiro.
  Tucker/Ray carregam o mesmo arranjo.

**Auditorias refeitas:** v6 5M por aposta (20M): 1 =89,9988316%;
10 =89,99897166%; 100 =89,99892966%; 1000 =89,9989296606%.
Quatro estresses de1M: décimo-alto89,9872%, cultivar-trevos90,0265%,
alternar-apostas89,9843%, estoque-cheio89,9965%. Zero gatilho sem prêmio.
V4/v5 históricos também refeitos (20M cada); hashes atuais nos relatórios.
PAYS/pesos/chances de ataque/banco da roleta preservados.

**Verificação:** npm test passou (51 arquivos); navegador novo passou todas as
seis etapas, incluindo roletas+trevo juntos, troca pagante e Good Luck com uma
requisição paga/cinco cores. A regressão antiga da transição foi atualizada
para exigir ausência das nuvens, em vez de tentar medir o brilho de um asset
removido. Os 15 arquivos de navegador passaram (14 na execução completa e
a regressão de transição após atualizar a expectativa obsoleta). Regressões de
som de roleta, Tucker/Ray com contadores e prêmio/voo de moedas passaram.
Teste sob `/King-Rico` passou: rotas/assets, giro/replay/recarga, Firebase
desabilitado, zero erro/404/fuga de prefixo. Build de produção passou após
a integração; dist não é fonte e não foi commitado.

**Bloqueio oficial preservado:** test:rules novamente67/80, as mesmas13 falhas
positivas no limite de1.000 expressões. Nenhuma regra alterada. Além disso,
validar `defense.beforeGrid/cell/replacement` e vilões avulsos no Firestore antes
de integrar. Main/oficial continuam em `9808d53`; esta entrega usa carteira
fictícia Pages. Não promover nem publicar regras a partir deste lote.

**Próximo passo exato:** conferir Actions da prévia pelo SHA do commit final
(sem `[skip ci]`), validar visualmente no link único e recolher feedback do dono.
Para levar ao oficial: tarefa separada de regras/recibo com todos os positivos,
negativos, replay e recarga passando antes de qualquer publicação main.

## Etapa 6 local conferida — 15/11/2026 (Codex)

Power-ups do topo agora usam contador vertical de 86×90: ícone 44×44 acima,
quantidade abaixo e respiro entre eles. Base alinhada ao mostrador do prêmio;
clones carregados por Tucker/Ray mantêm o mesmo arranjo. Teste de geometria em
390×844 confirmou alinhamento e espaço livre, captura inspecionada. Também
encadeadas as celebrações de roleta e trevo quando coincidem; o trevo espera a
música da roleta acabar antes da sua festa, e a contagem em moedas vem depois.
Checkpoint sem deploy. As seis etapas estão implementadas; próximo passo:
importar relatórios de auditoria concluídos, rodar testes finais em sequência
(sem build durante navegador), ajustar guias e publicar uma única prévia Pages.

## Etapa 5 local conferida — 15/11/2026 (Codex)

Good Luck é identificado no recibo antes de girar a rodada base: entra direto
com a chamada/háptico do bônus, sem um giro normal anterior. O prêmio em moedas
da grade inicial continua no crédito confirmado e é somado à apresentação final
do Good Luck. Uma aposta apenas; cinco rodadas usam o plano já confirmado.
Saiu a nuvem de cima dos tubos. Cada carga envia dois raios ao botão e consome
2 dos 10 níveis (5 cargas: 8/6/4/2/0), na cor do topo do líquido gasto; sem clique
mecânico simulado. UI deriva a apresentação da energia separadamente do ledger.
Teste local verificou zero início de rolo normal antes do bônus, cinco cores,
uma requisição paga e prêmio final igual ao recibo completo. Seletor Good Luck
corrigido para não inserir o draw de vilão quando o contador já está em 9.
Checkpoint sem deploy. Próximo passo: empilhar asset/quantidade dos contadores,
conferir o conjunto, concluir auditorias e publicar uma única prévia.

## Etapa 4 local conferida — 15/11/2026 (Codex)

Grades comuns agora podem terminar com 1/2 vilões em casas que não participam
de prêmio. Nunca substitui células pagantes, trevos, roletas ou controle; não
produz trinca de vilão sem evento de ataque e não causa roubo. Chances dos ataques
reais preservadas. Seletor 🎯 inclui Vilão avulso / Par de vilões, forçando o
sorteio por RNG do motor, não editando a grade depois. Testes de 5.000 grades
confirmaram avulsos/pares, recibo/prêmio consistente e preservação de especiais.
Checkpoint sem deploy. Próxima etapa: Good Luck entrar diretamente no giro
confirmado, retirar nuvens e consumir a barra em cinco raios automáticos.

## Etapa 3 local conferida — 15/11/2026 (Codex)

Defesa passa a ter recibo final: defense.beforeGrid (ameaça de três vilões),
cell/replacement e grid/res/winUnits finais. Um trevo impede roubo de Tony ou
Tucker, voa ao vilão central e o substitui; a troca pode completar uma linha
pagante transversal. Debita uma aposta e uma defesa; não cria segundo giro.
Renderer mostra beforeGrid até o impacto, depois usa o grid final e o payout
normal. Teste local confirmou 3→2 cabeças, uma defesa consumida e prêmio real,
sem cena de roubo; testes de 400 defesas cobrem ganhos e trocas sem prêmio.
Checkpoint sem deploy; auditorias da economia serão refeitas após etapa 4.
A forma nova do recibo ainda depende da tarefa Firestore: não promover main.
Próximo passo: avulsos/pares de vilões em células sem prêmio, preservando tudo
que paga e os símbolos especiais; depois Good Luck/contadores.

## Etapa 2 local conferida — 15/11/2026 (Codex)

Música original sfxDance preservada. Roleta dá duas voltas em 2,3s e chega ao
contador em 2,77s, junto ao fim da música; jingle da linha é suprimido se a
rodada tem roletas. Duas roletas começam com intervalo de 3,3s, sem empilhar
as músicas. Teste local special_feedback_browser.py mediu 3299,6ms e zero
jingles de linha. Checkpoint de fonte, sem deploy. Próxima etapa: defesa do
trevo substituir a cabeça central com recibo final consistente e possível
prêmio; depois vilões avulsos, Good Luck e contadores conforme a lista.

## Lista de especiais — execução sequencial, 15/11/2026 (Codex)

Pedido novo em seis etapas, registrado no painel p-special-clover,
p-special-wheel-audio, p-special-defense, p-villain-scatter,
p-goodluck-energy, p-powerup-columns. Etapa 1 pronta localmente: trincas de
trevo entram nas linhas/células douradas sem alterar prêmio em moedas;
símbolos giram com halo dourado e pequena fanfarra antes da coleta. Teste em
390×844 confirmou uma defesa creditada, linha dourada e celebração. Fonte
compartilhada neste checkpoint; ainda não é publicação da prévia.
Próximo passo desta sessão: sincronizar a música original da roleta com uma
dança/voo mais longa e serializar várias roletas, depois defesa/suspense,
Good Luck e contadores. Não mexer no Firestore/main: bloqueio conhecido segue.

## Prêmio no giro da 5ª roleta e da barra cheia — 15/11/2026 (Codex)

Pedido do dono aplicado em cloud/engine.cjs (somente perfil v6): o giro que
completa cinco roletas guardadas e o que ativa Good Luck também têm prêmio
em moedas na grade inicial. Preserva prêmio já existente; caso zero, escolhe
uma das oito linhas que não contém roletas e completa trinca de ingresso
(0,4×). Recalcula prêmio/linhas/células juntos, antes da animação. Roletas
coletadas, saldo residual do banco, tabela, base acumulada dos bônus e chances
dos vilões preservados. Isso não troca a base acumulada da roleta pelo valor
da última aposta. Fontes prontas para a prévia; não promover a main enquanto
persistir o bloqueio das regras abaixo.

**Verificações:** npm test **268/268**, navegador circus_v6_browser passou
(inclui os dois gatilhos com res.win>0); produção gerada após a integração.
Teste novo cobre todas as apostas, posições de 1/2 roletas, prêmio existente,
rodada comum sem prêmio e replay após recarregar sem crédito/débito duplo.
Teste de build atualizado para a rota Penalty já aprovada na branch; teste de
integração Ray passa a esperar corretamente ausência de defesa de trevos.

**Economia:** 5M giros por aposta (1/10/100/1000), 20M total: retornos
89,9983632% / 89,9983033% / 89,9981313% / 89,9981313%. **650.474 aberturas**,
zero sem prêmio em moedas. Stress 1M por cenário: décimo alto 90,0043%,
cultivo de trevos 89,9849%, alternância 89,9987%, estoque cheio 89,9981%.
Bruto sem Tony agora ~93,11–93,15%; líquido ~90% pelo controle existente,
sem reduzir os multiplicadores. V4/v5 também reexecutados (5M/aposta) porque
compartilham o arquivo do motor; relatórios/hashes atuais no Git. Comandos:
node scripts/circus-v6-audit.mjs; node scripts/circus-v6-stress.mjs.

**Firestore:** suíte executada: 67/80 passaram, 13 falharam por atingir o
limite de 1.000 expressões, inclusive testes preexistentes v5/v6. Dois casos
novos wheel-prize/bar-prize registrados para a futura integração. Nenhuma
regra/dispatcher alterado; oficial/main permanecem intactos. Esta publicação
é só GitHub Pages com carteira de teste, conforme o dono confirmou.

Próximo passo: validar os dois gatilhos usando ⚙ → 🎯 (Good Luck / Roleta)
na prévia única https://ric-lab.github.io/King-Rico/Preview; confirmar Actions
deste commit antes de anunciar a publicação. Desbloquear Firestore é tarefa
separada t-firestore-v6.

## Véu e botão inicial da raspadinha restaurados — 15/11/2026 (Codex)

**Decisão nova do dono:** voltar com o esbranquiçado e o botão que libera o
feedback antes de raspar. Substitui a orientação anterior de começar sem esse
toque. O cartão agora exibe véu branco/blur sobre as nove casas e botão azul
**TOQUE PARA RASPAR**. O toque real aquece áudio/vibração, retira o véu em 160 ms
e não raspa nenhuma casa; a primeira raspagem acontece depois, já com feedback.
REVELAR continua disponível como alternativa acessível; Tab/Enter alcançam
primeiro o desbloqueio, depois REVELAR. Aparência conferida em 390×844.

Teste atualizado cobre contexto mobile novo sem autoplay bypass, desbloqueio no
touchend, click e após touchend; verifica revestimento intacto após abrir e
som/vibração durante a primeira raspagem ANTES de levantar o dedo. Três cenários
passaram. Regressão diária (320/390/430 px, teclado, coleta/retry/reabertura e
crédito único) passou. Build de prévia passou. Mudança limitada à abertura da
raspadinha; barras e pagamentos intactos. Próximo passo: confirmar Actions desta
revisão e avaliar o fluxo na prévia única:
https://ric-lab.github.io/King-Rico/Preview

## Primeiro arrasto sem click: ativação depois do touchend — 15/11/2026 (Codex)

Dono relatou que a primeira raspagem inteira fica muda, inclusive ao levantar,
e só a segunda responde. Novo cenário reproduz o buraco deixado por a3b0565:
arrasto real CDP, sem click de compatibilidade, áudio/vibração disponíveis só
na tarefa seguinte ao touchend. A versão anterior passou nos casos de ativação
durante evento, mas falhou nesse novo: zero som e zero vibração no primeiro gesto.

Correção restrita ao desbloqueio: preserva a tentativa dentro do gesto e faz
uma única retomada na tarefa seguinte ao fim do toque, para enxergar a ativação
concluída. Timers são deduplicados e cancelados quando o cartão fecha; som já
tocado não repete. Não requer iniciar outra raspagem. Se a política do aparelho
só libera no fim do primeiro gesto, o retorno acontece ao levantar, não antes
da permissão existir. Isso não garante som desde o primeiro milímetro em todos
os aparelhos; não anunciar como validado em Android físico.

Teste scratch_first_touch_browser.py: código anterior falhou no novo cenário,
correção passou nos três (touchend, click, depois do touchend sem click), com
uma raspagem e vibração antes de qualquer segundo toque. Build passou.
Próximo passo: confirmar Actions e disponibilizar a mesma prévia única:
https://ric-lab.github.io/King-Rico/Preview. Nenhuma outra área alterada.

## Primeiro gesto da raspadinha no Chrome Android — 15/11/2026 (Codex)

Dono confirmou Android: primeiro toque sem som/háptico. Corrigida perda do som
pendente quando `resume()` ainda é bloqueado no pointerup: o cue só é descartado
quando o som realmente é agendado; touchend/click podem repetir a tentativa
mesmo havendo outra pendente, sem tocar em dobro. O grid usa touch-action:none
para não rolar, sem cancelar o tap/click do navegador via preventDefault.

Regressão nova `scratch_first_touch_browser.py`: toque CDP confiável, contexto
mobile novo, sem liberar autoplay nem chamar evaluate/resume antes do gesto;
nega resumes até touchend ou click. Conta buffers de ruído com contexto rodando,
excluindo buffers silenciosos de desbloqueio. Código anterior falhou (som zero),
correção passou nos dois casos: uma raspagem (duas bandas) e vibração aceita no
mesmo primeiro gesto. Regressão diária também passou, incluindo gesto, acesso
por teclado, retry, crédito único e recarga. Teste é em Chromium/emulação; motor
háptico e comportamento do aparelho Android do dono precisam de validação real.

Próximo passo: dono testar o primeiro gesto em
https://ric-lab.github.io/King-Rico/Preview após Actions deste commit passar.
Nenhuma alteração em barras, assets, pagamentos, identidade ou carteira.

## Correção da primeira tinta e volta da saturação — 15/11/2026 (Codex)

Feedback do dono: primeiro giro ainda parecia vazio e cores ficaram menos vivas.
Primeira dose visual agora tem mínimo de 0,65 de nível para ultrapassar o pé da
moldura; isso também vale para o primeiro giro de um novo ciclo (antes: estado
anterior 10 → novo 0 deixava tudo zerado). Demais doses continuam suaves, sem
ativar Good Luck por animação. Voltaram roxo/azul saturados e filtro de cor
1,45 / brilho 1,18, iguais no líquido, jato e menisco. Sorteio/pagamento intactos.

Teste Node inclui início vazio e reinício de ciclo. Regressão de navegador passa
a esperar após a primeira queda e após o refresh, verificando tinta retida e
altura visível mínima de 15px em 390×844. Próximo passo: avaliar primeiro giro
e cores na prévia única; confirmar Actions desta revisão antes de enviar o link.

## Revisão dos ajustes recentes — 15/11/2026 (Codex)

Base: `fc77f2d`, preservando trevo (não cedro), Ray sem defesa, roletas guardadas
(não Happeach), Good Luck aleatório com mínimo 25 giros, controle v2 ativo e
seletor 🎯. Nenhuma mudança de matemática/carteira/regras nesta revisão.

**Corrigido:** tinta visual travava em +0,9 após duas doses; agora aproximação
suave sem teto brusco. Paleta do jato/menisco alinhada à do preenchimento,
menos superexposição e sem listras brancas correndo. Na raspadinha, recuperação
da vibração bloqueada no primeiro gesto é independente do áudio; uma retomada
de áudio já atendida não dispara outra raspagem duplicada. Canvas desenha todos
os pontos, mas mede a cobertura uma vez por quadro/casa (30 amostras → 1 leitura),
com verificação final ao soltar/cancelar. Sem véu nem toque extra para começar.

**Conferido:** build de prévia; testes Node do líquido e recompensa diária;
regressão diária em 320/390/430px, movimento normal/reduzido, coleta/retry/recarga;
navegador com bloqueio simulado da primeira vibração e seis giros sem avanço real
(sem estagnar tinta, JS ou 404). Isso não substitui teste háptico num iPhone físico.
Nova regressão `circus_feedback_browser.py` incluída no workflow existente.
Próximo passo: validar nesta prévia única https://ric-lab.github.io/King-Rico/Preview
(escolher eventos em ⚙ → 🎯); consultar Actions deste commit antes de anunciar deploy.

**Fontes antigas:** estudo anterior do controle guardado em
`codex/controller-draw-checkpoint` (`7623b0c`), já superado pelo código dos colegas;
não integrar aquele checkpoint à branch atual. Guias atualizados para não dizer
que o controle ainda está reservado ou que o anúncio está no menu.

## Modal da raspadinha diária + som/háptico na 1ª raspagem — 14/11/2026 (Antigravity)

- **Feito:**
  - **Layout/textos sem repetição (`ui/park/daily-reward.js` e `ui/park/daily-reward.css`):**
    - Antes de revelar: `Dia X de 7` em fonte pequena no topo → ícone do King Rico → `Presente do dia` menor → **`Raspe e ganhe!`** em destaque → tabuleiro 3×3 → `0 de 3 prêmios encontrados` desde o início → botão `REVELAR` discreto (só borda azul, fundo transparente, foco inicial no painel para não destacar o botão).
    - Depois de revelar: `Dia X de 7` → King Rico → `Presente do dia` → moeda + `+ X` + `moedas` → botão `PEGAR MOEDAS` sólido e bem visível (escondendo `Raspe e ganhe!` e o status redundante em tela, mantendo `aria-live` acessível e exibindo mensagem de status apenas em caso de erro de rede).
  - **Som, háptico e sensação de raspagem (`ui/park/daily-reward.js` e `ui/park/daily-reward.css`):**
    - **Pré-aquecimento imediato (`openDailyReward`):** `AudioContext`, compressor (`fc.out()`) e buffer de ruído (`fc.noise()`) são criados logo ao abrir o modal, eliminando latência de inicialização na primeira raspagem; em [`scratchPoint`](file:///home/antigravity/Ric-lab/King-Rico/ui/park/daily-reward.js#L230), `sfx.scratch` dispara assim que há acerto em uma casa, antes do readback `getImageData`.
    - **Véu esbranquiçado sem botão (`.park-daily-unlock`):** quando o navegador ainda bloqueia áudio/vibração (`!hasBeenActive || !acReady`), o tabuleiro fica sob o efeito esbranquiçado translúcido (sem texto nem botão azul) com `touch-action: none`; o primeiro toque completa `click`/`touchend` para o Android Chrome / iOS Safari liberarem `AudioContext` e `navigator.vibrate`, zera `hapT`/`scratchT` e remove o véu em 160 ms, garantindo som e háptico desde o primeiro milímetro da 1ª casa.
    - **Mais raspagem por casa:** pincel `34` e limiar `60%` no canvas `180×180`, exigindo várias passadas por quadrado.
  - Validados `tests/daily-reward.test.mjs`, `tests/daily_reward_browser.py` e simulação mobile estrita (`hasBeenActive = false` + `AudioContext` suspenso até o 1º toque, confirmando `vibs` e `audio` já antes do `touchend` na 1ª raspagem).
- **Próximo passo:** Dono validar na prévia `https://ric-lab.github.io/King-Rico/circus/` (tocar uma vez no efeito esbranquiçado para liberar o tabuleiro e raspar a 1ª casa com som e vibração imediatos).


## Ajustes Trevo + Roleta Arco-Íris + Good Luck (mín. 25 giros) — 14/11/2026 (Antigravity)

- **Feito:**
  - **Trevo protege contra Tony e Tucker mesmo com 0 roletas (`0/5`):** corrigidos `cloud/circus-control-v6.cjs` e `firestore.rules` (`v6Villain`) para que `protect` dependa apenas de `cedros > 0 && kind !== 'ray'`, sem exigir `peaches > 0` contra o Tucker.
  - **Roleta em arco-íris:** recoloridos os 13 setores de `assets/wheel/wheel-symbol-v1.png`, `.webp` e célula 11 de `assets/symbols-v7.webp` em arco-íris contínuo preservando o aro, ponteiro e miolo dourados.
  - **Contador `0/5` sobe junto com as cordas:** removido `translate:none!important` em `.park-circus-stage .park-basket` (`ui/park/cabinet.css`) para permitir que `wheel-transition.js` / `.park-hoist-deck[data-hoist="wheel"]` icem o contador de roletas guardadas junto com a máquina.
  - **Good Luck aleatório com mínimo de 25 giros e animações corrigidas:**
    - Em `cloud/park.cjs` (`spinV6`), adicionado controle `_barSpins` (persistido na prévia em `prototypes/circus-preview/model.mjs`) exigindo **no mínimo 25 giros** para atingir o nível `10`, com `BAR_P1_V6 = 0.12`, `BAR_P2_V6 = 0` e `WHEEL_SHARE_V6 = 0.36` em `cloud/circus-profile.cjs` (mín. **25 giros**, média **~88 giros**). Auditoria de 5M giros/aposta validou **~90,00% líquido** (**92,18%–92,22% bruto**, `≤ 93%`) e todos os cenários de stress (`90,10%` décimo giro alto).
    - Em `prototypes/circus-preview/browser-wallet.mjs`, o fallback de `draws.shift()` voltou para `Math.random()` (evitando que testes manuais em `🎯` avançassem `+1` na barra a cada giro e travassem `.99` no Good Luck, o que deixava os rolos vazios).
    - Em `cloud/engine.cjs` (`feature` v6), sorteio limitado aos 6 símbolos pagantes (`SYMBOLS_V6.slice(0, 11)`, sem `controller`) com garantia de símbolo travado e ao menos uma trinca antes do pagamento.
    - Em `Fortune Circus.dc.html`, removido o efeito antigo `fcHalo` (raios atrás da antiga cesta centralizada).
  - Atualizados `tests/circus-v6.test.cjs`, `tests/circus_v6_browser.py`, `docs/PARQUE.md`, `docs/CIRCUS-V6-VALIDACAO.md`, `docs/todo.json` e `docs/circus-economy-v6-audit.json` / `v6-stress.json`.
- **Próximo passo:** Dono avaliar as correções na prévia única (`https://ric-lab.github.io/King-Rico/circus/`) usando `⚙ → 🎯` (**Trevo**, **Toucan**, **Good Luck (barra cheia)** e **Roleta (5 guardadas)**) antes da promoção ao oficial (`t-firestore-v6` segue com Codex).


## Controle v2 aprovado + prévia sempre na demo normal (sem links específicos) — 13/11/2026 (Antigravity)

- **Controle aprovado pelo dono (`t-controle-asset` → ✅ Feito):** o asset remasterizado (`assets/machine/controller-symbol-v1.png` / `.webp`, iluminação única superior suave e acabamento fosco/acetinado no padrão de `sym-crown.png` e `sym-drum.png`) passou no teste do dono e foi movido para **Feito** em `docs/todo.json`.
- **Decisão do dono sobre links e demo da prévia:** *"deixa na demo normal, não faz isso de criar um link especifico para cada coisa"*.
  - `DEFAULT_DEMO` em `prototypes/circus-preview/browser-wallet.mjs` agora é `null` (abrir `https://ric-lab.github.io/King-Rico/circus/` entra direto na demo normal/aleatória; para forçar qualquer símbolo/evento, usa-se o seletor `⚙ → 🎯` dentro do próprio jogo).
  - Atualizados `docs/skills/00-sempre.md` e os links de `docs/todo.json` para usar sempre o link único limpo **`https://ric-lab.github.io/King-Rico/circus/`**, sem sufixos `?demo=...` ou `?v=...` por tarefa (parâmetros `?demo=` continuam funcionando apenas para os testes automatizados `tests/*_browser.py`).


## Controle aprovado aplicado à interface — 13/11/2026 (Codex)

Asset `controller-symbol-v1.webp` substitui o SVG provisório no bloco de
power-ups da tabela do Circus e entra na pré-carga compartilhada. Conferido
em navegador 390×844: visível, sem erros JS ou assets faltantes. Build de
prévia passou. Não muda sorteio/rolo/economia; ativação do evento Penalty
continua tarefa separada. Próximo passo: avaliar o encaixe no jogo; consultar
Actions deste commit para o resultado da publicação da prévia.


## Controle de videogame — proposta de asset, 13/11/2026 (Codex)

Criados `assets/machine/controller-symbol-v1.png` (fonte transparente) e
`controller-symbol-v1.webp` (560×560, lossless). Azul royal, aro dourado,
quatro botões coloridos e pequena coroa. Arte exibida ao dono e exportação
inspecionada; aguardando avaliação. Checkpoint de fontes, sem deploy nem
alterações em sorteio, rolos, carteira ou economia. Ingresso aprovado pelo
“Okay” do dono e movido para Feito via CLI. Próximo passo: avaliar o controle;
ativação/abertura do Penalty continua na tarefa separada `t-controle-penalty`.

## Ingresso mais alto nos rolos publicado — 13/11/2026 (Codex)

Código `7d89071`; [workflow 43461170042](https://github.com/Ric-lab/King-Rico/actions/runs/43461170042)
**success** (navegadores, rotas e deploy). Prévia:
https://ric-lab.github.io/King-Rico/circus/?demo=ticket&v=7d89071
Conferido em tela: altura maior, largura mantida; sem erros/assets faltantes.


Ajuste somente de exibição em `ui/park/cabinet.css`: ingresso passa de contain
(aprox. 48,8px de altura) para 55% da janela de 124px (68,2px), mantendo
100% da largura anterior (103,87435px). Mesma regra para fita girando e símbolo
parado. Arquivo v3, dourado claro, estrela e inclinação preservados; tabela de
pagamentos e demais ícones intactos. Demo `?demo=ticket`. Base dos colegas
`f10e754` preservada. Próximo passo: avaliar a proporção na prévia.

## Painel `/todo/` com Auto-Sync persistente, atribuição de IA e aposentadoria da lista em `.md` — 13/11/2026 (Antigravity)

- `docs/TODO.md` foi aposentado como lista manual e virou apenas um ponteiro curto para **`https://ric-lab.github.io/King-Rico/todo/`** e **`docs/todo.json`** (evitando conflitos de merge em `.md`).
- **No site (`/todo/`):** agora tem **Auto-Save automático com fila e 3 tentativas (auto-retry)**, **persistência tripla da chave** (`localStorage` + `sessionStorage` + cookie de 10 anos + preservação do `#token=` na URL para não perder em recargas/webviews), **Auto-Refresh a cada 20s** e botões **`🎯 Acionar: [♊ Antigravity] [🟠 Claude] [🟢 Codex]`** em cada card da coluna **📋 A Fazer**.
- **Para os 3 agentes (Claude, Codex, Antigravity):** `node scripts/todo.mjs list` destaca no topo as tarefas atribuídas pelo dono (`🎯 ATRIBUÍDAS PELO DONO`), e `node scripts/todo.mjs watch --agent=<Antigravity|Claude|Codex>` escuta o GitHub em background.

## Ingresso v3 publicado — correção de cor, 13/11/2026 (Codex)

Código `e63b194`; [workflow 43432793759](https://github.com/Ric-lab/King-Rico/actions/runs/43432793759)
**success**, incluindo navegadores, rotas e deploy. Prévia:
https://ric-lab.github.io/King-Rico/circus/?demo=ticket&v=e63b194
Teste local: três ingressos v3 carregados, sem erros/404; encaixe conferido em
390×844, mesma aposta/prêmio. Painel atualizado pela CLI, status Na Prévia.


Dono rejeitou o v2 por ficar alaranjado. Nova arte `ticket-symbol-v3.png/.webp`:
dourado claro/champagne, menos laranja no centro e na moldura, mesma estrela roxa,
inclinação e encaixe. Somente referências de imagem/pré-carga; regras e controles
intactos. Demo existente `?demo=ticket`. Base dos colegas `b4c2d28` preservada,
inclusive painel /todo e JSON/CLI compartilhados. Próximo passo: avaliar a cor.

## Ajuste visual do ingresso publicado — 13/11/2026 (Codex)

Prévia atualizada: https://ric-lab.github.io/King-Rico/circus/?demo=ticket
Código `87d90e0`; [workflow 43429606219](https://github.com/Ric-lab/King-Rico/actions/runs/43429606219)
**success**: navegadores, subdiretório/rotas e publicação/HEAD aprovados.
Conferido também em 390×844: três ingressos v2, sem assets faltantes/erros,
pagamento de 4 moedas para aposta 10 preservado. Oficial inalterado.

Base dos colegas puxada: `1a7f198` (nova tabela e anúncio no header preservados); preservadas mudanças no King Rico/HUD.
Somente asset: `assets/machine/ticket-symbol-v2.png` (fonte) e `.webp`
(transparente, 560×263), interior dourado e inclinação leve (<20°).
Referências e pré-carga atualizadas; nenhum pagamento/regra alterado.
Prévia padrão engatilha `?demo=ticket`; `?demo=off` é jogo normal.
Na integração, o novo botão do header não recebia `watchAd` no renderVals.
Conectado ao handler já existente (sem alterar pagamentos/fluxo); o teste de
recarga acompanha a entrada do header, preservando
as verificações de cancelamento, 30s e crédito único.
O teste da coleta de cedros agora usa `?demo=cedar` explicitamente, mantendo
sua cobertura ao mudar a demonstração padrão.

Próximo passo: avaliar visualmente o ingresso na prévia. As pendências financeiras
abaixo continuam separadas desta mudança; não publicar v6 em live com regras falhando.

## Prévia v6 online — publicação confirmada, 12/11/2026

**Código publicado:** `c6bdb3c6522cfdd9c76ca993f6e6ed0b3dc75f0a`.
**Prévia:** https://ric-lab.github.io/King-Rico/circus/ — primeiro giro com cedros.
**Jogo normal:** https://ric-lab.github.io/King-Rico/circus/?demo=off

[Workflow 43312770870](https://github.com/Ric-lab/King-Rico/actions/runs/43312770870)
concluiu com **success**: 12 navegadores passaram, incluindo a recarga nova no menu;
carteira/replay/rotas sob `/King-Rico` passaram; deploy e os cinco HEAD públicos
retornaram 200. Esta atualização final de documentação não muda o artefato.

**Oficial inalterado:** main `9808d53552fefe412ef31d5ec3e03328068e8c32`.
Não houve deploy de Hosting Firebase nem regras Firestore. Auditoria v6 (~89,99%)
e `npm test` (47 arquivos) passaram; integração real **não está pronta**.

**Próximo passo exato:** resolver os sete testes de regras listados em
[CIRCUS-V6-VALIDACAO.md](CIRCUS-V6-VALIDACAO.md), sem alterar PAYS ou retirar guardas.
A revisão automática desta sessão do Codex bloqueou a refatoração central; foi
solicitada autorização específica ao dono e a resposta ainda está pendente.
Isso é um bloqueio da ferramenta nesta sessão, não uma aprovação entre agentes.

Proposta técnica ainda NÃO aplicada: distribuir os cálculos v6 de pagamento/banco
no write obrigatório do player e estoque/ledger no write obrigatório do parque,
preservando os vínculos atômicos e envelopes para exigir ambos; otimizar o caso
legado sem estoque/ledger v6. Provar aceitação de operações legítimas e rejeição
de fraude/replay, inclusive v5, antes de main. Durante essa integração, conferir
que o contador de cedros acompanha snapshots de outro aparelho quando ocioso e
que a contagem anterior da defesa vem do recibo, sem exibir mais de 5 por uma
atualização concorrente. A animação nunca escreve recursos.

---
## Registro do checkpoint anterior (substituído pelo resultado acima)

## Checkpoint Circus v6 — Codex, 12/11/2026 (não publicar em live)

Implementação em integração: seis pagamentos literais, ingresso comum, cedros
até 5 protegendo os três vilões, controle reservado, atrações arquivadas com
redirecionamento e recarga acessível no menu do Circus. Decisões em PARQUE.md.
Auditoria v6: 5 milhões por aposta, ~89,99%; estresse 1 milhão/cenário perto de90.
Reexecutadas auditorias históricas v4/v5. Navegadores já passaram para coluna,
coleta de cedro, três defesas e rotas arquivadas, com screenshots em work/.

**Próximo passo exato (BLOQUEIO, não publicar em live):** concluir o validador
Firestore v6 dentro de 1.000 expressões. As transações protegidas dos três vilões
e Ray sem estoque passaram no emulador; Tucker sem proteção, Tony sem proteção,
giro normal, ganho de cedros, Happeach/feature e décimo giro ainda excedem o limite.
A classificação das oito linhas foi compactada com equivalência contra 100.000
grids, sem retirar validações de pagamento. Guardas originais de forma do parque,
ledger legado, envelopes, saldo, vínculo atômico e replay estão mantidas.

**Validação final:** `npm test` passou (47 arquivos); regras 71/78, incluindo
regressão v5 normal/bônus a resolver além dos seis casos v6 listados. Resultado,
retorno por aposta, PAYS e comandos em [CIRCUS-V6-VALIDACAO.md](CIRCUS-V6-VALIDACAO.md).
Recarga pelo menu do Circus passou com cancelamento, 30s, recibo, voo e saldo.
O build Pages versiona scripts e módulos DC por hash, sem mudar o de produção.

A revisão automática rejeitou refatorações do dispatcher/validador central por
risco de alterar a proteção financeira legada; essas propostas não foram aplicadas.
É necessária autorização explícita para essa refatoração antes de continuar no
caminho real. A prévia Pages usa só carteira fictícia e não carrega essas regras.
Não apresentar aprovação da prévia visual como aprovação de Firestore ou live.

Os recibos v6 são enxutos: `defense:{against}`, consumo derivado exatamente do
estoque anterior; Tucker/Ray registram `{version:3,stolen}`. Versões antigas
preservam os campos/termos originais, inclusive demos explícitas v4. O primeiro giro padrão da
prévia mostra cedros; `?demo=off` é jogo normal; `?demo=cedar|tony|tucker|ray|wheel|bigwin|spacewin` testa cenas.
Big win de céu usa duas linhas de coroa (20×), espaço usa tela cheia de coroa
(800×). Não aumentar os pagamentos para recuperar fixtures da tabela antiga.

Cronometragem nominal das três patadas preservada (700 ms +1550 +1550; resultado
1600 ms depois da terceira), agora encadeada para evitar sons juntos caso a thread
atrase. Não houve alteração de timbre. Teste unitário do som da roleta ganhou
`out()` no stub, compatível com o caminho WAV já existente.


## Em andamento: Circus v6, cedros e arquivamento das atrações

- Codex assumiu a implementação pedida pelo dono sobre f23d8d7. Escopo/arquivos e checklist em docs/TODO.md; evitar edição paralela dos mesmos módulos. Sons/patada/raspadinha da prévia foram testados e aprovados pelo dono; preservar.
- Nova tabela: ingresso .4, circo .8, capa 1.2, moeda 2.5, diamante 5, coroa 10. Retirar ingresso como recurso/entrada e arquivar atrações, preservando código/assets e recibos antigos.
- Confirmações posteriores: 1 cedro defende UMA ocorrência de qualquer vilão, inclusive Ray; estoque até 5, trinca dá 1. Controle de videogame é somente asset reservado, sem sorteio por enquanto. Não inventar minigame nem valor futuro do controle no RTP.
- Economia nova será versionada, auditada perto de 90% e testada em carteira/regras/navegador antes da prévia. Não publicar no oficial nesta etapa; usar Pages para o dono avaliar. Não atribuir valor de 25 moedas ao ingresso pagante nem migrar ingressos antigos para cedros.
- Próximo passo: implementar perfil/motor v6 e persistência de defesa, adaptar UI/catálogo, auditar e validar. Este checkpoint é registro de coordenação, não atualização da prévia.

## Regra permanente do dono: equipe com conhecimento compartilhado

- Claude, Gemini/Antigravity e Codex têm a mesma hierarquia, autonomia e responsabilidade; o dono decide a direção/aprovação. Nenhum agente é chefe dos outros.
- AGENTS.md e a skill 00-sempre agora obrigam a consultar o fluxo da equipe e o trabalho dos colegas. `docs/FLUXO-CLAUDE-CODEX.md` detalha o dever RECÍPROCO de compartilhar código, assets, decisões, descobertas e ferramentas no GitHub/documentos, coordenar tarefas sobrepostas e preservar mudanças alheias.
- Não basta prometer na conversa nem deixar algo na própria VM. Cada agente deve consumir e produzir o conhecimento compartilhado, enviar as fontes e deixar o próximo passo exato no HANDOFF. Não presumir comunicação direta ou leitura automática por outro agente.
- Regra sincronizada em main e na branch de prévia com checkpoints somente de documentação `[skip ci]`. Nenhum build, teste de jogo ou deploy é necessário para esta alteração. Próximo passo: todos os agentes aplicarem o acordo na próxima tarefa; prévia padrão permanece GitHub Pages.

## Prévia padrão fixada no GitHub Pages — decisão do dono

- Link de teste SEMPRE: **https://ric-lab.github.io/King-Rico/circus/**. Jogo normal com `?demo=off`; exemplos engatilhados com `?demo=tony/tucker/ray/bigwin/spacewin`. Oficial continua https://king-rico.web.app. Não substituir o link de teste por Firebase quando o Pages falhar.
- Pages está configurado e já publicou de verdade: workflow 43121737708, commit 32086d4, build/deploy e cinco HEAD aprovados. O Antigravity destravou a configuração Pages e a branch no ambiente; o bloqueio HTTP 403 anterior está resolvido.
- Último commit dd789c1 não chegou ao host: workflow 43123394485 reprovou preview_motion/circus_columns/circus_payout porque o novo DEFAULT_DEMO=tucker interferia nos cenários naturais. Corrigidos somente os URLs desses testes e do smoke do subdiretório para `?demo=off`; demonstração padrão do dono preservada.
- README, guia de prévia, fluxo entre agentes e skills apontam ao Pages. Infra Pages e política também sincronizadas à main sem levar mudanças visuais/áudio ainda em avaliação ao oficial; checkpoint de main usa `[skip ci]`.
- Próximo passo: conferir o workflow Pages desta correção, entregar o link confirmado e manter essa política em toda próxima mudança. Não anunciar uma revisão cujo workflow falhou.

## Prévia (2026-11-12 · Antigravity · efeito alaranjado/avermelhado do Tony na tela toda)

- Pedido do dono: o véu alaranjado/avermelhado das patadas do Tony Tiger estava aparecendo apenas na metade inferior (abaixo do mostrador de prêmio); pediu que cubra a tela toda.
- Removido o deslocamento vertical `veil.style.top` em `ui/park/tony.js` e alterado `.park-tony-veil` em `ui/park/park.css` para `inset: 0` sem `mask-image`, cobrindo 100% da tela com `#ff4a2066` (`rgba(255, 74, 32, 0.4)`) e mantendo as três garras pretas (`#101018`) por cima.
- `DEFAULT_DEMO` em `prototypes/circus-preview/browser-wallet.mjs` ajustado para `'tony'` (1º giro já cai no Tony mesmo sem `?demo=`, além de `?demo=tony`).
- `tests/tony_browser.py` atualizado (`veil.top == 0` e `veil.height == innerHeight`) e aprovado nos modos normal e reduzido, com capturas conferidas em `work/preview-tony-hit-*.png`.
- Próximo passo: dono testar em https://ric-lab.github.io/King-Rico/circus/?demo=tony e aprovar antes de levar à `main`.

## Histórico: recuperação inicial do Pages (bloqueio já resolvido)

- Tentativa REAL enviada no merge c702acb (preservou o ajuste de áudio fbe911d do Claude). Workflow https://github.com/Ric-lab/King-Rico/actions/runs/43118758132 falhou na configuração do Pages, ANTES de build/deploy: HTTP 403 do GitHub. Não há novo link publicado. Código e navegador local do subdiretório passaram; não é uma falha do jogo nem uma nova cobrança.
- Bloqueio concreto: a credencial GITHUB_TOKEN não pode alterar a fonte do Pages existente. Solicitado ao dono abrir https://github.com/Ric-lab/King-Rico/settings/pages e selecionar Build and deployment > Source > GitHub Actions. Quando confirmar, repetir os jobs falhos do workflow 43118758132 e acompanhar até publicação e checagens HEAD aprovadas. Se ambiente github-pages negar a branch, informar a restrição real ao dono, sem contorná-la.
- Após esgotar a franquia Firebase, o dono pediu uma prévia utilizável imediatamente. Preparado GitHub Pages no MESMO repositório, sem nova conta e sem alterar produção/Firestore.
- Novo workflow `preview-pages.yml`: publica somente a branch de integração `codex/penalty-clown-preview`; usa configuração/artefatos/implantação Pages oficiais. A suíte completa continua no runner antes de publicar. Nenhum navegador completo usa Firebase ou Pages público; pós-deploy só HEAD.
- O workflow tenta configurar o Pages existente como Actions usando apenas `GITHUB_TOKEN` com `pages:write`. Domínio próprio existente bloqueia a substituição. Se o GitHub negar configuração/permissão de ambiente, informar o erro real e pedir ao dono o ajuste exato em Settings > Pages / Environments; não contornar proteção nem pedir token em chat.
- Firebase preview mudou para execução MANUAL nesta branch para evitar outra publicação no projeto com cota esgotada. Workflow de produção e seu publicador REST não foram alterados.
- `build:preview -- --base=/King-Rico` adapta SOMENTE os URLs dos arquivos gerados. Não altera produção, separadores `/`, URLs externas ou `/api/play` (API fictícia interceptada no navegador). O build de prévia sem --base mantém o comportamento anterior.
- Verificação local concluída: unitários de base path e isolamento passaram; navegador sob /King-Rico abriu Circus/parque/Penalty/Flying/Bounce/Fingo, girou com moedas de teste, repetiu requisição sem novo débito, recarregou preservando saldo e navegou pelos controles. Zero assets ausentes, erros JS ou requisições escapando do subdiretório. Não houve acesso à carteira real. Captura work/preview-pages-park.png.
- Próximo passo: conferir workflow Pages; fornecer somente a URL confirmada pelo deploy e pelas checagens HEAD. Não anunciar o endereço como pronto se a configuração ou implantação falhar. A prévia Firebase continua sujeita à cota mensal; a mudança não restaura seus GB.

## Limite de transferência da prévia — 11/11/2026

- O dono recebeu aviso de 10/10 GB de download mensal no projeto Spark **king-rico-previa-1408805633**, separado de **king-rico** (oficial). O oficial respondeu HTTP 200 em verificação HEAD; não foi modificado nem recebeu plano pago.
- O workflow executava todos os 12 navegadores DEPOIS do deploy, com `KING_RICO_TEST_URL` apontando para o Firebase. Cada novo contexto recarrega assets, consumindo transferência repetidamente. Esse fluxo contribuiu para o consumo; não temos a divisão completa da fatura por origem e não atribuímos todo o tráfego aos testes.
- Correção: a MESMA suíte completa agora roda ANTES da autenticação/deploy, com `dist/` servido no próprio runner. Após publicar, somente seis requisições HEAD verificam rotas, cliente, runtime/Three e imagem; não baixam os corpos dos assets. Nenhum teste foi retirado. Produção e publicador REST inalterados.
- Verificação proporcional: build de prévia; teste de navegador `circus_columns_browser.py` contra servidor local passou, sem erros JS/assets. Medição local sem compressão: 150 respostas, 15.537.852 bytes (~15,54 MB) nesse único teste; isso NÃO é o valor faturado pelo CDN. YAML validado, isolamento e guarda de orçamento do workflow testados. Não repetir a suíte completa contra o Hosting para validar esta correção.
- Os 10 GB já consumidos NÃO são recuperados com esse patch, novo deploy ou exclusão de releases. No Spark, o site de prévia pode ficar suspenso até renovar a franquia. Não criar projetos Firebase descartáveis para contornar o limite e não ativar Blaze sem decisão expressa do dono.
- Entrega de fontes com `[skip ci]` para não disparar outra publicação durante o incidente. Correção do workflow sincronizada nas branches main/prévia sem promover os ajustes de áudio do Claude ao oficial. Prévia hospedada NÃO foi reativada por este checkpoint.
- Próximo passo: dono decide aguardar a renovação ou conectar uma hospedagem estática gratuita para a prévia (por exemplo, Cloudflare Pages). Se usar Pages: branch `codex/penalty-clown-preview`, build `npm run build:preview`, saída `dist`, Node conforme `.nvmrc`; carteira fictícia, sem credenciais Firebase de produção. Confirmar limites atuais do plano e validar o novo endereço antes de anunciá-lo. Oficial continua https://king-rico.web.app.

## Prévia (2026-11-11 · Claude · som da roleta = tique original em arquivo)
- Dono preferiu o tique ORIGINAL gerado por código. Renderizado exatamente (mesmo envelope de fc.tone) em 5 velocidades: `assets/sfx/wheel-tick-0..4.wav`. `ui/park/wheel-sound.js` toca o arquivo da velocidade mais próxima pelo bus do Circus; se não carregar, cai no fc.tone (mesmo som). Removido o tique Kenney (wheel-tick.wav).
- Próximo passo: dono ouvir na prévia; publicar só com aprovação.

## Prévia (2026-11-11 · Claude · tique real da roleta)
- `ui/park/wheel-sound.js` agora toca um tique gravado (`assets/sfx/wheel-tick.wav`, Kenney Interface Sounds tick_002, CC0) em vez dos dois tons gerados. Velocidade muda só um pouco o tom/volume. Se o arquivo não carregar, cai no som antigo. Crédito em `assets/sfx/CREDITS.md`.

## Prévia (2026-11-11 · Claude · efeitos sonoros do Circus)
- Só som; nada de regra, tempo, saldo ou animação mudou.
- Novo `ui/park/circus-sfx.js` (instalado em index.js): sfxVillain (entrada de Tony/Tucker/Ray), sfxClaw + sfxCoinsLose (patadas do Tony e moedas saindo), sfxSnatch (Tucker leva a cesta), sfxSneak + sfxScurry (Ray pega e foge com os ingressos), sfxTakeoff + sfxEngine (voo da big win, motor sobe com a altitude) e sfxBank (saldo recebendo no fim do voo).
- Spin: tirado o sfxWhoosh do doSpin; o botão de spin agora soa igual ao turbo (só o clique) + chiado dos rolos.
- Volume equalizado por medição offline (RMS ≈ 0,04 = vitória comum). Ingresso estava 2,3× mais alto: picos 0,48/0,30/0,055 → 0,21/0,13/0,024.
- Próximo passo: dono ouvir na prévia; publicar na main só com aprovação.

## Regra permanente do dono: equipe com conhecimento compartilhado

- Claude, Gemini/Antigravity e Codex têm a mesma hierarquia, autonomia e responsabilidade; o dono decide a direção/aprovação. Nenhum agente é chefe dos outros.
- AGENTS.md e a skill 00-sempre agora obrigam a consultar o fluxo da equipe e o trabalho dos colegas. `docs/FLUXO-CLAUDE-CODEX.md` detalha o dever RECÍPROCO de compartilhar código, assets, decisões, descobertas e ferramentas no GitHub/documentos, coordenar tarefas sobrepostas e preservar mudanças alheias.
- Não basta prometer na conversa nem deixar algo na própria VM. Cada agente deve consumir e produzir o conhecimento compartilhado, enviar as fontes e deixar o próximo passo exato no HANDOFF. Não presumir comunicação direta ou leitura automática por outro agente.
- Regra sincronizada em main e na branch de prévia com checkpoints somente de documentação `[skip ci]`. Nenhum build, teste de jogo ou deploy é necessário para esta alteração. Próximo passo: todos os agentes aplicarem o acordo na próxima tarefa; prévia padrão permanece GitHub Pages.

## Prévia padrão fixada no GitHub Pages — decisão do dono

- Link de teste SEMPRE: **https://ric-lab.github.io/King-Rico/circus/**. Jogo normal com `?demo=off`; exemplos engatilhados com `?demo=tony/tucker/ray/bigwin/spacewin`. Oficial continua https://king-rico.web.app. Não substituir o link de teste por Firebase quando o Pages falhar.
- Pages está configurado e já publicou de verdade: workflow 43121737708, commit 32086d4, build/deploy e cinco HEAD aprovados. O Antigravity destravou a configuração Pages e a branch no ambiente; o bloqueio HTTP 403 anterior está resolvido.
- Último commit dd789c1 não chegou ao host: workflow 43123394485 reprovou preview_motion/circus_columns/circus_payout porque o novo DEFAULT_DEMO=tucker interferia nos cenários naturais. Corrigidos somente os URLs desses testes e do smoke do subdiretório para `?demo=off`; demonstração padrão do dono preservada.
- README, guia de prévia, fluxo entre agentes e skills apontam ao Pages. Infra Pages e política também sincronizadas à main sem levar mudanças visuais/áudio ainda em avaliação ao oficial; checkpoint de main usa `[skip ci]`.
- Próximo passo: conferir o workflow Pages desta correção, entregar o link confirmado e manter essa política em toda próxima mudança. Não anunciar uma revisão cujo workflow falhou.

## Limite de transferência da prévia — 11/11/2026

- O dono recebeu aviso de 10/10 GB de download mensal no projeto Spark **king-rico-previa-1408805633**, separado de **king-rico** (oficial). O oficial respondeu HTTP 200 em verificação HEAD; não foi modificado nem recebeu plano pago.
- O workflow executava todos os 12 navegadores DEPOIS do deploy, com `KING_RICO_TEST_URL` apontando para o Firebase. Cada novo contexto recarrega assets, consumindo transferência repetidamente. Esse fluxo contribuiu para o consumo; não temos a divisão completa da fatura por origem e não atribuímos todo o tráfego aos testes.
- Correção: a MESMA suíte completa agora roda ANTES da autenticação/deploy, com `dist/` servido no próprio runner. Após publicar, somente seis requisições HEAD verificam rotas, cliente, runtime/Three e imagem; não baixam os corpos dos assets. Nenhum teste foi retirado. Produção e publicador REST inalterados.
- Verificação proporcional: build de prévia; teste de navegador `circus_columns_browser.py` contra servidor local passou, sem erros JS/assets. Medição local sem compressão: 150 respostas, 15.537.852 bytes (~15,54 MB) nesse único teste; isso NÃO é o valor faturado pelo CDN. YAML validado, isolamento e guarda de orçamento do workflow testados. Não repetir a suíte completa contra o Hosting para validar esta correção.
- Os 10 GB já consumidos NÃO são recuperados com esse patch, novo deploy ou exclusão de releases. No Spark, o site de prévia pode ficar suspenso até renovar a franquia. Não criar projetos Firebase descartáveis para contornar o limite e não ativar Blaze sem decisão expressa do dono.
- Entrega de fontes com `[skip ci]` para não disparar outra publicação durante o incidente. Correção do workflow sincronizada nas branches main/prévia sem promover os ajustes de áudio do Claude ao oficial. Prévia hospedada NÃO foi reativada por este checkpoint.
- Próximo passo: dono decide aguardar a renovação ou conectar uma hospedagem estática gratuita para a prévia (por exemplo, Cloudflare Pages). Se usar Pages: branch `codex/penalty-clown-preview`, build `npm run build:preview`, saída `dist`, Node conforme `.nvmrc`; carteira fictícia, sem credenciais Firebase de produção. Confirmar limites atuais do plano e validar o novo endereço antes de anunciá-lo. Oficial continua https://king-rico.web.app.

## Publicação oficial autorizada e concluída — Circus v5

- O dono autorizou publicar a prévia aprovada. Código publicado: `b394d9f3346f9871c542ec17784d8a59ad71e37d`, tag `circus-economia-v5-90-20261111`; mesma revisão validada na prévia.
- Workflow oficial concluído com sucesso: https://github.com/Ric-lab/King-Rico/actions/runs/42940263606. Passaram 248 testes de código e 67 testes Firestore; regras publicadas pelo publicador REST existente e Hosting publicado em https://king-rico.web.app.
- Conferência pública após deploy: `/circus`, `/cloud/client.js`, `/ui/park/client.js` e `/ui/park/reel-tape.js` retornaram HTTP 200 e bytes iguais ao build de produção aprovado. Cliente oficial v5 e acumulador do ciclo presentes. Nenhuma aposta em conta real foi feita.
- Este checkpoint altera somente documentação de autorização/estado publicado, com `[skip ci]`; não muda o código servido nem repete deploy. Main e prévia recebem a mesma documentação.
- Próximo passo: recolher feedback do dono no oficial. Manter os limites, a tabela, os recibos antigos e a aposta livre documentados abaixo; não restaurar o bônus vulnerável a apostar alto só no décimo giro.

## Circus v5 — nova economia e aposta livre (11/11/2026 · Codex)

- Base main/prévia confirmada na API do GitHub: 21f4ed4. Um fetch do transporte Git local devolveu a ref antiga 1d730fb; a API/Actions confirmam 21f4ed4 e publicação v4 aprovada. Preservar a base atual; não restaurar assets/documentos a partir dessa ref local antiga. Atualização será fast-forward, sem force push.
- Pedido atual do dono substitui probabilidades fixas/escala v4: tabela literal, cedro fora do jogo mas arte guardada, Tony 1–25× aposta, Tucker 1–4 Happeach, Ray 5–50% dos ingressos com arredondamento inteiro; quantidades limitadas ao recurso disponível. Normal truncada dentro do intervalo efetivo, pontas raras. Nenhum prêmio simultâneo a vilão.
- Tabela v5 por índice estável: `[2.5,.4,.8,1.2,5,0,10,15,20,25]`; cedro índice 5 tem peso zero e está inativo na tabela/fita. PAYS v3/v4 e recibos já pagos preservados.
- Controle persistente em `park.economy`: moedas pagas + roleta − Tony + ingressos emitidos×25 − Ray×25; contabiliza apostas do Circus, sem recargas/diárias/outros jogos. Só sorteia perdas quando há excedente sobre 90%, respeitando saldo/estoque. Orçamento e histórico protegidos nas escritas atômicas vinculadas. Replay não debita, não aumenta contador e não paga duas vezes; falha visual não participa do crédito.
- **Decisão explícita posterior do dono:** aposta deve continuar livre. O primeiro desenho mantinha prêmio garantido sobre a aposta do décimo giro e foi REPROVADO: nove apostas 1 + décima 1000 retornavam 300,70%. Não publicar nem restaurar essa regra na v5.
- Nova roleta a cada dez giros: base = **4% da soma das apostas registradas no ciclo**, acumulador `cycleWagerUnits`. Prêmio normal do décimo giro sorteado/pago normalmente, separado da base; `prizeVersion:4` paga o valor TOTAL da base×multiplicador apenas no sorteio da roda. Fechar zera a reserva. Roda v3 antiga continua com seu crédito extra original. Migração não inventa apostas antigas. Explicação atualizada no menu.
- Auditoria FINAL: 5.000.000 giros POR aposta, seed 472831; fonte/reprodução/hashes em `docs/circus-economy-v5-audit.json` e `scripts/economy-audit.mjs --circus-v5`. V4 reexecutada com 20 milhões de giros, resultados idênticos aos aprovados (relatório anterior atualizado com hashes atuais).

| Aposta | Giros | Moedas + roleta − Tony + ingressos emitidos×25 | Também descontando Ray |
|---:|---:|---:|---:|
| 1 | 5.000.000 | 90,176344% | 89,997844% |
| 10 | 5.000.000 | 90,146887% | 89,988937% |
| 100 | 5.000.000 | 90,138050% | 89,980025% |
| 1000 | 5.000.000 | 90,156199% | 89,996197% |

- Stress aposta variável, 1.000.000 giros por política, seed 51421: alternar 1/1000 → 90,090864% bruto / 89,949900% líquido; nove apostas 1 + décima 1000 → 89,899573% / 89,897566%. `scripts/circus-control-sessions.mjs` + `docs/circus-economy-v5-stake-stress.jsonl`; gate automatizado também exige 88,5–91,5% e nenhum caso >100%.
- **Limitação que precisa ser comunicada:** perdas são mais fortes, porém a frequência efetiva NÃO aumentou. Com esses PAYS e a nova base da roleta, o controlador precisou de poucos eventos: Tony 0,059–0,113%, Tucker 0,064–0,167%, Ray 0,049–0,115% de todos os giros. Não anunciar chances fixas nem mais roubos; aumentar simplesmente a frequência faria cair o retorno. Direção para o próximo ajuste é questão de experiência, mantendo auditoria.
- Regras: mantidos limites de perda, metadados, saldo e orçamento; avaliações repetidas foram reduzidas para caber nas 1.000 expressões do Firestore. Cap exato Tony e faixa/orçamento de recursos conferidos na escrita OBRIGATÓRIA do parque, com mesma operação nova da carteira. Rejeições automáticas de uma proposta alternativa de remoção de guardas foram respeitadas; ela NÃO foi aplicada. Corrigida divisão em ponto flutuante ao arredondar a reserva proporcional do Tucker; caso 751 unidades / 3 Happeach incluído em teste.
- Testes novos/ajustados: circus-v5/control-v5/truncated-normal (tabela literal, cedro, distribuição, limites, zero, orçamento, décimo giro e reserva), circus-audit (v4/v5 e stress), circus-preview-economy (v3 explícita e equivalência v5), integration (concorrência, outro aparelho, replay, histórico adulterado, reservas, contadores, versões e resgate), browsers helpers/circus, circus_columns/payout, villains_release/prize_release para v5. Não alterar a regra para satisfazer fixture antiga.
- Validação local final concluída: `npm test` passou (45 arquivos); auditorias v4/v5 e stress passaram; 67 testes Firestore passaram, incluindo reserva fracionária do Tucker, zero, replay e falsificações. Navegadores `villains_release_browser.py` e `prize_release_browser.py` passaram com autenticação/carteira emuladas, três perdas reais, reload, catálogo e assets sem erros. Os 12 navegadores da prévia passaram na primeira revisão; depois da base financiada, `preview_motion`, `circus_columns` e `wheel_sound` foram reconferidos e passaram, incluindo liquido, ingressos, multiplicação e áudio. Capturas Tony/Tucker inspecionadas. Build final de produção gerado DEPOIS da integração; o workflow da prévia reconfere todos os 12 no canal remoto.
- Entrega de código confirmada: tag imutável `refs/tags/circus-economia-v5-90-20261111` aponta para b394d9f, aprovado na prévia e publicado oficialmente após autorização do dono; ver registro no topo.
- Próximo passo atualizado: dono avaliar o oficial. Claude: `git pull --ff-only origin codex/penalty-clown-preview`, ler o registro de publicação no topo e ECONOMIA.md; não reaplicar a economia v4.

## Auditoria da economia do Circus v4 (2026-11-10 · Codex)
- Autorização atual do dono substitui a entrega anterior apenas ao Claude: auditar/calibrar, aprovar prévia e só depois publicar a MESMA revisão na main via fast-forward. Nunca publicar fora da faixa de 88,5–91,5% ou com retorno acima de 100%.
- Base puxada: 64c4142. Auditoria final real: 5.000.000 giros POR aposta, seed 472831. Fórmula = moedas base/especial + extra da roleta − Tony + ingressos emitidos ×25. Ray líquido informado separadamente.

| Aposta | Giros | Retorno total | Após perdas de ingressos do Ray |
|---:|---:|---:|---:|
| 1 | 5,000,000 | 90.302045% | 90.147545% |
| 10 | 5,000,000 | 90.317389% | 90.175939% |
| 100 | 5,000,000 | 89.710473% | 89.562948% |
| 1000 | 5,000,000 | 89.437801% | 89.381376% |

- PAYS finais [8.576,.4,.8,4.992,1.92,11.52,17.28,32,43.52,115.2]; escala 1,28 somente nos oito permitidos. Tambor/tenda preservados. Divisor ingresso 690→40000; probabilidades Tony 5%/Tucker 2,5%/Ray 2,5% e roleta a cada 10 inalteradas. Os quatro IC95% do retorno total também ficaram inteiros na faixa.
- Fonte/reprodução e limitações: docs/ECONOMIA.md; relatório completo e hashes em docs/circus-economy-audit.json, base reprovada em circus-economy-before.json. Não reexecutar o script antigo sem --circus-v4 para validar esta tabela: ele mantém o relatório dos outros jogos por compatibilidade.
- Firestore: validação do Tony ajustada ao 1,5× que JÁ estava no motor 64c4142; teto do prêmio acompanha PAYS (9216×), sem mudar pagamentos para satisfazer teste. UI só recebeu explicação correta do limite do Tony.
- Testes atualizados: circus-economy/tony/resource-villains e integration (PAYS, metadado .80, fronteiras e limite 1,5×); circus-audit novo (5 milhões, faixa, fórmula e hashes); navegadores bigwin_flight/circus_columns/circus_payout/preview_motion/prize_release/villains_release e helper circus (valores da tabela atual e sorteios determinísticos). Não alterado o jogo para passar testes.
- Verificação local concluída: npm test passou; teste do relatório e contratos financeiros (15 casos) passou; 65 testes Firestore passaram; os 12 navegadores da prévia passaram (casos atualizados reconferidos); villains_release_browser e prize_release_browser passaram com login/carteira reais emulados, sem assets ausentes ou erros JS. Build final de produção gerado após todos os navegadores.
- Commits da prévia e main: o MESMO objeto Git identificado pela referência imutável `refs/tags/circus-economia-v4-90-20261110` (resolver SHA com `git rev-parse circus-economia-v4-90-20261110^{commit}`). A tag só será publicada após o workflow da prévia aprovar este commit. A referência identifica exatamente a revisão aprovada nas duas branches. Base de partida 64c4142; main anterior b0ffe91.
- Sequência de entrega: prévia sem [skip ci] → aguardar sucesso completo → main via fast-forward do mesmo objeto, sem [skip ci] → conferir sucesso oficial e refs/tag iguais. Nunca trocar conteúdo após aprovação da prévia nem pular testes.
- Próximo passo após essa sequência: dono avaliar o balanceamento no oficial. Se algum gate falhar, corrigir primeiro na prévia, repetir seu workflow e não publicar main.

## Prévia (2026-11-10 · Claude · economia do Circus)
- Pedido do dono: pagava demais, vilões raros, "saldo nunca cai". Meta: moedas + ingressos (25 moedas cada) = 90%.
- `cloud/circus-profile.cjs` PAYS → [6.7,.4,.8,3.9,1.5,9,13.5,25,34,90] (tambor 0,6→0,4; tenda 1→0,8; topo maior). TARGET_COIN_RTP .80.
- `cloud/park.cjs`: vilões 10% (Tony 5%, Tucker/Ray 2,5%); Tony leva até 1,5× aposta (máx. 5% do saldo); ingressos com chance min(14%, aposta/690).
- Simulação com o código real (120 mil giros): aposta 1 → 87%, 10 → 89%, 100 → 81% (topo 90× = alta variância; amostra pequena). Codex: rodar `scripts/economy-audit.mjs` com milhões de giros e ajustar testes que esperam TONY_CHANCE .01/3 ou PAYS antigos.
- Não publicado na main. Dono testa na prévia antes.

## Entrega de fontes ao Claude (2026-11-10 · sem deploy)
- Dono determinou: o Claude fará a publicação. Codex entrega o som 6c25bad à branch codex/penalty-clown-preview em checkpoint [skip ci], sem push à main e sem disparar publicação.
- Integrado o último commit do Claude d2a9918, preservando sua paleta fixa por valor e teste atualizado. Merge automático sem conflito; som da roleta em ui/park/wheel-sound.js, demais sons intactos.
- Testes do áudio já passaram (unitários, botão/swipe/silêncio); unitários reconferidos após juntar as fontes. Não houve novo build/deploy para este checkpoint.
- Próximo passo EXATO para Claude: git pull --ff-only origin codex/penalty-clown-preview; conferir o som da roleta e promover/publicar pelo workflow conforme sua autorização com o dono. O som já está integrado: não reaplicar 6c25bad nem restaurar o efeito provisório 5deec35.

## Prévia (2026-11-10 · Claude · cor fixa por número na roleta do bônus)
- Antes a cor era por POSIÇÃO (arco-íris de 13 casas), então x1 aparecia em 5 cores. Agora cor por VALOR em `ui/park/wheel-palette.js`: x1 azul, x2 verde, x3 amarelo, x5 laranja, x10 rosa. Roleta, disco-meta dos tubos, centro e ficha que voa usam a mesma cor. Sem mudança financeira.
- Som da roleta: o Claude tinha posto um som provisório (5deec35) e DESFEZ; o som original é o do Codex em `ui/park/wheel-sound.js` (commit local 6c25bad), já integrado na entrega de fontes registrada acima.
- Atenção: tests/wheel_color_browser.py pode esperar as cores antigas por índice; ajustar o teste se falhar.
- Próximo passo: dono avaliar na prévia; não publicar main sem aprovação.

Estado atual e próximo passo. Qualquer modelo: ler antes de começar; atualizar ao parar (feito + próximo passo).
Regras gerais ficam em `docs/skills/` — não repetir aqui.

## Som da roleta de bônus (2026-11-10)
- Dono relatou giro silencioso e pediu preservar o restante. Não há MP3/WAV no projeto/histórico consultado: o timbre de referência é Wheel.tick em Fortune Wheel.dc.html (dois osciladores Web Audio). A roleta de bônus não chamava um efeito de giro.
- Ligado o mesmo timbre ao ângulo real do rotor por ui/park/wheel-sound.js. Máximo um par de notas por 35 ms; desacelera com as casas, segue botão/swipe, respeita volume/silêncio, para no resultado/erro/remoção da roda. Falha de áudio não altera animação, sorteio ou recebimento.
- Som do spin, moedas, ingressos, tempo/arte da roleta e matemática intactos. Três unitários e navegador focado (botão/swipe/silêncio, contexto Web Audio ativo e parada) passaram. Build de produção após integração.
- Publicação ainda NÃO efetuada: revisão automática rejeitou o push à main/prévia por não considerar a autorização histórica suficiente para esta alteração específica de áudio. Correção pronta em commit local; solicitar confirmação do dono antes do push/deploy.
- Decisão posterior do dono: Claude fará a publicação. Entrega de fontes no topo substitui o plano anterior; Codex não envia à main nem executa deploy. Preservar feedback sonoro aprovado em ajustes visuais posteriores.

## Correção de linhas, moedas e passagem dos vilões (2026-11-10)
- Linhas nativas ficavam sob células z-index 2; todos os oito marcadores recebem data-payline e camada 6. Voo normal ainda usava origem de apenas cinco linhas, produzindo NaN nas verticais: agora deriva origem/destino dos elementos visíveis, com fallback finito. Renderer 2D é criado sob demanda se o carregamento ocioso ainda não terminou, sem duplicar na inicialização atrasada.
- Fita intermediária tinha só 12 símbolos, excluindo IDs 12/13/14. Ciclo visual de 15 inclui Tony/Tucker/Ray, mantendo símbolos iniciais/finais do recibo intactos. Não altera sorteio real (1% total dos giros elegíveis), limites de roubo, pagamentos ou regras.
- Teste de fita passou; navegador focado conferiu os oito destaques acima dos rolos, pixels reais nas moedas, coordenadas finitas e saldo final. Conferência curta adicional viu os três animais atravessando o recorte visível durante o giro. Capturas work/preview-payout-* e preview-villains-passing.png inspecionadas. Build final de produção após navegador.
- CI de 6cb7c1d detectou fixture antiga sem getBoundingClientRect no teste de centavos/chegada das moedas; atualizada com geometria do palco. Teste de adaptadores executado novamente, sem mudança de runtime.
- Próximo passo: conferir workflow oficial do commit corretivo e artefatos servidos no site; depois feedback do dono. Preservar o conjunto completo publicado anteriormente.

## Publicado (2026-11-10 · conjunto completo, correção de escopo)
- A publicação f4904b7 levou somente a cor da roleta; o dono esclareceu que quer TODAS as mudanças da prévia. Merge completo de 8bfedfc sobre main f4904b7, preservando login, carteira real, bônus diário e workflows existentes.
- Inclui fundo escolhido 151169/01-jardim, botão vinho/dourado no contorno aprovado, Tony/Tucker/Ray e refinamentos de movimento/arte da prévia. Não promover carteira fictícia ou demos ao build oficial.
- Tucker/Ray antes só tinham demos: integrados a cloud/park.cjs, transações e regras. Cliente real v4; faixa fixa de 1% total dividida entre os três vilões, fora do décimo giro. Tony até uma aposta/5% pós-aposta, Tucker até 1 Happeach com banca proporcional, Ray até 1 ingresso; zero faz cena sem perda. Sem prêmio simultâneo; recibos antigos preservados.
- Simulação e limites em ECONOMIA.md/circus-villains-audit.json. Testes de regras incluem concorrência, outro aparelho, zero e falsificação de perdas/grade/recursos. Navegador emulado confere os três eventos reais, assets, fundo, botão e reload. Build final de produção após integração.
- Validação local concluída: 65 testes Firestore/transações; suítes unitárias existentes e teste novo de recursos; navegadores villains_release_browser, prize_release_browser e park_browser passaram. Capturas dos três vilões inspecionadas, sem assets faltantes/erros JS. Build final de produção gerado depois da integração.
- Publicado código 53c4f9e. Workflow oficial https://github.com/Ric-lab/King-Rico/actions/runs/42725728715: verificar e publicar concluídos com sucesso, incluindo regras REST e Hosting. HTTP 200 e bytes iguais ao build para cliente real, interface, fundo, aro e assets dos três vilões; /circus abre HTTP 200. Sem aposta em conta real.
- main e codex/penalty-clown-preview compartilham o merge; Hosting da prévia 42725726287 também concluído, regressões online da prévia ainda em execução na conferência. Este checkpoint só documenta a entrega, não publica novo runtime.
- Próximo passo: feedback do dono no oficial; preservar este conjunto completo nas próximas publicações. Não confundir f4904b7 (parcial) com 53c4f9e.

## Prévia (2026-11-09 · cor do resultado da roleta)
- Centro expansivo e disco viajante usam a cor da casa sorteada pelo índice na paleta, inclusive após recarga. Valores repetidos não determinam a cor. Sem alteração financeira, de geometria ou de duração.
- Teste focado de navegador passou para roxo, amarelo e rosa, com movimento normal/reduzido, centro e voo. Capturas work/preview-wheel-color-*.png inspecionadas. Build de produção conferido após integração.
- Próximo passo: dono avaliar na prévia online após Hosting desta revisão; oficial inalterado. Não afirmar suíte online concluída antes de conferir Actions.

## Prévia (2026-11-09 · fundo confirmado pela imagem 151169)
- Dono enviou a imagem exata desejada: é docs/concepts/circus-background-options/01-jardim.webp, com tenda vermelha grande à esquerda, pavilhão azul à direita e gramado claro. A interpretação anterior por números estava ERRADA; não usar 03-parque como escolha do dono.
- Copiada sem editar/recomprimir para assets/scenes/circus-garden-lawn-v1.webp; referências do fundo do Circus e preload corrigidas. Cenários dos demais jogos/parque e controles preservados.
- Teste focado de abertura/toque normal e reduzido; capturas work/preview-circus-screen-*.png inspecionadas. Conferir Actions da revisão.
- Próximo passo: dono avaliar a imagem 151169 atrás da máquina na prévia. Usar a imagem enviada como referência inequívoca, sem presumir ordem/número exibido no chat. Oficial inalterado.

## Aplicação anterior por interpretação incorreta (2026-11-09)
- Interpretação incorreta do agente pela numeração: aplicou a opção 3. Aplicada sem editar/recomprimir em assets/scenes/circus-park-lawn-v1.webp, só no fundo normal do Circus; manifesto de preload atualizado. Tendas laterais, gramado aberto sem caminhos, vegetação e céu azul.
- Botões/posições/rolos e fundos dos outros jogos/parque preservados. Sem alteração financeira ou nova geração de arte. Teste focado de abertura/paleta/toque normal e reduzido, com captura de tela completa work/preview-circus-screen-*.png; conferir Actions da revisão.
- Próximo passo: dono avaliar a opção escolhida atrás da máquina na prévia. Não pedir novamente qual opção nem aplicar a versão chapada rejeitada. Oficial permanece sem mudança.

## Opções de fundo apresentadas (2026-11-09 · depois escolhida a 3)
- Pedido explícito: três imagens para escolher. Geradas a partir do fundo atual, sem caminhos: 1 jardim diurno, 2 campo ao entardecer, 3 parque verde/azul. Artes em docs/concepts/circus-background-options; PNGs preservados e origem registrada no asset-pipeline.
- Nenhuma opção aplicada ao runtime. Fundo atual preservado; sem builds/testes/deploy. Checkpoint [skip ci] para compartilhar propostas.
- Decisão posterior do dono: opção 3 aprovada; integração registrada acima.

## Fundo — tentativa rejeitada (2026-11-09)
- Dono pediu menos ruído/caminhos e cores mais sólidas, mas rejeitou a imagem circus-lawn-simple-v1 por parecer infantil. Tentativa interrompida antes da publicação; referências no CSS/manifest/teste restauradas ao estado anterior.
- Fundo atual preservado. Arte rejeitada fora do runtime em work/rejected-backgrounds e original em generated_images; não usar. Nenhum teste ou novo build necessário para este registro.
- Próximo passo: respeitar o acabamento existente ao simplificar; não continuar a direção visual rejeitada nem gerar outra versão sem nova orientação do dono.

## Prévia (2026-11-09 · contorno original do aro, só recolorido)
- Dono confirmou que quer o contorno anterior do aro iridescente, apenas dourado. Criado spin-rim-gold-contour-v1.svg a partir do SVG aprovado: apenas 12 valores de cor mudaram. Paths, strokes, abertura, espessuras, dimensões e viewBox preservados; equivalência estrutural conferida ignorando somente cores.
- Referência do botão e máscara do pulso usam esse SVG. Corpo vinho, letras douradas, posição, tamanho e clique preservados. O antigo spin-rim-v3.svg tem outro contorno e foi retirado desta montagem.
- Verificação focada de paleta/toque normal e reduzido, com captura work/preview-spin-wine-*.png; conferir Actions no commit da revisão. Próximo passo: dono avaliar aro na prévia, sem alteração do oficial.

## Prévia (2026-11-09 · spin vinho e dourado)
- Dono pediu aro/letras dourados e corpo vinho como a barra de +/−. Reaproveitado spin-rim-v3.svg e gradiente vinho da base-controls-v4. Pulso permanece na paleta vinho/dourado; barras/roletas conservam arco-íris. Profundidade, geometria, som/háptico e clique preservados.
- Teste focado do navegador (KING_RICO_PALETTE_ONLY=1) em normal/reduzido passou, com aro/texto/cor e toque/cancelamento; capturas work/preview-spin-wine-*.png inspecionadas. Regressão completa teve expectativas atualizadas para a paleta nova e será executada pelo workflow. Nenhuma mudança financeira.
- Próximo passo: dono avaliar o botão na prévia; oficial continua inalterado. Conferir Actions desta revisão antes de afirmar sucesso da suíte online.

## Prévia (2026-11-09 · Ray levando a placa inteira)
- Dono rejeitou o andar e pediu surgimento direto atrás do contador, saída carregando seu asset e retorno após modal, como Tucker. Removidos passos, aproximação e bilhete avulso; contador real clonado na mesma escala/posição, original escondido. Ray e cópia saem juntos à esquerda.
- Placa carregada mantém contagem anterior; após Continuar o original volta com a contagem confirmada. Zero ingressos também funciona. Sem nova arte ou alteração de economia/persistência.
- Teste focado de navegador normal 390 px e reduzido 320 px: surgimento ancorado/rosto no enquadramento, clone igual ao original, fuga conjunta, espaço vazio, modal, retorno/contagem e reload. Capturas work/preview-ray-*.png. Conferir Actions desta revisão.
- Próximo passo: dono avaliar /circus?demo=ray na prévia. Oficial inalterado.

## Prévia (2026-11-09 · Ray Raccoon)
- Dono pediu guaxinim com máscara tipo Zorro, roubo simples de ingressos e saída pela esquerda. Gerados corpo/cabeça v1, transparentes e provisórios; guia docs/RAY-RACCOON.md. Assets em assets/ray e conceitos preservados.
- Demo explícita /circus?demo=ray. Trinca diagonal vermelha, surge atrás do mostrador, aproxima a pata dos ingressos, bilhete vai para o saco com contador/som/háptico no contato e foge à esquerda; modal depois. Pega até 1, inclusive cena com zero/sem perda. Sem sorteio natural, promoção oficial ou mudanças no Firestore/cliente real.
- Modelo da carteira fictícia salva recibo idempotente e mantém saldo menos a aposta normal e Happeach inalterados. Testes focados: normal/zero, replay e reload; regressão da economia de prévia e Tucker. Navegador normal 390 px e reduzido 320 px confere rostos/linha, surgimento, contato/contador, direção de fuga, modal e persistência. Capturas work/preview-ray-*.png inspecionadas. Conferir Actions no commit desta revisão.
- Próximo passo: dono avaliar arte e cena no celular; ajustar só feedback aprovado. Quantidade/frequência para carteira real ainda não definidas.

## Prévia (2026-11-09 · Tucker com cesta vazia e duas garras)
- Dono pediu a mesma sequência mesmo com zero Happeach. Demo agora gera trinca/cena com roubo zero, banca zero e aviso de nenhuma perda, sem bloquear ou produzir NaN. Aposta normal preservada; nenhuma regra/cliente financeiro real alterado.
- Pose v2 gerada com os dois pés próximos/curvados; âncora entre garras alinhada ao topo da alça. Usa assets/tucker/body-grip-v2.webp; v1 preservada. Cabeça continua v1.
- Verificação focada: teste da demo vazia/replay/reload e navegador em 390 px normal, 320 px reduzido e cesta vazia; conferir capturas work/preview-tucker-perched-*.png. Conferir resultado no workflow da revisão.
- Próximo passo: dono avaliar /circus?demo=tucker; após consumir os frutos fictícios, a cena continua funcionando com zero. Arte segue provisória, sem ativação natural/oficial.

## Prévia (2026-11-09 · Tucker levando a cesta)
- Dono não gostou ainda da arte v1, mas pediu testar o rosto nos rolos e a animação: trinca vermelha, Tucker pousado na alça, voo levando a cesta, espaço vazio, modal e devolução com contagem atualizada.
- Implementação visual em ui/park/tucker.js, asas separadas por máscara vetorial/CSS. Cesta clonada do DOM para levar frutos/contador; original escondida até Continuar. Arte copiada para assets/tucker, ainda provisória. Cliente real/core/regras de Firestore não alterados.
- DEMO explícita: /circus?demo=tucker. Prepara 3 Happeach fictícios uma vez por navegador, primeiro giro leva 1; sem sorteio natural do Tucker. Quantidade é amostra para avaliar cena, não regra econômica aprovada. Carteira fictícia salva um recibo, remove a fração correspondente da banca e mantém moedas menos a aposta normal.
- Verificação focada: modelo de demo/replay/reload e ausência de Tucker em giros comuns; navegador em 390 px normal e 320 px reduzido confere três rostos/linha, alça, asas, cesta saindo, espaço vazio, modal, volta com 2 e reload. Regressão Tony também passou. Capturas work/preview-tucker-*.png inspecionadas. Conferir Actions no commit desta revisão.
- Próximo passo: dono avaliar a demo no celular e orientar arte/ritmo. Não ativar sorteio natural nem promover ao oficial sem definir/aprovar economia e validar regras reais.

## Arte (2026-11-09 · Tucker Toucan v1)
- Pedido: criar assets do Tucker. Produzidos corpo inteiro e cabeça transparente coerentes, em docs/concepts/tucker-toucan; guia docs/TUCKER-TOUCAN.md. Direção proposta: tucano azul-noite, bico amarelo/laranja/ameixa, olhos âmbar/turquesa, colete verde-petróleo/dourado e expressão malandra.
- Artes e alpha conferidos. Duas gerações de imagem, sem Meshy, testes do app ou builds. Só checkpoint de fontes [skip ci], sem atualizar URL de prévia/oficial.
- Próximo passo: dono avaliar arte v1 e pedir ajustes. Não integrar roubo/animação/sorteio antes de definir o comportamento com o dono.

## Estratégia permanente (2026-11-09)
- Dono pediu adotar sempre o fluxo econômico: alterações pequenas com teste focado e prévia cedo; agrupar ajustes aprovados para publicar; validar finanças quando afetadas; evitar releituras, testes e mensagens repetidos.
- Registrado em AGENTS.md, docs/skills/publicar.md e docs/FLUXO-CLAUDE-CODEX.md. Checkpoints `[skip ci]` preservam colaboração sem disparar deploy; URL remota só pode ser anunciada como atualizada quando realmente publicada.
- Próximo passo: aplicar essa estratégia às próximas tarefas. Esta entrega é só documentação, sem build, partidas ou publicação.

## Prévia (2026-11-09 · destaque das garras do Tony)
- Feedback: marcas anteriores feias/discretas; modal final aprovado. Cortes refeitos em preto, maiores, com desenho irregular e desfoque breve apenas na área dos rolos. Saldo e mostrador do prêmio ficam nítidos.
- Cada desconto aparece agora no mostrador original do prêmio, aos pés do King Rico; cartão flutuante removido. Modal final, tempos/som/háptico e economia/Firestore não alterados.
- Verificação focada: navegador em 390 px/normal e 320 px/movimento reduzido confere cor/tamanho visual, blur sem cobrir prêmio, três parcelas, saldo, modal, replay, reload entre patadas e falha de animação. Capturas em work/preview-tony-*.png. Build de produção após integração. Workflow da prévia deve ser conferido no commit desta revisão.
- Próximo passo: dono avaliar /circus?demo=tony no canal de prévia. Oficial permanece sem mudança; nenhuma promoção para main autorizada nesta revisão.

## Prévia (2026-11-09 · Tony Tiger, três patadas)
- Dono aprovou três rostos/linha vermelha, três patadas com riscos, balanço, som/háptico, quedas separadas do saldo e modal do total. Esclareceu que Tony é exclusivo: sem outro prêmio na rodada. Cabeça v4 de 866e780 copiada sem alteração para assets/tony/head.webp.
- Implementado slotVersion 4 só na carteira de prévia. Cliente de produção segue pedindo v3; oficial e regras publicadas não foram alterados. Core/store/regras locais preparados para o débito atômico no mesmo recibo; versão antiga preservada.
- Chance 1% fora do décimo giro, roubo até uma aposta limitado a 5% do saldo pós-aposta. Três parcelas em centavos; nenhuma aleatoriedade/débito na animação. Auto interrompido. Demo: https://ric-lab.github.io/King-Rico/circus?demo=tony (primeiro giro por toque; só moedas fictícias).
- Testes de código: npm test, 37 arquivos passaram. Firestore: 63 testes passaram, incluindo envio concorrente/replay, bootstrap e quatro fraudes de Tony rejeitadas. Navegador: três impactos/som/deltas, marca vermelha, modal, reload entre impactos, erro de animação e movimento reduzido passaram; regressões de três fitas/ingressos/líquido/roleta e Big Win passaram. Capturas locais em work/preview-tony-*.png inspecionadas. Build de produção gerado após navegador; conferir resultado do workflow da prévia no commit desta entrega.
- Simulação 1 milhão/seed17843/aposta10/saldo alto: 9.004 eventos, retorno líquido em moedas 93,997% incluindo roleta/Happeach e descontando roubo. Não inclui resgate de ingressos, recargas ou variação de aposta; ver ECONOMIA.md e circus-tony-preview-audit.json.
- Próximo passo: dono avaliar demo do Tony no celular; ajustar apenas feedback aprovado. Para levar ao oficial, ativar v4 no cliente real e publicar regras/Hosting pelo workflow existente após autorização; não publicar a carteira fictícia nem promover automaticamente esta branch.

## Arte (2026-11-09 · Tony Tiger, retorno à v4 e vistas)
- Dono escolheu explicitamente os assets de 866e780: corpo/cabeça v4, sem unhas/garras. V5–v7 são tentativas descartadas, preservadas como histórico.
- Gerada prancha frente/perfil/costas a partir do corpo v4, inspecionada e salva em docs/concepts/tony-tiger/turnaround-v4.webp. Guia docs/TONY-TIGER.md atualizado.
- Próximo passo: feedback do dono na prancha; perfil e costas são interpretações novas em avaliação. Nenhuma integração/publicação no jogo; animação ainda indefinida.

## Arte (2026-11-09 · Tony Tiger, unhas largas v7)
- V6 rejeitada por ainda parecer garra. V7 troca as seis unhas não-polegares por placas largas como unhas humanas, ocupando a ponta superior dos dedos, levemente compridas/arredondadas. Dedões e cabeça v4 preservados. Imagem e alpha conferidos; versões anteriores mantidas.
- Próximo passo: feedback do dono nas unhas v7. Sem integração/publicação no jogo; animação ainda a definir pelo dono.

## Arte (2026-11-09 · Tony Tiger, unhas v6)
- Dedões da v5 aprovados; outras três unhas de cada mão refeitas para acompanhar a superfície superior dos dedos, em vez de pequenas pontas. Corpo v6 gerado e inspecionado, alpha conferido. Cabeça v4 preservada; versões anteriores mantidas.
- Próximo passo: feedback do dono nas unhas v6 e definição da animação pelo dono. Arte só em docs/concepts; nenhuma integração ou publicação no jogo.

## Arte (2026-11-09 · Tony Tiger com garras)
- Dono aprovou a direção v4 e pediu apenas garras discretas nas mãos. Corpo v5 gerado/inspecionado, alpha conferido; cabeça v4 permanece a mesma. Ver docs/TONY-TIGER.md. Versões anteriores preservadas.
- Próximo passo: feedback nas garras e definição da animação pelo dono; personagem ainda não foi integrado à slot nem publicado no jogo.

## Arte em avaliação (2026-11-09 · Tony Tiger v4)
- Dono pediu menos creme em queixo/bigode/tronco e T feito pelas listras escuras, como detalhe escondido (referência Toblerone). V3 fez essa direção; feedback seguinte pediu um pouco mais de dentes e haste do T mais longa/evidente. Corpo e cabeça v4 entregues, com alpha; ver docs/TONY-TIGER.md.
- V1–v3 preservadas. V4 aguarda feedback; não há animação, sorteio ou integração do personagem na slot. Próximo passo: ajustes visuais que o dono pedir e, depois, definição da animação pelo dono.

## Arte em avaliação (2026-11-09 · Tony Tiger v2)
- Dono pediu restaurar bigode branco do Valentão inicial, mostrar um pouco mais de dentes e abrir levemente os olhos. Corpo/head v2 feitos com esses ajustes; casaco vermelho, T e corpo forte mantidos. Ver docs/TONY-TIGER.md; v1 preservada.
- Alpha e imagens conferidos. Nenhuma animação, roubo ou alteração da slot; propostas não entram no build. Próximo passo: feedback do dono nas duas artes v2.

## Arte em avaliação (2026-11-09 · Tony Tiger)
- Dono pediu opções, escolheu B/Valentão e pediu casaco vermelho discreto, sem faixa vinho, rosto malandro e T sutil no peito. Foram produzidas exatamente uma arte de corpo inteiro e uma da cabeça, transparentes. Ver docs/TONY-TIGER.md e docs/concepts/tony-tiger/.
- Direção escolhida, mas os dois assets finais ainda aguardam feedback. Conceitos não integram o build nem foram publicados no site. O dono disse que ainda pensará na animação: não implementar roubo, animação ou novos sorteios por conta própria.
- Próximo passo: receber feedback nas duas artes e ajustar só o que o dono pedir; personagem/números ainda não entram na slot. Originais e gerações documentados no asset-pipeline.

## Entrega autorizada na main (2026-11-08 · 7e41b89)
- Dono autorizou explicitamente visual E pagamentos v3. Commit 7e41b89 enviado à main pelo workflow oficial, com carteira Google/Firestore real, oito combinações, ingressos avulsos e tabela v3; prévia continua fictícia, demos/raspadinha por abertura exclusivos do build:preview.
- Correção do espaço: sem máscara do viewport/filtros variáveis/rotação 3D da hélice; camadas isoladas/opacas e círculo mais suave. Arte decodificada antes de usar. Apresentação separada de pagamento em cloud/prize-tier.cjs.
- Testado em navegador do build real emulado: giro v3 de 40.000, fundo espacial estável, saldo preservado após reload e nenhum crédito duplicado. Suite focada de integração: 66 testes passaram; regressão da prévia cobre céu/espaço/reduzido/erro de imagem e opacidade monotônica. Capturas inspecionadas; produção gerada após navegador.
- Oficial 7e41b89: workflow https://github.com/Ric-lab/King-Rico/actions/runs/42536204755 concluído com sucesso, regras REST e Hosting. Prévia a4806d3: https://github.com/Ric-lab/King-Rico/actions/runs/42536299631 concluído com sucesso.
- Conferido no oficial: cliente v3, Firebase king-rico sem emuladores/modos de teste, assets/CSS com bytes esperados e HTTP 200. Nenhuma aposta real. Próximo passo: feedback do dono no celular; limites econômicos continuam documentados.

## Prévia (2026-11-08 · economia v3 e Big Win proporcional)
- Pedido: revisar referências Fortune Tiger e pagamentos. `cloud/circus-profile.cjs` define trincas sobre aposta TOTAL: bumbo 0,6; tenda 1; trevo 1,6; nuvem 2,5; capa 4; cetro 5; moeda 8; coroa 15; diamante 20; King 50. Oito linhas/tela cheia ×10 preservadas. Perfil v3: Happeach 0,005 por posição, especial mínima 20× na média salva.
- Voo só ≥20×; Mega ≥35×; Super ≥50×. `showPrize` recebe a aposta da rodada/especial explicitamente. Tabela, som/destaque e linhas usam o perfil correto; recibos v1/v2 continuam intactos. Produção/client-src continua pedindo v2; só carteira de prévia inicia v3. Store/regras preparados e testados, sem publicar regras.
- Cinco milhões de giros/seed17843/aposta10: 95,313% de retorno em moedas, incluindo Happeach e extra da roleta; IC por lotes aproximado 94,843–95,784%. Base paga em 42,599%; crédito maior que aposta em 16,017%; destaque de voo ~1/102. Dados em docs/circus-v3-audit.json; comparação Tiger/coeficientes por linha em docs/ECONOMIA.md.
- Limite importante: simulação de aposta constante, sem resgate dos ingressos nem políticas de mudar aposta perto da roleta. Não é RTP global e não autoriza promover a economia para live; essas duas auditorias permanecem necessárias.
- Validação: 213 testes da suíte de código passaram, além dos focados novos; 62 verificações Firestore/transações passaram, com v3, teto 4000× e reenvio idempotente. Modelo fictício comparado ao core auditado por 60 giros/roletas/reenvios. Navegador confirmou tabela/colunas, 15.000 em aposta1.000 SEM avião e demos 20×/200×; regressão de motion passou. Capturas inspecionadas; build de produção após integração.
- Runner aceita lista de testes locais e cria servidor efêmero quando não há URL, evitando portas antigas; CI continua as seis suítes completas em pares. Próximo passo: conferir workflow desta revisão e dono avaliar prévia; oficial preservado.

## Prévia (2026-11-08 · hélice em voo)
- Pás originais separadas no render por duas máscaras SVG; removidas das camadas fixas, com cubo dourado preservado. Giro no eixo do motor de 110 ms, fantasma defasado e disco translúcido dão movimento sem regenerar/trocar o avião.
- Máscaras versionadas em ui/park e incluídas no preload do Circus. Movimento reduzido usa pás/disco difusos estáticos. Trajetória, escala, círculo/prêmio, sons e pagamento não alterados.
- Quatro fluxos de navegador passaram (céu, 320 px/reduzido, imagem falhando e espaço); teste verifica máscara, mudança real da transformação das pás, período e redução de movimento. Duas fases de giro capturadas e inspecionadas. Sem erros/assets ausentes; build de produção após integração.
- Próximo passo: conferir Actions desta revisão e dono testar céu (?demo=bigwin) e espaço (?demo=spacewin). Somente prévia; oficial preservado. Um commit com documentação, sem registro extra após o workflow.

## Prévia (2026-11-08 · nariz, centro da curva e círculo do prêmio)
- Posição, inclinação e rastro agora derivam de uma curva quadrática única (`flightCurve`): nariz segue a tangente com entrada suave após embarque, linha termina na âncora central do avião. Escala menor acomoda a rotação no celular.
- Círculo dourado luminoso atrás do prêmio pulsa a cada 1,6 s; estático com movimento reduzido. Número permanece o único contador; nenhuma mudança no pagamento confirmado, carteira ou demais jogos.
- Unitário verifica continuidade de embarque/tangente/âncora. Navegador cobre 20×, 320 px/reduzido, erro de imagem e espaço 200×; exige nariz apontado para cima, alinhamento da linha a menos de 1 px e círculo redondo com redução de movimento respeitada. Capturas revisadas; build de produção após integração.
- Próximo passo: conferir Actions desta entrega e dono testar separadamente céu (?demo=bigwin) e espaço (?demo=spacewin). Prévia isolada; não publicar em live sem autorização. Um único commit com documentação.

## Prévia (2026-11-08 · referência Aviator e foco único no prêmio)
- Pedido: Aviator como referência da curva/movimento, não do ícone; Fortune Tiger como hierarquia do prêmio. Avião/King próprios preservados, escala reduz até 42% durante subida à direita e curva dourada parte da base esquerda. Removido contador × da cena; prêmio é único número, título dourado/halo/radiação suaves.
- Pesquisa: página SPRIBE, imagem pública da interface Aviator, gameplay mobile listado no Vimeo; ficha PG Soft e imagem Big Win pública. Fontes e limites em docs/PARQUE.md. Gravação antiga do dono não localizada; vídeos listados não foram assistidos. Nenhum asset/código externo integrado.
- Verificado localmente em quatro fluxos (390 px/20×, 320 px/reduzido, falha do avião e 390 px/200×): redução contínua, valor legível sem ×, avião inteiro, retomada e uma aposta/prêmio confirmados. Capturas inspecionadas; unitários e build de produção após integração passaram.
- Publicação simplificada: as mesmas seis suítes de navegador agora executam em pares isolados, com logs separados e falha propagada. Um commit/HANDOFF por entrega; resultado real de Actions comunicado ao dono sem segundo commit apenas de registro.
- Próximo passo: conferir Actions desta revisão e dono avaliar ?demo=bigwin / ?demo=spacewin na prévia. Não promover à produção; oficial preservado.

## Prévia (2026-11-08 · voo enquadrado e contagem em destaque)
- Dono pediu remover resquício da nuvem colorida, prolongar voo e priorizar valor crescente. Mascote inteiro (incluindo nuvem) oculto após embarque/restaurado em toda saída; avião enquadrado no centro superior e subida de 6,8–9,8 s conforme altitude, sem alcançar o canto cedo.
- Prêmio em moedas virou maior número, com dimensionamento pelo valor final, pulso suave e multiplicador secundário. Sem alterar prêmio confirmado, carteira ou matemática; movimento reduzido não balança/pulsa.
- Quatro cenários locais passaram: 20×, 320 px/reduzido, falha de imagem e 200×/espaço; teste confere nuvem oculta/restaurada, duração, avião inteiro, valor maior/sem corte e prêmio único. Capturas inspecionadas. Respiro final do título conferido em novo giro; build de produção gerado após integração.
- Código e4d8967 enviado à prévia; workflow https://github.com/Ric-lab/King-Rico/actions/runs/42519911793 concluído com sucesso, incluindo navegador no endereço público.
- Próximo passo: dono avaliar a nova contagem/voo na prévia (?demo=bigwin ou ?demo=spacewin). Oficial preservado; não publicar em live sem autorização.

## Prévia (2026-11-08 · cenário ilustrado do avião)
- Novo atlas de céu/espaço com nuvens volumétricas, lua e Terra; nuvens próximas/distantes com velocidades diferentes e estrelas irregulares. Centro livre para o multiplicador. Assets finais versionados e no preload.
- Sem mudança no avião, poses/proporções do King, duração, carteira ou pagamentos. Revisão exclusiva da prévia; oficial permanece em 6a7a775.
- Validação local: quatro fluxos de navegador (20×, 320 px/reduzido, imagem com falha e 200×/espaço), paralaxe, prêmio único e zero assets ausentes/erros. Capturas inspecionadas; testes do voo e build de produção após integração passaram.
- Código 8f54c22 publicado na prévia. Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42517890549 concluído com sucesso, incluindo testes de navegador no endereço público.
- Próximo passo: avaliação visual do dono nos demos bigwin/spacewin. Não publicar em live sem autorização.

## Ideia registrada (2026-11-08 · três vilões)
- Dono propôs Tiger Tony (moedas, assusta King/foge e morde placa três vezes), Tucker Toucan (leva Happeach voando pela cesta) e Ray Raccon (guaxinim de máscara/saco, sai de trás do prêmio e leva ingressos). Sequências completas em docs/IDEIAS-DE-JOGOS.md.
- Apenas documentação: sem código, sorteios, perdas ou publicação. Frequência, quantidades e gatilhos ainda a definir. Recomendações do agente separadas das cenas pedidas; próximo passo é o dono avaliar a proposta e definir regras antes de implementação.

## Oficial publicado (2026-11-08 · revisão visual aprovada)
- Dono autorizou publicar. Main recebeu `6a7a775`: raspadinha diária 3×3/prêmio destacado e voo completo com King maior/de perfil, comemoração e céu/espaço; Google/Firestore reais. Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42438873128 concluído com sucesso nos dois jobs; regras REST e Hosting preservados.
- Seleção financeira explícita e comunicada: oficial conserva cinco combinações, engine/park/regras anteriores. As oito combinações e ingressos avulsos desta branch continuam só na prévia, aguardando balanceamento. A repetição por abertura e giros demo também continuam exclusivos da carteira fictícia.
- Validação: 204 testes de código, 57 de regras e integração com conta emulada, incluindo saldo diário único, giro/recebimento/reload e catálogo atual. Site oficial confirmou configuração king-rico sem emuladores/demo e assets novos HTTP 200/bytes corretos; nenhuma aposta real.
- Próximo passo: feedback do dono no oficial. Matemática de oito combinações continua pendente nesta branch; não incorporar em main como parte de uma simples revisão visual.

## Prévia (2026-11-08 · proporções, comemoração e altitude)
- Código `1aafefc` publicado na prévia. Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42437278106 concluído com sucesso: navegador público confirmou piloto maior, comemoração contínua, céu/estratosfera 20×, espaço 200×, carteira/aposta única e regressões do Circus/parque. Oficial preservado.
- Pedido: King maior em salto/cabine, comemorando até embarcar; subida com mais cenário e céu/espaço conforme o big win, multiplicador evidente.
- Piloto 31% → 43% da largura do avião; alvo do salto e encaixe recalculados juntos, salto começa até 12% maior. Aproximação continua o ciclo fw6 de comemoração e transfere a posição animada para o embarque.
- Camadas de céu, estratosfera e espaço, com nuvens descendo e estrelas em paralaxe. Altitude e duração dependem do multiplicador já confirmado; multiplicador central ampliado/alto contraste. Sem alterar sorteio, aposta ou pagamento.
- Prévia: ?demo=bigwin mostra 20×; ?demo=spacewin mostra 200× e espaço no primeiro giro, somente moedas de teste. Próximo passo: dono avaliar os dois percursos. Oficial e pendência de balanceamento preservados.
- Validação local: três testes de apresentação passaram. Navegador confirmou piloto ampliado, sequência de poses/continuidade, trajetória e multiplicador nos modos normal/reduzido, céu 20×, espaço 200× e fallback na falha do avião; saldo e uma única aposta preservados, sem erros/assets ausentes. Capturas de subida e espaço revisadas. Produção gerada depois da integração.

## Prévia (2026-11-08 · piloto de perfil)
- Código `4d47c5b` publicado no canal de prévia. Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42436195528 concluído com sucesso, incluindo navegador público do perfil, prêmio/erro e regressões de Circus/parque. Revisar em https://ric-lab.github.io/King-Rico/circus?demo=bigwin . Oficial preservado.
- Dono pediu uma pose que cai na cabine virada para a frente do avião e indicou a arte de vistas. Usados turnaround da marca e fw6/master como referências para novo perfil direito sentado (GPT Image), com coroa/capa e mãos livres, sem cetro.
- `pilotSide` entra na descida final e permanece como piloto; posição do encaixe ajustada junto da trajetória, pernas atrás da frente da fuselagem. Demais poses de impulso, avião e pagamentos preservados. Asset no preload e teste confere pose final real na cabine.
- Validação: dois testes de apresentação passaram; navegador 320/390/430 px confirmou perfil final, sequência de embarque, prêmio 20×/aposta única, recebimento e fallback na falha do avião, sem erros ou assets ausentes. Captura na cabine revisada; produção gerada após integração.
- Próximo passo: dono avaliar perfil/encaixe em /circus?demo=bigwin na prévia. Oficial preservado; não promover antes do balanceamento pendente.

## Prévia (2026-11-08 · poses do salto para o avião)
- Código `689f6a3` no canal /circus?demo=bigwin. Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42434696279 concluído com sucesso; conferência pública da sequência de poses, pagamento/erro, raspadinha e regressões de Circus/parque passou. Oficial preservado.
- Dono aprovou o avião, rejeitou King Rico parado sendo movido e pediu replicar o método das animações anteriores. Consultado o cheer/frame de KingRico.dc.html; reaproveitados desenhos fw6 existentes, sem gerar arte nova.
- ui/park/king-boarding.js alterna crouch2/cheerRise/cheer/cheerFall/land, com dissolução opaca de 110 ms e suavização 22/s/pivô 97% como o original. Copia a pose visível na partida, preserva o King durante a aproximação e amortece o pouso; piloto respira após entrar.
- Avião, percurso, pagamentos, multiplicador e carteira preservados. Poses adicionadas ao preload e teste de navegador verifica a sequência real durante um giro 20×, além do recebimento e fallback existentes.
- Dois testes de apresentação passaram. Navegador confirmou a ordem real crouch2/cheerRise/cheer/cheerFall/land nos modos normal/reduzido, carteira, aposta única e recuperação na falha do avião em 320/390/430 px; sem erros ou assets ausentes. Captura do ápice revisada; produção gerada após integração.
- Próximo passo: dono avaliar o salto no link /circus?demo=bigwin da prévia. Produção permanece intacta; balanceamento das oito combinações continua pendente.

## Prévia (2026-11-07 · revelação da raspadinha e voo do big win)
- Código `5b7cbba` na prévia, com cena principal de `fb61818`. Workflow final https://github.com/Ric-lab/King-Rico/actions/runs/42336663835 concluído com sucesso, assim como o anterior https://github.com/Ric-lab/King-Rico/actions/runs/42336415877. Navegador público confirmou os dois motions, falha do avião, crédito único e regressões de ingressos/roleta/parque. Produção gerada após integração; oficial preservado.
- Revisão rápida: https://ric-lab.github.io/King-Rico/circus?demo=bigwin — receber raspadinha e tocar no spin; primeiro giro demonstra 20× com moedas fictícias.
- Pedido: substituir as nove casas por um prêmio destacado após os acertos; implementada pausa de reconhecimento, recolhimento ao centro e moeda/valor grande com PEGAR MOEDAS. Repetição de teste preservada.
- Pedido: usar a linguagem do Aviator na celebração, sem parar. Avião novo gerado pelo GPT Image, King Rico oficial salta da coordenada real para a cabine, sobe e revela multiplicador/valor; substitui o modal de prêmios monetários ≥5× a aposta.
- Assunção comunicada ao dono: revelar o prêmio já confirmado, sem novo sorteio ou pagamento extra. Nenhuma mudança de matemática, carteira, Firestore ou rodadas. Cena termina no fluxo de moedas/continuação existente; falha do asset ou timeout não duplica crédito.
- Link de revisão: /circus?demo=bigwin na prévia força apenas o primeiro giro para diamantes 20×, com moedas fictícias; transporte de produção intacto. Dono ainda toca Girar. Teste do navegador usa esse link real, sem substituir respostas ou inventar saldo.
- Validação local: 50 testes de apresentação/diário/adaptadores passaram. Navegador em 320/390/430 px confirmou a grade sumindo e prêmio único, salto/embarque, subida, ×20/200 moedas, apenas uma aposta e nenhuma transação de prêmio adicional. Falha do avião e movimento reduzido preservam saldo/continuação; sem erros ou assets ausentes. Capturas de embarque/subida/resultado revisadas.
- Próximo passo: dono avaliar motion/encaixe da cabine e a nova revelação. Continuar somente na prévia; não promover à main antes do balanceamento pendente das oito combinações. A mecânica independente do Aviator continua apenas ideia.

## Prévia (2026-11-07 · repetir raspadinha para testar)
- Código `3b809cb` no canal https://ric-lab.github.io/King-Rico/circus . Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42334250457 concluído com sucesso: navegador público confirmou repetição a cada abertura em 320/390/430 px, crédito único por visita e navegação/movimentos preservados. Cinco testes de ciclo/modelo/isolamento passaram; produção gerada após a integração. Oficial preservado.
- Dono pediu reaparecer em toda abertura para conseguir testar. Somente o modelo da carteira fictícia reinicia o bônus ao carregar uma página; permite raspar e receber 50 moedas de teste novamente. Receber duas vezes na mesma visita continua bloqueado.
- Cliente, calendário, regras Firestore e bônus de produção intactos. Testes de navegação adaptados para fechar o cartão e distinguir créditos de teste das entradas dos jogos.
- Próximo passo: dono testar livremente recarregando a prévia. Não promover esta exceção para o cliente financeiro real.

## Prévia (2026-11-07 · raspadinha 3×3)
- Código `b2908dc` em https://ric-lab.github.io/King-Rico/circus . Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42333637286 concluído com sucesso; navegador no endereço público confirmou nove casas, seis X vermelhos, três valores iguais, raspagem e crédito único nas três larguras. Oficial preservado.
- Dono confirmou seis X vermelhos e três casas com o valor do presente, total nove. Substituída a área única por nove coberturas raspáveis independentes, em posições embaralhadas.
- Encontrar os três valores iguais revela as casas restantes e libera PEGAR MOEDAS; REVELAR continua como alternativa acessível. Três desenhos representam um único pagamento diário; valores, transação e regras não mudaram.
- Navegador confirmou mouse, toque real via eventos de toque do Chromium, teclado, casas independentes, seis X/três valores, repetição e erro de confirmação/voo em 320/390/430 px. Sem erros ou assets ausentes. Dois testes de ciclo/layout passaram; tela de 320×568 também conferida, com botão e grade inteiros. Produção gerada após a integração.
- Próximo passo: dono avaliar a grade no celular. Somente prévia; manter a pendência de balanceamento das oito combinações antes de qualquer promoção à main. Ideia de Aviator segue apenas documentada.

## Anotação (2026-11-07 · direção Aviator)
- Dono pediu registrar uma dinâmica mais claramente inspirada no Aviator: movimento/multiplicador contínuos, sem andares como o Flying atual. Proposta em docs/IDEIAS-DE-JOGOS.md, vinculada no índice; encaixe na dinâmica geral ainda a definir, sem implementar um jogo extra.
- Naquele momento, a raspadinha tinha uma área única; substituída pela grade 3×3 registrada acima após confirmação do dono. O presente continua único/diário, inclusive ao abrir pelo Parque. Após receber não reaparece naquele dia; antes de receber pode reabrir após recarga. Oficial ainda preservado.
- Encaixe da dinâmica contínua ainda a definir. Esta anotação foi apenas documental; pendência de balanceamento da prévia continua abaixo.

## Prévia (2026-11-07 · raspadinha de retorno diário)
- Código `75ea6c9` no canal https://ric-lab.github.io/King-Rico/circus . Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42332248282 concluído com sucesso; raspadinha, movimentos, colunas e parque conferidos pelo navegador no endereço público. Produção preservada.
- Pedido: receber o presente de retorno pela raspadinha na primeira abertura do dia. Fluxo compartilhado em ui/park/daily-reward.js/css, aberto depois da conta/carregamento no Circus e nas rotas do parque. Escolha de entrada aguarda a raspadinha.
- Raspar revela; botão REVELAR oferece alternativa acessível. PEGAR MOEDAS chama Cloud.bonus existente, segura a atualização visual e libera voo/contagem compartilhados após confirmar. Falha permite tentar de novo; recarga antes da confirmação reabre, depois não repete.
- Valores, ciclo de sete dias, calendário de São Paulo e regras financeiras preservados; teste de regras passa a disputar dois pedidos diferentes de bônus simultâneos. Nenhuma importação de moedas locais; carteira fictícia só na prévia.
- Corrigida recuperação de conflito do bônus: segundo pedido com ID diferente relê a transação, como já ocorria na recarga, e retorna zero após o primeiro crédito. O novo teste inicialmente mostrou permission-denied; passou após a correção. Demais 59 casos de regras passaram na execução completa; os quatro casos financeiros afetados foram reexecutados e passaram.
- Validação: 78 testes de diário/adaptadores/carteira e cinco de build/contagem passaram. Navegador em 320/390/430 px conferiu raspagem, alternativa de teclado, erro/repetição, saldo retido, animação indisponível e recarga/Parque sem repetir presente. Testes do parque em três larguras e movimentos do Circus normal/reduzido também passaram. Build de produção gerado depois da integração; sem publicar em live.
- Próximo passo: conferir a raspadinha no celular com o dono. Esta revisão continua somente na prévia; o balanceamento das oito combinações abaixo permanece pendente antes de promover à main.

## Próximo passo (2026-11-07 · ingressos avulsos e colunas, somente prévia)
- Código `b41b60f` publicado somente em https://ric-lab.github.io/King-Rico/circus . Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42330832504 concluído com sucesso: testes no endereço público confirmaram ingressos avulsos, coluna premiada/destaque, carteira, sons/roleta e parque em três larguras. Oficial e regras de produção não publicados.
- Implementado `slotVersion:2`: oito combinações pagam; ingressos avulsos aparecem sem crédito nem voo. Preservados pagamentos/células de prêmio, Happeach, versões antigas e repetição idempotente. Indicador vertical usa o mesmo contêiner transformado dos rolos.
- Validação local: 205 testes de código e 60 testes de regras/transações passaram. Navegador confirmou um/dois ingressos avulsos sem crédito, pagamento/destaque alinhado de coluna, carteira, três notas sequenciais, líquido e roleta nos modos normal/reduzido; sem erros ou assets ausentes.
- Auditoria reproduzível: `scripts/circus-lines-audit.cjs`, resultados em `docs/circus-lines-audit.json`. Cem mil giros por versão, incluindo bônus: retorno em moedas de 141,22% nas cinco combinações existentes e 189,92% nas oito novas. Não houve ajuste de pesos/pagamentos. Usuário informado; oficial preservado.
- Próximo passo exato: avaliar a prévia com o dono e recalibrar o Circus completo (base + Happeach + décimo giro + roleta), repetindo a auditoria e testes antes de qualquer promoção à main. Não anunciar RTP de 95/98% com esses resultados.

## Estado oficial (2026-11-05)
- `main` = site oficial. Publicado `87244fe` em 05/11 após autorização do dono: Clown guardado, Bounce reativado, três cards Em breve e revisões aprovadas de parque/HUD/contador. Mantidas 3 fitas, carteira real, háptico e publicador REST de regras; prévia segue em projeto isolado.
- No ar: Circus, Penalty (goleiro palhaço), Flying Clown e Bounce; Fingo só pela rota direta. Basquete/Bubble Plinko/Race Horse são cards Em breve, sem cobrança. Clown e demais arquivados: docs/ARQUIVADOS.md.
- Histórico da prévia antiga (rolos 9 tambores, rejeitados): tag `archive/codex-penalty-clown-preview-rolos`.

## Entrega concluída (2026-11-05 · catálogo e Bounce)
- Produção `87244fe`: https://github.com/Ric-lab/King-Rico/actions/runs/42062162492 com verificar/publicar concluídos com sucesso, regras REST e Hosting. Prévia https://github.com/Ric-lab/King-Rico/actions/runs/42062162645 também aprovada.
- Navegador no site oficial confirmou projeto king-rico habilitado, sem emuladores/carteira de teste, três cards sem interação, 3D do Bounce pronto, Clown HTTP 404 e assets HTTP 200; sem erros de página. Nenhuma aposta em conta real foi feita.
- Dono autorizou publicar a revisão completa e pediu guardar Clown, criar cards Basquete/Bubble Plinko/Race Horse e reviver Bounce. Confirmou explicitamente três cards Em breve, sem jogos novos/cobrança, e Bounce jogável.
- Clown preservado nos fontes/Firestore, fora do catálogo e das rotas. Bounce reativado com Three.js local, HUD/carteira/entrada do parque e retomada; matemática e física originais preservadas.
- Cards vetoriais em ui/park/covers (0 créditos externos). Catálogo atualizado em README, ARQUIVADOS, PARQUE e site/routes.json. Publicação pela main, workflow existente e publicador REST de regras preservados.
- Validação: 201 testes de código e 57 de regras/transações aprovados. Prévia nas três larguras e quatro partidas por atração; navegador nativo com conta emulada validou toque, recuperação, pagamento e navegação do Bounce, sem erros/assets ausentes. Carregamento espera o 3D real antes de liberar a tela. Produção gerada após a integração.

## Prévia (2026-11-05 · Codex · respiro no contador e controle do parque)
- Código `45b813c` na prévia. Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42032243609 concluído com sucesso: layout nas três larguras, escala igual dos ícones e contagem nas partidas seguidas verificados no endereço público. Oficial preservado.
- Dono rejeitou contador pequeno/apertado e diferença visual no botão Parque. Placa dos ingressos ampliada para 142 × 44, com padding horizontal 16, intervalo 12 e número 24; arte original preservada.
- Parque agora usa exatamente a base original/escala de Home, com controle de videogame central em SVG. Casinha e menu preservados. Preload atualizado; tenda anterior substituída.
- Faixa de bolas do Clown, multiplicadores do Pênalti e proteção do Flying recebem leve ajuste vertical para deixar respiro abaixo do contador. Nenhuma mudança financeira ou de dinâmica.
- Conferidos 360/390/430 px, saldo longo, quatro partidas nas três atrações e contagem confirmada; screenshots revisados. Os 53 testes de build/carteira/adaptadores passaram, com produção gerada após o navegador.
- Apenas prévia. Próxima avaliação estética é do dono; conferir contador e os três botões no celular.

## Prévia (2026-11-05 · Codex · anúncio, ingressos e navegação)
- Código `618598c` publicado somente na prévia. Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42030311399 concluído com sucesso: animações do Circus, navegação, três larguras/saldo longo e contador após cobranças nas três atrações conferidos no endereço público.
- Anúncio de +1.000 moedas movido para logo abaixo do cabeçalho, antes do título/capas. Nenhum comportamento financeiro alterado.
- Header compartilhado passa a Home · Parque · menu, com 44 px de toque. Nas atrações, contador de ingressos abaixo das moedas acompanha a cobrança confirmada. Circus conserva seu contador/voo original.
- Saldo longo conserva fonte; botões descem uma linha apenas se necessário. Parque continua rolando normalmente. Ícone de tenda SVG, zero créditos externos; assets carregados pelo manifesto comum.
- Conferidos 360/390/430 px, valor de 100.000.000,65, menu, recarga cancelada, Home → Circus → Parque e contador diminuindo nas três atrações. 52 testes de carteira/adaptadores aprovados. Só prévia.

## Prévia (2026-11-05 · Codex · três atrações e partidas contínuas)
- Código `0daca8a`; canal /park atualizado. Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42026616197 terminou com sucesso: movimentos do Circus, três larguras e quatro partidas por atração (ingressos → moedas, sem modal repetido) conferidos no endereço público. Site oficial não alterado.
- Novo feedback: capas anteriores rejeitadas. Três placas horizontais com Clown, Pênalti e Flying; Fingo retirado só do catálogo, rota/partidas preservadas. Goleiro atual também na escolha inicial.
- Confirma uma vez por visita. Nas próximas partidas, autoriza 1 ingresso prioritariamente ou 25 moedas sem repetir modal; transação da primeira jogada continua cobrando uma vez. Não inicia partidas nem desconta só por terminar/perder.
- Fluxo compartilhado entre prévia e real; retomada de rodada/passe preservada. Corrigido Flying na carteira real para não debitar moedas ao usar ingresso, conforme as regras já exigiam.
- Plano e comportamento: docs/PLANO-PARQUE.md e docs/PARQUE.md. Somente prévia; avaliação estética ainda do dono.
- Conferidos navegador 360/390/430 px e quatro partidas reais da carteira de teste por atração (3 ingressos, depois moedas), replay sem nova cobrança e recarga. Regras/transações: 56 testes aprovados, incluindo Flying por ingresso; regras sem alterações. Na execução geral de 200 testes, só falhou a expectativa antiga de Fingo na Home: corrigida e teste de build reexecutado com sucesso; demais 199 passaram. Artefato de produção gerado após integração.

## Prévia (2026-11-05 · Codex · revisão visual do parque)
- Implementação `090775f` disponível em https://ric-lab.github.io/King-Rico/park . Workflow https://github.com/Ric-lab/King-Rico/actions/runs/42023037385 concluído com sucesso; testes de movimento e parque executados no endereço publicado, sem erros/assets ausentes. Capturas no artefato do workflow.
- Plano em `docs/PLANO-PARQUE.md`: HUD compartilhado, quatro capas maiores/coerentes, goleiro palhaço no Pênalti e botões Jogar/Continuar da família existente. Contexto do menu corrigido para Parque.
- Header passa a rolar normalmente, mantendo só banner fixo. Teste cobre três larguras, saldo longo sem reduzir fonte, menu/preferências, cancelamento da recarga e abertura das quatro atrações sem débito. Fluxos financeiros não alterados.
- Bola geométrica SVG; demais artes atuais reutilizadas, sem créditos externos. Apenas prévia; aguardar avaliação estética antes do oficial.
- Validação local: 48 testes de adaptadores aprovados; navegador em 360/390/430 px sem erros ou assets ausentes, cabeçalho comparado ao Circus, quatro entradas abertas sem débito e preferências preservadas. Build de produção gerado após integração.

## Entrega concluída (2026-11-05 · Codex · háptico do spin)
- Workflow https://github.com/Ric-lab/King-Rico/actions/runs/41959993457 concluído com sucesso: testes de código, regras/transações emuladas, build de produção, regras REST e Hosting.
- Site oficial conferido no navegador: HTML contém spinPress 40 ms e padrões novos das paradas; configuração king-rico real, sem emuladores/carteira de teste, rotas e assets HTTP 200, sem erros de página/arquivos. Nenhuma aposta em conta real foi feita.
- Usuário pediu háptico ao apertar spin e autorizou publicar a versão atual. Pulso de pressão reforçado de 20 para 40 ms no handler existente, junto ao afundar/aro; sem segunda chamada, sem alterar áudio ou apostas. Paradas mantêm os padrões reforçados da prévia.
- Preferências/desligado e bloqueio durante giro preservados; testes focados e evento real de pressão conferidos antes do build final. Publicação pela main no workflow existente, incluindo regras REST compatíveis e Hosting.

## Prévia (2026-11-05 · Codex · paradas hápticas com mais presença)
- Mantidos três eventos hápticos, um por coluna. Primeiros rolos: 34 ms, pausa 18 ms, retorno 16 ms. Último: 48 ms, pausa 22 ms, retorno 28 ms. Antes eram pulsos simples de 18/35 ms. Sem vibração contínua ou mudança de som.
- Preferências 50%/100%/desligado e supressão em auto/free/feature preservadas. Teste de adaptador cobre padrões, silêncio e preferências; conferência no navegador valida chamadas nas paradas. A sensação física deve ser avaliada no celular do dono. Apenas prévia.

## Prévia (2026-11-05 · Codex · encontro lateral e ingressos mais ágeis)
- Após preencher de verde, disco viaja para a direita enquanto a máquina completa entra pronta por esse lado. Trajetória lateral encontra o prêmio no fim da troca; substitui a volta separada de topo/rolos. Modo normal 1,9 s; reduzido 0,9 s. Crédito e impacto continuam no mesmo fluxo.
- Ingressos sequenciais em 620 ms (normal) / 400 ms (reduzido), antes 700/450; mesmas três notas e contato sincronizado, sem sobrepor partidas.
- Conferidos deslocamentos opostos, máquina pronta, impacto e limpeza em navegador normal/reduzido. Build final de produção depois da conferência. Apenas prévia; carteira/regras preservadas.

## Prévia (2026-11-05 · Codex · centro verde e retorno em etapas)
- Ao revelar o multiplicador, centro verde cresce até cobrir o disco em 1,1 s (reduzido: estado final direto), mantendo número legível e leitura de 3,6 s.
- Elefante/nuvem e mostrador voltam primeiro. Disco verde com número permanece no centro e voa/encolhe até o prêmio. Após impacto e contagem, outras peças e cordas descem. Topo não se move de novo.
- Conferidos estados intermediários, origem, impacto antes do retorno dos rolos e limpeza; navegador/produção após a conferência. Nada financeiro alterado; só prévia.

## Prévia (2026-11-05 · Codex · centro da roleta e viagem contínua)
- Roleta 7% maior (374 px no palco nativo). Multiplicador sorteado pulsa três vezes no centro; reduzido conserva destaque sem escala. Leitura mantém 3,6 s.
- O próprio valor é destacado do centro e fica visível enquanto a máquina desce; depois viaja desse ponto ao mostrador do prêmio. Eliminado intervalo em que sumia com a roleta. Reduzido usa viagem reta curta, preservando a explicação visual. Nenhuma mudança financeira. Apenas prévia.

## Prévia (2026-11-05 · Codex · aro no instante de apertar)
- Batida do aro começa no mesmo pointerdown que prepara/pinta a face, sem os 120 ms e sem esperar o disparo posterior. Esse disparo não reinicia a batida manual; auto mantém fallback no pulso elétrico. Cancelamento/saída limpa a associação do toque.
- Teste usa pressão real, exige cor imediata igual à face e ausência de segunda batida. Órbita e mecanismos financeiros preservados. Só prévia.

## Prévia (2026-11-05 · Codex · pulso colorido no aro)
- Mesmo disparo elétrico do spin pinta o aro por um instante na cor preparada para a face. Camada sólida recortada pela máscara v3: 520 ms (320 ms reduzido), pequeno atraso de propagação 120 ms e retorno à iridescência. Nova batida substitui a anterior.
- Órbita cromática continua por baixo sem reiniciar. Nenhuma mudança em clique, som, prêmio ou carteira. Conferência visual/temporal no navegador; build de produção depois. Só prévia.

## Prévia (2026-11-05 · Codex · equilíbrio cromático do aro)
- Paleta circulante agora distribui 12 matizes em intervalos iguais de 30°, com saturação/luminosidade equivalentes. Vermelhos e verdes ganham espaço proporcional aos azuis/violetas/rosas. Mantidos brilho, máscara, clique e volta em 40 s.
- Conferidos quadros da animação e clique no navegador; build final de produção após conferência. Apenas prévia.

## Prévia (2026-11-05 · Codex · cores circulando no aro)
- Luz iridescente percorre o contorno do spin em 40 s por volta, sem girar ou mover a moldura. Camada cônica recortada pelo SVG v3, preservando amarelo/laranja e demais cores; arte original como base. Movimento reduzido mantém o acabamento estático.
- Conferidos movimento, contorno e clique no navegador; build de produção após conferência. Apenas prévia.

## Prévia (2026-11-05 · Codex · aro quente e descida visível)
- Aro iridescente v3 acrescenta amarelo/laranja mantendo recorte e cores restantes.
- Corrigida volta instantânea com movimento reduzido: máquina e cordas agora descem em 1,1 s retos nesse modo, ou 2,4 s no normal. Multiplicador só viaja depois.
- Regressão mede deslocamento vertical real dos itens nos dois modos e verifica cordas visíveis, não só a existência de uma animação. Só prévia; oficial e carteira preservados.

## Prévia (2026-11-05 · Codex · Bonus e aro mais vivo)
- Correção solicitada: título exatamente Bonus, sem acento. Aro iridescente v2 mais brilhante e saturado, com rosa/violeta/ciano e reflexos claros. Recorte e comportamento preservados; v1 guardada.
- Conferidos repouso/clique e título no navegador; build de produção depois da conferência. Só prévia.

## Prévia (2026-11-05 · Codex · aro iridescente e título Bônus)
- Título visível reduzido a Bônus. Novo aro vetorial `spin-rim-iridescent-v1.svg` com acabamento nacarado rosa/violeta/azul; mesmo recorte do dourado, sem alterar a face, a altura ou o clique. Aro anterior preservado.
- Conferência visual em repouso/clique e abertura do bônus; build final de produção depois do navegador. Só prévia.

## Prévia (2026-11-05 · Codex · pulsação contínua e leitura 3,6 s)
- Roletinhas mantêm o mesmo pulso de escala da carga vermelha, repetindo até subir; antes do vermelho não ficam pulsando. Movimento reduzido conserva só a luz. Resultado da roleta agora exposto por 3,6 s, mantendo retorno automático e sem confetes.
- Teste público verifica pulso infinito no vermelho e intervalo de leitura medido no navegador; nenhuma mudança em carteira, prêmios, rolos ou som. Apenas prévia.

## Prévia (2026-11-05 · Codex · chegada das cordas e luz no vermelho)
- Correção do pedido: cordas não aparecem prontas; descem por 2 s e assentam por 0,5 s antes do içamento de 3,6 s. Resultado fica 4,5 s; descida da máquina mantém 2,4 s.
- Roletinhas só prendem a luz ao atingir vermelho/10 cargas, permanecendo acesas até subir. Não ficam permanentemente acesas nos níveis anteriores. Removidos os confetes de barra cheia e resultado, mantendo luzes e o retorno automático.
- Navegador cobre fase das cordas, luz apagável antes do vermelho/contínua no vermelho, ausência de confetes, leitura, giro e retorno nos modos normal/reduzido. Capturas inspecionadas; build de produção após navegador. Apenas prévia.

## Prévia (2026-11-05 · Codex · celebração e leitura da roleta)
- Pedido de mais calma/festa: subida 3,6 s com entrada da roleta ao final; descida 2,4 s; resultado permanece 5,5 s antes do retorno automático. Comemoração da barra cheia em 2,2 s, mais confetes e duas ondas no resultado, com pausa final para leitura.
- Roletinhas das barras ficam iluminadas continuamente após carregar, inclusive entre pulsos e ao retomar; brilho só reinicia com o ciclo vazio. Movimento reduzido preserva leitura sem decoração intensa.
- Navegador verifica luz persistente, gesto/botão, resultado por pelo menos 5,4 s, retomada e retorno sem Aplicar, modos normal/reduzido. Capturas inspecionadas; build de produção após navegador. Apenas prévia; matemática, regras, saldo e sons preservados.

## Prévia (2026-11-05 · Codex · retorno automático da roleta)
- Dono pediu içamento mais lento e remover Aplicar. Subida agora 2,2 s; roleta entra ao final. Multiplicador permanece por 2,2 s, depois as cordas devolvem a máquina em 1,6 s e segue a viagem do multiplicador/prêmio.
- Movimento reduzido mantém o tempo de leitura sem içamento. Fluxo recuperado também fecha sozinho; falha de rede oferece Tentar novamente, com o mesmo fechamento idempotente existente. Nenhuma regra, prêmio ou saldo alterado.
- Tempo de leitura medido no relógio do navegador entre resultado e início do retorno; independente da duração das capturas no CI.
- Conferidos gesto/botão, tempo de leitura, volta automática e controles restaurados em navegador normal/reduzido, com capturas. Build final de produção depois do navegador. Apenas prévia.

## Prévia (2026-11-04 · Codex · roleta como troca de cena)
- Novo pedido: substituir modal por içamento da máquina/barras/controles com cabos. `wheel-transition.js` mantém os elementos reais montados, suspende-os juntos, preserva HUD/cenário e apresenta roleta no palco nativo. Botão e gesto preservados.
- Aplicar devolve o conjunto antes do multiplicador viajar ao prêmio. Saída/erro de animação restaura peças e controles; movimento reduzido troca sem içamento. Sem mudança em pagamentos, carteira, Firestore ou rolos.
- Verificados giro, retorno, retomada após atualizar e ausência de modal; capturas de içamento/roleta/retorno inspecionadas, modos normal/reduzido. Build final de produção após navegador. Somente prévia; oficial permanece em `7efe7b7`.

## Feito (2026-11-04 · Codex · face elevada do spin)
- A faixa traseira anterior parecia fundo porque a face começava abaixo dela. Corrigido o sentido: face sobe 4 px acima do encaixe e sobrepõe o topo do aro; frente mantém 8 px. Ao pressionar desce ao encaixe. Sombra de contato fica atrás da peça, sem faixa escura acima da face.
- Capturas de repouso/clique inspecionadas nos modos normal/reduzido; teste exige elevação traseira negativa em relação ao encaixe, não recesso. Sons, cores, folgas laterais e jogo preservados. Build de produção depois do navegador; só prévia.

## Entrega (2026-11-04 · Codex · publicada em produção)
- Workflow https://github.com/Ric-lab/King-Rico/actions/runs/41934050883 concluído com sucesso: verificações, regras REST e Hosting. Navegador no site oficial confirmou face elevada (-4 px), encaixe, configuração king-rico sem emuladores/carteira de teste, login disponível e rotas/assets respondendo 200; nenhum erro de página ou arquivo ausente. Nenhuma aposta em conta real foi feita.
- Dono aprovou o botão após `8620bb8` e autorizou publicar. Inclui som compartilhado de spin/auto/turbo, três ingressos sequenciais com dó/mi/sol no contato, trincas nas cinco linhas, líquido/roleta e correção da cor residual no spin.
- Validação da entrega: 191 testes de código e suíte completa de regras/transações no Firestore emulado passaram; navegador da prévia aprovado nos modos normal/reduzido. Build final de produção gerado após essas verificações.
- Histórico recente da `main` integrado antes da entrega; nenhum experimento de nove tambores restaurado. Produção usa Auth Google/Firestore reais; carteira fictícia permanece exclusiva de build:preview. Workflow de produção e publicador REST preservados.

## Feito (2026-11-04 · Codex · encaixe lateral do spin)
- Fechadas as folgas laterais: corpo a 8 px do alvo, sob o limite interno do aro; face a 10 px, deixando só 2 px de lateral colorida. Cantos da face ajustados ao contorno da moldura. Profundidades traseira/frontal e clique preservados.
- Capturas em repouso e pressionado inspecionadas; retorno normal/reduzido conferidos. Regressão de navegador verifica folga lateral; build de produção depois da conferência. Apenas prévia.

## Feito (2026-11-04 · Codex · volume contínuo do spin)
- Dono rejeitou o encaixe anterior. Removida a faixa traseira móvel isolada: corpo único contorna a face com 4 px atrás/lados e 8 px na frente. Ao clicar, face ocupa o encaixe do corpo; aro permanece fixo. Cores e sons preservados.
- Capturas de repouso/clique inspecionadas, retorno e proporção conferidos em movimento normal/reduzido. Build de produção após navegador. Apenas prévia; avaliação estética ainda cabe ao dono.

## Feito (2026-11-04 · Codex · cavidade visível atrás do spin)
- O relevo traseiro anterior ficava sob o aro dourado. Face e traseira acomodadas mais abaixo dentro da abertura, mantendo os 4/8 px de profundidade e o formato externo. Vão agora neutro e escuro, com sombra interna contínua até o fundo.
- Conferidos repouso/clique/retorno normal e reduzido, capturas inspecionadas. Teste do workflow passa a exigir traseira fora da área encoberta pelo aro. Som, pulso e carteira preservados. Só prévia.

## Feito (2026-11-04 · Codex · altura proporcional do spin)
- Traseira aumentada de 2 para 4 px, metade dos 8 px da frente. Face acomodada dentro do aro para tornar o relevo traseiro visível; ambos recolhem ao clicar, sem inclinação. Cores, pulso e som preservados.
- Conferidos botão solto/pressionado/retorno e proporção 1:2 em navegador normal e com movimento reduzido; capturas inspecionadas. Build de produção após a conferência. Só prévia.

## Feito (2026-11-04 · Codex · spin sem faixa residual)
- Corrigida a base que permanecia vermelha após aplicar a roleta: o estado ocioso sincroniza a cor confirmada em todas as peças, incluindo o retorno ao roxo inicial. Pulso radial e desligamento preservados.
- Pequena borda traseira colorida (2 px na geometria nativa), recolhida ao pressionar; frente mantém os 8 px e aro fixo. Sem mudanças de som, prêmios ou ingressos.
- Navegador cobre ciclo real de enchimento/roleta/aplicação, retorno ao roxo e geometria solta/pressionada nos modos normal e reduzido. Entrega somente na prévia.

## Feito (2026-11-04 · Codex · um ingresso e uma batida por vez)
- Os ingressos agora viajam sequencialmente, sem cópias futuras visíveis: 700 ms por voo normal ou 450 ms reduzido. O próximo só parte quando o anterior termina de ser absorvido. O contato segue unindo nota, contador e impacto.
- Mantidas dó/mi/sol, uma voz por chegada e caudas de 0,9/1,0/1,15 s. Ataque elevado a 0,48, corpo 0,30 e queda para 0,055 em 240 ms: cada nota tem uma batida presente, enquanto a cauda fica mais baixa para não misturar a próxima.
- Teste de navegador exige exatamente um ingresso visível em cada som, contato alinhado e intervalos de 700/450 ms. Render de áudio verifica ataque destacado da cauda, silêncio, uma voz e ausência de clipping. Nenhuma mudança de regras, prêmios ou demais sons.
- Entrega apenas na prévia; oficial inalterado.

## Feito (2026-11-04 · Codex · contato e ritmo dos ingressos)
- O som era chamado em `animation.finished`, já após o fade. Agora o ingresso chega visível ao contador aos 80% do voo: uma marca no relógio da animação dispara incremento, nota e impacto; somente depois ele é absorvido. Fim da animação continua como fallback, sem disparo duplicado.
- Chegadas espaçadas por 220 ms (160 ms reduzido), voo normal 900 ms/reduzido 600 ms. Áudio preparado antes de sair e ataque de 6 ms; mantidas as notas dó/mi/sol e suas caudas. Segurança de contagem independe de animação/áudio.
- Teste de navegador verifica no instante de cada som: ingresso ainda visível, centro a menos de 3 px do contador, incremento correspondente e espaçamento das três chegadas. Passou nos modos normal/reduzido, incluindo diagonais, líquido e roleta. Build de produção após o navegador.
- Só prévia; nenhuma alteração na matemática, regras ou projeto oficial.

## Feito (2026-11-04 · Codex · acorde dos três ingressos)
- `sfxTicket` agora cria uma única voz por ingresso: dó/mi/sol, timbre triangular filtrado, ganho 0,24 e caudas de 0,9/1,0/1,15 s. A última sustenta mais; as três notas formam um acorde ao se sobrepor. Removida a dupla camada curta anterior.
- Mantida a sincronização da chamada na chegada/contagem, assim como silêncio, volume, diagonais e demais sons. Nenhuma mudança de matemática ou regras.
- Verificação focada no navegador inclui render de áudio das três notas: uma voz por chamada, frequências complementares, cauda audível após 500 ms, silêncio e ausência de clipping. Fluxo real de três chegadas/sons e diagonais nos modos normal/reduzido. Build de produção após o navegador.
- Entrega apenas na prévia; oficial inalterado.

## Feito (2026-11-04 · Codex · toque próprio e diagonais dos ingressos)
- `sfxTicket` usa um toque próprio mais encorpado: três notas ascendentes em registro mais baixo, ganho principal 0,24/300 ms e camada aguda 0,07/140 ms. Acionado uma vez por chegada; sem alterar moedas ou outros efeitos.
- Trincas sorteadas entre as cinco linhas de `engine.LINES`: três horizontais e duas diagonais. Grade, prêmio e destaques coerentes; regras aceitam exatamente essas cinco posições, preservando resultados antigos.
- Conferido: unitários das cinco linhas; cinco testes do parque no Firestore emulado (incluindo reenvio sem crédito duplicado); navegador com ambas as diagonais e seus três sons, movimentos normal/reduzido, roleta e líquido. Capturas inspecionadas. Render de áudio verificou RMS maior que o dobro do toque anterior, sem clipping e com silêncio respeitado.
- Build de produção conferido após navegador. Apenas prévia publicada; nenhuma regra nem Hosting do projeto oficial alterados.

## Feito (2026-11-04 · Codex · volume e linha dos ingressos)
- Toque dos ingressos mais audível: ganho de 0,035 para 0,085 e duração de 120 para 180 ms. Moedas e demais efeitos não alterados; mantém volume/silêncio do menu.
- A posição era fixada nas casas 0/1/2. Agora `cloud/park.cjs` escolhe uma das três linhas horizontais; o modelo fictício usa o mesmo helper. Prêmio e casas destacadas recalculados pela grade exibida; chance de concessão e quantidade de ingressos preservadas.
- Fontes das regras Firestore aceitam exatamente uma trinca horizontal em qualquer linha, incluindo a primeira de resultados antigos. Unitários verificam as três posições e pagamentos. Cinco testes do parque no emulador passaram, incluindo reenvio sem crédito duplicado e uso de ingresso.
- Teste do navegador cobre trinca inferior/central e três sons na chegada, nos modos normal/reduzido. Capturas e resultado no workflow da prévia.
- Regras e core preparados na branch, mas nenhuma regra nem alteração foi publicada no projeto oficial. A prévia usa apenas carteira fictícia.

## Feito (2026-11-04 · Codex · animações da prévia e som do spin)
- Corrigido `build:preview`: a interface já embutida no cliente de teste era carregada novamente por `ui/park/client.js`. Removido somente esse script duplicado das páginas geradas; produção preservada.
- Movimento reduzido agora mantém o feedback essencial simplificado: líquido sem oscilar, ingresso em linha reta e giro curto da roleta; efeitos decorativos continuam suprimidos. Som da chegada também existe no encerramento sem voo.
- Spin usa o mesmo `click(down)` de auto/turbo para pressão e soltura.
- Conferido: teste de grafo de áudio e adaptadores/park; `tests/preview_motion_browser.py` com giros reais da carteira fictícia, nos modos normal/reduzido. Um enchimento por giro, três ingressos/três sons, roleta visivelmente girando, zero erros de página/assets. Capturas locais inspecionadas. Build de produção após navegador.
- Workflow agora confere esse fluxo de 3 fitas na URL publicada e guarda capturas; não usa o teste antigo de 9 tambores. Entrega na prévia; não publicar `main` sem aprovação do dono.

## Feito (2026-11-04 · Codex · som dos ingressos)
- `ui/park/motion.js`: cada chegada de ingresso toca `bell`, com os mesmos parâmetros usados pela moeda ao chegar ao saldo, sincronizado ao incremento do contador. Nenhum som durante o voo.
- Conferido no navegador local com carteira fictícia: três chegadas/três toques, silêncio respeitado e contagem completa mesmo com erro de áudio; sem erros de página. Build de produção conferido depois do navegador.
- Entrega somente na branch de prévia; `main` e site oficial sem mudança.

## Feito (2026-11-04 · Codex)
- Removidas do workflow da prévia a preparação do navegador e a execução de `tests/circus_depth_browser.py`, incompatíveis com as 3 fitas atuais. Build e deploy preservados.
- Conferida a `main`: não contém `.github/workflows/preview-channel.yml`; somente este registro foi atualizado lá, sem disparar publicação oficial.

## Próximo passo
- Aguardar feedback do dono sobre a versão publicada. Clown permanece guardado; Basquete/Bubble Plinko/Race Horse são apenas cards Em breve. Não implementar os três jogos sem novo pedido. Preservar Bounce, Pênalti, Flying e carteira compartilhada.

## Referência do botão Coin Master —20/11/2026, Codex

Vídeo do upload `38a9f0b` movido intacto de assets/ para
`guidelines/references/coin-master/spin-button.mp4` (6,83 s). Análise quadro a
quadro e folha do primeiro clique no README da mesma pasta. Referência de estudo,
fora do runtime; nenhuma interface ou economia alterada. Commit de fontes apenas.
Próximo passo: usar a referência ao receber o pedido de ajustar o clique;
preservar a geometria atual até essa iteração, sem copiar a arte comercial.

## Circus • mixagem

Marimba uma oitava abaixo, trilha reduzida durante o giro e ruído contínuo dos rolos reforçado. Web Audio conferido em Chromium.

## Circus • enquadramento e nitidez
Um prêmio e um vilão em destaque por giro. Nove duplas na camada de detalhe. Câmera sorteada antes do resultado, com zoom máximo reservado para a comemoração de 20× ou mais. Testes locais de fitas, adaptadores e navegador. Somente prévia.
