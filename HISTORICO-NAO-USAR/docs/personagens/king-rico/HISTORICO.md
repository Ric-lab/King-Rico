# Histórico de iteração — NÃO é especificação atual

A fonte atual é README.md + manifest.json. Aprovações/ausências abaixo são históricas.

# King Rico — ficha mestre e produção de animação

## Referência atual v5 — cetro com nove verdes

![Cetro com nove pedrinhas verdes](../../../assets/king-rico/model-sheet/master-scepter-nine-v5.png)

Nova imagem em avaliação; PNG exato e hash no manifesto. As seções seguintes são
histórico e não substituem a regra atual: grandes roxas à esquerda, verdes central
e inferior central, rosas à direita. EXATAMENTE nove pequenas verdes ao redor da
central. As três pequenas roxas da extrema esquerda foram removidas; a pequena
roxa inferior junto ao colar dourado permanece. Não restaurar a pedra azul do cetro.
Olhos/coroa/broche continuam azuis; broche com corte definido. Marca da barriga:
quatro folhas discretas sem caule, centralizadas na barriga. Cores e proporções
desta geração ainda dependem de avaliação; sem rig/modelo 3D novo ou aplicação.


## Referência mais recente: quatro folhas v4

![Quatro folhas suaves sem caule](../../../assets/king-rico/model-sheet/master-four-leaves-v4.png)

Pedido do dono: retirar o caule e manter somente quatro folhas claras/discretas
na barriga. PNG exato preservado; hash e dimensões no manifesto. A imagem nova
ainda aguarda avaliação. Não usar marca escura nem voltar ao caule em outras poses.
Reutilizar este arquivo preserva exatamente seus pixels; recriar por prompt não.
Consistência de novas poses exige o mesmo modelo/rig/material/render, ainda a produzir.

As seções abaixo são histórico. A paleta amostrada antiga é da v2; medir novamente
a fonte congelada antes de fixar os materiais do modelo.


## Orelha v3 — ajuste solicitado, aguardando avaliação

![Orelha com borda mais fina](../../../assets/king-rico/model-sheet/master-ear-v3.png)

Pedido: afinar a dobra superior perto da coroa; ela estava grossa, parecendo
um chifre/gárgula. Preservar tamanho geral da orelha. PNG exato e hash no
manifesto. Nova geração mostrada no chat; ainda sem aceite. Paleta amostrada
anterior é da v2, não uma medição desta v3. Não iniciar rig antes de fixar a arte.


28/11/2026 · Codex · especificação de produção, sem alteração do jogo.

## Correção de cor v2 — em avaliação

![Referência atual](../../../assets/king-rico/model-sheet/master-color-v2.png)

A geração magenta v1 foi REJEITADA pelo dono. O alvo inventado #8846C4 e a amostra
#8E3FBD dessa tentativa não representam a cor aprovada. Preservada como histórico
em `assets/king-rico/model-sheet/rejected-magenta-v1.png`, não usar no rig.

A v2 usa a [comparação original](../../../assets/king-rico/model-sheet/approved-color-comparison.png),
**personagem da DIREITA, “TOQUE MAIS QUENTE”**, como referência visual de cor.
Esta nova aplicação ainda aguarda avaliação; não é aprovação automática do modelo.
A comparação define cor, não autoriza copiar suas proporções/rosto antigos.

PNG exato/hash no manifesto; [paleta medida](palette.json). Reproduzir a medição:
`python docs/personagens/king-rico/sample-palette.py` (Pillow). Mede mediana sRGB
em áreas 11×11 registradas; não edita pixels. Cores medidas incluem luz e não são
albedo recuperado. Para novas poses, usar mesmo futuro modelo, materiais e render;
cor em prompt não garante reprodução. O PNG tem conteúdo no limite vertical:
futuros renders precisam de margem real de câmera.

## Estado da referência anterior

