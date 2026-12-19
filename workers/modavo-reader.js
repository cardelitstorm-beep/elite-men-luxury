import queue from "../data/inventory/fila_unica_leitura.json";

const ALLOWED_HOSTS = new Set([
  "meli.la",
  "mercadolivre.com.br",
  "www.mercadolivre.com.br",
  "mercadolibre.com",
  "www.mercadolibre.com",
  "mercadolibre.com.br",
  "www.mercadolibre.com.br",
  "produto.mercadolivre.com.br",
  "www.mercadolivre.com",
  "mlb.com",
  "www.mlb.com"
]);
const REDIRECT_CODES = new Set([301, 302, 303, 307, 308]);
const MAX_REDIRECTS = 8;
const MAX_BATCH = 5;

function json(data, status = 200) {
  return new Response(JSON.stringify(data, null, 2), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" }
  });
}
function isAllowed(url) {
  return url.protocol === "https:" && ALLOWED_HOSTS.has(url.hostname.toLowerCase());
}
function extractMlb(url) {
  const match = url.match(/(?:^|[^A-Z0-9])(MLB)-?(\d{6,})(?=$|[^0-9])/i);
  return match ? `MLB${match[2]}`.toUpperCase() : null;
}
async function resolveAffiliateLink(original) {
  let current = new URL(original);
  if (!isAllowed(current)) return { status: "FALHA", reason: "HOST_INICIAL_NAO_PERMITIDO" };
  for (let hop = 0; hop <= MAX_REDIRECTS; hop++) {
    let response;
    try {
      response = await fetch(current.toString(), {
        method: "GET",
        redirect: "manual",
        headers: { "user-agent": "MODAVO-Core-Reader/1.0 (+public catalog validation)" },
        signal: AbortSignal.timeout(12000)
      });
    } catch (error) {
      return { status: "FALHA", reason: "ERRO_REDE", detail: String(error).slice(0, 240) };
    }
    if ([403, 429, 451].includes(response.status)) {
      return { status: "BLOQUEIO", http_status: response.status, final_url: current.toString() };
    }
    if (REDIRECT_CODES.has(response.status)) {
      const location = response.headers.get("location");
      if (!location) return { status: "FALHA", reason: "REDIRECT_SEM_LOCATION", http_status: response.status };
      const next = new URL(location, current);
      if (!isAllowed(next)) return { status: "FALHA", reason: "REDIRECT_PARA_HOST_NAO_PERMITIDO", final_url: next.toString() };
      current = next;
      continue;
    }
    if (!response.ok) {
      return { status: response.status === 401 || response.status === 403 ? "BLOQUEIO" : "FALHA", http_status: response.status, final_url: current.toString() };
    }
    return { status: "RESOLVIDO", http_status: response.status, final_url: current.toString() };
  }
  return { status: "FALHA", reason: "LIMITE_DE_REDIRECTS_EXCEDIDO" };
}
async function saveResult(record, result, env) {
  if (env.RESULTS_KV) {
    await env.RESULTS_KV.put(`read:${record.source_id || record.affiliate_link}`, JSON.stringify(result));
    result.persistido_kv = true;
  } else {
    result.persistido_kv = false;
  }
  return result;
}
async function readOne(record, env) {
  const resolved = await resolveAffiliateLink(record.affiliate_link);
  const result = {
    source_id: record.source_id,
    modavo_id: record.modavo_id,
    affiliate_link: record.affiliate_link,
    read_at: new Date().toISOString(),
    status_resolucao: resolved.status,
    final_url: resolved.final_url || null,
    mlb_confirmado: null,
    dados_api: null,
    reason: resolved.reason || null,
    http_status: resolved.http_status || null
  };
  if (resolved.status !== "RESOLVIDO") return saveResult(record, result, env);
  const mlb = extractMlb(resolved.final_url);
  if (!mlb) {
    result.status_resolucao = "FALHA";
    result.reason = "MLB_NAO_ENCONTRADO_NA_URL_FINAL";
    return saveResult(record, result, env);
  }
  result.mlb_confirmado = mlb;
  let apiResponse;
  try {
    apiResponse = await fetch(`https://api.mercadolibre.com/items/${mlb}`, {
      headers: { "accept": "application/json", "user-agent": "MODAVO-Core-Reader/1.0" },
      signal: AbortSignal.timeout(12000)
    });
  } catch (error) {
    result.status_resolucao = "FALHA";
    result.reason = "ERRO_API_PUBLICA";
    result.api_error = String(error).slice(0, 240);
    return saveResult(record, result, env);
  }
  if ([403, 429, 451].includes(apiResponse.status)) {
    result.status_resolucao = "BLOQUEIO";
    result.http_status = apiResponse.status;
    result.reason = "API_PUBLICA_BLOQUEOU";
    return saveResult(record, result, env);
  }
  if (!apiResponse.ok) {
    result.status_resolucao = "FALHA";
    result.http_status = apiResponse.status;
    result.reason = "API_PUBLICA_RETORNOU_ERRO";
    return saveResult(record, result, env);
  }
  const item = await apiResponse.json();
  result.dados_api = {
    id: item.id || null,
    title: item.title || null,
    price: item.price ?? null,
    currency_id: item.currency_id || null,
    available_quantity: item.available_quantity ?? null,
    status: item.status || null,
    seller_id: item.seller_id ?? null,
    thumbnail: item.thumbnail || null,
    pictures: Array.isArray(item.pictures) ? item.pictures.map(p => p.secure_url || p.url).filter(Boolean) : [],
    permalink: item.permalink || null,
    last_updated: item.last_updated || null
  };
  result.status_resolucao = "SUCESSO";
  return saveResult(record, result, env);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/reader/status" && request.method === "GET") {
      const summary = {
        total: queue.individual_links.length,
        processed: 0,
        pending: queue.individual_links.length,
        sucesso: 0,
        falha: 0,
        bloqueio: 0
      };
      if (env.RESULTS_KV) {
        let cursor;
        do {
          const page = await env.RESULTS_KV.list({ prefix: "read:", limit: 1000, cursor });
          for (const key of page.keys) {
            const saved = await env.RESULTS_KV.get(key.name, { type: "json" });
            if (!saved || !saved.status_resolucao) continue;
            summary.processed++;
            if (saved.status_resolucao === "SUCESSO") summary.sucesso++;
            else if (saved.status_resolucao === "FALHA") summary.falha++;
            else if (saved.status_resolucao === "BLOQUEIO") summary.bloqueio++;
          }
          cursor = page.list_complete ? undefined : page.cursor;
        } while (cursor);
        summary.pending = Math.max(0, summary.total - summary.processed);
      }
      return json({
        project: "MODAVO_CORE",
        queue_total: summary.total,
        queue_pending: summary.pending,
        queue_processed: summary.processed,
        counts: { sucesso: summary.sucesso, falha: summary.falha, bloqueio: summary.bloqueio },
        max_batch: MAX_BATCH,
        storage_configured: Boolean(env.RESULTS_KV),
        execution_enabled: Boolean(env.READER_TOKEN)
      });
    }
    if (url.pathname === "/api/reader/run" && request.method === "POST") {
      if (!env.READER_TOKEN) return json({ error: "READER_TOKEN_NAO_CONFIGURADO" }, 503);
      if (request.headers.get("authorization") !== `Bearer ${env.READER_TOKEN}`) {
        return json({ error: "NAO_AUTORIZADO" }, 401);
      }
      let body;
      try { body = await request.json(); } catch { return json({ error: "JSON_INVALIDO" }, 400); }
      const cursor = Number.isInteger(body.cursor) && body.cursor >= 0 ? body.cursor : 0;
      const batchSize = Number.isInteger(body.batch_size) ? Math.min(MAX_BATCH, Math.max(1, body.batch_size)) : 1;
      if (cursor >= queue.individual_links.length) return json({ done: true, cursor, total: queue.individual_links.length, results: [] });
      const batch = queue.individual_links.slice(cursor, cursor + batchSize);
      const results = [];
      for (const record of batch) results.push(await readOne(record, env));
      const nextCursor = cursor + batch.length;
      return json({
        done: nextCursor >= queue.individual_links.length,
        cursor,
        next_cursor: nextCursor,
        total: queue.individual_links.length,
        processed: results.length,
        counts: {
          sucesso: results.filter(x => x.status_resolucao === "SUCESSO").length,
          falha: results.filter(x => x.status_resolucao === "FALHA").length,
          bloqueio: results.filter(x => x.status_resolucao === "BLOQUEIO").length
        },
        results
      });
    }
    if (env.ASSETS) return env.ASSETS.fetch(request);
    return new Response("Not found", { status: 404 });
  }
};
