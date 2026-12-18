const json=(data,status=200)=>new Response(JSON.stringify(data),{status,headers:{"content-type":"application/json; charset=utf-8","cache-control":"no-store"}});
export default {async fetch(request,env){
 const url=new URL(request.url);
 if(url.pathname==="/api/health"){
  if(!env.DB)return json({service:"MODAVO",ok:false,databaseConfigured:false,databaseReady:false,error:"d1_binding_missing"},503);
  try{
   await env.DB.prepare("SELECT 1 AS ok").first();
   await env.DB.prepare("SELECT validation_status FROM marketplace_offers LIMIT 1").first();
   await env.DB.prepare("SELECT 1 FROM catalog_products LIMIT 1").first();
   await env.DB.prepare("SELECT enabled FROM marketplace_settings LIMIT 1").first();
   await env.DB.prepare("SELECT 1 FROM offer_validation_history LIMIT 1").first();
   await env.DB.prepare("SELECT 1 FROM storefront_events LIMIT 1").first();
   const settings=await env.DB.prepare("SELECT COUNT(*) AS total,SUM(CASE WHEN marketplace='mercado_livre' AND enabled=1 THEN 1 ELSE 0 END) AS ml_enabled,SUM(CASE WHEN marketplace IN ('shopee','amazon') AND enabled=0 THEN 1 ELSE 0 END) AS future_disabled FROM marketplace_settings WHERE marketplace IN ('mercado_livre','shopee','amazon')").first();
   if(settings?.total!==3||settings?.ml_enabled!==1||settings?.future_disabled!==2)return json({service:"MODAVO",ok:false,databaseConfigured:true,databaseReady:false,error:"marketplace_configuration_invalid"},503);
   return json({service:"MODAVO",ok:true,databaseConfigured:true,databaseReady:true,model:"central-products-marketplace-offers",marketplaces:{mercado_livre:"enabled",shopee:"disabled",amazon:"disabled"}});
  }catch{return json({service:"MODAVO",ok:false,databaseConfigured:true,databaseReady:false,error:"database_schema_unavailable"},503);}
 }
 if(url.pathname==="/api/products"&&request.method==="GET"){
  if(!env.DB)return json({error:"d1_binding_missing",products:[]},503);
  try{
   const result=await env.DB.prepare("SELECT o.id,p.id AS product_id,o.marketplace,COALESCE(o.title_override,p.title) AS title,p.description,p.category,o.affiliate_url,o.image_url,o.status,o.price_brl,o.commission_percent FROM marketplace_offers o INNER JOIN catalog_products p ON p.id=o.product_id INNER JOIN marketplace_settings ms ON ms.marketplace=o.marketplace WHERE o.status='published' AND o.validation_status='approved' AND ms.enabled=1 AND o.marketplace='mercado_livre' AND date(o.evidence_valid_until) IS NOT NULL AND date(o.evidence_valid_until)>=date('now') ORDER BY p.title COLLATE NOCASE").all();
   const setting=await env.DB.prepare("SELECT setting_value FROM site_settings WHERE setting_key='primary_list_url'").first();
   return json({products:result.results||[],primary_list_url:setting?.setting_value||""});
  }catch{return json({error:"catalog_unavailable",products:[]},503);}
 }
 if(url.pathname==="/api/preview/products"&&request.method==="GET"){
  if(env.MODAVO_PREVIEW_MODE!=="true")return json({error:"not_found"},404);
  if(!env.DB)return json({error:"d1_binding_missing",products:[]},503);
  try{
   const result=await env.DB.prepare("SELECT o.id,p.id AS product_id,o.marketplace,COALESCE(o.title_override,p.title) AS title,p.description,p.category,o.image_url,o.external_id,o.status,o.validation_status,o.price_brl FROM marketplace_offers o INNER JOIN catalog_products p ON p.id=o.product_id WHERE o.marketplace='mercado_livre' AND o.status='draft' AND o.validation_status='pending' ORDER BY p.title COLLATE NOCASE").all();
   return json({preview:true,products:result.results||[]});
  }catch{return json({error:"preview_catalog_unavailable",products:[]},503);}
 }
 if(url.pathname==="/api/events"&&request.method==="POST"){
  if(!env.DB)return json({accepted:false,stored:false,reason:"d1_binding_missing"},503);
  let event;try{event=await request.json();}catch{return json({error:"invalid_json"},400);}
  if(!new Set(["page_view","product_click"]).has(event.event_type))return json({error:"invalid_event_type"},400);
  const productId=typeof event.product_id==="string"?event.product_id.slice(0,80):null;
  const offerId=typeof event.offer_id==="string"?event.offer_id.slice(0,80):null;
  if(event.event_type==="product_click"){
   if(!productId||!offerId)return json({error:"product_and_offer_required"},400);
   try{
    const valid=await env.DB.prepare("SELECT 1 AS ok FROM marketplace_offers WHERE id=? AND product_id=? AND status='published' AND validation_status='approved' AND date(evidence_valid_until)>=date('now')").bind(offerId,productId).first();
    if(!valid)return json({error:"offer_not_public"},404);
   }catch{return json({error:"event_validation_failed"},503);}
  }
  const pagePath=typeof event.page_path==="string"&&event.page_path.startsWith("/")?event.page_path.slice(0,240):"/";
  const source=typeof event.source==="string"?event.source.slice(0,80):"storefront";
  try{await env.DB.prepare("INSERT INTO storefront_events(event_type,product_id,offer_id,source,page_path) VALUES(?,?,?,?,?)").bind(event.event_type,productId,offerId,source,pagePath).run();return json({accepted:true,stored:true},202);}
  catch{return json({accepted:false,stored:false,error:"event_storage_failed"},503);}
 }
 if(url.pathname.startsWith("/api/"))return json({error:"not_found"},404);
 return env.ASSETS.fetch(request);
}};
