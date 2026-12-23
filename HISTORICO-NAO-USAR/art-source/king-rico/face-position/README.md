# Editor de posição: boca e presas

Pedido do dono, 29/11/2026: usar a arte frontal original e permitir que ELE
posicione boca e presas. Editor Canvas2D, sem geração durante uso, sem WebGL,
servidor de inferência, API, saldo ou jogo integrado.

URL de autoria: https://ric-lab.github.io/King-Rico/king-rico-2d/rosto/
Confirmar workflow de publicação antes de declarar esse endereço atualizado.

## Fontes fixas e significado

Fonte visual é a PRIMEIRA arte frontal: neutral-front-draft/rejected-tusks-v1.png.
O nome registra a rejeição anatômica anterior, não uma nova aprovação. É usada
neste editor justamente para o dono corrigir as posições manualmente. Fonte
intacta; hash, canvas e clean plate em manifest.json. A mestre v2 e a amostra
atual no jogo NÃO são substituídas.

clean-plate.png é uma edição GPT Image que remove apenas presas/boca para
reparar pele sob posições antigas. Somente pequenas máscaras dessa imagem são
usadas. O restante do personagem vem da fonte original, assim como as presas,
a linha da boca e a tromba. Com posições zeradas, render == fonte em pixels.
Há retoque aproximado nas antigas áreas de encaixe quando as peças se movem;
isso é um estudo de posição, não um novo desenho anatômico ou rig final.

editor.js contém extração de marfim por cor em ROIs limitadas, máscara estreita
da linha da boca, reparo suave e composição. A boca fica atrás da tromba; presas
em primeiro plano. A forma/perspectiva do dente não é remodelada por arrastar.
Movimentos grandes podem pedir retoque final das sombras/encaixes.

## Interação e arquivos

- Dois pontos por padrão: Boca e Presas (movimento conjunto).
- Checkbox permite arrastar presas esquerda/direita separadamente.
- Afastamento espelhado, escala e inclinação; números em pixels da fonte.
- Setas no ponto: 1px; Shift+seta: 5px. Mouse/toque, captura e cancelamento.
- Desfazer, zerar, comparar original e zoom rosto/corpo.
- Salvar baixa JSON e guarda no aparelho; Copiar valores permite colar no chat.
- PNG transparente em1189×1323 sem controles; importação JSON valida schema,
  SHA das DUAS fontes, limites, campos e tamanho do arquivo.

Para Claude/Gemini reproduzirem um ajuste: usar fontes e editor deste diretório,
importar o JSON salvo pelo dono e exportar PNG. Nenhuma nova geração deve ser
feita para aplicar coordenadas. Não alterar hashes para fazer arquivo de outra
revisão passar na validação. Não aplicar ao jogo sem pedido do dono.

## Empacotamento e conferência

```sh
python scripts/characters/package-king-rico-face.py
python scripts/characters/verify-king-rico-face.py
npm run build:preview
python scripts/characters/verify-king-rico-face.py --built
```

O pacote é HTML autossuficiente com fontes embutidas. Só build de prévia inclui
esta rota; produção/Firebase/main não mudam. O estúdio antigo tem link para ela.
Relatório browser-report.json; screenshots/exports locais em work/ (diagnósticos).

Validação cobre fonte idêntica com zero offsets, drag real mouse/toque, nudge,
presas independentes, undo, restauração local, JSON round-trip e rejeição de outra
fonte, PNG alfa e viewport390 sem overflow. Conferir visualmente deslocamento
para perto da tromba para não aceitar recortes de pele junto das peças.

Uma edição GPT Image para clean plate; ferramenta não informou custo. Sem Meshy
ou outra API paga. Kit corporal/expressões continua pendente de fechar a base.
