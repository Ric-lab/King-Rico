# King Rico — Design System

Guia do produto atual, revisado em **01/11/2026** após a publicação do Circus
aprovado. Prefira o comportamento implementado e testado a uma descrição antiga.
Referências do editor em `components/`, `tokens/`, `ui_kits/` e
`guidelines/*.card.html` não substituem os componentes de execução em `ui/`.

## Produto e público

Jogos casuais de moedas virtuais em português, com identidade de circo e King
Rico, o elefante violeta coroado. Público piloto: terceira idade. Priorize números
legíveis, alvos fáceis de tocar, poucas decisões por tela e resposta imediata.
Não há dinheiro real. Não prometer vitória ou retorno garantido.

A Home é o Circus; o parque reúne Pênalti, Flying Clown e Bounce.
Basquete, Bubble Plinko e Race Horse aparecem como cards Em breve, sem ação.
Clown foi guardado; Fingo conserva apenas rota direta. Os demais jogos mantêm suas rotas; protótipos
preservados fora da Home não são novas atrações oficiais. Catálogo e fontes no
[README](README.md); ingressos e pagamentos em [Parque](docs/PARQUE.md).

## Direção visual atual

Home e Circus usam o parque diurno `assets/scenes/circus-daylight-v1.webp`:
céu azul, gramado aberto verde, vegetação lateral e espaço para respirar. O cenário normal não
recebe escurecimento ou desfoque global. Os outros jogos conservam seus cenários;
não trocar todos os fundos como consequência de uma revisão do Circus.

Creme e dourado sustentam números, molduras e superfícies dos rolos.
Na revisão de 09/11/2026, o spin usa o mesmo vinho da barra de aposta:
`#80142b` → `#640c24` → `#3f091c`. Aro dourado com o asset
`spin-rim-gold-contour-v1.svg`, texto dourado `#f4c951` e destaque quente `#ffe29b`
ao apertar. Auto/turbo conservam seu azul-turquesa.

O botão mantém face rígida, relevo, som, háptico e pulso radial, mas permanece
vinho ao longo da carga e depois da roleta. O aro não é mais iridescente nem
recebe a cor das barras: seu pulso é dourado. O líquido e as mini-roletas
continuam com a paleta arco-íris; amarelo da carga `#ffda24`.
Esta escolha substitui a paleta roxa/branca/colorida da prévia v54.

Roxo continua na marca, nos personagens e em telas que ainda o usam; não é uma
regra para escurecer os novos fundos. Os tokens antigos são referências, não uma
ordem para restaurar a paleta anterior.

Use os personagens e símbolos existentes, mantendo suas proporções e recortes.
A nuvem do King Rico continua em 2D. Não substituir arte de marca por emoji ou
ícones genéricos. Efeitos devem responder a uma ação ou estado, sem disputar
atenção com aposta, prêmio e ação principal.

## Texto e números

- pt-BR; nomes de marca preservados. Frases curtas, concretas, dirigidas a você.
- Botões com ação clara e poucas palavras. Caixa alta nos controles do jogo;
  títulos e explicações seguem a interface existente.
- Valores em formato brasileiro, sem abreviações: `1.000`, `100.000.000,65`.
  Preservar centavos reais e o formatador compartilhado; não inventar precisão
  em um jogo nem arredondar valores confirmados em outro.
- O saldo comporta até `100.000.000,65` sem reduzir a fonte por quantidade de
  dígitos. Use números tabulares e os componentes compartilhados.
- Multiplicadores devem coincidir com as regras do jogo e com o valor pago.
  Não copiar uma tabela de matemática para o design system.

Baloo 2 é a fonte principal de números e controles. Rammetto One e Luckiest Guy
servem aos letreiros existentes. Preserve as fontes locais e o contraste; não
importar uma nova família para cada tela. A escala da cena ajusta a apresentação
ao aparelho, sem deformar imagens ou diminuir números longos isoladamente.