O dono aprovou no chat a versão retomada pelo print do celular, com **somente a
borda da abertura da tromba mais grossa, como uma rosquinha**. Essa é a direção
atual. Aumentos posteriores de cabeça, orelhas e coroa foram descartados.
Existe uma arte aprovada; ainda NÃO existe um novo modelo 3D aprovado dessa arte.
Este documento estabelece identidade, contrato de arquivos e critérios de trabalho.
Não promete reprodução perfeita por prompt nem chama um GLB antigo de modelo novo.

**Pendência de fonte:** o PNG exato da última geração não sobreviveu à troca do
ambiente da ferramenta. Não foi possível recuperá-lo nesta sessão. Antes de
modelar, exportar o original da imagem aprovada no chat e versioná-lo como
`assets/king-rico/model-sheet/approved-front-v1.png`, com SHA-256 no manifesto.
Não gerar uma aproximação e apresentá-la como o arquivo recuperado.

A [referência histórica preservada](../../../assets/king-rico/model-sheet/historical-before-trunk-edits.png)
é anterior às correções da tromba: serve para recuperar contexto e detalhes,
**não é a fonte final aprovada nem autorização para voltar à tromba antiga**.
O manifesto identifica essa diferença explicitamente.

## Identidade que não deve mudar entre poses

| Parte | Regra aprovada pelo dono |
|---|---|
| Silhueta | Elefante rechonchudo, amigável, barriga redonda, pernas curtas, orelhas abertas; proporções do print retomado, sem a cabeça ampliada das tentativas rejeitadas. |
| Pele | Roxo mais rico que o original claro, entre a versão original e ametista, com leve calor violeta. A imagem final determina a cor; não escolher novo roxo a cada render. |
| Rosto | Olhos azuis alinhados, sobrancelhas escuras, sorriso simpático. Pequenos dentes superiores individualizados e canino levemente reconhecível; evitar faixa branca reta. |
| Presas | Marfim, separadas da boca por pele visível, apontando para frente e um pouco para cima; não confundir presas externas com caninos. |
| Tromba | Curva contínua, afunilamento gradual, sem engrossar/afinar alternadamente. Ponta curvada para cima, pequeno orifício escuro inclinado para cima e borda carnuda arredondada mais grossa, integrada à pele. Só essa borda foi engrossada no último aceite. |
| Coroa | Ouro, joia azul frontal, pontas com esferas; tamanho anterior às ampliações rejeitadas. |
| Capa | Vermelha com acabamento dourado, broche azul no peito. |
| Barriga | Quatro folhas em coração, marca tonal clara e discreta, integrada à superfície; SEM caule. |
| Mãos/pés | Manter contagem e forma visíveis da fonte, unhas claras; vistas ocultas ainda precisam de definição, não inventar dedos adicionais. |
| Cetro | Haste verde e ouro, gema oval central VERDE, pequenos pontos verdes. Na coluna à esquerda de quem olha, as três gemas são ROXAS. Não transformar a gema verde central em roxa. Regra atual completa na seção v5 acima (nove pequenas verdes e sem três roxas externas). |
| Acabamento | Cartoon 3D polido, volumes esculpidos como os vilões, materiais distintos; sem pele gelatinosa, tecido plástico ou luzes brancas estouradas. |

Não fixamos hexadecimais ou medidas milimétricas a partir de screenshot comprimido.
Após recuperar a fonte, medir pontos normalizados e amostrar cores de meios-tons,
separando albedo de iluminação. Registrar tolerâncias numéricas após a medição.
O print é uma vista em três quartos; **não tratá-lo como desenho ortográfico**.

## Decisão técnica

Criar **um único modelo mestre no Blender**, com topologia e pesos revisados para
este mascote. Todas as poses virão desse arquivo, dos mesmos materiais e do mesmo
rig. IA pode ajudar a explorar vistas; não é o mecanismo que garante identidade.
Vistas laterais/costas ainda são interpretações até serem conferidas com o dono.

