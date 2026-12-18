import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const source = await readFile(new URL("../src/index.js", import.meta.url), "utf8");
const moduleUrl = "data:text/javascript;base64," + Buffer.from(source).toString("base64");
const { default: worker } = await import(moduleUrl);

const request = (path, init={}) => new Request("https://modavo.test" + path, init);
const staticAssets = { fetch: async () => new Response("static asset", {status:200}) };

for (const [path,init] of [
  ["/api/health",{}],
  ["/api/products",{}],
  ["/api/events",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({event_type:"page_view"})}]
]) {
  const response = await worker.fetch(request(path,init), {ASSETS:staticAssets});
  assert.equal(response.status,503, path + " must fail closed without D1");
}

const sqlCalls=[];
const db={
  prepare(sql) {
    sqlCalls.push(sql);
    return {
      first: async () => {
        if (sql.includes("COUNT(*) AS total")) return {total:3,ml_enabled:1,future_disabled:2};
        if (sql.includes("setting_value")) return {setting_value:"https://meli.la/2DAvARU"};
        return {ok:1};
      },
      all: async () => ({results: sql.includes("status='draft'") ? [{
        id:"ODRAFT",product_id:"PDRAFT",marketplace:"mercado_livre",title:"Corrente em staging",
        description:"",category:"Colares e correntes",image_url:null,external_id:"MLB1234567890",status:"draft",
        validation_status:"pending",price_brl:99
      }] : [{
        id:"O001",product_id:"P001",marketplace:"mercado_livre",title:"Corrente teste",
        description:"Descrição",category:"Colares e correntes",affiliate_url:"https://meli.la/abc123",
        image_url:null,status:"published",price_brl:99,commission_percent:12
      }]}),
      bind: (...args) => ({
        first: async () => ({ok:1}),
        run: async () => ({success:true, args})
      })
    };
  }
};
const env={DB:db,ASSETS:staticAssets};

let response=await worker.fetch(request("/api/health"),env);
assert.equal(response.status,200);
let payload=await response.json();
assert.equal(payload.databaseReady,true);
assert.equal(payload.marketplaces.shopee,"disabled");
assert.equal(payload.marketplaces.amazon,"disabled");

response=await worker.fetch(request("/api/products"),env);
assert.equal(response.status,200);
payload=await response.json();
assert.equal(payload.products[0].id,"O001");
assert.equal(payload.primary_list_url,"https://meli.la/2DAvARU");
const productQuery=sqlCalls.find(sql=>sql.includes("FROM marketplace_offers o"));
assert.ok(productQuery.includes("validation_status='approved'"));
assert.ok(productQuery.includes("ms.enabled=1"));
assert.ok(productQuery.includes("date(o.evidence_valid_until)>=date('now')"));


response=await worker.fetch(request("/api/preview/products"),env);
assert.equal(response.status,404,"preview drafts must be hidden outside staging");
response=await worker.fetch(request("/api/preview/products"),{...env,MODAVO_PREVIEW_MODE:"true"});
assert.equal(response.status,200);
payload=await response.json();
assert.equal(payload.preview,true);
assert.equal(payload.products[0].status,"draft");
assert.equal(payload.products[0].validation_status,"pending");
assert.equal(payload.products[0].id,"ODRAFT");
assert.equal(payload.products[0].external_id,"MLB1234567890");
assert.equal("affiliate_url" in payload.products[0],false,"preview must not expose affiliate URLs");
const previewQuery=sqlCalls.find(sql=>sql.includes("status='draft'"));
assert.ok(previewQuery.includes("validation_status='pending'"));

response=await worker.fetch(request("/api/events",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({event_type:"product_click",product_id:"P001",offer_id:"O001",page_path:"/",source:"test"})}),env);
assert.equal(response.status,202);
assert.equal((await response.json()).stored,true);
assert.ok(sqlCalls.some(sql=>sql.includes("INSERT INTO storefront_events")));

response=await worker.fetch(request("/api/events",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({event_type:"product_click"})}),env);
assert.equal(response.status,400);

response=await worker.fetch(request("/api/unknown"),env);
assert.equal(response.status,404);

console.log("OK: Worker API fail-closed, health, catálogo aprovado, evidência vigente, marketplaces e eventos.");
