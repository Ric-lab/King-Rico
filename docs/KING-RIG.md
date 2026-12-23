# King Rico Web • boneco do Circus

Em `ui/park/king-rig.js`, troque só `emerald` para mudar o acessório padrão. A arte aprovada está no commit a3fee09, com os hashes no HANDOFF. O arquivo WebP carrega uma vez. O PNG mestre fica fora do render. O acessório tem tamanho em unidades do quadro 400 × 400, ângulo em graus horários e ponto de pega [x,y] em frações da imagem original. A rotação deixa o cabo em pé.

## Experimentar no console da prévia local

```js
const boneco = window.KingRico.rig
boneco.pose({body:1, arm:3, wrist:-2, scepter:6})
boneco.reset()
await boneco.equip(null)
await boneco.equip({
  src: new URL('../assets/symbols/scepter-swap-emerald-v1.webp', location.href).href,
  grip:[.245,.772], size:168, angle:-43
})
```

## Próximo passo para Claude

- O componente continua dono das reações e da transição entre poses. Manter KingRico.dc.html e King Rico.dc.html idênticos. O módulo é carregado por ui/park/index.js. Não criar outro timer.
- A hierarquia é corpo → ombro → punho → cetro. A mão cobre o cabo. O objeto poses guarda os pivôs por desenho. Para incluir uma nova reação, registrar o nome do data-f e os pivôs. A função drawKing aceita uma pele com três passes. Para testar uma pele nativa, use boneco.setSkin({body,arm,fingers}) com funções (contexto, imagemDaPose, pivôs, ...). boneco.setSkin() restaura violet. Cada função desenha no mesmo quadrado local com a transformação do respectivo osso já aplicada.
- Para arte nova, exportar camadas transparentes alinhadas pelo mesmo quadro. Desenhar a capa e orelha inteiras, tronco, cabeça e expressões em body, braço até a palma em arm e dedos em fingers. O encaixe do cetro continua automático. Articular cabeça, tromba e orelhas como filhos do corpo quando existirem camadas completas. O estudo art-source/king-rico/rig2d tem outra base e não substitui os desenhos violet-v3.
- Limite atual da arte plana original: as regiões escondidas atrás do cetro são reconstruídas com a orelha oposta e uma dobra de capa de outra pose. Para movimentos grandes, usar camadas completas antes de ampliar ângulos. pose() serve para ajustes pontuais, não chamar em loop. O jogo mantém o movimento original e só compõe o canvas na primeira visita de cada pose ou ao editar o boneco.
- Testar com node --test tests/king-reactions.test.cjs e, servindo dist em 4178, python3 tests/king_rig_browser.py e python3 tests/king_reactions_browser.py.

[Captura local do Circus em 390 × 844](../art-source/king-rico/rig2d/circus-emerald.jpg)