Entrega preferida ao jogo: renders 2D transparentes de animações produzidas em 3D.
GLB em tempo real é opção posterior, se houver uma necessidade de câmera/interação.
Não converter agora o jogo para Three.js nem substituir os sprites existentes.

Blender está instalado nesta VM. Nenhuma geração Meshy, compra, API paga ou
consumo de créditos foi iniciado nesta tarefa.

## Arquivos antigos inspecionados

Ver [inventário reproduzível](legacy-inventory.json).

- `assets/models/king-rico.glb`: uma malha, sem rig/animações.
- `assets/models/king-rico-toy.glb`: uma malha, sem rig/animações.
- `assets/models/king-rico-anim.glb`: uma malha, um skin de 24 juntas e oito clipes.
- `assets/brand/king-rico-turnaround.png`: vistas históricas, não aprovadas para a nova arte.
- `assets/king-rico/fw6/master.webp`: fonte antiga do jogo, preservada.

O pipeline existente relata falha de auto-rig/mocap humano: mistura de partes,
pele gelatinosa; pesos rígidos também produziram quebras. A inspeção desta tarefa
conferiu estrutura dos GLBs, **não validou visualmente suas deformações**.
São candidatos a reaproveitamento após comparação, nunca equivalentes automáticos
à nova arte. Preservar todos; não gastar novamente com a mesma tentativa automática.

## Ordem de execução e entregas

1. **Fonte:** recuperar o PNG aprovado, registrar hash e adicionar contato visual
   lado a lado com a referência histórica. Congelar esta versão como `v1`.
2. **Ficha:** frente, perfil, costas e três quartos, mesma escala e linha de chão.
   Definir o que não aparece no print (costas da capa, implantação da cauda etc.).
   Vistas novas são propostas até revisão; não redesenhar silenciosamente o rosto.
3. **Volumes:** modelo parado com materiais simples; conferir silhueta, cabeça,
   orelhas, barriga e tromba antes de detalhes. Comparação no ângulo da fonte.
4. **Modelo mestre:** materiais, olhos, dentes, presas, coroa, cetro e capa.
   Só depois de a pose neutra corresponder à ficha, iniciar o rig.
5. **Prova de rig:** piscar, sorrir, agachar e levantar braços. Conferir giro lateral
   de cabeça e tromba; corrigir pesos antes de criar a biblioteca.
6. **Biblioteca:** produzir os clipes descritos abaixo do mesmo arquivo mestre.
7. **Exportação:** render com alfa, pivô/enquadramento estáveis, atlas/metadados e
   prova em tela pequena. Integração no jogo em tarefa separada, preservando eventos.

Não há aprovação implícita de frente/perfil/costas ou de rig porque este plano foi salvo.

## Contrato do modelo e rig (proposta técnica)

- `.blend` mestre em `assets/king-rico/rig/king-rico-v1.blend`; futura exportação
  `.glb` derivada, nunca substitui o fonte editável. Sem arquivo vazio de fachada.
- Blender: Z para cima, metros, pés em Z=0, frente para -Y; origem no chão entre
  os pés. Normalizar altura do corpo sem coroa a 1 unidade de referência e registrar
  fator de escala. GLB exportado com conversão de eixos do exportador.
- Objetos nomeados: `Body`, `Eyes`, `Teeth`, `Tusks`, `Crown`, `Cape`, `Scepter`,
  `Rig`, câmera e luzes. Coroa/cetro rígidos, sem deformação de pele.
- Controles: `root`, `pelvis`, `spine`, `head`, mãos/pés IK, orelhas esquerda/direita,
  cadeia de tromba com controles de base/meio/ponta. Quantidade de ossos só após
  prova de deformação. Evitar escala não uniforme em presas/coroa/tromba.
- Expressões/shape keys: `blink_L`, `blink_R`, `smile`, `mouth_open`, `brow_raise`.
  Fechar pálpebras sobre olhos, sem esmagar globo; dentes não atravessam boca.
