# Assets (2D/3D)

Ler `guidelines/asset-pipeline.md` antes de gastar créditos.
1. Diagnosticar antes: olhar o asset-fonte, nomear a técnica, estimar créditos.
2. Geométrico (moeda, gema, ficha, carta) = código. Orgânico (personagem, fruta) = Meshy. Fumaça/brilho = 2D.
3. Asset-fonte com albedo plano; a luz vem do render.
4. Frente/verso/lado no mesmo pedido de estilo, mesma referência de cor.
5. Confirmar com o dono qual é o asset certo antes de gerar (ex.: Happeach com braços e pés).
6. Um objeto por vez; comparar lado a lado com o original.
7. Fundo de recorte: verde #00FF00 se o objeto tem branco/rosa/magenta.
8. Registrar custo e resultado no Log do asset-pipeline.

Rejeitado:
- Ingresso com centro mel/âmbar alaranjado (v2): dono prefere dourado mais claro/champagne, mantendo estrela roxa e inclinação.
- Lava/estética agressiva fora da paleta do circo.
- Bola/gota "água" com blobs (marching cubes): pareceu sólido imitando líquido.

- Escudo com luz/reflexos brancos por setor destoa da roleta: dono quer cores
  uniformes, sem raios metálicos internos; ouro só na borda externa e centro.

## Personagem principal — consistência entre poses (28/11/2026)
Consultar `docs/personagens/king-rico/README.md` e seu manifesto antes de produzir
King Rico. Um único mestre + materiais/rig + render configurado; prompts não
asseguram identidade em poses diferentes. GLBs antigos são candidatos, não o novo
modelo aprovado. Fonte ausente deve ser declarada, jamais substituída em silêncio.
Ampliação conjunta de cabeça/orelhas/coroa foi rejeitada; vale a versão retomada.

- King Rico: tentativa magenta v1 rejeitada em 28/11. Não usar #8846C4 como cor
  aprovada. Referência de cor é o personagem da direita “TOQUE MAIS QUENTE” em
  `assets/king-rico/model-sheet/approved-color-comparison.png`. Aplicação v2 aguarda avaliação.

- King Rico barriga: quatro folhas suaves/claras SEM caule (pedido 28/11); marca escura foi rejeitada. Fonte mais recente no manifesto da ficha mestre.

- King Rico cetro (28/11): remover três pequenas roxas da extrema esquerda; exatamente 9 pequenas verdes ao redor da central. Grandes esquerda roxas, central e oval inferior verdes, direita rosa. Ver manifesto v5.

## King Rico — mestre aprovado (28/11/2026)
Fonte canônica `assets/king-rico/model-sheet/approved-front-v1.png`; ficha atual em
`docs/personagens/king-rico/README.md`. Substitui candidatos e pendência de recuperar
PNG. Rodar `verify-master.py` antes de derivar. Não regenerar por prompt nem relocar
hash para esconder mudanças. Para poses, usar mesmo futuro modelo/rig/materiais;
rig ainda não feito. Histórico separado não é autorização para voltar às tentativas.

- Estúdio Blender King Rico: `art-source/king-rico/` + gerador em scripts/characters.
  Clay antigo inspecionado não é o modelo novo. Arquivos Blender ficam fora de
  assets para não entrarem no build recursivo; denoising desligado nesta VM.

- 28/11/2026: reconstrução procedural do King Rico rejeitada por perder identidade.
  Esferas/tubos e rig tecnicamente válidos não constituem fidelidade artística.
  Não repetir esse método nem apresentar o arquivo rejeitado como modelo final.
  Próxima rota: teste imagem→3D com PNG aprovado; sem nova assinatura, Meshy ou API
  paga (dono não tem mais acesso). Ver IMAGEM-PARA-3D na ficha do personagem.

- King Rico: direção ativa é 2D com fonte fixa, não conversão 3D. Ver rig2d no
  art-source. Dono prefere acabamento liso/plástico brilhante como assets do jogo;
  grão e textura de pele/tecido da proposta anterior não agradaram. Nova opção
  brilhante ainda precisa de avaliação; não trocar mestre em silêncio. Rig frontal
  não revela partes ocultas: preparar artes extras para perfil/poses amplas.

- King Rico glossy (28/11) rejeitado: coroa aumentou e brilho/olhos deram vale da
  estranheza. Nova direção reduz coroa e simplifica reflexos/olhos para cartoon
  simpático do fw6. Soft-cartoon candidato ainda aguarda avaliação; não promover.

- Coroa do King Rico: ajuste por porcentagem gerou joia gigante e perdeu o desenho; rejeitado. Usar fw6/master.webp como referência direta de forma da coroa, sem redesenhar apenas pela descrição.

- 28/11: dono aprovou mestre 2D v2 (“Agora pronto, é esse”). Fonte definitiva
  art-source/king-rico/rig2d/approved-master-v2.png. Usar hash/manifesto atual,
  cor A e coroa fw6; não regenerar arte aprovada. Só movimentos por fonte fixa.

- 28/11: animações atuais inspecionadas são desenhos completos, não rig 3D.
  Biblioteca derivada v2 em art-source/king-rico/poses-v2/ segue esse método
  para avaliação na prévia. Pedir novas poses autoriza derivados, não modificar
  a mestre. Preservar fontes, hashes, alinhamento dos pés e aliases explícitos;
  não declarar identidade 100% garantida por geração com referência.

- 29/11: reflexos brancos pontuais na borda dourada do escudo rejeitados.
  Padronizar com wheel-symbol-v1: ouro contínuo e centro ocre, sem brilho
  branco extra nas quinas. Referência direta dos dois assets na edição.

- 29/11: aproximar o acabamento do King Rico ao dos vilões NÃO significa copiar
  o olhar malandro/semicerrado. Expressão vilanesca rejeitada; herói deve ter
  olhos abertos, sobrancelhas suaves e sorriso acolhedor. Proposta simpática
  violeta viva em avaliação, parada na prévia, sem substituir a mestre.

- 29/11: neutro frontal do King Rico teve presas mal encaixadas. Pedido atual:
  presas um pouco mais altas e laterais, na maçã do rosto; não aproximá-las
  novamente da tromba/boca. Candidato e histórico em neutral-front-draft,
  sem aceite automático. Finalizar anatomia antes de produzir biblioteca.

- 29/11: para posição de boca/presas, usar o editor de recortes fixos em
  art-source/king-rico/face-position; dono ajusta e compartilha JSON com SHA.
  Não gerar outra imagem para traduzir esses offsets. Reparo sob posição antiga
  é local e aproximado; não chamar de rig completo/garantia de qualquer pose.

- 29/11: referência violeta v3 aprovada pelo dono (“E é esse cara msm kk”):
  `reference-violet-v3/turnaround-three-views-profile-tusk.png`. Derivados animados
  em `poses-v3/`, sprites separados em `assets/king-rico/violet-v3/`; não usar v2
  como mestre atual. Rejeitado: afirmar joia rosa corrigida quando continuava roxa;
  usar referência ampliada do cetro e revisar visualmente os três pontos da coluna.