## Cabeçalho, saldo e controles comuns

Publicado em 05/11: o HUD passa a Home, Parque e configurações; nas atrações,
ingressos aparecem abaixo das moedas. Saldo longo conserva a fonte e desloca
os três botões para a segunda linha apenas quando necessário. Ver
[controles](ui/CONTROLS.md) e [parque](docs/PARQUE.md). HUD e catálogo publicados após autorização do dono.

[ui/CONTROLS.md](ui/CONTROLS.md) define os componentes de execução:

- `ui/header.css` e `ui/interface.js`: saldo, Home e menu com o mesmo alinhamento,
  proporções e referência de escala. Alvos de toque de pelo menos 44 px.
- `ui/banner.js` e `ui/banner.css`: faixa de teste fixa de 60 px e separador;
  a Home rola normalmente, incluindo seu cabeçalho. Não há SDK de anúncios ativo.
- `ui/controls.css`: botões e steppers compartilhados; estados normal, ativo,
  desabilitado e foco. Wheel continua sendo referência para esses controles.
- `ui/round-controls.js`: aposta antes da partida e PEGAR/SUBIR durante a rodada,
  compartilhados por Neck e Flying Clown.
- `ui/wallet.js` e `ui/wallet-value.js`: contagem e voo das moedas. Ganhos começam
  a contar quando a primeira moeda chega; descontos contam para baixo sem voo.

O saldo confirmado no Firestore é independente da apresentação. Falha de animação
não pode perder ou duplicar crédito. Ao retomar, mostrar o valor salvo. O presente
é diário; a recarga atual simula 30 segundos, sem anúncio comercial real.
Na prévia de 07/11, `ui/park/daily-reward.js` apresenta esse presente como
raspadinha compartilhada, com King Rico/moeda existentes, cartão creme/dourado
e botão azul. Grade 3×3: seis X vermelhos e três valores iguais, com destaque
verde nas casas premiadas reveladas. Desde a decisão de 15/11/2026, as casas
começam sob véu esbranquiçado com botão azul **TOQUE PARA RASPAR**: um toque
real libera áudio/vibração e retira a camada antes da primeira raspagem.
O toque de abertura não raspa casas. REVELAR permite jogar sem gesto;
PEGAR MOEDAS confirma um único crédito diário.
Depois dos três acertos, recolher a grade ao centro e apresentar apenas moeda,
valor grande e ação de receber, com tempo para reconhecer a combinação antes.
Não adicionar um segundo modal diário próprio a cada página.

Big win do Circus na prévia: `ui/park/bigwin-flight.js/css`, avião azul/dourado
em `assets/circus/bonus-plane.webp` e King Rico oficial em camadas. A cabine
oculta a parte inferior do piloto; salto parte da coordenada real do personagem.
Multiplicador/prêmio acompanham a mesma linha de tempo de subida; não são outra
transação. O modal monetário antigo fica oculto somente durante o voo.
No embarque, usar as poses desenhadas fw6 e o método de dissolução opaca de
110 ms do King Rico original, com pivô nos pés e suavização exponencial (22/s).
Evitar representar o salto apenas movendo/encolhendo o desenho neutro.
Na chegada à cabine, usar `assets/circus/king-pilot-side.webp`, olhando para o
nariz do avião (direita), com mãos à frente e corpo sentado. A transição para
esse perfil acontece ainda na queda, não somente após desaparecer na cabine.
Proporção atual do piloto: 43% do avião, com cabine cobrindo as pernas. Manter
o ciclo de comemoração ativo durante a aproximação; a pose de partida do salto
deve ser a última posição animada, sem congelar esperando a aeronave. Subida usa
camadas de nuvens/estratosfera/espaço com paralaxe; altura ligada ao multiplicador
confirmado. Na prévia, prêmio em moedas é o maior número no centro inferior; multiplicador
separado foi removido. Avião segue curva ascendente e reduz progressivamente
para parecer mais distante; rastro discreto reforça a trajetória. Número dourado
é o foco, com círculo luminoso pulsante e sem outro contador concorrente.
Nariz acompanha a tangente da curva de subida; rastro encontra o centro
do avião. Em movimento reduzido, círculo fica estático. A nuvem colorida
da origem não deve continuar visível após embarcar.

