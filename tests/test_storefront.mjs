import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const html = await readFile(new URL("../index.html", import.meta.url), "utf8");

// API click contract: Worker requires both the central product ID and offer ID.
assert.match(html, /function track\(eventType, productId, offerId, pagePath\)/);
assert.match(html, /offer_id:\s*offerId\s*\|\|\s*null/);
assert.match(html, /data-product-click=.*data-offer-id=/);
assert.match(html, /track\('product_click',\s*link\.getAttribute\('data-product-click'\),\s*link\.getAttribute\('data-offer-id'\)\)/);
assert.match(html, /track\('page_view',\s*null,\s*null,\s*location\.pathname\)/);

// API returns offer id in id and central product id in product_id.
assert.match(html, /product_id:\s*String\(row\.product_id\s*\|\|\s*''\)/);
assert.match(html, /id:\s*String\(row\.id\)/);

// Render the actual numeric offer price instead of showing description as price.
assert.match(html, /price_brl:\s*row\.price_brl\s*==\s*null\s*\?\s*null\s*:\s*Number\(row\.price_brl\)/);
assert.match(html, /product\.price_brl\s*!=\s*null\s*\?\s*new Intl\.NumberFormat/);

console.log("OK: storefront sends product_id + offer_id and renders D1 price.");

assert.match(html, /new URLSearchParams\(location\.search\)\.get\('preview'\) === '1'/);
assert.match(html, /api\/preview\/products/);
assert.match(html, /VER DETALHES · EM VALIDAÇÃO/);
assert.match(html, /Preço informado na base:/);
assert.match(html, /RASCUNHO/);
assert.match(html, /row\.status === 'draft' && row\.validation_status === 'pending'/);
assert.match(html, /id="product-detail-dialog"/);
assert.match(html, /data-preview-detail/);
const deployedHtml = await readFile(new URL("../public/index.html", import.meta.url), "utf8");
assert.equal(deployedHtml, html, "O HTML testado deve ser o mesmo arquivo servido pelo Worker.");
console.log("OK: preview de staging exibe cards, detalhe local e bloqueia CTA comercial.");
