# Estado atual: restauração das animações oficiais — 29/11/2026

Dono rejeitou as animações violeta v3 e pediu as da versão oficial, corrigindo
somente a tromba que desalinha em um momento. Referência operacional restaurada:
main `99be039`, players KingRico/King Rico, `assets/king-rico/fw6/` e piloto oficial.
A referência artística violeta continua guardada; sua aprovação não é aceite das
animações derivadas. Não reativar v3 automaticamente.

Fontes e hashes oficiais em `art-source/king-rico/official-animation-restoration/manifest.json`.
O wrapper de registro conserva o tamanho/posição atuais da prévia; movimentos,
poses, moeda na mão, olhar de cabeça baixa e embarque voltam ao oficial.
Nenhum quadro da tromba foi alterado sem identificar o defeito. Pergunta pendente
ao dono: em qual momento ocorre (olhar os rolos, moeda na mão ou comemoração)?
Restauração conferida localmente, checkpoint de fontes sem publicação remota.

Testes focados: `node tests/king-reactions.test.cjs` confere hashes dos desenhos
oficiais e sequência de poses; `python3 tests/king_reactions_browser.py` confere
os desenhos realmente renderizados e o giro no navegador. Não altera pagamentos.

## Histórico da tentativa v3 (animação rejeitada)

# King Rico — referência violeta v3 e animação do jogo

Aceite do dono em 29/11/2026: **“E é esse cara msm kk. Anima ele pro jogo”.**
Referência atual: `art-source/king-rico/reference-violet-v3/turnaround-three-views-profile-tusk.png`.
Substitui a direção anterior para novos derivados; arquivos antigos permanecem históricos.
Coroa segue a prancha aprovada `reference-violet-v3/crown-turnaround-study.png`.
Cetro: coluna esquerda roxa, centro verde, direita rosa **inclusive a menor inferior**.

## Animação na branch da prévia

Fontes: `art-source/king-rico/poses-v3/` (duas folhas com seis desenhos e um piloto).
Pacote: `assets/king-rico/violet-v3/`, 13 WebPs, 512×512, aproximadamente 678 KiB juntos.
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

Avião: `ui/park/king-boarding.js` usa a mesma família e piloto de perfil, nos cues
existentes de preparação, salto e entrada na cabine. Não altera saldo nem sorteios.
Escala do herói continua 1,50 no registro externo; movimento usa camada interna.
A imagem parada temporária foi retirada. Somente prévia; main não alterada.

Verificação: `node --test tests/king-reactions.test.cjs` e
`python3 tests/king_reactions_browser.py`; regressão do avião em
`tests/bigwin_flight_browser.py`. A geração não promete identidade exata em qualquer
pose: fontes aceitas e hashes são o contrato, e cada derivado passa por revisão visual.

## Histórico: mestre anterior v2 (28/11/2026)

# Mestre anterior v2

**Aceite do dono em 28/11/2026: “Agora pronto, é esse”.**

![King Rico aprovado](../../../art-source/king-rico/rig2d/approved-master-v2.png)

Fonte: `art-source/king-rico/rig2d/approved-master-v2.png` (1189×1323 RGBA).
SHA-256: `a1f293d49232a87126776bc66463eae1f596dd35b312871b1ea83a1a6d0fe3be`.
Este é o PNG exato mostrado e aprovado, sem nova geração, recorte ou recoloração.
A v1 foi preservada como histórico; não é mais a mestre para trabalhos novos.
Nenhuma imagem do jogo oficial foi substituída nesta tarefa.

## Identidade congelada

- Cor **A**, roxo mais azulado; acabamento cartoon suave, liso, com reflexos controlados.
- Desenho e proporções desta imagem: não aumentar cabeça, orelhas ou coroa.
- Coroa segue o asset fw6 do jogo: pontos finos, centro mais alto, esferas proporcionais
  e safira moderada dentro da faixa dourada. Não voltar ao emblema azul gigante.
- Olhos azuis simples/simpáticos, sorriso com dentes individualizados, presas com
  encaixes limpos; tromba curva com abertura para cima e borda arredondada.
- Quatro folhas suaves na barriga, sem caule. Capa vermelha/dourada; broche azul de frente.
- Cetro: roxo à esquerda (inclusive a pequena inferior no mesmo material), verde
  central e inferior, rosa à direita, pequenas verdes; sem três roxas externas.

A imagem define a forma aprovada. Não redesenhar por descrição, não copiar tentativas
rejeitadas nem chamar uma aproximação gerada de reprodução exata.

## Cor reproduzível e integridade

[Paleta medida](palette.json) contém coordenadas/método e o hash da fonte. São
amostras sRGB iluminadas, não albedo físico. Renderizar a mesma textura evita
inventar novas cores; nenhuma animação deve aplicar um filtro de recoloração.

```sh
python docs/personagens/king-rico/verify-master.py
```

O verificador confere bytes, pixels, tamanho, transparência e paleta. Não trocar
hash/arquivo automaticamente para ocultar mudanças. Nova revisão precisa de novo
aceite. A tela pode interpolar alguns valores ao redimensionar; hash da fonte não
promete screenshots idênticos entre GPUs ou poses.

## Animação atual — 2D

[Estúdio e instruções](../../../art-source/king-rico/rig2d/README.md): uma textura
fixa e malha plana com UVs/pivôs/pesos. Editor manual de cabeça, orelhas, braços/cetro e capa, com posição do corpo,
undo/redo e export PNG/JSON. Respiração opcional; piscada deformada removida.
Mesma imagem, sem nova geração por quadro.
Pivôs e centros dos olhos ajustados para a v2. Capa, orelhas e braço/cetro têm
regiões de influência; o salto transporta o personagem inteiro.

**Não é um rig de qualquer pose.** Perfil, braços muito elevados, boca nova e
poses com partes antes escondidas precisam de peças/expressões adicionais aprovadas.
A implementação atual não inventa essas partes nem promete animação final de salto
com pernas articuladas. Continuar daí, sem retomar a reconstrução procedural 3D.

- [Ficha visual](reference.html).
- [Manifesto de fontes e estado](manifest.json).
- [Histórico de arte e tentativas](HISTORICO.md), apenas contexto.
- [Rota 3D pesquisada anteriormente](IMAGEM-PARA-3D.md), não é o próximo trabalho ativo.

## Entrega e próximos passos compartilhados

Claude, Gemini e Codex devem usar o mesmo PNG/hash e os fontes do rig2d no GitHub.
A prova não exige Blender ou serviço pago. O gerador `package-king-rico-2d.py`
produz HTML único com imagens embutidas para compartilhar; fontes ficam fora do build.

Próximo: avaliar/refinar o movimento frontal com a arte v2; criar uma biblioteca
fixa de peças ocultas/expressões se forem necessárias poses maiores. Integração no
jogo é tarefa separada. A arte está aprovada; não pedir novo aceite da mesma imagem.

## Biblioteca do jogo derivada da v2 — prévia, 28/11/2026

[Poses desenhadas e exportador](../../../art-source/king-rico/poses-v2/README.md):
24 chaves frontais + piloto de perfil, seguindo o player pose-to-pose existente
(no Circus e embarque do avião), com os mesmos tempos e dissolução. PNGs
gerados são derivados sujeitos a avaliação, não nova mestre nem cópias exatas
garantidas. O editor mantém a fonte congelada. Originais fw6 preservados em
archive; caminho ativo mantido por compatibilidade. Sem publicação na main.
