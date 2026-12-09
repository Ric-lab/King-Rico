# Estudo de cabeçalho —09/12/2026

Dono considera retirar King: v5 grande/central, win pequeno/lateral e falta chão. Imagens são capturas REAIS do jogo em390×844 com overrides CSS; nenhuma arte nova. Não são publicações nem aprovação estética. Base publicada f09949e.

A-clean: sem King, win260×56 central; máquina e controles sobem juntos60 unidades (game-lift70). B-smaller: King1,35 no lugar de1,85; win270×38, apoio dourado fino conectado à máquina. A borda no alto foi rejeitada anteriormente; seu retorno aqui é SOMENTE um teste de apoio, depende de escolha do dono.

CSSs isolados são propostas, NÃO importados no jogo. Para reproduzir: build:preview, abrir Circus390×844; aplicar ui/park/spin-v7.css e depois o CSS escolhido via style. Rodar estado idle/introLit true e displayWin16832051.74 apenas na carteira fictícia. A captura A mostra mais gramado abaixo por subir o grupo, questão ainda aberta.

Correção comum já preparada em spin-v7.css: sombra reta6px com miolo escuro constante, no lugar do gradiente amplo24px. Nenhuma posição de símbolo ou regra mudou. Prévia permanece na versão anterior até publicar lote escolhido.

## C — Win na nuvem
Pedido posterior do dono: nuvem cheia, redonda, limpa de detalhes, coerente com o céu. Flight-cloud-bank foi rejeitada como detalhada e fora da estética. Uma nova geração transparente, sem referência antiga, branco com sombra azul suave; custo não informado pela ferramenta. Original integral em win-cloud.png (sem editar, conversão ou remover alpha); C-cloud.css troca só o fundo da plaqueta e mantém valor real/DOM na composição A. Captura C-cloud.png em390×844 com valor longo. Não publicado nem aprovado ainda. Para reprodução local, servir win-cloud.png em /study-win-cloud.png e aplicar CSS C sobre spin-v7.css.
