from __future__ import annotations
import argparse, csv, json, re, unicodedata
from collections import defaultdict
from pathlib import Path
from typing import Any
INV_REQUIRED_COLUMNS=["id_link","url_original","produto_identificado","preco_brl","comissao_percentual","vendedor","status","observacoes"]
AUD_REQUIRED_COLUMNS=["url","id_link","preco_minimo_ok","comissao_minima_confirmada","material_comprovado","reputacao_e_reclamacoes","descricao_e_fotos","entrega_e_prazo","status","decisao","pendencias"]
KNOWN_STATUSES={"em_analise","liberado_para_teste","aprovado_para_teste","triagem_comercial_positiva","duplicado_consolidado","excluido_comercial","aprovado_publicacao","bloqueado"}
PRICE_FLOOR_BRL=80.0
MLB_RE=re.compile(r"\bMLB\d+\b",re.I); MLBU_RE=re.compile(r"\bMLBU\d+\b",re.I); MELI_LA_RE=re.compile(r"https?://meli\.la/[A-Za-z0-9_-]+",re.I)
def strip_accents(v:str)->str:
 return "".join(c for c in unicodedata.normalize("NFKD",v) if not unicodedata.combining(c))
def normalize_status(raw:str|None)->tuple[str,bool]:
 s=re.sub(r"[\s\-]+","_",strip_accents((raw or "").strip().lower()))
 return (s,False) if s in KNOWN_STATUSES else ("status_nao_padronizado",True)
def validate_headers(fields:list[str]|None,required:list[str],label:str)->None:
 actual=[x.strip() for x in (fields or [])]; missing=[x for x in required if x not in actual]
 if missing: raise ValueError(f"Cabeçalhos obrigatórios ausentes em {label}: {', '.join(missing)}")
def parse_brl_number(raw:str|None)->tuple[float|None,str]:
 s=(raw or "").strip()
 if not s:return None,"ausente"
 if s.upper() in {"NAO_INFORMADO","PENDENTE","NULL","NONE","-"}:return None,"nao_informado"
 s=s.replace("R$","").replace("%","").replace(" ","")
 if "," in s and "." in s:s=s.replace(".","").replace(",",".")
 elif "," in s:s=s.replace(",",".")
 try:return float(s),"ok"
 except ValueError:return None,"invalido"
def extract_meli_links(*texts:str)->list[str]:
 out=[]
 for t in texts:
  for u in MELI_LA_RE.findall(t or ""):
   if u not in out:out.append(u)
 return out
def extract_identifiers(sources:dict[str,str])->dict[str,Any]:
 aa={};bb={}
 for origin,txt in sources.items():
  a=sorted({x.upper() for x in MLB_RE.findall(txt or "")});b=sorted({x.upper() for x in MLBU_RE.findall(txt or "")})
  if a:aa[origin]=a
  if b:bb[origin]=b
 all_a=sorted({x for v in aa.values() for x in v});all_b=sorted({x for v in bb.values() for x in v});conf=[]
 if len(all_a)>1:conf.append("MLB_CONFLICT:"+",".join(all_a))
 if len(all_b)>1:conf.append("MLBU_CONFLICT:"+",".join(all_b))
 return {"mlb":all_a[0] if len(all_a)==1 else None,"mlbs_detectados":all_a,"mlb_origens":aa,"mlbu":all_b[0] if len(all_b)==1 else None,"mlbus_detectados":all_b,"mlbu_origens":bb,"conflitos":conf}
def _read_grouped_rows(path:Path,required:list[str],label:str)->dict[str,list[dict[str,str]]]:
 with path.open(encoding="utf-8-sig",newline="") as f:
  reader=csv.DictReader(f);validate_headers(reader.fieldnames,required,label);g=defaultdict(list)
  for line,row in enumerate(reader,start=2):
   rid=(row.get("id_link") or "").strip();entry={c:(row.get(c) or "").strip() for c in (reader.fieldnames or [])};entry["_linha_csv"]=str(line);g[rid].append(entry)
  return dict(g)
def compare_urls(a:str,b:str)->str:
 if not a and not b:return "ausente"
 if a and b and a==b:return "coincidente"
 return "divergente"
