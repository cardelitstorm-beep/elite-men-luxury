# Protocolo de liberação rápida — ELITE MEN LUXURY

Data de implantação: 10/12/2026

## Objetivo
Reduzir o tempo de entrada de produtos no catálogo sem confundir dados preliminares com validação. A operação passa a usar uma triagem objetiva e acompanhamento diário por métricas.

## Requisitos obrigatórios para liberar um produto para teste
Um produto só recebe status **LIBERADO PARA TESTE** quando todos os itens abaixo estiverem comprovados:

1. **Fornecedor nacional:** anúncio com origem/expedição nacional confirmada. Excluir oferta internacional, importação ou origem não esclarecida.
2. **Sem duplicidade:** comparar URL afiliada, ID do anúncio/catálogo e produto/variação. A mesma URL ou o mesmo anúncio não pode entrar duas vezes; manter um registro canônico e apontar aliases.
3. **Boa reputação:** verificar reputação do vendedor efetivo e sinais do anúncio. Não confundir perfil afiliado com vendedor. Reprovar diante de padrão recorrente de reclamações relevantes.
4. **Comissão:** mínimo operacional de 12%, confirmada no painel de afiliados para aquele link/anúncio. Percentual histórico ou informado sem confirmação fica como pendente.
5. **Material:** composição e acabamento/banho compatíveis com a categoria, comprovados na ficha do anúncio ou documentação confiável. Para anéis e braceletes dourados, exigir comprovação explícita de banho/folheação a ouro; aparência dourada não basta.

Preço não será um bloqueio universal nesta fase: registrar o preço vigente e avaliar comissão em reais, competitividade e conversão durante o teste. Não presumir aprovação por nota alta, volume de vendas, título promocional ou comissão elevada.

## Estados operacionais
- **LIBERADO PARA TESTE:** todos os cinco requisitos comprovados.
- **PENDENTE:** falta evidência de um ou mais requisitos; não publicar.
- **REPROVADO:** duplicado sem valor adicional, internacional, reputação inadequada, comissão abaixo do mínimo ou material incompatível/não comprovável após verificação.
- **EM TESTE:** publicado após liberação, com métricas diárias.

## Métricas após publicação
Registrar por produto e por período: impressões (quando disponíveis), cliques, CTR, vendas, conversão, comissão gerada, comissão por clique, cancelamentos e devoluções. Revisar preço, criativo e posicionamento com base nos resultados. Pausar se houver deterioração de reputação, reclamação material relevante ou divergência entre oferta e produto recebido.

## Auditoria de partida da base em 10/12/2026
- Inventário: 92 linhas; deduplicar por URL e ID de anúncio antes de contar produtos únicos.
- Matriz de auditoria: 92 linhas.
- Produtos formalmente aprovados: 0.
- Comissão: 10 registros marcados como confirmada e 1 como sim; os demais estão pendentes, informados pelo usuário, parciais ou precisam reconfirmação.
- Material: 88 pendentes, 3 parciais e 1 vazio; nenhum registro aparece como material comprovado.
- Reputação/reclamações: 78 pendentes, 12 parciais, 1 parcial baseado em site próprio e 1 vazio; nenhum registro está marcado como plenamente validado.
- Entrega/origem: 1 registro contém alerta explícito de origem internacional; deve ser excluído da fila de liberação até reclassificação comprovada como nacional.
- Duplicidade conhecida: URL do Link 059/124 deve permanecer uma única vez.

**Decisão:** com a evidência atualmente registrada, nenhum dos 92 registros pode ser liberado ainda. A fila será processada em ordem de maior prontidão: primeiro os anúncios com comissão já confirmada, reputação identificável e evidência de material; os demais permanecem pendentes, sem bloquear a entrada de novos links na triagem.
