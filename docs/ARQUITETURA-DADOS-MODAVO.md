# Organização dos dados MODAVO

- `public/catalogo-publico.json` é o catálogo servido pelo bundle Cloudflare, pois `wrangler.jsonc` aponta para `./public`.
- O catálogo na raiz é espelho de compatibilidade; os dois devem permanecer byte a byte iguais.
- `public/index.html` é o HTML servido; o `index.html` da raiz será mantido sincronizado.
- `data/inventory/` guarda snapshots e bases de recebimento. `audit/logs/` guarda snapshots e relatórios de auditoria.
- `source_id` 01–50 identifica apenas a posição da base recebida; não é ID R nem `id_link` legado.
- Ausência de imagem, MLB ou vendedor não impede recebimento e reconciliação; impede apenas afirmar validação ou liberar publicação comercial.
- Links afiliados são preservados literalmente; nunca reconstruídos.
- O catálogo público só deve conter ofertas com evidência comercial suficiente. Itens em análise permanecem fora da vitrine.

## Limite do manifesto R001–R076

O seed legado da main contém 145 produtos e 144 IDs distintos no formato Rnnn, mas não contém o manifesto completo R001–R076. Os sete mapeamentos da PR #29 podem ser lidos do seed; não se atribui status aos IDs ausentes sem o manifesto-fonte.
