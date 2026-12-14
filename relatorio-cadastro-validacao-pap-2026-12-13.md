# MODAVO — Teste de cadastro e validação PAP
Data: 2026-12-13  
Ambiente: WordPress.com staging — site 259724115  
CPT: `papafpro_product`  
Branch de auditoria: `modavo-rebrand`

## Resultado da leitura integral do CPT
Consulta paginada com os seis status explícitos, 100 itens por página:
- Página 1: 100 registros — 29 `publish`, 3 `draft`, 68 `trash`.
- Página 2: 86 registros — 86 `trash`.
- Página 3: 0 registros.
- Total reconciliado: 186 registros = 29 publicados + 3 rascunhos + 154 na lixeira.

Nenhum status foi alterado. Nenhum registro foi restaurado ou excluído.

## Testes de integridade dos 32 registros ativos
Leitura individual via contexto `edit` de todos os 29 publicados e 3 rascunhos:
- ID, status e título: leitura concluída.
- Link afiliado: preenchido nos 32.
- Marketplace: `mercadolivre` nos 32.
- Imagem destacada: presente nos 32.
- Conteúdo e resumo: presentes nos 32.
- Preço estruturado em `papafpro_affiliate_price`: vazio nos 32.
- Nota em `papafpro_rating`: 3 registros com valor 5; 29 com valor 0.
- SEO title e SEO description individuais: vazios nos 32.
- Flag `_modavo_publicacao_aprovada`: `false` nos 32.

## Resultado dos testes
| Teste | Resultado |
|---|---|
| Paginação e reconciliação de status | PASSOU |
| Leitura individual dos 32 ativos | PASSOU |
| Link afiliado preenchido | PASSOU |
| Marketplace preenchido | PASSOU |
| Imagem destacada presente | PASSOU |
| Conteúdo e resumo presentes | PASSOU |
| Preço estruturado | FALHOU — 32/32 vazios |
| Nota estruturada | FALHOU — 29/32 zerados |
| SEO individual | FALHOU — 32/32 vazios |
| Aprovação comercial explícita | FALHOU — 32/32 false |

## Bloqueios e salvaguardas
1. Os 29 itens em `publish` não estão aprovados para a MODAVO: a flag de aprovação está `false`. Status WordPress não substitui validação comercial.
2. O preço não deve ser preenchido usando apenas valores históricos do CSV. Exige confirmação atual do anúncio.
3. Nota, comissão, vendedor, origem/envio, garantia/devolução e qualidade do material exigem evidência atual por produto. Campo ausente significa pendência, não aprovação.
4. Não alterar status, flag de aprovação, conteúdo comercial ou lixeira automaticamente.
5. Não liberar a Home fixa atual até validar a regra de exibição e testar o filtro de aprovação em ambiente controlado.

## Próximas implementações necessárias
- Validador automático por produto com resultado `aprovado`, `pendente` ou `reprovado`, sempre acompanhado de evidências e data de verificação.
- Chave de conciliação primária: URL afiliada normalizada; ID PAP como identificador técnico.
- Rotina PAP → GitHub somente leitura inicialmente: snapshot, diff e relatório de divergências, sem sobrescrever arquivos mestres.
- Escrita GitHub → PAP restrita a campos permitidos, com aprovação humana e releitura pós-gravação.
- Testes automatizados de duplicidade de URL, preço mínimo R$80, comissão individual confirmada >=12%, avaliação >=4,0, vendedor identificado, origem nacional, garantias/devolução e link válido.
- Testes de regressão para garantir que nenhum teste altere `status`, flag de aprovação, Home ou itens na lixeira.

## Limite desta execução
Este commit registra uma auditoria funcional real de leitura e integridade. Ainda não instala um serviço de sincronização contínua nem um validador executável no WordPress. A integração automática completa permanece pendente até implementação e testes de escrita controlada.
