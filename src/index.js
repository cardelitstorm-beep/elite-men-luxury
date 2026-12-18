const json=(data,status=200)=>new Response(JSON.stringify(data),{status,headers:{"content-type":"application/json; charset=utf-8","cache-control":"no-store"}});
export default {async fetch(request,env){
 const url=new URL(request.url);
 if(url.pathname==="/api/health"){
  if(!env.DB)return json({service:"MODAVO",ok:false,databaseConfigured:false,databaseReady:false,error:"d1_binding_missing"},503);
  try{
   await env.DB.prepare("SELECT 1 AS ok").first();
   await env.DB.prepare("SELECT validation_status FROM products LIMIT 1").first();
   await env.DB.prepare("SELECT 1 FROM product_validation_history LIMIT 1").first();
   return json({service:"MODAVO",ok:true,databaseConfigured:true,databaseReady:true});
  }catch{return json({service:"MODAVO",ok:false,databaseConfigured:true,databaseReady:false,error:"database_schema_unavailable"},503);}
 }
 if(url.pathname==="/api/products"&&request.method==="GET"){
  if(!env.DB)return json({error:"d1_binding_missing",products:[]},503);
  try{
   const result=await env.DB.prepare("SELECT id,marketplace,title,description,category,affiliate_url,image_url,status FROM products WHERE status='published' AND validation_status='approved' AND marketplace='mercado_livre' ORDER BY featured DESC,title COLLATE NOCASE").all();
   const setting=await env.DB.prepare("SELECT setting_value FROM site_settings WHERE setting_key='primary_list_url'").first();
   return json({products:result.results||[],primary_list_url:setting?.setting_value||""});
  }catch{return json({error:"catalog_unavailable",products:[]},503);}
 }
 if(url.pathname==="/api/events"&&request.method==="POST"){
  if(!env.DB)return json({accepted:false,stored:false,reason:"d1_binding_missing"},503);
  let event;try{event=await request.json();}catch{return json({error:"invalid_json"},400);}
  if(!new Set(["page_view","product_click"]).has(event.event_type))return json({error:"invalid_event_type"},400);
  const productId=typeof event.product_id==="string"?event.product_id.slice(0,80):null;
  const pagePath=typeof event.page_path==="string"&&event.page_path.startsWith("/")?event.page_path.slice(0,240):"/";
  const source=typeof event.source==="string"?event.source.slice(0,80):"storefront";
  try{await env.DB.prepare("INSERT INTO events(event_type,product_id,source,page_path) VALUES(?,?,?,?)").bind(event.event_type,productId,source,pagePath).run();return json({accepted:true,stored:true},202);}
  catch{return json({accepted:false,stored:false,error:"event_storage_failed"},503);}
 }
 if(url.pathname.startsWith("/api/"))return json({error:"not_found"},404);
 return env.ASSETS.fetch(request);
}};
