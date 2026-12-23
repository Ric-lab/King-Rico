# King Rico: violeta v3, o único em uso

Aceite do dono em 29/11/2026: **“E é esse cara msm kk. Anima ele pro jogo”.**
Referência atual: `art-source/king-rico/reference-violet-v3/turnaround-three-views-profile-tusk.png`.
Qualquer outro King (fw6, mestre v2, rig2d, leaning, apresentador com placa) é antigo e está em `HISTORICO-NAO-USAR/`.
Coroa segue a prancha aprovada `art-source/king-rico/reference-violet-v3/crown-turnaround-study.png`.
Na mão, o cajado longo de esmeralda (`art-source/king-rico/cajado-serpentina.png`); encaixe em [KING-RIG.md](../../KING-RIG.md).
O kit de autoria sem cetro para rig futuro está em `art-source/king-rico/rig-v1/`.

## Animação

Fontes: `art-source/king-rico/poses-v3/` (duas folhas com seis desenhos cada).
Pacote: `assets/king-rico/violet-v3/`, 12 WebPs, 512×512.
Reprodução: `python3 scripts/characters/export-king-rico-v3.py`; manifesto registra hashes
referência→folhas→sprites e os índices exatos. Apenas recorte/escala/empacotamento,
sem recoloração. Derivados desenhados são para avaliação do movimento; aceite da
referência não representa aprovação automática de cada novo desenho.

`KingRico.dc.html` e `King Rico.dc.html` usam o mesmo player: poses desenhadas,
dissolução opaca (100 ms, 35 ms nas pálpebras) e deslocamento curto suavizado.
Repouso imóvel: duas piscadas normais e um wink, a cada 4,8 s. Giro: olhar baixo
até a parada real dos rolos. Prêmio: alegria curta e sustentada até o fim do voo
das moedas/especiais. Sem prêmio: lamento de 480 ms e repouso. Vilão: alerta
mantido até a cena terminar. Nova reação substitui imediatamente a anterior;
nenhum timer independente retorna a idle no meio de outra cena. Aba oculta pausa
apresentação; redução de movimento mantém expressões sem deslocamento corporal.

Avião e raspadinha mostram o mesmo boneco do alto da slot, montado por `king-rig.js`, com o
cajado comprido. No avião ele salta, entra pela cabine (`plane-cockpit-mask.svg` esconde o corpo
atrás da borda) e voa acenando de frente. O piloto de perfil saiu em 23/12. Não altera saldo nem sorteios.
Escala do herói continua 1,50 no registro externo; movimento usa camada interna.

Verificação: `node --test tests/king-reactions.test.cjs` e
`python3 tests/king_reactions_browser.py`; regressão do avião em
`tests/bigwin_flight_browser.py`. A geração não promete identidade exata em qualquer
pose: fontes aceitas e hashes são o contrato, e cada derivado passa por revisão visual.
