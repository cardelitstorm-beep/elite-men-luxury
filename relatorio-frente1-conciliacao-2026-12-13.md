# MODAVO — Relatório atualizado de conciliação da Frente 1
Data da atualização: 2026-12-13
Site WordPress: 259724115
CPT: papafpro_product
Branch: modavo-rebrand

## Painel de progresso
- Conciliação dos 146 candidatos com PAP: 125/146 vinculados (85,6%); 21 sem vínculo PAP confirmado.
- Correção das divergências documentais: 16/16 links divergentes normalizados (100%).
- Identificação dos 154 registros na lixeira: 154/154 classificados por vínculo ao inventário ou a um registro publicado (100% de identificação; nenhuma exclusão/restauração executada).
- Identificação dos 21 candidatos sem vínculo: busca adicional por títulos na lixeira executada; nenhum vínculo PAP relevante foi confirmado. Resolução efetiva: 0/21.
- Lista comercial final: 0% concluída; zero aprovação definitiva de produção comprovada.

## Escopo e proteção
- Cruzados inventario.csv (146 linhas), auditoria.csv (146 linhas), 29 produtos publish, 3 drafts e 154 registros trash.
- Nenhum produto foi publicado, despublicado, restaurado ou excluído.
- Os arquivos-fonte inventario.csv e auditoria.csv foram preservados. Correções e conciliações estão em arquivos separados.

## Correções documentais
Foram identificadas 16 divergências de status entre inventário e auditoria.
- Inventário reconciliado: 4 status normalizados (Link 109; 213; 214; 215).
- Auditoria reconciliada: 13 status normalizados (Links 026, 109, 112, 114, 116, 128, 162, 166, 170, 175, 182, 196 e 197).
- O Link 109 aparece nos dois conjuntos; portanto, são 16 links distintos.
- As decisões comerciais e pendências não foram alteradas; apenas campos de status foram harmonizados.

