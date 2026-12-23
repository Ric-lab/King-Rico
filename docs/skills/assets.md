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
| King Rico | `art-source/king-rico/reference-violet-v3/turnaround-three-views-profile-tusk.png` e as folhas de `art-source/king-rico/poses-v3/` |
| Cajado longo | `art-source/king-rico/cajado-serpentina.png` |
| Joia de troca | `assets/symbols/gem-swap-emerald-v1.png` |
| Escudo | `assets/symbols/shield-defense-blue-cross-v1.png` |
| Moeda que voa | `art-source/king-rico-coin/` |
| Visor e dígitos | `art-source/king-rico-visor/` |
| Baú, capa, diamante, coroa, moeda | `assets/symbols/treasure-chest-v3-final.png` (mestre do `treasure-chest-v2.webp`), `assets/symbols-v7.png` |
| Tony, Tucker, Ray | `docs/concepts/{tony-tiger,tucker-toucan,ray-raccoon}/` |

## King Rico

- Existe um só: o violeta v3. O dono: "E é esse cara msm kk". Qualquer outro King no repositório é antigo, mesmo que algum texto o chame de mestre aprovado.
- Poses novas saem da mesma família desenhada, não de prompt nem de montagem de recortes. A mão no cajado é a parte difícil: mostrar ampliada ao dono antes de aplicar.
- Olhos abertos, sorriso acolhedor. O olhar malandro é dos vilões.
- Cabeça, orelhas e coroa não mudam de proporção. Presas na altura da maçã do rosto, longe da tromba.

## Rejeitado

- Reconstrução do King por esferas e tubos, conversão automática para 3D e acabamento brilhante com cara de vale da estranheza.
- Mão, capa ou cajado do King compostos à mão a partir de recortes: "ta tudo torto".
- Esmeralda grande no topo do cajado. Vai até o chão, com a fita dourada em espiral.
- Escudo com brilho branco nas quinas ou raios metálicos dentro.
- Líquido feito de bolhas 3D.
- Lava ou qualquer estética agressiva fora do circo.