Reutilizar os componentes comuns antes de criar outro botão ou cabeçalho. A arte
integrada do Circus tem montagem própria; não aplicar seu relevo a todos os jogos
nem usar essa exceção para duplicar carteira, login ou menu.

## Máquina Circus aprovada

A cena de referência mede 453 × 802. A máquina atual é montada em peças separadas,
com geometria em `ui/park/cabinet.css`; não é uma placa única de fundo. Artes do
palco antigo ainda têm consumidores e não devem ser apagadas por esse motivo.

- Três rolos contínuos, com as nove posições visíveis; janela de altura
  intermediária de 320 unidades e curva suave nas linhas externas.
- Uma fita e uma parada por coluna, da esquerda para a direita. Um símbolo não
  pode mudar de identidade ao atravessar a separação entre linhas. A matemática
  continua 3 × 3; janelas travadas do bônus preservam suas posições.
- Visor alto, creme com contorno dourado, alinhado ao umbigo do King Rico.
  Ingresso e cesta Happeach menores, com bases alinhadas ao visor e sem ocupar
  a área do personagem. O contador de ingressos mostra apenas o número.
- Barras laterais com interior branco, terminais discretos e base encostando na
  área de controles. O líquido sobe em novas cores com o pulso de energia;
  máscaras de luz e sombra seguem o alpha da peça, inclusive a barra inteira,
  sem retângulos escurecendo o cenário.
- Spin de 373 × 88 unidades: x = 40, topo efetivo = 667, base = 755 na cena
  de referência. Auto e turbo ficam encaixados na barra da aposta.

O clique é rígido: face, lateral, sombra e aro separados. O aro e o alvo ficam
fixos. O spin percorre 8 unidades por translação, pressiona em 55 ms e retorna
em 180 ms, sem escala, deformação ou inclinação. Auto/turbo também deslocam a
face e distinguem ligado/desligado. Não restaurar os cursos de 10/14/18 px das
tentativas anteriores, o verde antigo ou a deformação de silicone.

Som de pressionar/soltar e vibração respeitam preferências. Segurar ou cancelar
não aposta; um toque completo gera uma única operação. Respeitar movimento
reduzido. O pulso da máquina permanece.

Na revisão aprovada v54, a próxima cor avança
em 420 ms com máscara circular, incluindo a lateral do relevo. A cor atual
permanece de base e a próxima é preparada numa camada separada. Cancelar
restaura a cor anterior; concluir a carga confirma a nova base antes de retirar
a cobertura circular, evitando flashes. Retomar a página deriva a cor do nível
salvo, sem criar dados de carteira. Aro, alvo e auto/turbo não mudam. Movimento
reduzido faz a troca instantaneamente. O curso anterior de 3 unidades foi
substituído por esta revisão.

A roleta bônus pequena e grande compartilham as cores de
`ui/park/wheel-palette.js`. Números claros, centro sem “MULTIPLIQUE”, giro por
botão ou gesto. O centro se preenche com a cor da casa sorteada, e o disco do multiplicador
conserva essa cor durante o voo até o prêmio; depois, as moedas
viajam ao saldo. Retomar conserva o sorteio e o crédito confirmado.

Assets ativos, exportadores e histórico das tentativas estão em
[assets/machine/README.md](assets/machine/README.md). Histórico não é especificação
ativa. O build/preload usa `ui/art-manifest.json`.

## Fontes e manutenção