URL_HEADERS=["id_modavo","url","papel_observado","origem_registro","destino_confirmado","afiliado_confirmado","evidencia","data_consulta"]
def write_urls_evidence(path:Path,ig:dict,ag:dict)->list[dict[str,str]]:
 rows=[];seen=set()
 def add(rid,url,origin):
  if not url:return
  key=(rid,url)
  if key in seen:
   for existing in rows:
    if (existing["id_modavo"],existing["url"])==key:
     origins=existing["origem_registro"].split("|")
     if origin not in origins:existing["origem_registro"] += "|"+origin
     return
  seen.add(key);rows.append({"id_modavo":rid,"url":url,"papel_observado":"NAO_CONFIRMADO","origem_registro":origin,"destino_confirmado":"DESTINO_NAO_CONFIRMADO","afiliado_confirmado":"PENDENTE_DE_VALIDACAO_AFILIADO","evidencia":"origem_historica_sem_validacao_ao_vivo","data_consulta":""})
 for rid in sorted(set(ig)|set(ag)):
  for inv in ig.get(rid,[]):
   add(rid,inv.get("url_original",""),"inventario.url_original")
   for url in extract_meli_links(inv.get("observacoes","")):add(rid,url,"inventario.observacoes")
  for aud in ag.get(rid,[]):
   add(rid,aud.get("url",""),"auditoria.url")
   for url in extract_meli_links(aud.get("pendencias","")):add(rid,url,"auditoria.pendencias")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=URL_HEADERS,delimiter=";");w.writeheader();w.writerows(rows)
 return rows
