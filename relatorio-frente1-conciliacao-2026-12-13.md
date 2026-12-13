# MODAVO — Relatório de conciliação da Frente 1
Data da auditoria: 2026-12-13
Site WordPress: 259724115
CPT: papafpro_product
Branch: modavo-rebrand

## Escopo e proteção
- Cruzados inventario.csv (146 linhas), auditoria.csv (146 linhas) e os registros PAP do WordPress.
- Consultados 29 produtos publish, 3 drafts e 154 registros trash.
- Nenhum produto foi publicado, despublicado, restaurado ou excluído nesta execução.
- Os arquivos-fonte inventario.csv e auditoria.csv foram preservados. Foram criadas cópias reconciliadas e relatórios separados.

## Correções documentais
Foram identificadas 16 divergências de status entre inventário e auditoria.
- Inventário reconciliado: 4 status normalizados (Link 109; 213; 214; 215).
- Auditoria reconciliada: 13 status normalizados (Links 026, 109, 112, 114, 116, 128, 162, 166, 170, 175, 182, 196 e 197).
- O Link 109 aparece nos dois conjuntos; portanto, são 16 links distintos, não 17.
- As decisões comerciais e pendências não foram alteradas; apenas os campos de status foram harmonizados com a decisão já registrada e com o inventário.

## Conciliação PAP
- 29 registros publish: 28 associados ao inventário pela URL afiliada; PAP ID 64 (https://meli.la/13tLN2n) segue sem correspondência.
- 3 drafts: associados pelos slugs às referências de inventário 199, 146 e 200.
- 146 candidatos no inventário: 125 possuem vínculo PAP rastreável por URL, slug ou título exato; 21 permanecem sem vínculo PAP comprovado.
- Um status WordPress publish não representa aprovação comercial.
- Nos 29 publish: 19 decisões nao_aprovado; 4 pendencia_monitoravel; 5 liberado_para_teste_com_pendencias_monitoraveis; 1 sem correspondência. Zero aprovação definitiva para produção.

## Auditoria da lixeira
- 154 registros consultados.
- 132 registros têm associação com algum ID de inventário (121 por slug + 11 por título exato normalizado).
- Essas 132 associações correspondem a 113 IDs de inventário únicos; há 19 ocorrências adicionais de entradas repetidas distribuídas por 15 IDs.
- 22 registros continuam sem conciliação segura. Não presumir que sejam duplicatas; preservar até verificar conteúdo, URL afiliada, histórico e datas.
- Não restaurar nem excluir nenhum registro nesta etapa.

## Pendências objetivas
1. Identificar o anúncio original do PAP ID 64.
2. Recuperar a URL e a identidade do Link 043; não associar a outro anúncio.
3. Conciliar individualmente os 22 itens da lixeira sem correspondência.
4. Verificar os 19 registros repetidos associados a 15 IDs de inventário e determinar quais são duplicatas reais.
5. Identificar a origem dos 21 candidatos sem vínculo PAP comprovado.
6. Validar preço, comissão, vendedor, reputação, material, garantia, estoque e entrega antes de qualquer aprovação comercial.
7. Revisar campos próprios PAP de preço e avaliação: os campos de preço estavam vazios nos 29 publish na auditoria anterior; não foram preenchidos porque o preço de inventário não substitui confirmação de preço atual.

## Arquivos de trabalho
- inventario-reconciliado-2026-12-13.csv
- auditoria-reconciliada-2026-12-13.csv
- conciliacao-frente1-inventario-pap-2026-12-13.csv
- conciliacao-frente1-lixeira-pap-2026-12-13.csv
