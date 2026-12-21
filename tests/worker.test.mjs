import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const workerSource = await readFile(new URL("../worker.js", import.meta.url), "utf8");
const { default: worker } = await import(
  `data:text/javascript;base64,${Buffer.from(workerSource).toString("base64")}`
);

function makeEnv({ dbFails = false, allowedOrigins = "", adminToken = "" } = {}) {
  return {
    ALLOWED_ORIGINS: allowedOrigins,
    ADMIN_TOKEN: adminToken,
    DB: {
      prepare() {
        return {
          bind() {
            return {
              first: async () => {
                if (dbFails) throw new Error("database unavailable");
                return { clicks: 0, conversions: 0, confirmed_commission_brl: 0 };
              },
              all: async () => ({ results: [] }),
              run: async () => ({ success: true })
            };
          },
          first: async () => {
            if (dbFails) throw new Error("database unavailable");
            return { ok: 1 };
          }
        };
      }
    },
    ASSETS: { fetch: async () => new Response("asset") }
  };
}

async function call(path, { method = "GET", body, headers = {} } = {}, env = makeEnv()) {
  const request = new Request(`https://modavo.test${path}`, {
    method,
    headers,
    ...(body === undefined ? {} : { body })
  });
  return worker.fetch(request, env);
}

test("health reports the database as available", async () => {
  const response = await call("/api/health");
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), { status: "ok", database: "D1" });
});

test("health fails closed when the database is unavailable", async () => {
  const response = await call("/api/health", {}, makeEnv({ dbFails: true }));
  assert.equal(response.status, 503);
  assert.deepEqual(await response.json(), { status: "unavailable", database: "D1" });
});

test("public catalog rejects non-Mercado-Livre marketplaces", async () => {
  const response = await call("/api/products?marketplace=shopee");
  assert.equal(response.status, 400);
});

test("public catalog rejects unknown categories", async () => {
  const response = await call("/api/products?category=Brincos");
  assert.equal(response.status, 400);
});

test("click endpoint rejects malformed JSON with 400", async () => {
  const response = await call("/api/events/click", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: "{"
  });
  assert.equal(response.status, 400);
  assert.deepEqual(await response.json(), { error: "Corpo JSON inválido." });
});

test("click endpoint rejects JSON null and arrays with 400", async () => {
  for (const body of ["null", "[]"]) {
    const response = await call("/api/events/click", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body
    });
    assert.equal(response.status, 400);
  }
});

test("click endpoint rejects an empty product ID", async () => {
  const response = await call("/api/events/click", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ id: " " })
  });
  assert.equal(response.status, 400);
});

test("conversion endpoint rejects malformed JSON with 400", async () => {
  const response = await call("/api/admin/conversions", {
    method: "POST",
    headers: {
      authorization: "Bearer test-token",
      "content-type": "application/json"
    },
    body: "{"
  }, makeEnv({ adminToken: "test-token" }));
  assert.equal(response.status, 400);
  assert.deepEqual(await response.json(), { error: "Corpo JSON inválido." });
});

test("conversion endpoint rejects JSON null and arrays with 400", async () => {
  for (const body of ["null", "[]"]) {
    const response = await call("/api/admin/conversions", {
      method: "POST",
      headers: {
        authorization: "Bearer test-token",
        "content-type": "application/json"
      },
      body
    }, makeEnv({ adminToken: "test-token" }));
    assert.equal(response.status, 400);
  }
});

test("admin metrics require authentication", async () => {
  const response = await call("/api/admin/metrics");
  assert.equal(response.status, 401);
});

test("preflight rejects origins outside the allowlist", async () => {
  const response = await call("/", {
    method: "OPTIONS",
    headers: { origin: "https://attacker.example" }
  }, makeEnv({ allowedOrigins: "https://modavo.example" }));
  assert.equal(response.status, 403);
});

test("preflight returns CORS headers for an allowed origin", async () => {
  const response = await call("/", {
    method: "OPTIONS",
    headers: { origin: "https://modavo.example" }
  }, makeEnv({ allowedOrigins: "https://modavo.example" }));
  assert.equal(response.status, 204);
  assert.equal(response.headers.get("access-control-allow-origin"), "https://modavo.example");
});

test("unknown API routes return 404", async () => {
  const response = await call("/api/not-a-route");
  assert.equal(response.status, 404);
});
