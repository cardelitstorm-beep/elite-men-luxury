#!/usr/bin/env python3
"""Auditoria fail-closed do feed público MODAVO (Mercado Livre na fase 1)."""
import json, re, sys, math
from urllib.parse import urlsplit
from datetime import date
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CATALOG_PATH=ROOT/"public"/"catalogo-publico.json"
AFFILIATE_RE=re.compile(r"^https://meli\.la/[a-z0-9]+$",re.I)
LIST_RE=re.compile(r"^https://(www\.)?(mercadolivre\.com\.br|meli\.la)/[^\s]+$",re.I)
ALLOWED_CATEGORIES={"Colares e correntes","Pulseiras","Anéis","Pingentes","Kits e conjuntos","Acessórios"}
MIN_PRICE_BRL=80.0
MIN_COMMISSION_PERCENT=12.0

class ValidationError(ValueError): pass

def validate_product(p, ids=None, urls=None, external_ids=None):
    ids=ids if ids is not None else set()
    urls=urls if urls is not None else set()
    external_ids=external_ids if external_ids is not None else set()
    if not isinstance(p,dict): raise ValidationError("registro de oferta inválido")
    pid=str(p.get("id") or "").strip()
    if not pid or not str(p.get("title") or "").strip(): raise ValidationError("ID e título são obrigatórios")
    if pid in ids: raise ValidationError(f"ID duplicado: {pid}")
    ids.add(pid)
    if str(p.get("marketplace","mercado_livre")).lower()!="mercado_livre": raise ValidationError(f"{pid}: marketplace não habilitado nesta fase")
    if str(p.get("status") or "").lower()!="published": raise ValidationError(f"{pid}: status precisa ser published")
    if str(p.get("validation_status") or "").lower()!="approved": raise ValidationError(f"{pid}: aprovação comercial ausente")
    ext=str(p.get("external_id") or "").strip()
    if not re.fullmatch(r"MLB[0-9]+",ext,re.I): raise ValidationError(f"{pid}: ID externo MLB inválido")
    if ext in external_ids: raise ValidationError(f"{pid}: ID externo duplicado: {ext}")
    external_ids.add(ext)
    u=str(p.get("affiliate_url") or "").strip()
    if not AFFILIATE_RE.fullmatch(u): raise ValidationError(f"{pid}: link afiliado Mercado Livre inválido")
    if u in urls: raise ValidationError(f"{pid}: link afiliado duplicado")
    urls.add(u)
    if p.get("category") not in ALLOWED_CATEGORIES: raise ValidationError(f"{pid}: categoria inválida")
    try:
        price=float(p["price_brl"])
        commission=float(p["commission_percent"])
    except (KeyError,TypeError,ValueError):
        raise ValidationError(f"{pid}: preço e comissão são obrigatórios")
    if not math.isfinite(price) or not math.isfinite(commission): raise ValidationError(f"{pid}: preço ou comissão não finitos")
    if commission>100: raise ValidationError(f"{pid}: comissão acima de 100%")
    if price<MIN_PRICE_BRL: raise ValidationError(f"{pid}: preço abaixo de R$80")
    if commission<MIN_COMMISSION_PERCENT: raise ValidationError(f"{pid}: comissão abaixo de 12%")
    if not str(p.get("seller_name") or "").strip(): raise ValidationError(f"{pid}: vendedor não identificado")
    if p.get("seller_country")!="BR" or p.get("shipping_origin")!="BR":
        raise ValidationError(f"{pid}: vendedor e envio devem ser nacionais")
    rating=p.get("rating")
    if rating is not None:
        try: rating=float(rating)
        except (TypeError,ValueError): raise ValidationError(f"{pid}: avaliação inválida")
        if not math.isfinite(rating) or rating<0 or rating>5: raise ValidationError(f"{pid}: avaliação deve estar entre 0 e 5")
    if p.get("affiliate_link_verified") is not True: raise ValidationError(f"{pid}: link afiliado não verificado")
    evidence=urlsplit(str(p.get("evidence_url") or ""))
    if evidence.scheme!="https" or not evidence.netloc: raise ValidationError(f"{pid}: evidência HTTPS obrigatória")
    expiry=str(p.get("evidence_valid_until") or "")
    try: expiry_date=date.fromisoformat(expiry)
    except ValueError: raise ValidationError(f"{pid}: validade da evidência ausente ou inválida")
    if expiry_date<date.today(): raise ValidationError(f"{pid}: evidência vencida")
    snapshot=str(p.get("source_snapshot_hash") or "")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}",snapshot): raise ValidationError(f"{pid}: hash SHA-256 da captura inválido")
    for key,label in (("source_snapshot_hash","hash da captura"),("validation_version","versão da validação"),
                      ("validated_at","data da validação"),("validated_by","responsável pela validação"),
                      ("source_commit","commit de origem"),("source_branch","branch de origem"),("source_environment","ambiente de origem")):
        if not str(p.get(key) or "").strip(): raise ValidationError(f"{pid}: {label} obrigatório")
    image=urlsplit(str(p.get("image_url") or ""))
    if image.scheme!="https" or not image.netloc or not image.path: raise ValidationError(f"{pid}: foto real do anúncio com URL HTTPS obrigatória")
    return True

def validate_catalog(c):
    if not isinstance(c,dict) or c.get("schemaVersion")!=1: raise ValidationError("schemaVersion/catálogo inválido")
    if c.get("marketplace")!="mercado_livre": raise ValidationError("somente Mercado Livre habilitado nesta fase")
    lu=c.get("primary_list_url","")
    if lu and not LIST_RE.fullmatch(lu): raise ValidationError("primary_list_url não é URL oficial HTTPS")
    products=c.get("products")
    if not isinstance(products,list): raise ValidationError("products precisa ser uma lista")
    ids=set(); urls=set(); external_ids=set()
    for product in products: validate_product(product,ids,urls,external_ids)
    return len(products)

def main():
    try: count=validate_catalog(json.loads(CATALOG_PATH.read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError,ValidationError) as error:
        print(f"ERRO: {error}"); sys.exit(1)
    print(f"Catálogo MODAVO aprovado: {count} oferta(s).")
if __name__=="__main__": main()