- Capa: controles simples para clipes curtos e bake determinístico; simulação
  procedural não deve mudar a identidade ou tornar o render irreproduzível.
- Salvar versão do Blender, render engine, color management, luzes, câmera,
  resolução, FPS e seed junto ao fonte. Reprodutibilidade do mesmo projeto exige
  essas dependências; não é promessa de pixels idênticos em qualquer ferramenta.
- Albedo sem sombras/reflexos pintados; a referência já iluminada é alvo de render,
  não textura para receber uma segunda iluminação por cima.

## Biblioteca inicial (a produzir, não existente)

| Clipe | Conteúdo / condição |
|---|---|
| `idle` | Respiração mínima e piscadas; loop sem salto. |
| `smile` | Sorriso e sobrancelhas, mesma anatomia e dentes. |
| `celebrate` | Alegria com braços/orelhas, sem transformar volumes. |
| `jump` | Antecipação, impulso, ápice, descida, pouso e recuperação. |
| `startled` | Reação a vilão, leitura clara sem deformar cabeça. |
| `pilot_enter` | Salto vira perfil voltado ao nariz do avião; mãos livres, cetro ocultado por estado explícito; testar encaixe na cabine. |
| `pilot_idle` | Perfil sentado, mãos no comando, pequenas reações; não sprite frontal girado. |

Começar por `idle`, `smile` e `jump`; durações serão ajustadas à interação real.
Export de prova: 30 fps, alfa RGBA, resolução inicial 1024 por quadro com margem
de ação; reduzir após conferir no Android. Formato final e orçamento de memória
dependem da integração, não gerar atlas enorme sem medir.

## Critérios de aceite por pose

- Sobrepor render neutro à fonte em mesma câmera: comparar proporções e contornos,
  além de mostrar imagens lado a lado. Expressões nunca justificam mudar o modelo.
- Presas, unhas, coroa e cetro não derretem; tromba sem quinas/estrangulamento;
  pescoço/ombros sem costura ao mover; olhos e dentes sem cruzamentos.
- Cabeça/orelhas/coroa mantêm escala durante os clipes. Exagero de movimento pode
  existir; squash de anatomia só após prova visual aprovada.
- Pés no chão no idle; curva de salto sem deslizar; loop fecha em pose e velocidade.
- Alfa sem fundo preto/franja; nenhuma ponta cortada. Pivô/escala/câmera consistentes
  entre quadros, poses e atlas. Inspecionar claro/escuro e no tamanho real da UI.
- Renders no mesmo Blender/seed/configuração devem repetir o movimento. Conferir
  quadro inicial, ápice, pouso e reprodução completa; teste estrutural não substitui olhar.

## Como Claude, Gemini e Codex continuam

Ler este documento, `manifest.json`, inventário e topo do HANDOFF. Todos têm a mesma
hierarquia. Escolher a próxima tarefa no painel; registrar responsável/arquivos antes
de alterar fonte binário. Um editor por `.blend` por vez: Git não mescla malha/rig.
Outros colegas podem revisar ficha, render ou exportador em arquivos separados.

Prompt de continuidade:

> Continue o King Rico pela ficha `docs/personagens/king-rico/README.md`. Primeiro
> resolva a fonte aprovada ausente; não regenere e diga que é o original. Preserve
> a cabeça/orelhas/coroa do print retomado e só o aro carnudo da ponta da tromba
> engrossado. Inspecione os GLBs antigos antes de reaproveitar; auto-rig humano já
> falhou. Entregue uma pose neutra comparável antes de novas animações. Compartilhe
> todos os fontes, configurações e pendências no GitHub, sem alterar o jogo publicado.

Ao encerrar: registrar fonte e hash usados, versão da ferramenta, alterações,
provas vistas, rejeições, próximo passo e commit. Não afirmar que outro agente foi
avisado só porque o arquivo foi escrito; este pacote é a fonte compartilhada.
