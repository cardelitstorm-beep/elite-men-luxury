const JSON_HEADERS = { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" };
const response = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: JSON_HEADERS });
const cors = (request, env, res) => {
  const origin = request.headers.get("Origin");
  const allowedOrigins = (env.ALLOWED_ORIGINS || "")
    .split(",")
    .map(value => value.trim())
    .filter(Boolean);
  const h = new Headers(res.headers);
  if (origin && allowedOrigins.includes(origin)) {
    h.set("access-control-allow-origin", origin);
    h.set("vary", "Origin");
  }
  h.set("access-control-allow-methods", "GET,POST,PUT,OPTIONS");
  h.set("access-control-allow-headers", "content-type,authorization");
  return new Response(res.body, { status: res.status, headers: h });
};
const isAdmin = (request, env) => {
  const token = env.ADMIN_TOKEN;
  return Boolean(token && request.headers.get("authorization") === `Bearer ${token}`);
};
const MARKETPLACES = new Set(["mercado_livre", "shopee", "amazon"]);

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "OPTIONS") return cors(request, env, new Response(null, { status: 204 }));
    try {
      if (url.pathname === "/api/health" && request.method === "GET") {
        const result = await env.MODAVO_DB.prepare("SELECT 1 AS ok").first();
        return cors(request, env, response({ status: result?.ok === 1 ? "ok" : "error", database: "D1" }, result?.ok === 1 ? 200 : 503));
      }

      if (url.pathname === "/api/products" && request.method === "GET") {
        const category = url.searchParams.get("category");
        const marketplace = url.searchParams.get("marketplace") || "mercado_livre";
        if (marketplace !== "mercado_livre") return cors(request, env, response({ error: "A vitrine pública está limitada ao Mercado Livre" }, 400));
        let query = "SELECT id, listing_id, title, category, price_brl, rating, review_count, sales_text, seller, stock, listing_url, affiliate_url, image_url, status, marketplace, commission_rate, commission_confirmed, notes, updated_at FROM products WHERE status = 'approved' AND marketplace = ?";
        const values = [marketplace];
        if (category) { query += " AND category = ?"; values.push(category); }
        query += " ORDER BY updated_at DESC LIMIT 200";
        const { results } = await env.MODAVO_DB.prepare(query).bind(...values).all();
        return cors(request, env, response({ products: results }));
      }

      if (url.pathname === "/api/events/click" && request.method === "POST") {
        const body = await request.json();
        if (typeof body.product_id !== "string" || !body.product_id.trim()) return cors(request, env, response({ error: "product_id obrigatório" }, 400));
        const product = await env.MODAVO_DB.prepare("SELECT id, affiliate_url FROM products WHERE id = ? AND status = 'approved' AND marketplace = 'mercado_livre'").bind(body.product_id).first();
        if (!product || !product.affiliate_url) return cors(request, env, response({ error: "Produto não encontrado, não aprovado ou sem link afiliado" }, 404));
        await env.MODAVO_DB.prepare("INSERT INTO click_events (product_id, referrer) VALUES (?, ?)").bind(product.id, request.headers.get("referer") || null).run();
        return cors(request, env, response({ recorded: true, destination: product.affiliate_url }));
      }

      if (url.pathname === "/api/admin/products" && ["POST","PUT"].includes(request.method)) {
        if (!isAdmin(request, env)) return cors(request, env, response({ error: "Unauthorized" }, 401));
        const p = await request.json();
        const required = ["id","title","category"];
        if (required.some(k => typeof p[k] !== "string" || !p[k].trim())) return cors(request, env, response({ error: "id, title e category são obrigatórios" }, 400));
        const marketplace = p.marketplace || p.source || "mercado_livre";
        if (!MARKETPLACES.has(marketplace)) return cors(request, env, response({ error: "marketplace deve ser mercado_livre, shopee ou amazon" }, 400));
        const status = p.status || "pending";
        if (!["pending", "approved", "paused", "rejected"].includes(status)) return cors(request, env, response({ error: "status inválido" }, 400));
        if (marketplace === "mercado_livre" && p.affiliate_url && !/^https:\/\/(meli\.la\/[a-z0-9]+|([a-z0-9-]+\.)?mercadolivre\.com\.br\/)/i.test(p.affiliate_url)) return cors(request, env, response({ error: "affiliate_url inválida para Mercado Livre" }, 400));
        const sql = `INSERT INTO products (id, listing_id, title, category, price_brl, rating, review_count, sales_text, seller, stock, listing_url, affiliate_url, image_url, status, source, marketplace, commission_rate, commission_confirmed, notes, updated_at)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
          ON CONFLICT(id) DO UPDATE SET listing_id=excluded.listing_id, title=excluded.title, category=excluded.category, price_brl=excluded.price_brl, rating=excluded.rating, review_count=excluded.review_count, sales_text=excluded.sales_text, seller=excluded.seller, stock=excluded.stock, listing_url=excluded.listing_url, affiliate_url=excluded.affiliate_url, image_url=excluded.image_url, status=excluded.status, source=excluded.source, marketplace=excluded.marketplace, commission_rate=excluded.commission_rate, commission_confirmed=excluded.commission_confirmed, notes=excluded.notes, updated_at=CURRENT_TIMESTAMP`;
        await env.MODAVO_DB.prepare(sql).bind(p.id,p.listing_id||null,p.title,p.category,p.price_brl??null,p.rating??null,p.review_count??null,p.sales_text??null,p.seller??null,p.stock??null,p.listing_url??null,p.affiliate_url??null,p.image_url??null,status,p.source||marketplace,marketplace,p.commission_rate??null,p.commission_confirmed?1:0,p.notes??null).run();
        return cors(request, env, response({ saved: true, id: p.id, marketplace }, 201));
      }

      if (url.pathname === "/api/admin/conversions" && request.method === "POST") {
        if (!isAdmin(request, env)) return cors(request, env, response({ error: "Unauthorized" }, 401));
        const v = await request.json();
        const marketplace = v.marketplace || "mercado_livre";
        if (!MARKETPLACES.has(marketplace)) return cors(request, env, response({ error: "marketplace deve ser mercado_livre, shopee ou amazon" }, 400));
        await env.MODAVO_DB.prepare("INSERT INTO conversion_events (product_id, order_reference, commission_brl, source, marketplace, confirmed) VALUES (?, ?, ?, ?, ?, ?)").bind(v.product_id||null,v.order_reference||null,v.commission_brl??null,v.source||"manual",marketplace,v.confirmed?1:0).run();
        return cors(request, env, response({ recorded: true, marketplace }, 201));
      }

      if (url.pathname === "/api/admin/metrics" && request.method === "GET") {
        if (!isAdmin(request, env)) return cors(request, env, response({ error: "Unauthorized" }, 401));
        const { results } = await env.MODAVO_DB.prepare("SELECT * FROM product_metrics ORDER BY clicks DESC LIMIT 200").all();
        const totals = await env.MODAVO_DB.prepare("SELECT (SELECT COUNT(*) FROM click_events) AS clicks, (SELECT COUNT(*) FROM conversion_events) AS conversions, (SELECT COALESCE(SUM(commission_brl),0) FROM conversion_events WHERE confirmed=1) AS confirmed_commission_brl").first();
        const { results: marketplaceTotals } = await env.MODAVO_DB.prepare("SELECT marketplace, COUNT(*) AS conversions, COALESCE(SUM(CASE WHEN confirmed=1 THEN commission_brl ELSE 0 END),0) AS confirmed_commission_brl FROM conversion_events GROUP BY marketplace ORDER BY marketplace").all();
        return cors(request, env, response({ totals, marketplace_totals: marketplaceTotals, products: results }));
      }

      if (url.pathname.startsWith("/api/")) return cors(request, env, response({ error: "Not found" }, 404));
      return env.ASSETS.fetch(request);
    } catch (error) {
      const rawRequestId = request.headers.get("cf-ray") || crypto.randomUUID();
      const requestId = rawRequestId.replace(/[^a-zA-Z0-9._-]/g, "").slice(0, 64) || crypto.randomUUID();
      return cors(request, env, response({
        error: "Internal error",
        detail: error instanceof Error ? error.message : "unknown",
        request_id: requestId
      }, 500));
    }
  }
};
