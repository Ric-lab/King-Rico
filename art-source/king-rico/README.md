# Estúdio do King Rico — fontes de produção, fora do jogo

28/11/2026 · Blender 4.3.2 · **primeira inspeção de formas; não é o modelo final**.

## Entregue e executado

- `studio/king-rico-clay-inspection.blend`: cena editável com a malha antiga,
  material cinza real (não imagem dessaturada), três luzes, quatro câmeras
  ortográficas e imagem aprovada embutida para comparação no viewport.
- Quatro renders PNG: frente, três quartos, lado e costas, a 640×640.
- `studio/studio-report.json`: fonte/hash, polígonos, câmeras e configurações.
- Gerador reproduzível `scripts/characters/king-rico-studio.py`; sem API paga.

```sh
blender -b -t 4 --python scripts/characters/king-rico-studio.py -- --render
```

Comando sem `--render` recria e salva somente a cena. `--resolution` controla o
tamanho das provas. `--source` permite inspecionar outra malha preservando a
original. `--output` separa experimentos. Blender e seed são fixados no relatório;
não há garantia de pixels idênticos entre versões/arquiteturas diferentes.

## Resultado da inspeção — importante para a equipe

A malha `assets/models/king-rico.glb` é antiga: **não tem coroa, capa nem cetro**.
Tem 203.465 vértices e 378.804 triângulos, uma malha unida e nenhum rig. O rosto,
presas, orelhas e tromba divergem da arte aprovada; as superfícies têm defeitos
visíveis perto da boca. A versão `king-rico-toy.glb` também foi renderizada
localmente e representa a mesma anatomia antiga, sem resolver essas diferenças.

Logo, esta cena é uma ferramenta de inspeção e ponto de partida técnico, **não
uma conversão fiel da nova imagem nem autorização para animar o personagem antigo**.
Não criar clipes finais, aplicar as cores ou publicar esses renders como King
Rico final. A malha precisa de reconstrução/retopologia com peças nomeadas e
face/tromba adequadas antes de skinning. Pintar de cinza não corrige a anatomia.

## Próximo trabalho concreto

1. Abrir a cena e conferir a arte embutida contra as vistas. Comparar silhueta e
   landmarks; definir perfil/costas que a imagem aprovada não especifica.
2. Construir o modelo neutro compatível com a arte: corpo, cabeça/orelhas/tromba,
   olhos, boca/dentes, presas, unhas; coroa/capa/cetro separados e nomeados.
   Não substituir cabeça por esferas genéricas nem ocultar defeitos com materiais.
3. Mostrar provas cinzas na mesma câmera antes de finalizar materiais/rig.
4. Definir albedos separados da luz; a paleta amostrada no PNG é cor iluminada.
5. Criar rig próprio e testar blink/sorriso/agachar/salto. Mocap humano/auto-rig
   já falhou antes. Manter pele/coroa/cetro com regras de deformação apropriadas.
6. Só então renderizar biblioteca curta, exportar para o celular e integrar em
   tarefa específica. Preservar os assets ativos e matemática do jogo.

## Celular e limites

O `.blend` e os renders de inspeção ficam em `art-source/`, porque o build copia
`assets/` recursivamente. **Nada novo deste estúdio entra no build do jogo**.
O celular receberá apenas exports selecionados; o Blender fica na máquina de
produção. Malha densa offline não obriga o celular a carregá-la.

Orçamento inicial para a prova de animação, ainda a medir no Android: imagem do
personagem de 256–384 px, 24 fps, clipe curto de até 1 s. 24 quadros RGBA de
256×256 equivalem a 6 MiB de pixels decodificados, mesmo se WebP ocupar poucos
KB no download. Usar este cálculo ao escolher atlas; não confundir tamanho de
arquivo com memória/GPU. Não exportar 640×640×dezenas de quadros por padrão.

## Conferência desta etapa

Os quatro renders executaram em CPU, sem GPU/serviço externo. Frente e outras
vistas foram inspecionadas; divergências acima registradas. Pico reportado pelo
Blender durante a frente: cerca de 152 MiB; aproximadamente 12 s de render a
640×640/48 amostras nesta VM (não extrapolar para outros equipamentos).
O Blender instalado não tem OpenImageDenoise; gerador usa denoising desligado.
As provas podem mostrar grão; não são os exports de produção.

Todos os colegas usam a [ficha aprovada](../../docs/personagens/king-rico/README.md)
e atualizam HANDOFF. Reservar edição de binários: um editor por `.blend` por vez.
