# King Rico — prova de rig 2D frontal

28/11/2026. **Método atual: uma textura RGBA fixa e uma malha 2D contínua**.
Sem modelo 3D, assinatura, geração de quadros por IA ou reconstrução do corpo.
A tentativa procedural 3D foi rejeitada e não é usada aqui.

## Abrir

A partir da raiz do checkout:

```sh
python -m http.server 4182 --bind 127.0.0.1
```

Abrir `http://127.0.0.1:4182/art-source/king-rico/rig2d/` em navegador com WebGL2.
Funciona sem Blender. Chrome/Android é o alvo, mas esta tarefa testou Chromium
na VM e viewport móvel; **não substitui teste em aparelho físico**.

A fonte aprovada atual é `approved-master-v2.png`, escolhida pelo dono em
28/11/2026: cor A azulada, cartoon suave e coroa seguindo fw6. PNG exato, hash e
paleta na ficha canônica. O seletor oferece só mestre atual e referência anterior
histórica; nenhuma tentativa rejeitada é usada como fonte ativa.

## O que foi implementado

- Uma malha plana 64×68 com UVs fixas, pesos suaves e pivôs para cabeça, orelhas,
  braço/cetro e duas regiões da capa. Quatro folhas e cores continuam na textura.
- Respiração e balanço pequenos; salto frontal leve; comemoração discreta;
  piscada por compressão local da região dos olhos. Esta última é **uma prova de
  deformação**, não um desenho de pálpebras/expressões final aprovado.
- Slider de amplitude, pausa/retomada, pose parada, duas fontes de arte e export
  de configuração JSON. Movimento reduzido inicia parado. Aba oculta pausa.
- Máximo de 30 atualizações/s, uma textura sem mipmaps, sem bibliotecas externas.
- Sem WebGL2, mostra imagem estática e mensagem, sem quebrar o restante da página.

`rig.js` é o módulo; `rigDefinition` documenta máscaras/pivôs em coordenadas
normalizadas com Y para baixo. Todo estado é função do tempo/modo/amplitude.
Não são peças recortadas/reinventadas: o mecanismo deforma a mesma superfície
2D com a imagem original, evitando espaços vazios de um recorte incompleto.

## Limite importante de fidelidade

O arquivo PNG aprovado tem hash fixo. Em repouso a malha coincide com a UV
original; shader só amostra a textura, sem trocar cor/material ou redesenhar.
A imagem-fonte é preservada byte a byte. Isso **não promete pixels de tela
idênticos entre GPUs**: interpolação e tratamento de alfa do navegador podem
produzir pequenas diferenças. O relatório registra a comparação realizada.

Movimentos naturalmente deformam a projeção 2D. Por isso esta prova limita
amplitude: não garante perfil, braços acima da cabeça, giros, perspectiva nova ou
salto com pernas articuladas. Para isso ainda precisamos de peças desenhadas,
partes ocultas e expressões adicionais aprovadas, com uma biblioteca fixa.
Não dizer que o rig está pronto para qualquer pose ou que é um Spine completo.

## Validação executada

```sh
python docs/personagens/king-rico/verify-master.py
python scripts/characters/package-king-rico-2d.py
python scripts/characters/verify-king-rico-2d.py
```

Último comando inicia um servidor temporário local e requer Python Playwright e Chromium em `/usr/bin/chromium`.
Verifica repouso geométrico idêntico, comparação de cores do render (tolerância
numérica pequena), faces não invertidas na amplitude máxima, erros WebGL/página,
seletor atual/histórico, viewport 390 px e pausa/retomada. `browser-report.json` guarda evidências.
Screenshots ficam em work/. Conferidos visualmente desktop e celular simulado.
`motion-proof.mp4` mostra a arte v2 aprovada em movimento; movimento ainda é prova técnica.

## Entrega para o dono e compartilhamento

`package-king-rico-2d.py` gera `work/king-rico-2d-demo.html`, arquivo único com
CSS/JS e os dois PNGs embutidos, sem requests externos. Pode ser servido como
HTML normal; abrir `file://` depende da política do navegador (o Chromium desta
VM bloqueia esse protocolo). Não anunciar link remoto atualizado: não houve deploy.

Fontes, PNG candidato, parâmetros e relatório ficam no GitHub para Claude,
Gemini e Codex. HTML empacotado é derivado reproduzível; não duplicar os PNGs no Git.
Os fontes da prova ficam fora de `assets/` e não entram no build recursivo do jogo.
Acabamento/arte v2 aprovados e congelados. Integração e otimização do export são
uma próxima tarefa; nenhum deploy ou alteração do jogo nesta etapa.

Textura 1218×1292: cerca de 6 MiB de texels RGBA na GPU (fora buffers/cópia CPU).
Só uma textura ativa, sem atlas de dezenas de quadros. Isto é cálculo de memória,
não medição de consumo total ou promessa de FPS em celular mediano.

## Regravar a prova em vídeo

```sh
python scripts/characters/package-king-rico-2d.py
python scripts/characters/capture-king-rico-2d.py
ffmpeg -y -framerate 20 -i work/king-rico-2d-motion/%03d.png -vf 'scale=480:-2' -c:v libx264 -pix_fmt yuv420p -crf 22 -movflags +faststart art-source/king-rico/rig2d/motion-proof.mp4
```

O capturador inicia servidor temporário próprio. Quadros são capturas da mesma
textura deformada no navegador, não imagens geradas por IA. `work/` é derivado.
