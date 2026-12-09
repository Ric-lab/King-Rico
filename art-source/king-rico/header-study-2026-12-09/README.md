# Estudo de cabeçalho —09/12/2026

Dono considera retirar King: v5 grande/central, win pequeno/lateral e falta chão. Imagens são capturas REAIS do jogo em390×844 com overrides CSS; nenhuma arte nova. Não são publicações nem aprovação estética. Base publicada f09949e.

A-clean: sem King, win260×56 central; máquina e controles sobem juntos60 unidades (game-lift70). B-smaller: King1,35 no lugar de1,85; win270×38, apoio dourado fino conectado à máquina. A borda no alto foi rejeitada anteriormente; seu retorno aqui é SOMENTE um teste de apoio, depende de escolha do dono.

CSSs isolados são propostas, NÃO importados no jogo. Para reproduzir: build:preview, abrir Circus390×844; aplicar ui/park/spin-v7.css e depois o CSS escolhido via style. Rodar estado idle/introLit true e displayWin16832051.74 apenas na carteira fictícia. A captura A mostra mais gramado abaixo por subir o grupo, questão ainda aberta.

Correção comum já preparada em spin-v7.css: sombra reta6px com miolo escuro constante, no lugar do gradiente amplo24px. Nenhuma posição de símbolo ou regra mudou. Prévia permanece na versão anterior até publicar lote escolhido.

## C — Win na nuvem
Pedido posterior do dono: nuvem cheia, redonda, limpa de detalhes, coerente com o céu. Flight-cloud-bank foi rejeitada como detalhada e fora da estética. Uma nova geração transparente, sem referência antiga, branco com sombra azul suave; custo não informado pela ferramenta. Original integral em win-cloud.png (sem editar, conversão ou remover alpha); C-cloud.css troca só o fundo da plaqueta e mantém valor real/DOM na composição A. Captura C-cloud.png em390×844 com valor longo. Não publicado nem aprovado ainda. Para reprodução local, servir win-cloud.png em /study-win-cloud.png e aplicar CSS C sobre spin-v7.css.

## D — Nuvem de cenário e hierarquia do prêmio
C rejeitada como malfeita (nuvem/texto). D usa silhueta assimétrica, menos repetição de gomos, centro com volume limpo; nova geração transparente, custo não informado. PNG original sem retoque em win-cloud-v2.png. Texto: PRÊMIO discreto azul acinzentado, valor30px da própria fonte do jogo, peso900, dourado escuro sólido para contraste. Tentativa local de texto com gradiente/stroke ficou vazada e foi descartada. Sem relevo ou contorno grosso. Grupo sobe46 unidades (lift56) para acomodar nuvem mais alta sem encostar no HUD. Estudo não publicado/aprovado. Captura real390×844 com valor longo e console conferidos. Servir PNG em /study-win-cloud-v2.png para reproduzir CSS D.

## E — Aproveitar espaço inferior
Dono apontou gramado vazio no estudo D. E mantém a nuvem, aumenta escalaY do gabinete0,98→1,20, reposiciona o gabinete e desce controles84 unidades nativas em relação a D. Três linhas iguais; artes compensadas emY0,74 para preservar tamanho/proporção, sem esticar símbolos. Captura real390×844; contadores cabem também em393×700, sem erros de console. Só proposta local, sem publicar; se aprovado integrar geometria/máscaras/pulso e conferir giro real antes de implantar.

## F — Altura intermediária e nuvem arredondada
E rejeitada como comprida; dono pediu diminuir um pouco e respiro para nuvem, além de rever formato. F escalaY1,11 (−7,5% vs E), símbolos compensados0,80, controles16 unidades acima de E. Nuvem v3 gerada uma vez, arquivo original preservado integralmente em win-cloud-v3.png, sem edição; custo não informado. Pontas redondas, sem pico alto/cauda, área branca central maior. Caixa300×114 no alto, com faixa de céu antes da máquina. Texto/prêmio de D mantidos. Captura real390×844 e contadores393×700 conferidos. NÃO publicado/aprovado. Para reproduzir, servir PNG em /study-win-cloud-v3.png e aplicar CSS F depois de spin-v7.css.

## G — Nuvens do cenário, sem rótulo
Pedido do dono: tirar PRÊMIO; nuvem deve integrar cenário, a da direita existente é boa; precisa esquerda e central. Referência exata: assets/scenes/circus-garden-lawn-v2.webp, nuvem superior direita. Uma geração de camada transparente esquerda+central referenciada no fundo, sem editar o fundo original ou a nuvem direita. PNG integral sky-clouds-left-center.png. CSS G expande só arte de nuvem para o céu, mantém campo numérico separado e remove pseudo-rótulo; geometria dos rolos/controles segue F. Número alinhado à massa branca central. Captura real390×844 e contadores393×700, console sem erro. Custo não informado. Só estudo local, não aprovado/publicado. Servir PNG em /study-sky-clouds.png para reproduzir.

## H — Limpeza das nuvens
Dono pediu remover direita, empurrar esquerda para fora e tirar sobra de nuvem antiga acima/atrás da slot. Nova edição do céu original em sky-clean-top.png (uma chamada imagegen, custo não informado): remove bancos superior direito e esquerdo antigo. Só céu editado usado via pseudo da camada ambiente com máscara até34–40%: tendas/gramado continuam no fundo original. Camada G dividida por CSS: centro imóvel com máscara suave21–27% para não cortar sua borda, esquerda deslocada40 unidades nativas para fora. CSS H/captura real390×844, contadores393×700/console conferidos. Ainda estudo local, não publicado. Reproduzir servindo céu limpo em /study-sky-clean.png e camada G em /study-sky-clouds.png.

## I — Base da nuvem e leitura do valor
Pedido: melhorar central/texto, base da nuvem ruim. Uma edição da camada G gerou sky-cloud-center-refined.png: base central com volumes suaves/roundos, sem faixa azul chapada e pontas. Só imagem central trocada no CSS I; nuvem pequena da esquerda continua original G e céu limpo H preservado. Texto32px violeta ligado à paleta do spin, contorno branco fino0,65px para leitura, sem rótulo. Central7 unidades acima para preservar intervalo até slot. Captura real390×844, limites393×700 e console conferidos. Fonte PNG integral, custo de geração não informado. Estudo local ainda não aprovado/publicado. Servir nova central em /study-cloud-center-refined.png além das rotas H.

## Integração aprovada (09/12)
Dono: “Prefiro o escrito em dourado e ai pode colocar na prévia”. Integração I com dourado32px na fonte real, geometria F, céu H. Fontes aceitas empacotadas em assets/circus/cloud-win por export-runtime.py; runtime-manifest.json registra hashes/dimensões. CSS ativo em ui/park/spin-v7.css; estudos A–I permanecem históricos, não são rotas/páginas de teste. Publicação somente na prévia; conferir Actions.
