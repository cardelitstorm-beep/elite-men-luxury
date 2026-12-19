# MODAVO — Cloudflare D1 setup

## Marketplace model
The database supports three distinct marketplace origins:
- `mercado_livre`
- `shopee`
- `amazon`

Each product stores its marketplace separately from the ingestion/source note. Product IDs and original/affiliate URLs remain unchanged. Listing IDs are indexed together with marketplace so IDs from different marketplaces do not collide in lookup workflows. Click events remain linked to the exact product; conversion records also store marketplace for marketplace-level reporting.

## Implemented in this repository
- Initial D1 schema: `migrations/0001_init.sql`.
- Marketplace expansion migration: `migrations/0002_marketplaces.sql`.
- Worker API in `worker.js` (health, approved catalog, marketplace filtering, click events, token-protected product/conversion writes and metrics).
- Static assets are served by the same Worker using the `ASSETS` binding.

## Required Cloudflare account steps
1. Create the D1 database named `modavo-db` in Cloudflare (Workers & Pages → D1 SQL database), or run `npx wrangler d1 create modavo-db`.
2. Copy the actual database ID into `wrangler.jsonc`, replacing `REPLACE_WITH_CLOUDFLARE_D1_DATABASE_ID`.
3. Apply all pending migrations: `npx wrangler d1 migrations apply modavo-db --remote`.
4. Set secret `ADMIN_TOKEN` with `npx wrangler secret put ADMIN_TOKEN`. Do not put this secret in source control.
5. Deploy using the existing Cloudflare project pipeline, then verify `/api/health` reports `{"status":"ok","database":"D1"}`.
6. Verify the API and metrics using authorized test requests.

## API notes
- `GET /api/products?marketplace=mercado_livre` filters by marketplace. Accepted values are `mercado_livre`, `shopee`, and `amazon`.
- Product writes accept `marketplace`; omitted values default to `mercado_livre` for backward compatibility.
- Conversion writes accept `marketplace`; omitted values default to `mercado_livre` for backward compatibility.
- The public catalog exposes only `status=approved` by default.
- No product records are seeded automatically. Existing records must be reviewed and imported with exact IDs and original/affiliate URLs preserved.
- Conversion and commission metrics are factual only when actual marketplace reports or validated manual records are entered. Click counts are site-side events, not marketplace sales.
- D1 creation, database ID replacement, secret configuration, migration application and live verification require Cloudflare account actions.
