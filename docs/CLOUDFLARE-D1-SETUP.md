# MODAVO — Cloudflare D1 setup

## Implemented in this repository
- D1 schema and migration `migrations/0001_init.sql`.
- Worker API in `worker.js` (health, approved catalog, click events, token-protected product/conversion writes and metrics).
- Static assets are served by the same Worker using the `ASSETS` binding.

## Required Cloudflare account steps (not performed from GitHub)
1. Create the D1 database named `modavo-db` in the Cloudflare dashboard (Workers & Pages → D1 SQL database), or run `npx wrangler d1 create modavo-db`.
2. Copy the actual database ID into `wrangler.jsonc`, replacing `REPLACE_WITH_CLOUDFLARE_D1_DATABASE_ID`.
3. Apply migrations: `npx wrangler d1 migrations apply modavo-db --remote`.
4. Set secret `ADMIN_TOKEN`: `npx wrangler secret put ADMIN_TOKEN`. Do not place this secret in source control.
5. Deploy using the existing Cloudflare project pipeline, then verify `/api/health` reports `{"status":"ok","database":"D1"}`.
6. Verify the Worker routes and D1 metrics with authorized test requests.

## Notes
- The public API exposes only products with `status=approved` by default.
- Product records are not seeded automatically: existing records must be reviewed and imported with their exact IDs and original/affiliate URLs preserved.
- Conversion and commission metrics are only factual when actual marketplace reports or validated manual records are entered. Click counts are site-side events, not Mercado Livre sales.
- The D1 database creation, ID replacement, secret configuration, migration application and deployment are Cloudflare-account actions; GitHub commits alone do not complete them.
