import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
const source = await readFile(new URL("../worker.js", import.meta.url), "utf8");
const { default: worker } = await import(`data:text/javascript;base64,${Buffer.from(source).toString("base64")}`);
const PRODUCT={id:41,seq_code:"R001",title:"Pulseira masculina de aço",category:"Pulseiras",price_brl:120,rating:4.8,review_count:20,image_url:"https://http2.mlstatic.com/produto.jpg",affiliate_url:"https://meli.la/abc123",listing_url:"https://produto.mercadolivre.com.br/MLB-123456789",ml_item_id:"MLB123456789",marketplace:"mercado_livre"};
function env({dbFails=false,allowedOrigins="",adminToken="test-token",duplicate=false,rows=[PRODUCT],product=PRODUCT}={}){
 const writes=[];
 return {ALLOWED_ORIGINS:allowedOrigins,ADMIN_TOKEN:adminToken,writes,DB:{prepare(sql){return{bind(...args){return{
  first:async()=>{if(dbFails)throw Error("db down");if(sql.includes("SELECT ci.id, ci.affiliate_url"))return product?{id:product.id,affiliate_url:product.affiliate_url}:null;if(sql.includes("SELECT id FROM conversion_events WHERE order_reference"))return duplicate?{id:2}:null;if(sql.includes("SELECT COUNT(*) FROM click_events"))return{clicks:0,conversions:0,confirmed_commission_brl:0};return{ok:1}},
  all:async()=>({results:rows}),run:async()=>{writes.push({sql,args});return{success:true}}
 };},first:async()=>{if(dbFails)throw Error("db down");return{ok:1}}}}},ASSETS:{fetch:async()=>new Response("asset")}};
}
async function call(path,opts={},e=env()){return worker.fetch(new Request("https://modavo.test"+path,{method:opts.method||"GET",headers:opts.headers||{},...(opts.body===undefined?{}:{body:opts.body})}),e);}
test("health reports D1 available",async()=>{const r=await call("/api/health");assert.equal(r.status,200);assert.deepEqual(await r.json(),{status:"ok",database:"D1"});});
test("health fails closed if D1 is unavailable",async()=>{assert.equal((await call("/api/health",{},env({dbFails:true}))).status,503);});
test("public catalog rejects other marketplaces and unknown categories",async()=>{assert.equal((await call("/api/products?marketplace=shopee")).status,400);assert.equal((await call("/api/products?category=Brincos")).status,400);});
test("public API does not expose individual affiliate URL",async()=>{const d=await (await call("/api/products")).json();assert.equal(d.products[0].id,"R001");assert.equal("affiliate_url" in d.products[0],false);});
test("/go logs click then redirects to the affiliate URL",async()=>{const e=env();const r=await call("/go/R001",{},e);assert.equal(r.status,302);assert.equal(r.headers.get("location"),PRODUCT.affiliate_url);assert.equal(e.writes.length,1);assert.match(e.writes[0].sql,/INSERT INTO click_events/);});
test("/go blocks unavailable product",async()=>{assert.equal((await call("/go/R001",{},env({product:null}))).status,404);});
test("click route rejects malformed JSON, null and arrays",async()=>{for(const body of ["{","null","[]"]){assert.equal((await call("/api/events/click",{method:"POST",headers:{"content-type":"application/json"},body})).status,400);}});
test("click route rejects empty id",async()=>{assert.equal((await call("/api/events/click",{method:"POST",headers:{"content-type":"application/json"},body:'{"id":" "}' })).status,400);});
test("click route records allowed product without exposing destination",async()=>{const e=env();const r=await call("/api/events/click",{method:"POST",headers:{"content-type":"application/json"},body:'{"id":"R001"}'},e);assert.equal(r.status,200);assert.deepEqual(await r.json(),{recorded:true});assert.equal(e.writes.length,1);});
test("conversion route requires admin auth",async()=>{assert.equal((await call("/api/admin/conversions",{method:"POST",headers:{"content-type":"application/json"},body:"{}"})).status,401);});
test("conversion route rejects malformed JSON, null and arrays",async()=>{for(const body of ["{","null","[]"]){assert.equal((await call("/api/admin/conversions",{method:"POST",headers:{authorization:"Bearer test-token","content-type":"application/json"},body})).status,400);}});
test("conversion route validates source and commission",async()=>{for(const body of [{item_id:41,confirmed:true,commission_brl:12,source:"unknown"},{item_id:41,commission_brl:-1,source:"manual"},{item_id:41,confirmed:true,commission_brl:null,source:"manual"}]){assert.equal((await call("/api/admin/conversions",{method:"POST",headers:{authorization:"Bearer test-token","content-type":"application/json"},body:JSON.stringify(body)})).status,400);}});
test("conversion route rejects duplicate order reference",async()=>{const r=await call("/api/admin/conversions",{method:"POST",headers:{authorization:"Bearer test-token","content-type":"application/json"},body:JSON.stringify({item_id:41,order_reference:"order-1",commission_brl:12,confirmed:true,source:"marketplace_report"})},env({duplicate:true}));assert.equal(r.status,409);});
test("conversion route accepts valid confirmed conversion",async()=>{const e=env();const r=await call("/api/admin/conversions",{method:"POST",headers:{authorization:"Bearer test-token","content-type":"application/json"},body:JSON.stringify({item_id:41,order_reference:"order-2",commission_brl:18.5,confirmed:true,source:"marketplace_report"})},e);assert.equal(r.status,201);assert.equal(e.writes.length,1);assert.equal(e.writes[0].args[3],"marketplace_report");});
test("admin metrics require authentication",async()=>{assert.equal((await call("/api/admin/metrics",{},env({adminToken:"secret"}))).status,401);});
test("CORS rejects unapproved origins and allows configured origins",async()=>{assert.equal((await call("/",{method:"OPTIONS",headers:{origin:"https://attacker.example"}},env({allowedOrigins:"https://modavo.example"}))).status,403);const r=await call("/",{method:"OPTIONS",headers:{origin:"https://modavo.example"}},env({allowedOrigins:"https://modavo.example"}));assert.equal(r.status,204);assert.equal(r.headers.get("access-control-allow-origin"),"https://modavo.example");});
test("unknown API routes return 404",async()=>{assert.equal((await call("/api/not-a-route")).status,404);});