| Assunto | Fonte de execução / guia |
|---|---|
| Telas, rotas e catálogo | `.dc.html`, `site/routes.json`, [README](README.md) |
| Máquina e interação Circus | `ui/park/`, `Fortune Circus.dc.html`, [Parque](docs/PARQUE.md) |
| Controles, saldo e menu | `ui/`, [Controles](ui/CONTROLS.md) |
| Matemática e persistência | `cloud/`, `firestore.rules`, [Economia](docs/ECONOMIA.md) |
| Arte e proveniência | `assets/`, [Pipeline](guidelines/asset-pipeline.md) |
| Testes e publicação | [Desenvolvimento](docs/DESENVOLVIMENTO.md), [Publicação](docs/PUBLICACAO.md) |

Uma mudança aprovada deve atualizar o guia do assunto e, quando mudar um padrão,
este documento ou o guia compartilhado. Identificar propostas, protótipos e
revisões rejeitadas; não promovê-los a regras atuais. Registrar evidências e
limites reais. Documento sozinho não garante padronização: reaproveitamento de
código e verificação no navegador continuam necessários.


## Navegação e desligamento — revisão v54

Abrir o jogo vai direto ao Circus; o parque é uma tela separada, acessível pelo
contador de ingressos ou swipe vertical para baixo no cenário. Não reconhecer
gestos iniciados em botões, menu ou roleta, nem abandonar uma rodada ativa.
O parque oferece volta clara ao Circus. As quatro atrações, a sessão e a
carteira compartilhada continuam iguais. A tela do parque não repete a capa
de entrada da máquina. A pintura do botão apaga instantaneamente; o LED leva 40 ms. Acender permanece
circular em 420 ms. Não acelerar o movimento rígido de retorno do botão por
confusão com o desligamento da luz.


## Refinamento do parque e da luz — revisão v54

O parque usa superfícies claras e tranquilas, sem o cenário detalhado atrás dos
textos nem repetido dentro dos cards. Quatro escolhas com personagem, nome e
JOGAR/CONTINUAR. O preço aparece uma vez; o contador é identificado como
INGRESSOS e a recarga fica em área secundária. As imagens são assets dos jogos;
o ícone do Fingo usa os pegs do mesmo layout de execução.

O LED aceso tem núcleo branco e halo frio curto, com contorno escuro preservado
no verde e amarelo. Só a pintura da face e lateral apaga instantaneamente:
transição de saída zero. O LED mantém 40 ms para apagar e o pulso acende em
420 ms; o retorno mecânico mantém 180 ms. As versões anteriores são histórico.

### Prévia · cenário do grande prêmio (08/11/2026)
Céu/estratosfera/espaço usam atlas ilustrado com centro livre para números;
nuvens orgânicas em duas profundidades e estrelas irregulares substituem
elipses e padrões repetidos. Terra e lua pertencem à pintura do espaço.
Subida indicada pela paralaxe descendente; preservar contraste do multiplicador.
Revisão incluída na entrega visual/financeira autorizada em 08/11/2026.

Hélice do voo (prévia): reutilizar as próprias pás da ilustração, separadas
por máscaras SVG em tempo de renderização. Corpo/cubo fixos, pás em giro de
110 ms com fantasma leve e disco de ar; evitar rodar o nariz ou duplicar pás
paradas. Em movimento reduzido, efeito difuso estático.

Prévia v3 (08/11/2026): celebração do voo usa prêmio/aposta confirmada, nunca
valor absoluto: Grande ≥20×, Mega ≥35×, Super ≥50×. Especial usa a aposta média
salva. Retornos comuns ficam no mostrador da máquina. Tabela visual e valores
das linhas usam o perfil salvo no recibo; novas prévias usam slotVersion 3.

Voo espacial: evitar máscara/filtros animados de tela inteira e rotação 3D de
sprites recortados. Céu/espaço em camadas próprias, fundo opaco após entrada;
rotação da hélice em 2D e brilho do círculo com variação suave. Não alterar a
iluminação da tela inteira para destacar o prêmio.

