# Coleta autenticada do PAP — auditoria dos 29 publicados

Data da coleta: 2026-12-13  
Site: `259724115`  
Tipo de conteúdo: `papafpro_product`  
Fonte: WordPress.com MCP, operações `wpcom_content_types_list`, `wpcom_content_types_get`, `wpcom_content_items_list` e `wpcom_content_items_get`, com `context=edit`.  
Escopo: somente leitura. Nenhum registro foi alterado.

## Prova de acesso e escopo

- O PAP expôs o tipo `papafpro_product` na listagem de tipos.
- O tipo informa suporte a `custom-fields` e `editor`.
- A listagem autenticada com status `publish` retornou exatamente 29 itens em uma página.
- Os 29 itens foram consultados individualmente por ID com contexto `edit`, incluindo `content` e `meta`.
- A coleta foi feita diretamente no PAP; o CSV do GitHub não foi usado como fonte desses campos.

## Resultado consolidado

| Verificação | Resultado |
|---|---:|
| Produtos publicados consultados | 29/29 |
| Link afiliado presente no metadado `papafpro_affiliate_link` | 29/29 |
| Preço estruturado `papafpro_affiliate_price` vazio | 29/29 |
| Preço monetário encontrado no conteúdo do cartão | 29/29 |
| Flag `_modavo_publicacao_aprovada` igual a `false` | 29/29 |
| Rating PAP igual a zero | 26 |
| Rating PAP igual a cinco | 3 |
| SEO title vazio | 29/29 |
| SEO description vazia | 29/29 |
| Campos próprios de comissão ou vendedor nos metadados retornados | Nenhum |

**Interpretação:** o valor monetário extraído do conteúdo é o preço que o cartão está exibindo, não uma confirmação de preço atual no marketplace. Comissão e vendedor não podem ser considerados confirmados a partir do cadastro atual. Ratings iguais a cinco também não têm, nesta coleta, evidência de origem ou data; ratings zero significam ausência de nota registrada no campo, não avaliação negativa.

## Inventário lido ao vivo

| PAP ID | Produto | Preço no conteúdo | Rating PAP |
|---:|---|---:|---:|
| 100 | Corrente Tijolinho 1mm com Pingente Nossa Senhora Aparecida 60 cm | R$ 200,64 | 0 |
| 98 | Kit Cordão e Pulseira Lacraia 13mm em Moeda Antiga | R$ 141,55 | 0 |
| 94 | Medalha São Bento Dupla Face com Cordão 60 cm | R$ 369,90 | 0 |
| 93 | Corrente Masculina 5,5mm com Pingente Ferradura | R$ 180,67 | 0 |
| 92 | Dedeira Masculina Comendador Ajustável Banhada a Ouro 18K | R$ 139,99 | 0 |
| 91 | Corrente Masculina com Pingente Miguel Arcanjo 50 cm | R$ 230,40 | 0 |
| 90 | Corrente Masculina Minimalista 1mm com Cruz 70 cm | R$ 160,00 | 0 |
| 89 | Escapulário Masculino São Bento 60 cm Banhado a Ouro 18K | R$ 160,00 | 0 |
| 88 | Escapulário Masculino São Bento 50 cm Banhado a Ouro 18K | R$ 160,00 | 0 |
| 87 | Corrente Masculina com Pingente Banhada a Ouro 24K | R$ 199,99 | 0 |
| 86 | Kit Colar, Pulseira e Pingente 4mm Banhado a Ouro | R$ 169,19 | 0 |
| 85 | Escapulário Masculino São Jorge 60 cm Banhado a Ouro 18K | R$ 163,20 | 0 |
| 84 | Anel Masculino com Pedra Ônix Natural Banhado a Ouro | R$ 109,90 | 0 |
| 83 | Medalha São Bento Dupla Face com Cordão Baiano 60 cm | R$ 119,90 | 0 |
| 82 | Kit Corrente, Pulseira e Pingente Banhado a Ouro 18K | R$ 183,58 | 0 |
| 81 | Anel Masculino São Bento com Cruz Sagrada | R$ 112,80 | 0 |
| 80 | Kit Masculino Cordão e Pulseira Tijolinho 3mm | R$ 173,18 | 0 |
| 79 | Anel Masculino com Pedra Granada Vermelha Banhado a Ouro | R$ 121,07 | 0 |
| 78 | Escapulário Masculino Nossa Senhora e Jesus Banhado a Ouro 18K | R$ 128,90 | 0 |
| 77 | Pulseira Grumet 13mm em Moeda Antiga | R$ 142,00 | 0 |
| 76 | Pulseira Masculina Grumet Lacraia 13mm Banhada a Ouro 18K | R$ 125,10 | 0 |
| 75 | Pulseira Masculina Grumet Flat 4mm Banhada a Ouro 18K | R$ 113,05 | 0 |
| 74 | Kit Corrente e Pulseira com Pingente de Cruz | R$ 259,74 | 0 |
| 73 | Pulseira Masculina Grumet Dupla 13mm | R$ 125,00 | 0 |
| 72 | Pulseira Bracelete Fechado 10mm Banhado | R$ 126,40 | 0 |
| 63 | Escapulário Nossa Senhora Aparecida 60 cm Banhado a Ouro 18K | R$ 230,00 | 5 |
| 62 | Corrente Masculina Grumet 2,5mm 60 cm Banhada a Ouro 18K | R$ 161,50 | 5 |
| 61 | Corrente Masculina Grumet 2,5mm 50 cm Banhada a Ouro 18K | R$ 152,00 | 5 |
| 64 | Corrente Piastrine 2mm com Pingente Estrela de Davi | R$ 134,30 | 0 |

## Contrato de coleta reproduzível

A sequência autenticada a repetir em cada execução é:

1. Consultar `wpcom_content_types_list` e confirmar o slug `papafpro_product`.
2. Consultar `wpcom_content_types_get` para confirmar suporte a campos personalizados.
3. Listar todos os itens com `status=publish`, `context=edit`, paginação explícita e registrar `pagination.total` e `total_pages`.
4. Buscar cada ID por `wpcom_content_items_get`, `context=edit`, solicitando `id,title,status,modified,content,excerpt,meta`.
5. Preservar por item o ID PAP, título, status, modified, URL afiliada, preço estruturado, rating, flag de aprovação, SEO title/description e conteúdo original.
6. Extrair o preço do conteúdo em coluna separada, sem promovê-lo a preço confirmado.
7. Registrar a origem de cada evidência: PAP, anúncio do marketplace ou confirmação documental externa.
8. Produzir saída versionada com timestamp, contagem, erros de leitura e hash do snapshot.
9. Falha de leitura, campo ausente ou evidência sem origem deve resultar em pendência, nunca em aprovação.

## Limites e próximos passos técnicos

- Esta execução comprova que a sessão conectada consegue ler os registros do PAP com contexto de edição. Não comprova que um script externo possui credenciais ou acesso direto à API REST.
- A coleta reproduzível deve continuar usando a conexão autenticada do WordPress disponível no ambiente de execução, ou uma credencial de integração dedicada armazenada em segredo — nunca hardcoded no repositório.
- Não foi encontrada comissão nem vendedor nos metadados retornados. É necessário identificar onde o PAP armazena esses dados ou criar um contrato de evidência separado antes de validar esses critérios.
- A leitura não verificou preço atual, estoque, vendedor, reputação, origem nacional, garantia, devolução ou comissão no anúncio externo.
- Nenhum status, conteúdo, metadado, flag de aprovação, publicação ou item da lixeira foi alterado.