def reconcile_modavo_v2(inventario_path:Path,auditoria_path:Path,output_path:Path,urls_output_path:Path|None=None)->dict[str,Any]:
 ig=_read_grouped_rows(inventario_path,INV_REQUIRED_COLUMNS,"inventario.csv");ag=_read_grouped_rows(auditoria_path,AUD_REQUIRED_COLUMNS,"auditoria.csv");ids=sorted(set(ig)|set(ag))
 if urls_output_path is None: urls_output_path=output_path.with_name("urls_evidencia.csv")
 write_urls_evidence(urls_output_path,ig,ag)
 keys=["registros_processados","ids_duplicados_inventario","ids_duplicados_auditoria","ids_ausentes_em_um_dos_arquivos","urls_coincidentes","urls_divergentes","urls_ausentes","preco_abaixo_80","preco_ausente","comissao_ausente","comissao_nao_informada","comissao_invalida","comissao_historica_nao_confirmada","vendedor_ausente","titulo_ausente","status_nao_padronizado","conflitos_identificadores"]
 st={k:0 for k in keys};st["ids_unicos"]=len(ids);records=[];by_mlb=defaultdict(list)
 for rid in ids:
  ir=ig.get(rid,[]);ar=ag.get(rid,[])
  if len(ir)>1:st["ids_duplicados_inventario"]+=1
  if len(ar)>1:st["ids_duplicados_auditoria"]+=1
  if not ir or not ar:st["ids_ausentes_em_um_dos_arquivos"]+=1
  for ix in range(max(len(ir),len(ar),1)):
   inv=ir[ix] if ix<len(ir) else {};aud=ar[ix] if ix<len(ar) else {};ui=inv.get("url_original","");ua=aud.get("url","");us=compare_urls(ui,ua)
   st[{"coincidente":"urls_coincidentes","divergente":"urls_divergentes","ausente":"urls_ausentes"}[us]]+=1
   title=inv.get("produto_identificado","");seller=inv.get("vendedor","");obs=inv.get("observacoes","")
   price,ps=parse_brl_number(inv.get("preco_brl"));comm,cs=parse_brl_number(inv.get("comissao_percentual"));si,ni=normalize_status(inv.get("status",""));sa,na=normalize_status(aud.get("status",""))
   ident=extract_identifiers({"inventario.produto_identificado":title,"inventario.observacoes":obs,"inventario.url_original":ui,"auditoria.url":ua,"auditoria.pendencias":aud.get("pendencias","")})
   if ident["conflitos"]:st["conflitos_identificadores"]+=1
   alt=extract_meli_links(obs,aud.get("pendencias",""));links=[]
   for u in [ui,ua,*alt]:
    if u and u not in links:links.append(u)
   urls=links
   flags=[]
   if not ir:flags.append("AUSENTE_NO_INVENTARIO")
   if not ar:flags.append("AUSENTE_NA_AUDITORIA")
   if len(ir)>1:flags.append("ID_DUPLICADO_INVENTARIO")
   if len(ar)>1:flags.append("ID_DUPLICADO_AUDITORIA")
   if us=="divergente":flags.append("URL_DIVERGENTE")
   if us=="ausente":flags.append("URL_AUSENTE")
   if not title:flags.append("TITULO_AUSENTE");st["titulo_ausente"]+=1
   if not seller:flags.append("VENDEDOR_AUSENTE");st["vendedor_ausente"]+=1
   if price is None:flags.append("PRECO_AUSENTE");st["preco_ausente"]+=1
   elif price<PRICE_FLOOR_BRL:flags.append("PRECO_ABAIXO_80");st["preco_abaixo_80"]+=1
   if cs=="ausente":flags.append("COMISSAO_AUSENTE");st["comissao_ausente"]+=1
   elif cs=="nao_informado":flags.append("COMISSAO_NAO_INFORMADA");st["comissao_nao_informada"]+=1
   elif cs=="invalido":flags.append("COMISSAO_INVALIDA");st["comissao_invalida"]+=1
   elif cs=="ok":flags.append("COMISSAO_HISTORICA_NAO_CONFIRMADA");st["comissao_historica_nao_confirmada"]+=1
   if ni or na:flags.append("STATUS_NAO_PADRONIZADO");st["status_nao_padronizado"]+=1
   if inv.get("status") and aud.get("status") and si!=sa:flags.append("STATUS_DIVERGENTE")
   flags.extend(ident["conflitos"])
   rec={"id_link":rid,"ocorrencia":ix+1,"linha_inventario":int(inv["_linha_csv"]) if inv.get("_linha_csv") else None,"linha_auditoria":int(aud["_linha_csv"]) if aud.get("_linha_csv") else None,"url_comparacao":us,"url_original_inventario":ui or None,"url_auditoria":ua or None,"urls_preservadas_sem_papel":urls,"links_alternativos_historicos":alt,"produto_identificado":title or None,"preco_brl":price,"preco_estado":ps,"comissao_percentual":None,"comissao_percentual_historica":comm,"comissao_estado":"NAO_CONFIRMADO","vendedor":seller or None,"status_inventario_raw":inv.get("status",""),"status_inventario_norm":si,"status_auditoria_raw":aud.get("status",""),"status_auditoria_norm":sa,"observacoes_inventario":obs,"auditoria":{k:aud.get(k) or None for k in ["preco_minimo_ok","comissao_minima_confirmada","material_comprovado","reputacao_e_reclamacoes","descricao_e_fotos","entrega_e_prazo","decisao","pendencias"]},"identificadores":ident,"flags":flags,"public_publishable":False}
   records.append(rec);st["registros_processados"]+=1
   for mlb in ident["mlbs_detectados"]:by_mlb[mlb].append({"id_link":rid,"ocorrencia":ix+1,"urls_preservadas_sem_papel":urls,"status_inventario_raw":inv.get("status",""),"status_auditoria_raw":aud.get("status","")})
 manifest={"schema_version":"2.0","repository":"cardelitstorm-beep/elite-men-luxury","source_branch":"modavo-rebrand","public_publishable":False,"estatisticas":st,"duplicidades_por_mlb":{k:v for k,v in sorted(by_mlb.items()) if len(v)>1},"registros":records}
 output_path.parent.mkdir(parents=True,exist_ok=True);output_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8");return manifest
def main():
 p=argparse.ArgumentParser(description="Reconciliador MODAVO V2");p.add_argument("--inventario",type=Path,default=Path("inventario.csv"));p.add_argument("--auditoria",type=Path,default=Path("auditoria.csv"));p.add_argument("--output",type=Path,default=Path("manifesto_146.json"));p.add_argument("--urls-output",type=Path,default=Path("urls_evidencia.csv"));a=p.parse_args();reconcile_modavo_v2(a.inventario,a.auditoria,a.output,a.urls_output)
if __name__=="__main__":main()
