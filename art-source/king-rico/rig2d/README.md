# King Rico — editor de poses frontais 2D

Fonte aprovada: `approved-master-v2.png`, sem recoloração nem nova geração.
**Endereço previsto no Pages: https://ric-lab.github.io/King-Rico/king-rico-2d/**.
O workflow confirma resposta HTTP e revisão do HTML após publicar; verificar
Actions antes de anunciar o link como atualizado. O jogo oficial não foi alterado.

## Usar

- Toque numa parte/ponto do personagem e arraste. O ponto do corpo desloca o
  personagem inteiro; cabeça, orelhas, braço/cetro e capa têm controles próprios.
- O slider refina o ângulo. Posição/inclinação/tamanho do corpo ficam abaixo.
- Desfazer, refazer e Original permitem experimentar sem perder a referência.
- Baixar PNG exporta fundo transparente SEM os pontos ou a interface.
- Salvar pose baixa JSON e guarda uma cópia neste navegador/aparelho (até 20).
  Abrir pose salva importa JSON validado contra a arte mestre e limites atuais.
- Ver em movimento aplica respiração leve sobre a pose. Editar pausa o movimento.
- Teclado: Tab até o ponto e setas ajustam seu ângulo. Identificação por aria-label.

O limite de deformação reduz movimentos que inverteriam a malha. Isso não é um
rig de perfil/poses amplas: a imagem não contém partes escondidas. Para braços
muito elevados, virar de lado e olhos fechados corretos ainda são necessárias
peças adicionais aprovadas. **A piscada deformada foi removida**: não reativá-la
como se fosse uma expressão pronta.

## Fontes e repetibilidade

`rig.js` mantém uma textura RGBA e malha plana 64×68 com UVs/pesos/pivôs fixos.
`editor.js` acrescenta controles manuais, validação, histórico e exportação.
O JSON usa esquema `king-rico-pose-v1` e o SHA-256 da fonte. Valores desconhecidos,
não finitos, fora dos limites, arquivos grandes e outra versão de arte são recusados.

Nenhum filtro muda a cor. A fonte é preservada byte a byte; o render pode ter
pequenas diferenças de interpolação/alfa entre GPUs. Cores e formas não são
regeneradas por IA ao criar uma pose. Posições mudam de forma limitada pela malha.

## Rodar e testar

```sh
python -m http.server 4182 --bind 127.0.0.1
# Abrir http://127.0.0.1:4182/art-source/king-rico/rig2d/
```

Para HTML único sem dependências externas:

```sh
python scripts/characters/package-king-rico-2d.py
```

Saída: `work/king-rico-2d-demo.html`. Abrir por HTTP evita o bloqueio file:// do
Chromium desta VM. O Pages usa o mesmo empacotador via `build-preview.mjs`, em
`dist/king-rico-2d/index.html`, e não inclui o editor no build de produção.

```sh
python docs/personagens/king-rico/verify-master.py
python scripts/characters/verify-king-rico-2d.py
# Após build de prévia, testar também rota no subdiretório:
python scripts/characters/verify-king-rico-2d.py --built
```

Verificações: controle por teclado/mouse/toque via CDP, desfazer/refazer/reset,
export PNG com alfa, salvar/importar JSON, rejeitar fonte/valores inválidos,
animação/pausa, viewport 390px, geometria neutra e erros JS/WebGL. Relatório em
`browser-report.json`; capturas/downloads de teste em work/.

Testado em Chromium com viewport/toque móvel emulado; ainda não é medição em
telefone físico. Em navegador sem WebGL2, mostra referência estática e mensagem.
A textura é de cerca de 6 MiB de texels RGBA, sem atlas de quadros ou modelo 3D.
Loop limitado a 30 atualizações/s e pausado em aba oculta; animação é opcional.

## Compartilhamento

Claude/Gemini/Codex usam este diretório, ficha e manifesto em
`docs/personagens/king-rico/`. O build publica só o HTML empacotado; `.blend`,
arquivo histórico e fontes de autoria continuam fora dos assets do jogo.
Não promover testes de pose à arte mestre nem alterar o PNG sem novo aceite.