### Tony — evento de perda (prévia v4, 09/11/2026)
Três rostos aprovados v4 usam círculos/linha vermelhos, sem dourado de vitória.
Três contatos separados por 1,55 s: cortes pretos largos sobre os rolos brevemente desfocados,
balanço curto (omitido com movimento reduzido), saldo vermelho e números
caindo. Saldo e mostrador do prêmio permanecem nítidos; o mostrador original
exibe em vermelho o desconto de cada patada, sem cartão flutuante no King. Modal claro com total vermelho e Continuar azul. Sem prêmio paralelo.
Reutilizar sons/hápticos e contador compartilhados; não debitar pela animação.

### Tucker — prévia de animação, arte provisória (09/11/2026)
Trinca com círculos/linha vermelhos como Tony. Usar a cesta real como referência
de posição/tamanho; durante o voo uma cópia visual leva frutos e contador,
escondendo a original. Asas animadas separadamente por máscaras do asset,
sem movimento repetitivo em modo reduzido. Mostrar espaço vazio antes do aviso.
Cesta retorna somente após Continuar, com contagem confirmada. Arte v1 ainda
não aprovada: não tratar o tucano atual como personagem finalizado.

Tucker, ajuste de preensão: usar body-grip-v2.webp, com pés juntos/curvados.
Ancorar o ponto médio das duas garras (49% X, 94,5% Y do quadro da ave) no topo
da alça (50% X, 12% Y da cesta); manter esse vínculo durante o voo. A cesta
vazia participa da mesma cena, com aviso de perda zero.

### Ray — apresentação de roubo de ingresso, prévia v1 (09/11/2026)
Máscara preta tipo dominó, guaxinim cinza/creme e saco de estopa. Cabeça para
trinca; corpo para cena. Reutilizar vermelho dos outros vilões e modal claro
aprovado. Surgimento direto atrás da placa de ingressos, com recorte. Ray e uma cópia
visual do contador inteiro saem juntos à esquerda, sem movimento de passos.
Original escondido, espaço vazio, modal e retorno da placa com nova contagem.
Preservar escala e posição do contador real; manter rosto dentro da tela.

### Fundo do Circus — imagem 151169 confirmada (09/11/2026)
Usar assets/scenes/circus-garden-lawn-v1.webp: mesma arte de
concepts/circus-background-options/01-jardim.webp, aprovada pelo dono.
Gramado sem caminhos, tendas laterais, vegetação e céu azul, acabamento
ilustrado com profundidade. A tentativa de gramado chapado foi rejeitada.
Aplicado só ao cenário normal do Circus; componentes/posição da máquina,
roleta e cenário do parque não mudam nesta revisão.

## Especiais do Circus — prévia 15/11/2026

Trevo premiado usa o dourado nativo da linha mais halo e pulso próprios. Serializar
áudio: roletas (duas voltas/2,3s, chegada em2,77s, intervalo3,3s), festa do trevo e
contagem. Não sobrepor jingle de linha às roletas. Defesa deve atingir a cabeça
central real, revelar a grade final e manter um único débito. Good Luck entra antes
do giro base visual e gasta cinco cargas com clique do botão, sem raios. Contadores verticais:
ícone30×30 acima e número18px abaixo em68×64; mesma base do prêmio e arranjo nos
clones carregados.

### Ajustes aprovados em 16/11/2026

Power-ups menores (68×64) aproximam-se do painel de prêmio; mantêm o arranjo
vertical e a mesma base, tom marfim e contorno dourado. A defesa não gira como
um adesivo: segue arco contínuo com rotação leve, contato dourado e pulso da
troca. Good Luck usa clique mecânico e consumo de líquido, sem raios.

### Trevo aciona o spin — 16/11/2026

