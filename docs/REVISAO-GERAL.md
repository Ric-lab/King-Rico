# King Rico · revisão de produto e engenharia

Referência de 15/12/2026. Prévia `6e9ed6b` e main `4deb0a6`. Recomendações para priorizar com o dono. A revisão cobre fontes, testes existentes, documentação, pacote local e amostras do Circus em Chromium. Não houve nova auditoria financeira, execução da suíte completa nem medição em celular físico.

## Antes de promover a próxima versão

1. **Validar a passagem da v7 para a v8 com a carteira real emulada.** A prévia está 65 commits à frente da main nessa comparação. As diferenças incluem `cloud/client-src.js`, motor, armazenamento e `firestore.rules`. A v8 passa a exigir trinca de roletas e retira o controle. Pages usa carteira fictícia. O workflow Firebase roda a suíte de regras, mas o da prévia não a executa. Rodar `npm run test:rules` no candidato antes da promoção e anexar o resultado à tarefa existente `t-rules-preexisting-v7-defense`. A main já recebeu uma correção do limite de expressões. A falha antiga do painel precisa de reconferência.
2. **Cobrir a troca de versão no meio do jogo.** Em `tests/integration.mjs` já há testes da trinca v8, banco e repetição. Acrescentar uma jornada começando na v7 com 4/5 roletas, trocando a aposta e completando a quinta na v8. Recarregar durante o bônus e abrir uma segunda aba. Conferir o banco das apostas, uma única coleta e o saldo final. Repetir com uma partida antiga já paga antes de retirar rotas.

## Próximo lote de experiência e desempenho

3. **Reduzir a espera até o primeiro giro.** Em 320 × 568, a abertura local até depois do presente diário registrou 204 entradas locais de navegação e recursos, 20.917.946 bytes de corpos descomprimidos. Babel sozinho somou 3.137.752 bytes. Esses valores não medem tráfego comprimido nem memória de textura. Medir o tempo até o botão responder em Android intermediário. Primeiro testar carregar visitantes do céu e aparições após a cena principal, antes do primeiro uso. Depois avaliar pré-compilar os templates que usam Babel. Conferir o primeiro giro e o disparo imediato pelo seletor.
4. **Dar prioridade visual a um personagem por vez.** Na captura de 390 × 844 o avião passou diretamente atrás da cabeça do Tucker pousado. Em `ui/park/circus-aaa-fx.js`, coordenar o visitante aéreo e o personagem quando os trajetos coincidem. Para o teste manual, dar preferência ao personagem. Conferir as três aparições, inclusive ao iniciar um giro no meio. Hoje esses controles não aparecem nos testes versionados.
5. **Melhorar a leitura em telas pequenas.** Em 320 × 568 o selo +1.000 encosta no topo dos rolos e os contadores inferiores têm pouco espaço para o texto. Testar uma pequena folga acima da máquina e números maiores dentro dos contadores. Verificar 0/5, 4/5, saldo longo, ganho e aposta máxima. Preservar o alcance do botão e as três linhas visíveis. Em 390 × 844, Enter, Espaço e clique já avançaram a aposta corretamente.
6. **Responder à mudança de movimento reduzido durante a partida.** Em `renderSky`, ativar a preferência interrompe o agendamento. O início só é configurado na instalação. Tratar a troca nos dois sentidos, limpar a aparição e redesenhar o cenário parado. Ao reativar, conferir que existe apenas um ciclo de animação.

## Manutenção e publicação

7. **Enxugar o pacote distribuído.** O build local ocupou 190 MiB em disco. `scripts/build.mjs` copia toda a pasta de assets, incluindo 74 MiB de modelos, 14 MiB de folhas de referência do King e 3 MiB de rascunhos dos símbolos. Inventariar rotas, referências dinâmicas e ferramentas de arte antes de excluir itens do pacote. Manter originais no repositório. Comparar o tamanho do artefato e verificar requisições com erro.
8. **Estabilizar os ajustes de layout.** Em `ui/park/spin-v7.css`, 93 linhas usam `!important` e a posição dos botões depende do texto em português de aria-label. Usar as classes existentes de mais e menos e consolidar as medidas compartilhadas com os contadores. Comparar capturas pequenas e altas antes de remover sobrescritas.
9. **Unificar o catálogo e o estado de cada versão.** O README abre com v6 e cedros. A seção histórica da economia ainda menciona main v6. O cliente da main consultada usa v7. `site/routes.json` mantém Circus e Penalty ativos, enquanto `tests/pages_preview_browser.py` ainda justifica Penalty pelo controle removido. Confirmar o destino dos acessos antigos e atualizar README, guia geral e painel juntos. Separar no topo de cada guia o estado ativo do histórico.

## Depois de estabilizar a slot

10. **Experimentar o parque como cofre lento.** Uma atração permanente, animada, com renda limitada enquanto o jogador está fora e coleta única. Mostrar preço, saldo que sobra e capacidade antes da compra. Observar se a pessoa entende a coleta e deseja a segunda atração. Só depois avaliar expansão e contratempos pontuais. Medir a emissão do parque separadamente do RTP dos giros, para entender a variação total do saldo.
