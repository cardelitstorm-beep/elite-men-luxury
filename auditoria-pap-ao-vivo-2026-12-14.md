# MODAVO — auditoria PAP ao vivo e fila de preparação
Data da consulta: 14/12/2026
Fonte operacional: WordPress/PAP Afiliados Pro, site 259724115, contexto edit.
Escopo: leitura; nenhum registro alterado.

## Resultado da auditoria dos 29 publicados
- 29/29 têm URL afiliada no meta `papafpro_affiliate_link`.
- 29/29 têm o meta estruturado `papafpro_affiliate_price` vazio. Os preços aparecem no HTML do conteúdo do cartão, mas não no campo estruturado de preço do PAP.
- 29/29 têm `papafpro_rating` preenchido com 0 ou 5; 26 estão em 0 e 3 estão em 5. A existência do valor 5 não foi tratada como prova de avaliação atual.
- 29/29 têm `jetpack_seo_html_title` e `advanced_seo_description` vazios na leitura atual.
- 29/29 têm `_modavo_publicacao_aprovada=false`.
- Comissão e vendedor efetivo não aparecem como campos próprios no conjunto de metadados PAP lido. O conteúdo público não é evidência de comissão nem de identidade do vendedor.

## Conclusão
A auditoria deve tratar o preço visível no conteúdo como dado não estruturado, e não como preço PAP validado. O campo de preço deve ser preenchido/validado no PAP somente após confirmar a origem e a atualidade do valor. Comissão e vendedor exigem evidência externa documentada; não podem ser inferidos do perfil afiliado nem de observações históricas.

## Correção do processo
O script `scripts/auditar_catalogo_seguro.py` permanece um auditor do CSV, não um conector PAP. Foi ajustado para não aceitar como vendedor confirmado valores como “vendedor efetivo não identificado”, “não confirmado” ou “perfil afiliado”. Para validar PAP, a coleta deve usar a leitura autenticada dos registros no WordPress/PAP e gerar uma exportação auditável; não há endpoint/API PAP↔GitHub confirmado nesta etapa.

## Candidatos preparados
Foram separados 3 candidatos com status “liberado para teste” ou “triagem comercial positiva” e sem PAP ID no arquivo de conciliação:
- 196 — Pulseira masculina banhada a ouro 24K com garantia.
- 197 — Pulseira de moeda antiga banhada a ouro 24K.
- 214 — Corrente masculina minimalista 1 mm com cruz banhada a ouro 18K.

Eles estão somente em uma fila documental de pré-validação. Nenhum cadastro foi criado. Nenhum item da lixeira foi restaurado. Os demais candidatos com status de teste/triagem já têm vínculo PAP registrado na conciliação, em geral com status na lixeira, e não foram preparados para novo cadastro para evitar duplicidade.

## Segurança operacional
Nenhum status, conteúdo comercial, preço, comissão, flag de aprovação, publicação ou item da lixeira foi alterado. Nenhuma aprovação comercial foi concedida.
