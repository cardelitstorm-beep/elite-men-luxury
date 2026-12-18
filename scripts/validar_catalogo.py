#!/usr/bin/env python3
"""Validação comercial independente do PAP para o catálogo público MODAVO."""
import json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CATALOG_PATH=ROOT/"public"/"catalogo-publico.json"
AFFILIATE_RE=re.compile(r"^https://meli\.la/[a-z0-9]+$",re.I)
LIST_RE=re.compile(r"^https://(www\.)?(mercadolivre\.com\.br|meli\.la)/[^\s]+$",re.I)
ALLOWED_CATEGORIES={"Colares e correntes","Pulseiras","Anéis","Pingentes","Kits e conjuntos","Acessórios"}
MIN_PRICE_BRL=80.0; MIN_COMMISSION_PERCENT=12.0; MIN_RATING=4.0
class ValidationError(ValueError): pass

def validate_product(p, ids=None, urls=None):
    ids=ids if ids is not None else set(); urls=urls if urls is not None else set()
    if not isinstance(p,dict): raise ValidationError("registro de produto inválido")
    pid=str(p.get("id") or "").strip()
    if not pid or not str(p.get("title") or "").strip(): raise ValidationError("ID e título são obrigatórios")
    if pid in ids: raise ValidationError(f"ID duplicado: {pid}")
    ids.add(pid)
    if str(p.get("marketplace","mercado_livre")).lower()!="mercado_livre": raise ValidationError(f"{pid}: marketplace não permitido")
    if str(p.get("status") or "").lower()!="published": raise ValidationError(f"{pid}: status precisa ser published")
    if str(p.get("validation_status") or "").lower()!="approved": raise ValidationError(f"{pid}: validação comercial não aprovada")
    u=str(p.get("affiliate_url") or "").strip()
    if not AFFILIATE_RE.fullmatch(u): raise ValidationError(f"{pid}: link afiliado Mercado Livre inválido")
    if u in urls: raise ValidationError(f"{pid}: link afiliado duplicado")
    urls.add(u)
    if p.get("category") not in ALLOWED_CATEGORIES: raise ValidationError(f"{pid}: categoria inválida")
    try: price=float(p["price_brl"]); commission=float(p["commission_percent"]); rating=float(p["rating"])
    except (KeyError,TypeError,ValueError): raise ValidationError(f"{pid}: preço, comissão e avaliação obrigatórios")
    if price<MIN_PRICE_BRL: raise ValidationError(f"{pid}: preço abaixo de R$80")
    if commission<MIN_COMMISSION_PERCENT: raise ValidationError(f"{pid}: comissão abaixo de 12%")
    if rating<MIN_RATING or rating>5: raise ValidationError(f"{pid}: avaliação deve estar entre 4 e 5")
    if not str(p.get("seller_name") or "").strip(): raise ValidationError(f"{pid}: vendedor não identificado")
    if p.get("seller_country")!="BR" or p.get("shipping_origin")!="BR": raise ValidationError(f"{pid}: vendedor e envio devem ser nacionais")
    for k,label in (("return_policy_verified","devolução"),("warranty_verified","garantia"),("affiliate_link_verified","link afiliado")):
        if p.get(k) is not True: raise ValidationError(f"{pid}: {label} não verificada")
    if not str(p.get("evidence_url") or "").startswith("https://"): raise ValidationError(f"{pid}: evidência HTTPS obrigatória")
    image=str(p.get("image_url") or "").strip()
    if image and not image.startswith("https://"): raise ValidationError(f"{pid}: imagem precisa usar HTTPS")
    return True

def validate_catalog(c):
    if not isinstance(c,dict) or c.get("schemaVersion")!=1: raise ValidationError("schemaVersion/catálogo inválido")
    if c.get("marketplace")!="mercado_livre": raise ValidationError("somente Mercado Livre habilitado")
    lu=c.get("primary_list_url","")
    if lu and not LIST_RE.fullmatch(lu): raise ValidationError("primary_list_url não é URL oficial HTTPS")
    products=c.get("products")
    if not isinstance(products,list): raise ValidationError("products precisa ser uma lista")
    ids=set(); urls=set()
    for p in products: validate_product(p,ids,urls)
    return len(products)

def main():
    try: count=validate_catalog(json.loads(CATALOG_PATH.read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError,ValidationError) as e:
        print(f"ERRO: {e}"); sys.exit(1)
    print(f"Catálogo MODAVO aprovado: {count} oferta(s).")
if __name__=="__main__": main()
