const JSON_HEADERS = {
  "content-type": "application/json; charset=utf-8",
  "cache-control": "no-store"
};
const CATEGORIES = new Set([
  "Correntes e cordões",
  "Pulseiras",
  "Anéis",
  "Pingentes e escapulários",
  "Braceletes"
]);
const MIN_COMMISSION = 12;
const MIN_PRICE_BRL = 80;

function json(body, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { ...JSON_HEADERS, ...extraHeaders }
  });
}
function withCors(request, env, response) {
  const origin = request.headers.get("Origin");
  const allowed = String(env.ALLOWED_ORIGINS || "")
    .split(",").map(v => v.trim()).filter(Boolean);
  const headers = new Headers(response.headers);
  if (origin && allowed.includes(origin)) {
    headers.set("access-control-allow-origin", origin);
    headers.set("vary", "Origin");
    headers.set("access-control-allow-methods", "GET,POST,OPTIONS");
    headers.set("access-control-allow-headers", "content-type,authorization");
  }
  return new Response(response.body, { status: response.status, headers });
}
function isAdmin(request, env) {
  const configured = env.ADMIN_TOKEN;
  const supplied = request.headers.get("authorization") || "";
  return Boolean(configured && supplied === `Bearer ${configured}`);
}
async function readJsonObject(request) {
  try {
    const body = await readJsonObject(request);
        if (!body) return withCors(request, env, json({ error: "Corpo JSON inválido." }, 400));
    return body && typeof body === "object" && !Array.isArray(body) ? body : null;
  } catch {
    return null;
  }
}
function validAffiliateUrl(value) {
  if (typeof value !== "string") return false;
  try {
    const url = new URL(value);
    return url.protocol === "https:" &&
      url.hostname.toLowerCase() === "meli.la" &&
      !url.username && !url.password &&
      /^\/[A-Za-z0-9]+\/?$/.test(url.pathname) &&
      !url.search && !url.hash;
  } catch { return false; }
}
function validListingUrl(value) {
  if (typeof value !== "string") return false;
  try {
    const url = new URL(value);
    return url.protocol === "https:" &&
      (url.hostname === "mercadolivre.com.br" ||
       url.hostname.endsWith(".mercadolivre.com.br")) &&
      !url.username && !url.password;
  } catch { return false; }
}
function validImageUrl(value) {
  if (typeof value !== "string") return false;
  try {
    const url = new URL(value);
    return url.protocol === "https:" && !url.username && !url.password;
  } catch { return false; }
}
function publicGateSql() {
  return `
    ci.publish_status = 'approved'
    AND ci.marketplace = 'mercado_livre'
    AND ci.ml_item_id IS NOT NULL AND TRIM(ci.ml_item_id) <> ''
    AND ci.listing_url LIKE 'https://%'
    AND ci.affiliate_url LIKE 'https://meli.la/%'
    AND ci.image_url LIKE 'https://%'
    AND ci.price_brl IS NOT NULL
    AND (ci.price_brl >= ? OR TRIM(COALESCE(ci.price_exception_ref, '')) <> '')
    AND ci.rating >= 4
    AND ci.stock > 0
    AND ci.commission_pct >= ?
    AND ci.commission_confirmed = 1
    AND TRIM(COALESCE(ci.commission_evidence_ref, '')) <> ''
    AND (SELECT la.is_verified FROM link_audits la
         WHERE la.item_id = ci.id AND la.source_url = ci.affiliate_url
         ORDER BY la.checked_at DESC, la.id DESC LIMIT 1) = 1
    AND (SELECT la.destination_type FROM link_audits la
         WHERE la.item_id = ci.id AND la.source_url = ci.affiliate_url
         ORDER BY la.checked_at DESC, la.id DESC LIMIT 1) = 'product'
    AND (SELECT la.resolved_url FROM link_audits la
         WHERE la.item_id = ci.id AND la.source_url = ci.affiliate_url
         ORDER BY la.checked_at DESC, la.id DESC LIMIT 1)
         LIKE 'https://%.mercadolivre.com.br/%'
    AND NOT EXISTS (
      SELECT 1 FROM catalog_items duplicate
      WHERE duplicate.ml_item_id = ci.ml_item_id
        AND duplicate.id <> ci.id
        AND duplicate.publish_status = 'approved'
    )
    AND ci.category IN ('Correntes e cordões','Pulseiras','Anéis','Pingentes e escapulários','Braceletes')
  `;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "OPTIONS") {
      const origin = request.headers.get("Origin");
      const allowed = String(env.ALLOWED_ORIGINS || "").split(",").map(v => v.trim()).filter(Boolean);
      if (origin && !allowed.includes(origin)) return json({ error: "Origin not allowed" }, 403);
      return withCors(request, env, new Response(null, { status: 204 }));
    }

    try {
      if (url.pathname === "/api/health" && request.method === "GET") {
        try {
          await env.DB.prepare("SELECT 1 AS ok").first();
          return withCors(request, env, json({ status: "ok", database: "D1" }));
        } catch {
          return withCors(request, env, json({ status: "unavailable", database: "D1" }, 503));
        }
      }

      if (url.pathname === "/api/products" && request.method === "GET") {
        const marketplace = url.searchParams.get("marketplace") || "mercado_livre";
        if (marketplace !== "mercado_livre") {
          return withCors(request, env, json({ error: "A vitrine está limitada ao Mercado Livre." }, 400));
        }
        const category = url.searchParams.get("category");
        if (category && !CATEGORIES.has(category)) {
          return withCors(request, env, json({ error: "Categoria inválida." }, 400));
        }
        let sql = `
          SELECT ci.seq_code AS id, ci.title, ci.category, ci.price_brl,
                 ci.rating, ci.review_count, ci.image_url, ci.affiliate_url,
                 ci.marketplace, ci.listing_url, ci.ml_item_id
          FROM catalog_items ci
          WHERE ${publicGateSql()}
        `;
        const values = [MIN_PRICE_BRL, MIN_COMMISSION];
        if (category) { sql += " AND ci.category = ?"; values.push(category); }
        sql += " ORDER BY ci.sales_rank ASC, ci.updated_at DESC LIMIT 200";
        const result = await env.DB.prepare(sql).bind(...values).all();
        const products = (result.results || [])
          .filter(p =>
            validAffiliateUrl(p.affiliate_url) &&
            validImageUrl(p.image_url) &&
            validListingUrl(p.listing_url) &&
            typeof p.ml_item_id === "string" && p.ml_item_id.trim() &&
            CATEGORIES.has(p.category) &&
            p.marketplace === "mercado_livre" &&
            typeof p.title === "string" && p.title.trim()
          )
          .map(p => ({
            id: p.id,
            title: p.title,
            category: p.category,
            price_brl: p.price_brl,
            rating: p.rating,
            review_count: p.review_count,
            image_url: p.image_url,
            marketplace: p.marketplace
          }));
        return withCors(request, env, json({ products }));
      }

      if (url.pathname.startsWith("/go/") && request.method === "GET") {
        let id = "";
        try { id = decodeURIComponent(url.pathname.slice(4)).trim(); } catch {}
        if (!id) return json({ error: "Oferta indisponível" }, 404);
        const sql = `
          SELECT ci.id, ci.affiliate_url
          FROM catalog_items ci
          WHERE ci.seq_code = ? AND ${publicGateSql()}
          LIMIT 1
        `;
        const product = await env.DB.prepare(sql)
          .bind(id, MIN_PRICE_BRL, MIN_COMMISSION).first();
        if (!product || !validAffiliateUrl(product.affiliate_url)) {
          return json({ error: "Oferta indisponível" }, 404);
        }
        await env.DB.prepare(
          "INSERT INTO click_events (item_id, referrer) VALUES (?, ?)"
        ).bind(product.id, request.headers.get("referer") || null).run();
        return new Response(null, {
          status: 302,
          headers: { "location": product.affiliate_url, "cache-control": "no-store" }
        });
      }

      if (url.pathname === "/api/events/click" && request.method === "POST") {
        const body = await readJsonObject(request);
        if (!body) return withCors(request, env, json({ error: "Corpo JSON inválido." }, 400));
        const id = typeof body.id === "string" ? body.id.trim() : "";
        if (!id) return withCors(request, env, json({ error: "id obrigatório" }, 400));
        const sql = `
          SELECT ci.id, ci.affiliate_url
          FROM catalog_items ci
          WHERE ci.seq_code = ? AND ${publicGateSql()}
          LIMIT 1
        `;
        const product = await env.DB.prepare(sql)
          .bind(id, MIN_PRICE_BRL, MIN_COMMISSION).first();
        if (!product || !validAffiliateUrl(product.affiliate_url)) {
          return withCors(request, env, json({ error: "Oferta indisponível" }, 404));
        }
        await env.DB.prepare(
          "INSERT INTO click_events (item_id, referrer) VALUES (?, ?)"
        ).bind(product.id, request.headers.get("referer") || null).run();
        return withCors(request, env, json({ recorded: true }));
      }

      if (url.pathname === "/api/admin/metrics" && request.method === "GET") {
        if (!isAdmin(request, env)) return withCors(request, env, json({ error: "Unauthorized" }, 401));
        const totals = await env.DB.prepare(`
          SELECT
            (SELECT COUNT(*) FROM click_events) AS clicks,
            (SELECT COUNT(*) FROM conversion_events) AS conversions,
            (SELECT COALESCE(SUM(commission_brl),0) FROM conversion_events WHERE confirmed=1) AS confirmed_commission_brl
        `).first();
        const products = await env.DB.prepare(`
          SELECT ci.seq_code AS id, ci.title, ci.category,
            (SELECT COUNT(*) FROM click_events ce WHERE ce.item_id=ci.id) AS clicks,
            (SELECT COUNT(*) FROM conversion_events ve WHERE ve.item_id=ci.id) AS conversions,
            (SELECT COALESCE(SUM(ve.commission_brl),0) FROM conversion_events ve
             WHERE ve.item_id=ci.id AND ve.confirmed=1) AS confirmed_commission_brl
          FROM catalog_items ci
          ORDER BY clicks DESC, ci.updated_at DESC LIMIT 200
        `).all();
        return withCors(request, env, json({ totals, products: products.results || [] }));
      }

      if (url.pathname === "/api/admin/conversions" && request.method === "POST") {
        if (!isAdmin(request, env)) return withCors(request, env, json({ error: "Unauthorized" }, 401));
        const body = await readJsonObject(request);
        if (!body) return withCors(request, env, json({ error: "Corpo JSON inválido." }, 400));
        const itemId = Number(body.item_id);
        const confirmed = body.confirmed === true;
        const commission = body.commission_brl == null ? null : Number(body.commission_brl);
        const source = typeof body.source === "string" && body.source.trim() ? body.source.trim() : "manual";
        const allowedSources = new Set(["manual", "marketplace_report", "api_import"]);
        const orderReference = typeof body.order_reference === "string" && body.order_reference.trim()
          ? body.order_reference.trim() : null;
        if (!Number.isInteger(itemId) || itemId <= 0 ||
            (commission !== null && (!Number.isFinite(commission) || commission < 0)) ||
            (confirmed && commission === null) || !allowedSources.has(source)) {
          return withCors(request, env, json({ error: "Dados de conversão inválidos." }, 400));
        }
        if (orderReference) {
          const existing = await env.DB.prepare(
            "SELECT id FROM conversion_events WHERE order_reference = ? LIMIT 1"
          ).bind(orderReference).first();
          if (existing) return withCors(request, env, json({ error: "Referência de pedido já registrada." }, 409));
        }
        await env.DB.prepare(
          "INSERT INTO conversion_events (item_id, order_reference, commission_brl, source, confirmed) VALUES (?, ?, ?, ?, ?)"
        ).bind(itemId, orderReference, commission, source, confirmed ? 1 : 0).run();
        return withCors(request, env, json({ recorded: true }, 201));
      }

      if (url.pathname.startsWith("/api/")) {
        return withCors(request, env, json({ error: "Not found" }, 404));
      }
      return env.ASSETS.fetch(request);
    } catch (error) {
      console.error("MODAVO Worker error", error);
      return withCors(request, env, json({ error: "Internal server error" }, 500));
    }
  }
};
