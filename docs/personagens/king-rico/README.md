# King Rico: o violeta, único em uso

Aceite do dono em 29/11/2026: **“E é esse cara msm kk. Anima ele pro jogo”.**
Referência atual: `art-source/king-rico/reference-violet-v3/turnaround-three-views-profile-tusk.png`.
Qualquer outro King (fw6, mestre v2, rig2d, leaning, apresentador com placa) é antigo e está em `HISTORICO-NAO-USAR/`.
Coroa segue a prancha aprovada `art-source/king-rico/reference-violet-v3/crown-turnaround-study.png`.
Na mão, o cajado novo (`art-source/king-rico/cajado-serpentina-v2.png`), já dentro de cada pose. Pedido do dono em 23/12, com a esmeralda na altura da base dos olhos.
O kit de autoria sem cetro para rig futuro está em `art-source/king-rico/rig-v1/`.

## Animação

Desenhos: `art-source/king-rico/poses-violet-v3/` (12 poses, das folhas de `poses-v3/`, ainda com o cetro antigo).
Pacote: `assets/king-rico/violet-v4/`, 12 WebPs, 640×640.
Reprodução: `python3 scripts/characters/king-rico-cajado.py`. Ele tira o cetro antigo de cada desenho,
reconstrói orelha, capa e sombra que ficavam atrás dele e coloca o cajado novo por trás dos dedos.
Corpo, rosto, coroa e mão são os desenhos aprovados, sem repintura. O boneco montado por peças
(`king-rig.js`) saiu junto: o dono mandou esquecer.

`KingRico.dc.html` e `King Rico.dc.html` usam o mesmo player: poses desenhadas,
dissolução opaca (100 ms, 35 ms nas pálpebras) e deslocamento curto suavizado.
Repouso imóvel: duas piscadas normais e um wink, a cada 4,8 s. Giro: olhar baixo
até a parada real dos rolos. Prêmio: alegria curta e sustentada até o fim do voo
das moedas/especiais. Sem prêmio: lamento de 480 ms e repouso. Vilão: alerta
mantido até a cena terminar. Nova reação substitui imediatamente a anterior;
nenhum timer independente retorna a idle no meio de outra cena. Aba oculta pausa
apresentação; redução de movimento mantém expressões sem deslocamento corporal.

Na raspadinha o King não aparece: fica só o nome dele, `assets/brand/king-rico-nome-v1.webp` (dono, 23/12). O voo de avião saiu em 23/12.
Escala do herói continua 1,50 no registro externo; movimento usa camada interna.

Verificação: `node --test tests/king-reactions.test.cjs` e
`python3 tests/king_reactions_browser.py`. A geração não promete identidade exata em qualquer
pose: fontes aceitas e hashes são o contrato, e cada derivado passa por revisão visual.