Giro grátis: o próprio trevo viaja ao botão; no impacto, usa o clique nativo do
spin, sem balão +1. Defesa sem legenda flutuante. Efeitos de prêmio precisam
conferir com a grade atual; limpar na fila/confirmação do próximo giro e não
reaproveitar halo/linha de um resultado anterior sobre símbolos diferentes.

### Good Luck — revisão de16/11/2026

O resultado pode ser pequeno: contagem normal no mostrador abaixo20×, sem
encenação de grande vitória garantida. Não aumentar o prêmio visualmente.
A energia é o asset `goodluck-bolt-v1.svg`, com queda vertical e contato no
spin; preservar a drenagem, sem feixes saindo dos tubos ou flash de viewport.
Depois de gastar, os tubos ficam vazios até o próximo giro confirmado.

### Arte aprovada — 17/11/2026
Trevo: `assets/symbols/clover-rainbow-gold-v1.webp`, gradiente contínuo
arco-íris com contornos e caule dourados. Raio do topo dos dois tubos:
`assets/machine/meter-bolt-rainbow-v1.webp`, silhueta larga aprovada,
mesmo material. Não confundir com os sprites animados do raio Good Luck,
que permanecem intactos. A aplicação nos rolos usa sprite separado sobre
a célula5, tanto na fita móvel como nas casas fixas; atlas antigo preservado.

### Prévia v7 — escudos nos rolos e voos aos contadores ovais (21/11/2026)
A célula5 da slot machine (fitas giratórias, casas fixas e tabela POWER-UPS) e
a defesa usam `assets/symbols/shield-defense-blue-cross-v1.webp` (desde 22/12/2026):
borda dourada grossa com rebites, quatro campos em dois azuis, cruz dourada e medalhão
central com coroa. O escudo arco-íris anterior ficou só como arquivo. Estoque até5
aparece no contador oval sob a tecla `−` (`.park-key-count-shield`, que abre o
modal dos escudos). Os voos de coleta/defesa/giro grátis do escudo partem e
pousam diretamente no contador oval sob `−`, e o voo da roleta (`dance`) pousa
no contador oval sob `+` (`.park-key-count-wheel`), com pulso na chegada.
Em 23/11/2026: o botão circular verde `+` (`.kr-hud-ad`, anúncio/recarga) voltou
centralizado logo abaixo da engrenagem de configurações (`.kr-menu-button`), as
apostas permitem `2.500`, `5.000` e `10.000` (ajuste para `38px` quando a aposta
tem 6+ caracteres no botão de giro) e a roleta v6 usa `×2, ×4, ×6, ×8, ×10`
com cores por valor em `ui/park/wheel-palette.js` (preservando roletas v1–v5).

### Composição Circus v7 — wireframe do dono,20/11/2026 (prévia)
Máquina e spin em sequência central, com respiro antes do banner. Spin começa
em601,5px no palco453×802, com −/+ centralizados nas laterais. Prêmio é um bloco
único220×56 em117.833/158px: placa e valor compartilham os limites. Não aplicar
posição ou escala separada ao número. Máquina usa um grupo `.park-cabinet-body`
com escala1.08 e deslocamento−41,75px; a origem interna dos rolos permanece nativa.
Contador de roleta não aparece nessa composição. Escudos seguem junto ao saldo.

Refinamento20/11: gap do prêmio à máquina11,75 unidades; da máquina ao spin15,62.
As camadas `.park-reel-effects` de dourado/apagado pertencem ao mesmo grupo
do gabinete e mantêm a transformação interna dos rolos, sem escala independente.

