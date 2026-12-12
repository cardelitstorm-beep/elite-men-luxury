# MODAVO — cruzamento PAP x GitHub — 12/12/2026

## Escopo e fontes verificadas
- WordPress staging: site 259724115, tipo de conteúdo `papafpro_product`.
- GitHub: branch `modavo-rebrand`.
- Arquivos comparados: `pap/papafpro-export.csv`, `inventario.csv`, `pap/triagem_historico_146_2026-12-12.csv`, `pap/papafpro-lote-01-rascunhos.csv` e `pap/liberacoes.csv`.
- Foram lidos os quatro produtos do PAP e seus campos editáveis disponíveis.

## Produtos já existentes no PAP — não duplicar

| ID PAP | URL afiliada | ID histórico GitHub | MLB | Resultado do cruzamento |
|---:|---|---:|---|---|
| 61 | https://meli.la/2Quito8 | 141 | MLB4731713227 | Correspondência confirmada. Inventário registra R$152,00 e comissão histórica de 32%; vendedor efetivo, material/banho, garantia e reclamações continuam pendentes. |
| 62 | https://meli.la/33L5teK | 142 | MLB4731726021 | Correspondência confirmada. Inventário registra R$161,50 e comissão histórica de 32%; vendedor efetivo, material/banho, garantia e reclamações continuam pendentes. |
| 63 | https://meli.la/1jVTRES | 144 | MLB4870716409 | Correspondência confirmada. Inventário registra R$230,00 e comissão histórica de 32%; vendedor efetivo, material/banho, garantia e reclamações continuam pendentes. |
| 64 | https://meli.la/13tLN2n | — | — | Sem correspondência por URL no inventário.csv nem na triagem de 146 linhas. Manter rascunho, não apagar nem duplicar; revisar origem e histórico separadamente. |

Os três primeiros produtos estão corretamente relacionados entre o PAP e o GitHub, mas **não estão liberados para publicação**: a triagem histórica os classifica como não aprovados/pendentes de auditoria. Os valores de preço e comissão são históricos e precisam de confirmação atual no painel de afiliados.

## Lote preparado no GitHub, ainda ausente do PAP

| ID histórico | URL | Produto | Preço histórico | Comissão registrada | Triagem |
|---:|---|---|---:|---:|---|
| 019 | https://meli.la/2ZpWs1U | Pulseira Grumet Lacraia 9 mm | R$169,49 | 22% | Passou na triagem rápida; pendências monitoráveis |
| 195 | https://meli.la/2twVDD5 | Pulseira Grumet Flat 6 mm | R$132,34 | 22% | Passou na triagem rápida; pendências monitoráveis |
| 201 | https://meli.la/1amkB44 | Kit corrente + pulseira + pingente | R$183,58 | 22% | Passou na triagem rápida; pendências monitoráveis |
| 207 | https://meli.la/33kBhKf | Kit corrente + pulseira + pingente cruz | R$259,74 | 22% | Passou na triagem rápida; pendências monitoráveis |

Esses quatro itens constam em `pap/papafpro-lote-01-rascunhos.csv`, mas ainda não têm ID PAP. O CSV é preparação de importação, não prova de importação concluída.

## Integridade dos dados e limitações encontradas
1. `pap/liberacoes.csv` contém somente o cabeçalho: zero liberações formais registradas.
2. O CSV de exportação PAP contém os quatro IDs 61–64, com preços e URLs de imagem vazios.
3. No WordPress, os quatro itens estão como `draft`, sem imagem destacada (`featured_media=0`). O conteúdo editável recuperado contém título, descrição e resumo.
4. O tipo `papafpro_product` declara suporte a título, editor, imagem destacada, resumo e autosave, mas não a `custom-fields`. Os campos específicos do PAP (preço, link, imagem externa, comissão etc.) não foram expostos pela interface REST consultada. Não alterar esses campos por tentativa nem presumir que o CSV os sincronizou.
5. O lote 01 ainda depende de atualização/validação dos dados atuais e do procedimento de importação do PAP. Não publicar nem importar até completar as verificações e registrar a liberação.
6. O inventário GitHub recuperado continua com 146 registros (145 URLs e um registro sem URL); isso não comprova recuperação de todos os quase 200 links mencionados.

## Próximas ações seguras
- Preservar os rascunhos PAP 61–64.
- Não reimportar os três produtos já correspondidos (141, 142, 144).
- Revisar a procedência do PAP 64 e localizar seu registro histórico correto, se existir.
- Confirmar preço, comissão, link afiliado, anúncio/MLB e imagem dos quatro itens do lote 01.
- Só então preencher `pap/liberacoes.csv` com os dados verificados e executar importação como rascunho.
- Manter a publicação pública bloqueada até autorização expressa.

