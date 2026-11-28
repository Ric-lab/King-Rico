# King Rico — referência mestre aprovada v1

## Direção atual: rig 2D, não produção 3D

[Prova 2D e instruções](../../../art-source/king-rico/rig2d/README.md): textura fixa
e malha plana, com movimentos frontais pequenos, sem redesenhar o personagem.
Acabamento liso/brilhante pedido pelo dono em PNG separado, em avaliação; não
substituiu automaticamente a fonte aprovada. Respiração/salto leve/comemoração
e piscada de prova estão implementados; perfil e poses amplas ainda exigem arte.
A rota de gerador 3D abaixo é histórica, não o próximo passo ativo.


**Aprovada pelo dono em 28/11/2026.** A referência passa a ser o PNG abaixo, não
as tentativas ou a comparação antiga. Fonte apenas; não substituiu o jogo.

![King Rico aprovado](../../../assets/king-rico/model-sheet/approved-front-v1.png)

- [Ficha visual com amostras](reference.html) — abrir no navegador a partir de um checkout.
- [Manifesto e assinatura do PNG](manifest.json).
- [Cores medidas e coordenadas das amostras](palette.json).
- [Inventário dos modelos antigos](legacy-inventory.json).
- [Histórico e contrato proposto para rig/animação](HISTORICO.md).

## Regras fixas

1. Usar **approved-front-v1.png**, com o SHA-256 registrado. Não escolher um PNG
   antigo por ele parecer mais nítido, nem regerar o personagem por descrição.
2. Mesmas proporções de cabeça, corpo, orelhas e coroa; borda das orelhas fina.
3. Pele violeta da fonte atual. As cores da paleta são pixels sRGB iluminados,
   não albedo físico. Não aplicar a cor de uma luz em todo o corpo.
4. Olhos azuis, dentes individualizados, presas de marfim com encaixes limpos.
   Tromba com afunilamento contínuo, abertura para cima e borda de rosquinha.
5. Barriga: quatro folhas suaves em coração, sem caule, no centro da barriga.
6. Cetro visto de frente: grandes roxas à esquerda; central e inferior verdes;
   rosas à direita. Nove pequenas verdes ao redor da central. Sem três pequenas
   roxas na extrema esquerda. Roxinha inferior com mesmo material das maiores.
   Margens douradas laterais equilibradas. Verde inferior oval, voltada de frente.
7. Coroa e broche com joias azuis, corte definido. Broche aparenta olhar para
   frente, com facetas/luz que não sugiram inclinação para baixo.
8. Capa vermelha/dourada e haste verde; preservar detalhes do PNG.

## O que é repetível agora

O PNG exato pode ser copiado e composto sem redesenhar. A verificação abaixo
falha se bytes, pixels, tamanho, transparência ou paleta medida forem alterados:

```sh
python docs/personagens/king-rico/verify-master.py
```

Requer Pillow. A medição pode ser repetida por `sample-palette.py`; não altera
imagem. Não atualizar manifesto/hash automaticamente para fazer uma falha passar.
Se houver nova mudança aprovada, versionar nova revisão e registrar o aceite.

O hash garante identidade deste arquivo, **não a identidade de uma pose nova**.
Gerar outra imagem usando o mesmo prompt ou hex não garante as mesmas formas.
Esta fonte também contém pixels no limite superior e pequenos resíduos de alfa:
ela fixa identidade visual, não prova que um recorte está pronto para produção.
Não usar edição automática para "corrigir" o mestre sem registrar nova versão.

## Modelo e rig — próxima etapa, ainda não produzidos

O caminho é um único `.blend` com anatomia, materiais, olhos, dentes, presas,
coroa/cetro e rig próprios. Reutilizar a mesma malha em todas as poses. Posição
na tela muda na animação; o que permanece é anatomia, implantação de acessórios,
cores dos materiais e regras de iluminação, não coordenadas rígidas de braços.

Primeiro construir/conferir vistas e modelo neutro comparável a esta fonte; depois
validar sorriso, piscada e salto antes de biblioteca maior. Câmera, luz, gestão de
cor, render engine, versão do Blender e seed devem acompanhar o arquivo mestre.
Arquivar fontes, texturas, rig e configuração no GitHub, não só GLB/renders.

Os GLBs antigos não representam automaticamente esta nova referência. Pipeline
registra falha de auto-rig/mocap humano (pele gelatinosa e pesos ruins): não repetir
sem revisão de malha/pesos. Blender está disponível; não foi iniciado serviço pago.

Entrega preferida: animações feitas em 3D e renderizadas em 2D transparente para
o celular. Nenhuma substituição do personagem ativo ou publicação nesta tarefa.

## Continuidade compartilhada

Claude, Gemini e Codex usam os mesmos arquivos. Ler o HANDOFF, escolher etapa no
painel e reservar os arquivos; um editor por `.blend` por vez. Próximo passo exato:
criar vistas e prova neutra sob a referência congelada, sem gerar poses em lote.
As instruções antigas de recuperar fonte ausente e esperar aceite estão superadas.

## Estúdio Blender disponível — inspeção, 28/11/2026
[Fontes e quatro vistas](../../../art-source/king-rico/README.md) fora do build.
Malha antiga renderizada em cinza, com divergências registradas; não é modelo
final e não tem novo rig. Próximo: reconstruir formas/acessórios sob a referência
aprovada. O plano de exportar animações leves permanece; nenhum asset ativo mudou.

## Atualização: rejeição da reconstrução e nova rota (28/11/2026)

A reconstrução procedural posterior foi explicitamente REJEITADA pelo dono.
Não há modelo/rig novo aprovado. Fonte/render/Blend rejeitados estão no arquivo
histórico, sem aplicação no jogo. A imagem 2D aprovada continua sendo a base.

Seguir [Imagem para 3D sem assinatura adicional](IMAGEM-PARA-3D.md). Dono não tem
Meshy e não quer contratar outro serviço. Demos gratuitos encontrados, mas acesso
real da VM bloqueado por HTTP 403; nenhuma conversão foi executada. Depende de
acesso normal ao demo; não repetir a tentativa por primitivas.
