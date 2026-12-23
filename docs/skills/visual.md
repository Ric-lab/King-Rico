# Visual, layout e 3D

1. Ler o arquivo que REALMENTE vai ao ar (`Fortune Circus.dc.html`, `ui/park/`, `prototypes/circus-preview/royal*`), não uma cópia.
2. Posição se mede na tela: retângulo real e pixels do print. `getComputedStyle` não inclui as transformações dos pais.
3. Mudança visual só é entregue depois de ver: print no tamanho de celular, mais de um giro seguido.
4. Reaproveitar moedas, botões e fontes do jogo (Baloo 2, Rammetto One, Luckiest Guy). A direção está em [DESIGN-SYSTEM.md](../../DESIGN-SYSTEM.md).
5. Contraste e legibilidade para idosos acima de efeito.
6. Festivo e claro. O dono rejeita escuro, chapado, "nojento de feio" em código quando a peça pede arte.
7. Rápido, mas dá para ver: efeitos sobrepostos, sem espera entre um e outro, e o número importante para na tela.
8. Efeito que passa da casa vai na camada da frente (`.kr-front`); dentro dos rolos ele é cortado. Falta de espaço se resolve aumentando a máquina, não encolhendo o efeito.
9. Efeito novo tem versão para movimento reduzido e não derruba o giro (medir quadros por segundo). Sombra tripla em peça girando já derrubou de 59 para 28.

## Aprendizados que continuam valendo

- Uma família visual só: arte 3D brilhante ao lado de SVG chapado ou caixa em CSS quebra a sensação de jogo grande.
- Não mexer em som, tempo ou posição de elemento aprovado durante um ajuste que não é dele.
- Som, contagem, impacto e contato visível compartilham a mesma marca de tempo. Notas muito juntas viram um acorde só.
- Primeiro toque no Android: áudio só destrava com gesto de verdade; não descartar o som antes disso.
- Nada de timer solto para reação do King: ela segue o estado do jogo.
- Quem é carregado (contador levado pelo Ray ou pelo Tucker) some do lugar até o fim da cena e volta com a conta nova.
- Voo de um lado para outro usa a origem e o destino medidos na hora, nunca posição fixa.
- Personagem escondido atrás da máquina precisa de recorte fixo: nenhum pixel da coroa ou da asa pode sobrar na borda.
- Avião: nariz segue a curva de subida, hélice gira separada do corpo, prêmio é o número principal e não há outro contador concorrente.
- Nunca usar `filter` em CSS sobre `preserve-3d`: achata no Chromium.
- Dado dos vilões: câmera a 45°, aro contínuo na mesa, feltro vivo (Tony `#ff7a12`, Ray `#08ba66`, Tucker `#168eff`), giro no sentido do deslocamento. A face nunca troca depois de parar.
- Um número escolhido na conversa pode estar errado: quando o dono manda uma imagem, vale a imagem.

## Rejeitado

- Contraste escuro na trinca, medalhão roxo, raios girando e salto em sequência.
- Visor chapado com cara de código, borda larga com safiras e brilho desfocado em volta dele no prêmio.
- Medalhão pequeno. Fica em 124 px.
- Moldura dourada grossa e fundo roxo ou preto atrás dos rolos.
- Botão com forma própria torta: teclas − e + seguem o contorno do botão principal, com base nivelada e símbolo reto.
- Textos, ícones ou explicações sobre o que a animação já mostra.
- Aparições dos vilões grandes, paradas ou subindo como um cartão. São pequenas, ancoradas no cenário e em primeiro plano.
- Confete no bônus da roleta antiga não volta; confete só na trinca.
- Gramado chapado e árvores de brinquedo no fundo.
- Trocar o King por outro modelo, cor ou pose para resolver posição.

O dono testa no celular. Print de computador não encerra o assunto: dizer "falta conferir no aparelho".
