# MODAVO — Ponte PAP para WooCommerce

Versão 1.0.0 — implementação isolada para revisão.

## Escopo
- Lê um único registro `papafpro_product` por vez.
- Cria um produto externo WooCommerce em `draft`.
- Preserva o link de afiliado como URL do produto externo.
- Reutiliza a imagem destacada já existente no WordPress; não baixa nem cria anexos.
- Usa SKU determinístico `PAP-{ID}`, metadados de origem e consulta de vínculo para idempotência.
- Reexecução atualiza o mesmo produto vinculado e força novamente o estado `draft`.
- Não altera nem publica o registro PAP.

## Pré-requisitos
- WordPress com o tipo `papafpro_product` registrado.
- WooCommerce ativo.
- Produto PAP com título, imagem destacada válida e link afiliado HTTPS `meli.la`.
- Link lido de `_modavo_affiliate_url` ou do marcador `<!-- MODAVO_AFILIADO: https://meli.la/... -->` no conteúdo.

## Aprovação de publicação
A sincronização sempre cria/atualiza como rascunho. Para impedir publicação manual ou por outro fluxo, o filtro verifica no PAP:
- `_modavo_publicacao_aprovada = 1`
- `verified_at` preenchido
- `evidence_ref` preenchido

Se qualquer condição falhar, a tentativa de publicar o produto WooCommerce vinculado é rebaixada para rascunho. O contrato usa os mesmos campos de evidência exigidos pelo validador do catálogo público. A instalação deve confirmar que o PAP grava esses três metadados no registro individual; não presumir que estejam presentes.

## Instalação controlada
1. Revisar o código e validar os nomes reais dos metadados no ambiente de homologação.
2. Instalar/ativar o plugin somente em staging.
3. Em Ferramentas → MODAVO — PAP → WooCommerce, informar um único ID PAP.
4. Conferir produto WooCommerce criado como rascunho, SKU, URL, imagem e descrição.
5. Repetir o mesmo ID: deve atualizar o mesmo produto, sem duplicar.
6. Testar tentativa de publicação sem aprovação e com aprovação/evidência.
7. Não habilitar sincronização em lote nem deploy em produção sem aprovação explícita.

## Limitações conhecidas
- Preço não é transferido: o esquema/meta de preço do PAP não foi confirmado e produtos externos podem ter preço exibido de modo diferente conforme tema/configuração.
- Categorias, atributos, variações, estoque e comissão não são sincronizados.
- O resolvedor existente grava `_modavo_affiliate_url` no PAP, mas os registros históricos podem usar outro campo ou marcador. O plugin recusa sincronizar se não localizar um link afiliado válido.
- A proteção de publicação cobre produtos WooCommerce com metadado de vínculo `_modavo_pap_id`; não é uma trava global para produtos não vinculados.