### Spin King Rico — forma aprovada, identidade20/11/2026 (prévia)
O dono aprovou a forma/clique de2eaead6 e pediu a própria identidade: base dourada,
tampa roxa e Baloo 2 em pé, peso800. Só valor da aposta; sem GIRAR/moeda/dica.
Os paths principais permanecem idênticos à forma da gravação, inclusive contorno
luminoso e curso27px. Fontes SVG atuais: spin-king-base-gold-v1,
spin-king-cap-purple-v1 e spin-king-side-purple-v1. Originais CM preservados.
Os +/− seguem o material: base dourada fixa, tampa azul-clara e lateral azul,
com símbolos azul-escuros legíveis. Alvos61×100 e posições mantidos; tampa afunda
12px sem transladar a base. Luz650ms, automático, sons e escudos continuam iguais.

### Inventário de defesa — cinco posições verticais,20/11/2026
Cinco escudos abaixo do saldo, de cima para baixo; cheios verdes e vazios
apagados. Sem ícone único+fração numérica, sem nova carteira. Coluna com alvo
mínimo44px de largura, na linha do saldo. Coleta chega ao próximo slot; consumo
parte do último preenchido. Texto de estoque continua disponível no rótulo acessível.

Refinamento das teclas: desenhar contornos internos acompanhando o perfil do
spin, com bases niveladas e símbolos retos. Usar os SVGs v2 esquerdo/direito;
girar o conjunto não resolve o encaixe pedido pelo dono.

### Dado integrado aos vilões — direção atual23/11

Seguir a coreografia do dono: o rosto do vilão central cresce além da tela e
revela feltro laranja/Tony, verde/Ray ou azul/Tucker, com o rosto no centro.
Dado Three.js sempre vermelho, pontos claros, lançado pelo swipe. Valor grande
cresce até ocupar a tela, fazendo a transição de volta ao Circus. Tony mantém
as três patadas; os outros vão ao modal da perda. Não usar painel creme,
cabeçalho, demonstração separada ou adicionar transferências extras de itens.

Refinamento do dado23/11: corpo2,4unidades (antes2,05), mais baixo na mesa.
Feltro com fibras tileáveis em mapa/relevo; cores e rosto central preservados.
A face nunca deve trocar depois de o dado já ter parado.

## Novo modelo do King Rico — especificação, 28/11/2026
A [ficha mestre](docs/personagens/king-rico/README.md) registra a nova arte aprovada
no chat e a produção futura por um único modelo/rig. Ainda não aplicada ao jogo.
PNG mestre aprovado v2 em `art-source/king-rico/rig2d/approved-master-v2.png`, com hash e paleta na ficha. Editor frontal por malha fixa; biblioteca de 24 poses desenhadas + piloto derivada para avaliação na prévia. O jogo conserva player pose-to-pose, dissolução opaca e movimento global. Ver `art-source/king-rico/poses-v2/README.md`; oficial só muda após promoção autorizada.
Não gerar cada pose independentemente nem ampliar cabeça/orelhas/coroa novamente.

### Saldo do Circus com mascote ampliado — prévia, 29/11/2026
Balão em altura intermediária (32,5px nativos), a 8px da esquerda; moeda de 28,5px. Valor completo
e tamanho dos dígitos mantidos. Não deslocar o mascote conforme o saldo cresce.
Override do Circus em spin-v7.css, sem alterar o cabeçalho das outras telas.

### King Rico violeta v3 — prévia, 29/11/2026

Referência atual e movimentos documentados em `docs/personagens/king-rico/README.md`.
Herói neutro, simpático, sem sorriso de prêmio no repouso; poses desenhadas em
`assets/king-rico/violet-v3/`. Reações seguem revelação real do resultado, sem
antecipar vilões. Registro externo mantém escala 1,50; camada interna anima sem
sobrescrever a composição. Main não alterada por esta integração.

### Circus Web com cascatas · prévia
O símbolo de munição é uma bola de circo com coroa marfim no botão azul, corpo vermelho e borda amarela em zigue-zague. A arte original foi gerada com referência do dono e exportada a 320 px em WebP. O visor violeta e dourado separa etapa, fator e valor. A chave marfim de giro garantido mostra o preço completo e indica ativação em verde com marca de seleção.
