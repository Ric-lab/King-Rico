> **Atual07/12:** somente3 posições completas por fita. Fitas/efeitos recortados em283,5..667,5 (384), Y1,047120418875 e arteY0,906122449: preservam a janela física e o tamanho das artes. Elementos das pontas ficam invisíveis; buffer512 é só da animação. Notas anteriores de5 posições são históricas/rejeitadas.

# Símbolos dos rolos — 24/11/2026 (atualizado 28/11 na prévia v7: 11 artes ativas)

As artes ativas nos rolos (11 na prévia `slotVersion: 7`, com ID `7` inativo e preservado em disco; 12 na `v6`) usam o mesmo material em todas as 9 casas e na fita móvel.
Originais PNG/WebP permanecem intactos.

- Fonte única: `scripts/reel-symbols.py` (Pillow), lista de arquivos/tiles ativos.
- Área visível: até 90% da largura e 82% da altura da caixa corrigida dos rolos.
  Formatos naturais permanecem: ingresso horizontal, escudo vertical, coroa larga.
- Centralização pela caixa de alfa>100, sem usar margens transparentes como tamanho.
- `ui/park/reel-symbols.css` gerado atende `data-reel-symbol` em estático e móvel.
  Clipe do tile elimina vazamento de vizinhos; composição 3D comum mantém nitidez.
- Direção ativa06/12: fita lisa, sem curvatura/perspectiva nas artes; mesma geometria ao travar.
  A fita usa células 126×128 com arte 103,87435×124, como as casas paradas.
- Tipos de prêmio/roubo mantêm seus efeitos específicos. Não forçar linha dourada
  em um vilão só para padronizar: mesma regra visual para o mesmo estado válido.
- Preloads do HTML e holder de imagens seguem os 7 arquivos únicos da lista.
  Controle 15 também passa na sequência visual; resultado salvo não muda.

Após mudar uma arte: executar `python3 scripts/reel-symbols.py`, revisar CSS/JSON
produzidos e conferir `npm run build:preview` seguido de
`python3 scripts/test-preview-browsers.py circus_symbols_browser.py`.
O teste compara 108 posições, fita parada no mesmo ponto, estado travado,
carregamento, proporção e efeitos. Produz folha real de screenshots em
`work/preview-symbol-sheet-after.png` e dados em `work/preview-symbol-audit-after.json`.
O modo diagnóstico `KING_RICO_SYMBOL_BASELINE=1` captura o antes sem exigir a
normalização; nunca é usado no workflow. Não redesenhar assets para mudar margens.

Geometria normal/fita: tolerância 0,15px; travado: 0,2px. Comparação de pixels:
média absoluta < 1,5 em RGB 0…255, permitindo rasterização entre plataformas.
A medição desta implementação ficou abaixo de 0,01, com silhuetas alinhadas.

## Continuidade e giros parciais —06/12/2026
As6 metades usam a mesma célula126×128, arte103,87435×124 da fita (a perspectiva±15°/scaleY0,96 foi removida pelo dono no refino seguinte), recortadas em64px. A sombra das extremidades pertence à coluna fixa de efeitos, não à cópia estática. Ao aparecer uma fita, esconder apenas a metade que realmente está girando. `movingWindows` recorta o resultado do blur nas linhas móveis (margem64, passo128); casas travadas não recebem filme atrás nem retalhos de papel antigo. Mesmo material contínuo, independentemente de vitória/trava/rolagem. Testes: reel_fit_browser.py em3 celulares, paisagem e tablet; circus_symbols_browser.py nas11 artes×9 casas.

Compatibilidade da abertura: ID7 legado ainda existe no grid inicial e é apresentado como a coroa6 normalizada em spin-v7.css. Continua inativo no sorteio/fitas/PAYS. Ao regenerar a arte da coroa6, manter essa apresentação antiga consistente ou migrar o grid inicial numa tarefa própria; não reativar7 como símbolo novo.

Direção final06/12: apresentação plana em todas as posições, inclusive metades/travas. Papel creme contínuo, sem sombra de cilindro; blur continua vertical só durante giro. Curvatura do ensaio anterior foi rejeitada, não reintroduzir.

Janela atual06/12: o recorte externo limita235,5..715,5 da fita (480unidades); mostra48/128 de cada símbolo externo, não mais64. Centros das3 casas válidas e PITCH128 permanecem. Papel e efeitos seguem480; host lógico512 e recortes de travas continuam na mesma origem. Não confundir bordas visíveis com área lógica ao medir/animar.

Refino da linha vermelha06/12: gabineteY0,98 em vez de1,11; somente as artes recebemY×(1,11/0,98)=1,1326530612, origem central, mantendo proporção visual anterior. Mesma compensação em repouso/fita/metades/trava, sem interferir no pulso de prêmio. Nos limites internos do host parcial, respiro de4px evita franjas do filtro na célula vizinha (a união lógica das faixas continua igual).