## Conciliação PAP
- 29 registros publish: 28 associados ao inventário pela URL afiliada; PAP ID 64 (https://meli.la/13tLN2n) segue sem correspondência no inventário.
- 3 drafts: associados pelos slugs às referências de inventário 199, 146 e 200.
- 146 candidatos: 125 possuem vínculo PAP rastreável por URL, slug ou título exato; 21 permanecem sem vínculo PAP comprovado.
- Buscas adicionais por título dos 21 candidatos na lixeira não retornaram correspondências relevantes. Dois resultados parciais foram falsos positivos e não foram associados.
- Um status WordPress publish não representa aprovação comercial.
- Nos 29 publish: 19 decisões nao_aprovado; 4 pendencia_monitoravel; 5 liberados somente para teste com pendências; 1 sem correspondência. Zero aprovação definitiva para produção.

## Revisão individual dos 22 registros antes não conciliados
- 21 dos 22 possuem URL afiliada PAP que corresponde exatamente a uma URL do inventário.
- O registro PAP ID 70 contém https://meli.la/13tLN2n, o mesmo link do PAP ID 64 publicado, mas não há correspondência no inventário oficial. Classificado como cópia histórica relacionada ao PAP 64.
- Três pares de registros repetem a mesma URL:
  - PAP 68 e 128 — inventário 068.
  - PAP 97 e 146 — inventário 097.
  - PAP 99 e 144 — inventário 099.
- As 21 correspondências são referências a 18 IDs de inventário distintos; esses 18 IDs já estavam representados entre os 113 IDs únicos conciliados na primeira leitura. Portanto, a nova inspeção explicou registros históricos repetidos, sem aumentar a contagem de IDs únicos do inventário ligados à lixeira.
- Resultado: os 154 registros da lixeira estão identificados por relação com inventário ou PAP publicado. Não foram excluídos nem restaurados. A classificação de registros repetidos não autoriza exclusão automática.

## Auditoria da lixeira — contagem consolidada
- 154 registros consultados.
- 132 já estavam associados a inventário por slug ou título normalizado exato.
- 21 registros adicionais foram conciliados por URL afiliada exata; essas URLs apontam para IDs de inventário já representados entre os 113 IDs únicos.
- 1 registro adicional (PAP 70) associado ao PAP 64 publicado, fora do inventário.
- 113 IDs únicos de inventário aparecem associados aos registros da lixeira; há registros históricos repetidos.
- Não restaurar nem excluir sem verificar histórico, conteúdo, datas, relação com o catálogo e decisão comercial.

## Pendências objetivas
1. Resolver os 21 candidatos sem vínculo PAP: recuperar histórico de importação, URL original, slug ou referência de origem. Não criar novos cadastros para preencher lacunas.
2. Recuperar a URL e a identidade do Link 043.
3. Investigar o PAP ID 64 e decidir sua conciliação com o inventário, sem presumir que é produto aprovado.
4. Verificar individualmente os registros repetidos identificados e documentar se são duplicatas técnicas ou versões históricas.
5. Validar preço atual, comissão, vendedor, reputação, material, garantia, estoque e entrega antes de qualquer aprovação comercial.
6. Revisar campos próprios PAP de preço e avaliação: os campos de preço estavam vazios nos 29 publish na auditoria anterior; não foram preenchidos porque o preço de inventário não substitui confirmação de preço atual.

## Arquivos de trabalho
- inventario-reconciliado-2026-12-13.csv
- auditoria-reconciliada-2026-12-13.csv
- conciliacao-frente1-inventario-pap-2026-12-13.csv
- conciliacao-frente1-lixeira-pap-revisada-2026-12-13.csv
- investigacao-21-candidatos-sem-vinculo-pap-2026-12-13.csv

 
## Investigação complementar dos 21 candidatos — rodada 2
- A busca foi refeita diretamente no tipo PAP `papafpro_product`, cobrindo os status publish, draft, pending, private e trash.
- Cobertura por título: 21/21 candidatos pesquisados (100% da investigação por título).
- Cobertura por URL curta: 20/20 URLs existentes no inventário consultadas exatamente. Nenhuma gerou correspondência PAP exata; portanto, não foi confirmado vínculo PAP novo para esses 20 candidatos.
- Três resultados por semelhança de título foram rejeitados como falsos positivos por divergência do link afiliado:
  - Link 121 (`1dTjNnU`) versus PAP 74 (`33kBhKf`).
  - Link 162 (`2aGMr5X`) versus PAP 486 (`2RYKQKe`).
  - Link 214 (`1Eu3G6K`) versus PAP 90 (`13wDN3T`).
  Nenhum desses pares foi associado.
- Link 043: o histórico de conversa registra o envio de `https://meli.la/1y31wAx` em 09/12/2026 durante a conversa de registro do 043. A associação ao 043 foi feita pelo assistente, sem confirmação explícita do usuário; o destino do link não foi recuperado. A busca no PAP e no repositório não encontrou esse código. A comissão final registrada é 22%, após correção explícita do usuário de 32% para 22%. Produto, preço e vendedor não estão confirmados. Hipóteses de produto/preço/vendedor geradas anteriormente pelo assistente não são evidência.
- A URL `https://meli.la/33L5teK` é um registro separado: histórico do inventário ID 142, Corrente masculina Grumet 2,5 mm Rei18K, 60 cm, preço histórico R$161,50. No PAP atual, o ID 62 está publicado com essa URL; o ID 466 está na lixeira e contém a mesma URL no conteúdo. Isso não comprova relação com o Link 043. Ambos os registros foram preservados; nenhuma restauração, exclusão ou alteração de status foi feita.
- Resultado desta rodada: investigação de títulos e links disponíveis concluída; resolução dos vínculos dos 21 candidatos permanece 0/21 confirmada. Não foram criados produtos nem alterados status no PAP.
- Próxima ação específica do Link 043: validar se `1y31wAx` é de fato a URL daquele registro e, em seguida, recuperar o destino do anúncio. Até lá, manter identidade e produto em aberto.
