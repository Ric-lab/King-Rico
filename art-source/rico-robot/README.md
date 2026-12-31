# Rico Robot · frontal aprovada

Esta é a referência do personagem em pose anatômica, com os braços afastados. O King Rico violeta continua no jogo. A aprovação cobre só a vista frontal. A profundidade, as costas, o perfil e o modelo para rotação continuam em aberto.

[PNG original](Rico-Robot.png) · [PNG 4K](Rico-Robot-4K.png) · [Medidas em JSON](medidas.json) · [759 cortes do M](Conferencia.csv) · [Gerador da frontal](fonte/LEIA-ME.md)

<img src="Rico-Robot.png" width="560" alt="Rico Robot de frente com cabeça flutuante rosa, rosto de cristal azul, braços curvos, tronco lilás e pés rosas">

## Como reconstruir a silhueta

1. **Cabeça.** Uma esfera rosa independente flutua no U. O vão deixa o fundo aparecer. Centralizar o cristal, os olhos e o sorriso no eixo da cabeça. Preservar o reflexo superior esquerdo e o azul luminoso com profundidade. Sem pescoço, coroa ou roupa.
2. **M rosa.** Os dois braços, o peito e o vale formam uma faixa contínua de seção redonda. A curva de um braço passa sob a cabeça e segue para o outro. Manter o ombro arredondado, sem ponta. Em eventual estudo de perfil, conferir se o braço próximo oculta o trecho central do M. Evitar alargar a faixa sobre o peito e as costas.
3. **Gatinho lilás.** É o volume inteiro do tronco e da pelve. As duas pontas arredondadas superiores entram nas axilas, e a curva entre elas acompanha a parte inferior do M. A base forma um arco largo entre as pernas. Preservar essa forma ao reposicionar as mãos. A cor lilás se estende por toda a profundidade do tronco.
4. **Mãos.** Palmas arredondadas, com um polegar pequeno integrado à borda interna. Deixar espaço visível até o lilás.
5. **Pernas e pés.** As pernas rosas se encaixam diretamente sob o gatinho. Os pés são baixos e largos, com sola alinhada, cantos redondos e abertura leve para fora. Evitar bico ou lateral vertical rígida.

## Medidas da arte

Valores em pixels. A origem fica no canto superior esquerdo, com x para a direita e y para baixo. A coluna inicial é zero. Os intervalos incluem o primeiro pixel e excluem o limite final. A silhueta usa alfa ≥ 128 em 255. O eixo x = 724 passa entre as colunas 723 e 724.

| Elemento | Frontal de trabalho | Frontal 4K |
|---|---:|---:|
| Tela transparente | 1448 × 1264 | 4096 × 3576 |
| Personagem visível, incluindo braços | 1040 × 1201 | 2944 × 3398 |
| Margens esquerda, superior, direita, inferior | 204, 28, 204, 35 | 576, 79, 576, 99 |
| Cabeça na linha central, largura × altura | 440 × 440 | 1244 × 1245 |
| Vão vertical central sob a cabeça | 16 | 46 |
| Largura horizontal máxima de cada mão com polegar | 196 | 554 |
| Folga horizontal mínima de cada polegar até o lilás | 21 | 60 |
| Largura da caixa de cada pé na base | 262 | 741 |
| Altura entre a base do lilás e a sola | 143 | 404 |

A medição das mãos usa as linhas 718 a 838 e a dos polegares usa 728 a 786 na frontal de trabalho. A caixa dos pés engloba as linhas a partir de 1160 na frontal ou 3282 em 4K. Os valores da coluna 4K foram medidos no segundo PNG. Ele usa a mesma textura e uma silhueta renderizada em resolução maior. Para mudar a escala, preservar a proporção e aplicar o mesmo fator nos dois eixos.

### Pontos da frontal de trabalho

| Região | Coordenadas ou dimensões em px |
|---|---|
| Cabeça | Centro (724, 248), raio 220. Caixa x [504, 944), y [28, 468) |
| Cristal | Cerca de 312 px de diâmetro. Os reflexos e a borda difusa fazem parte da textura |
| Olhos | Centros aproximados (675, 249) e (773, 249). Sorriso centrado em x = 724 |
| U central | A cabeça acaba em y = 468. A borda de trás começa em 484, a da frente em 512 e o lilás em 692 |
| M | Raio nominal 90, espessura frontal 180, medida perpendicularmente ao eixo até o punho |
| Curvas superiores do gatinho | Próximas de (525, 625) e (923, 625) |
| Gatinho | Largura máxima 620, x [414, 1034). A base central termina em y = 1086 |
| Mãos | Última linha visível de ambas em y = 838 |
| Pés | Em y = 1180, x [426, 688) e [760, 1022). Vão de 72 nessa linha. Última linha de ambas as solas em y = 1228 |

**Por que aparecem 208 px de rosa no meio?** O trecho de 484 a 512 mostra 28 px da borda posterior do vale. A frente vai de 512 a 692 e mede 180 px. Somar as duas partes dá 208 px. Usar 208 como diâmetro engrossaria os braços.

## Como conferir e reproduzir

- Baixe [Conferencia.html](Conferencia.html) e [Rico-Robot.png](Rico-Robot.png) na mesma pasta. Abra o HTML e mova o controle para examinar os 759 cortes da faixa. A coluna `frente_px` do CSV mede a frente. A coluna `rosa_total_px` inclui a borda posterior. As curvas suavizadas dão estimativas de 179,047 a 182,270 px na frente, com média de 179,763 px.
- [Silhueta.csv](Silhueta.csv) guarda os intervalos opacos de cada linha do PNG de trabalho, inclusive os espaços entre dedos e corpo. Cada linha do CSV identifica um trecho contínuo com início inclusivo e fim exclusivo.
- [fonte/](fonte/) contém as curvas, a textura de entrada, os pontos de projeção e os scripts da frontal. A textura de entrada tem proporções anteriores. Use o PNG renderizado acima como referência final. A câmera e a luz foram preparadas para essa vista.
- Para verificar os arquivos a partir desta pasta, execute `sha256sum -c SHA256SUMS`. Para reproduzir as duas resoluções, siga o [guia do gerador](fonte/LEIA-ME.md).
