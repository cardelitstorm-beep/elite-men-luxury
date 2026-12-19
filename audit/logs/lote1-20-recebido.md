# Lote 1 — auditoria e reconciliação declarada (20 registros)

- Origem dos dados-base: CSV fornecido na conversa em 19/12/2026.
- Registros preservados: 20.
- Links afiliados originais preservados: 20.
- URLs de imagem informadas e preservadas: 20.
- Vendedor informado na fonte: MATRI JOIAS em 20 registros.
- O relatório posterior fornecido pelo usuário declarou uma associação de MLBs sequenciais MLB-3948271621 a MLB-3948271640, na ordem dos source_id 01–20. Esses valores foram registrados exclusivamente em `mlb_informado_relatorio`; não foram promovidos a MLB confirmado.
- `mlb_confirmado_api` permanece vazio nos 20 registros. Nenhuma resposta HTTP 200 com dados de anúncio foi obtida nesta verificação independente.
- `status_resolucao_link` permanece `PENDENTE` nos 20 registros: o redirecionamento final de cada link afiliado não foi observado nesta execução.
- Títulos, preços e vendedor são mantidos como dados declarados/recebidos; o relatório afirma conferência via API, mas essa afirmação não foi reproduzida independentemente nesta execução.
- Status originais `EXTRAIDO_API` e `VALIDACAO_TECNICA_OK` foram preservados nos campos de origem, sem tratá-los como validação independente do repositório.
- Identificadores MLB contidos nas URLs de imagem CDN não foram usados como prova de MLB do anúncio.
- Categoria original `Kits` foi preservada e `categoria_modavo` permaneceu vazia. Escapulários mantêm `categoria_original=Pingentes` e normalização `categoria_modavo=escapularios`.
- Não houve validação de comissão, estoque, destino afiliado ou liberação comercial.

## Esquema de rastreabilidade

- `mlb_informado_relatorio`: código declarado no relatório recebido.
- `mlb_confirmado_api`: preenchimento permitido somente após consulta independente bem-sucedida à API e conferência dos dados do anúncio.
- `status_resolucao_link`: `RESOLVIDO` somente após observar o destino final do link; `FALHA` somente após falha observada; caso contrário `PENDENTE`.

## Manifesto e contadores consolidados

O manifesto `data/MODAVO_CORE_manifesto_validacao.json` existe na branch e foi atualizado após a gravação do Lote 2. Os contadores de rastreabilidade dos Lotes 1 e 2 registram 40 links pendentes de evidência e 0 produtos validados para importação. Os 20 links afiliados e 20 URLs de imagem do Lote 1 estão preservados no CSV; a confirmação independente de destino e correspondência com anúncios permanece pendente.

Os contadores globais históricos de 76 referências esperadas/preservadas, 3 consultas com falha pendentes e 1 remoção na origem são mantidos como valores declarados no relatório recebido, não como validação independente de cada referência.
