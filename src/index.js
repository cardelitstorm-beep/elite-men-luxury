const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status,
  headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" }
});

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (url.pathname === "/api/health") {
      let databaseConfigured = Boolean(env.DB);
      let databaseReady = false;
      if (env.DB) {
        try {
          await env.DB.prepare("SELECT 1 AS ok").first();
          databaseReady = true;
        } catch (error) {
          return json({ service: "MODAVO", ok: false, databaseConfigured, databaseReady, error: "database_unavailable" }, 503);
        }
      }
      return json({ service: "MODAVO", ok: true, databaseConfigured, databaseReady });
    }

    if (url.pathname === "/api/products" && request.method === "GET") {
      if (env.DB) {
        try {
          const result = await env.DB.prepare(
            "SELECT id, marketplace, title, description, category, affiliate_url, image_url, status FROM products WHERE status = 'published' AND marketplace = 'mercado_livre' ORDER BY featured DESC, title COLLATE NOCASE"
          ).all();
          const setting = await env.DB.prepare("SELECT setting_value FROM site_settings WHERE setting_key = 'primary_list_url'").first();
          return json({ products: result.results || [], primary_list_url: setting?.setting_value || "" });
        } catch (error) {
          return json({ error: "catalog_unavailable" }, 503);
        }
      }
      const response = await env.ASSETS.fetch(new Request(new URL("/catalogo-publico.json", url), request));
      if (!response.ok) return json({ error: "catalog_unavailable" }, 503);
      return new Response(response.body, {
        headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" }
      });
    }

    if (url.pathname === "/api/events" && request.method === "POST") {
      if (!env.DB) return json({ accepted: false, stored: false, reason: "analytics_database_not_configured" }, 202);
      let event;
      try {
        event = await request.json();
      } catch {
        return json({ error: "invalid_json" }, 400);
      }
      const allowed = new Set(["page_view", "product_click"]);
      if (!allowed.has(event.event_type)) return json({ error: "invalid_event_type" }, 400);
      const productId = typeof event.product_id === "string" ? event.product_id.slice(0, 80) : null;
      const pagePath = typeof event.page_path === "string" && event.page_path.startsWith("/")
        ? event.page_path.slice(0, 240) : "/";
      const source = typeof event.source === "string" ? event.source.slice(0, 80) : "storefront";
      try {
        await env.DB.prepare(
          "INSERT INTO events (event_type, product_id, source, page_path) VALUES (?, ?, ?, ?)"
        ).bind(event.event_type, productId, source, pagePath).run();
        return json({ accepted: true, stored: true }, 202);
      } catch (error) {
        return json({ accepted: false, stored: false, error: "event_storage_failed" }, 503);
      }
    }

    if (url.pathname.startsWith("/api/")) return json({ error: "not_found" }, 404);
    return env.ASSETS.fetch(request);
  }
};
