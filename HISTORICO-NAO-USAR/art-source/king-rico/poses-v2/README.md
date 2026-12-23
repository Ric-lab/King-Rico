# King Rico aprovado v2 — poses desenhadas para o jogo

Derivadas em 28/11/2026 a pedido do dono, após inspeção do player real em
`KingRico.dc.html`, `King Rico.dc.html` e `ui/park/king-boarding.js`.

O jogo usa desenhos completos alinhados, trocas temporizadas, dissolução opaca
de 110 ms e transformações leves do corpo inteiro. Não usa o editor de malha
para suas expressões. Esta biblioteca segue esse método: 24 poses frontais e
um piloto de perfil, derivados do mestre aprovado v2. O mestre permanece intacto.

As poses são novas artes geradas com referência; **não são uma reprodução
matematicamente exata do mestre nem estão aprovadas por ele estar aprovado**.
Avaliar no jogo, especialmente coroa, joias, dedos e mudanças de expressão.
Não usar esta biblioteca como nova mestre nem substituir o PNG do editor.

- `happy-wave.png`: felicidade e preparação/aceno/retorno.
- `coin-root.png`: moeda na mão, lançamento, olhar, captura e expectativa.
- `jump.png`: agachar, subir, ápice, cair, pousar e dança.
- `dance-reactions.png`: dança, cetro, surpresa e tristeza.
- `pilot.png`: piloto de perfil com mãos livres, olhando para a direita.

Fontes PNG preservadas. Exportação WebP de empacotamento:

```sh
python scripts/characters/export-king-rico-poses.py
python scripts/characters/verify-king-rico-game-poses.py
```

O exportador apenas recorta as seis células, redimensiona e posiciona no canvas
transparente de 1024px. Sem recoloração/pintura procedural. Não normaliza cada
bbox para a mesma altura: agachar deve diminuir o personagem. `manifest.json`
registra fontes, hashes, exportações e os nomes intermediários que reutilizam
uma pose-chave (não são 43 desenhos diferentes). `browser-report.json` registra
os estados vistos no player real. Vídeo de conferência em `motion-proof.mp4`; capturas locais em `work/`.
Gravar novo vídeo é opcional: `KING_RICO_RECORD_VIDEO=1` (exige FFmpeg do Playwright).

Saída conserva o caminho `assets/king-rico/fw6/` por compatibilidade com os dois
players, preloads e embarque. Original anterior em
`archive/characters/king-rico/fw6-before-approved-v2/`. Piloto anterior ali também.
Não excluir o arquivo com espaço no nome: ambos têm consumidores.

Produção oficial só muda após autorização/publicação na main. Esta integração
é para avaliação na prévia compartilhada; não altera som, saldo ou pagamentos.

GPT Image: quatro folhas + um piloto, duas correções de fundo. Ferramenta não
informou custo/créditos; nenhuma API paga externa ou Meshy usada.
