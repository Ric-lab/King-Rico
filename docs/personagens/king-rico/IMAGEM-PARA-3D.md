# Nova rota — imagem para 3D sem assinatura adicional

Pesquisa e verificação: 28/11/2026, Codex. **Nenhuma conversão iniciada ou cobrada.**

O dono não tem mais Meshy e não quer pagar outra assinatura. A reconstrução
procedural foi rejeitada. Não insistir, contratar serviço ou consumir créditos
pagos para avançar sem autorização explícita.

## Fonte única

`assets/king-rico/model-sheet/approved-front-v1.png`.
SHA-256 `4385857d4d2aac6c7981ee20ff0cb8835ad49559f38ce8e22f851ce40dfe8d4b`.
Não usar o render procedural, malha antiga ou uma nova geração de imagem.

## Opções encontradas e limitações reais

| Rota | Situação |
|---|---|
| [TRELLIS.2 — demo oficial Microsoft](https://huggingface.co/spaces/microsoft/TRELLIS.2) | Demo hospedado público; candidato a teste sem assinatura. Disponibilidade/cota/acesso efetivo ainda não validados. |
| [Hunyuan3D-2.1 — demo oficial Tencent](https://huggingface.co/spaces/tencent/Hunyuan3D-2.1) | Segunda opção hospedada; mesma limitação de disponibilidade/acesso. |
| TRELLIS.2 local | Não instalar nesta VM: [repositório oficial](https://github.com/microsoft/TRELLIS.2) pede GPU NVIDIA de pelo menos 24 GB. Nesta VM não há dispositivo NVIDIA exposto e há cerca de 9,7 GiB de RAM de sistema; RAM não substitui VRAM/CUDA. |
| Meshy | NÃO é a rota escolhida: dono não tem acesso e recusou assinatura. Pesquisa oficial: [100 créditos gratuitos/mês](https://docs.meshy.ai/en/webapp/pricing), Lite 10 créditos por geração; download grátis limitado a 10 modelos Meshy 6 Lite segundo [tabela](https://www.meshy.ai/pricing). Outros modelos/exportações podem exigir plano; não prometer uso gratuito da versão mais potente. |

URLs oficiais foram encontradas pela pesquisa; isso não significa que uma
geração tenha sido executada ou que o demo esteja aceitando tarefas agora.

Tentativa real em 28/11: leitura dos `/config` públicos de
`microsoft-trellis-2.hf.space` e `tencent-hunyuan3d-2-1.hf.space` falhou no proxy
da VM com **HTTP 403 Forbidden**, antes de qualquer upload. Não houve login,
upload, tarefa de GPU ou gasto. Não tentar contornar o bloqueio com proxies,
hosts alternativos, contas ou rotação de IP. Navegador autorizado/acesso normal
é a próxima dependência; os links podem ser abertos pelo dono ou colega.

## Teste mínimo quando houver acesso normal

1. Confirmar que o demo é gratuito para essa execução e está disponível. Se
   pedir pagamento, parar. Respeitar login/cotas/fila, sem repetir para contornar.
2. Usar o PNG mestre exato. Não ativar redesenho da referência. Não gerar vistas
   inventadas em lote nem gastar com texturização/auto-rig nesta primeira prova.
3. Registrar URL/provider, versão/modelo se expostos, seed/configuração, data,
   licença e custo exibidos. A licença precisa ser conferida antes de produção;
   disponibilidade gratuita do demo não resolve automaticamente direitos do output.
4. Fazer uma conversão e avaliar primeiro rosto e silhueta. Quando permitido,
   exportar geometria GLB/OBJ; guardar o original em art-source/, fora do build.
5. Importar no estúdio Blender existente; renderizar em cinza nas câmeras de
   conferência, sem usar textura para esconder anatomia. Comparar com o PNG.
6. Verificar cabeça/orelhas/tromba/presas/sorriso, encaixes, mãos e acessórios.
   Imagem única não determina costas nem topologia; não chamar o resultado de
   perfeito ou rigável só porque parece bom de frente.
7. Se a identidade não se sustentar, registrar e parar antes do rig. Se promissor,
   corrigir malha/retopologia, separar acessórios e só então animar/materializar.

O estúdio continua útil. Os controles/capa/cetro/coroa provisórios não autorizam
reusar o corpo rejeitado. Não aplicar modelo algum ao jogo até fidelidade e
deformações terem sido verificadas.

## Continuidade para Claude/Gemini/Codex

Bloqueio atual é acesso ao demo gratuito, não falta de outro script de Blender.
Não dizer que a geração está rodando. Não reutilizar automaticamente a API Meshy
do histórico. Compartilhar GLB, recibo de parâmetros e provas no GitHub quando
existirem; nunca apenas uma URL temporária do serviço.
