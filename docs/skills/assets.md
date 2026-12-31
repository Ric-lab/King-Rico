# Assets (2D/3D)

1. Diagnosticar antes: abrir o arquivo que o jogo usa hoje ([lista de peças](../JOGO-ATUAL.md)) e nomear a técnica.
2. Confirmar com o dono qual é a arte certa antes de gerar. Quando ele manda imagem, a imagem é a referência.
3. Geométrico (moeda, visor, dígitos, dado) = Blender ou código. Personagem = desenho do violeta v3. Fumaça e brilho = 2D.
4. Uma peça por vez, comparada lado a lado com a original, no tamanho de uso.
5. Fonte sem luz pintada quando a luz vier do render. Uma luz só, sem vários pontos brancos.
6. Recorte: verde #00FF00 se o objeto tem branco, rosa ou magenta.
7. Guardar o mestre (PNG grande, SHA-256) e o que o jogo carrega (WebP), com o gerador em `art-source/`. Peça trocada vai para `HISTORICO-NAO-USAR/` no mesmo commit.
8. Trocar peça da fita: mudar `scripts/reel-symbols.py`, rodar o script e conferir a fita.
9. Meshy, API paga ou crédito: nunca sem autorização explícita do dono.

## Mestres do jogo de hoje

| Peça | Mestre |
|---|---|
| King Rico | `art-source/king-rico/reference-violet-v3/turnaround-three-views-profile-tusk.png` e as poses de `art-source/king-rico/poses-violet-v3/`; o jogo carrega `violet-v4`, gerado por `scripts/characters/king-rico-cajado.py` |
| Cajado longo | `art-source/king-rico/cajado-serpentina-v2.png` |
| Joia de troca | `assets/symbols/gem-swap-emerald-v1.png` |
| Escudo | `assets/symbols/shield-defense-blue-cross-v1.png` |
| Moeda que voa | `art-source/king-rico-coin/` |
| Visor e dígitos | `art-source/king-rico-visor/` |
| Baú | `art-source/symbols/treasure-chest-red-metal.png` (mestre do `treasure-chest-red-v4.webp`) |
| Capa, diamante, coroa, moeda | `assets/symbols-v7.png` |
| Base do SPIN com SURE WIN | `scripts/spin-base-sure.py` (gera as duas artes, apagada e acesa) |
| Tela de carregamento | `art-source/loading/` (palco vazio e o King do jogo por cima) |
| Ícone do aplicativo e capa antes de abrir | `art-source/app/icone.py` (o rosto do King do jogo; arte nova sempre com número novo no nome) |
| Cenários da volta ao mundo | `art-source/scenes/` (Blender e código; medidas da área visível no README de lá) |
| Tony, Tucker, Ray | `docs/concepts/{tony-tiger,tucker-toucan,ray-raccoon}/` |

## King Rico

- Existe um só: o violeta v3. O dono: "E é esse cara msm kk". Qualquer outro King no repositório é antigo, mesmo que algum texto o chame de mestre aprovado.
- Poses novas saem da mesma família desenhada, não de prompt nem de montagem de recortes. A mão no cajado é a parte difícil: mostrar ampliada ao dono antes de aplicar.
- Olhos abertos, sorriso acolhedor. O olhar malandro é dos vilões.
- Cabeça, orelhas e coroa não mudam de proporção. Presas na altura da maçã do rosto, longe da tromba.

## Rico Robot · estudo separado do King do jogo

A [frontal aprovada](../../art-source/rico-robot/README.md) reúne PNGs, gerador, silhueta e 759 cortes. O gatinho lilás forma todo o tronco e a pelve. O M rosa tem 180 px de espessura frontal no mestre de 1448 px. O vão central sob a cabeça mede 16 px.

## Rejeitado

- Rico Robot em 3D e vistas lateral e traseira experimentais. Preservar a frontal aprovada como referência de proporção.
- Reconstrução do King por esferas e tubos, conversão automática para 3D e acabamento brilhante com cara de vale da estranheza.
- Ponteiro da roleta grande, com rubi, estreito com safira ou em triângulo creme chapado ("vc fez de deboche né?"): é o losango largo todo dourado (`assets/circus/wheel-gold-v1.svg`). Peça nova usa os materiais que já estão na tela.
- Tecla ou botão chapado ao lado do SPIN: os três têm o mesmo ouro, a mesma cúpula e a mesma saturação (violeta elétrico e azul). Número e sinais ficam deitados na tampa, com entalhe em cima e luz quente em volta; sinal branco de frente para a tela foi recusado.
- Tecla − ou + "aberta", com o lado de dentro sem acompanhar o SPIN: os dois lados correm paralelos, com a mesma folga (`LEAN` em `scripts/bet-keys.py`).
- Letreiro ou botão colado por cima de uma peça: o que faz parte da peça é desenhado nela.
- Mão, capa ou cajado do King compostos à mão a partir de recortes: "ta tudo torto".
- Esmeralda grande no topo do cajado, ou cajado mais alto que o rosto. A esmeralda fica na altura da base dos olhos, e ele vai até o chão, com a fita dourada em espiral.
- Escudo com brilho branco nas quinas ou raios metálicos dentro.
- Líquido feito de bolhas 3D.
- Lava ou qualquer estética agressiva fora do circo.
