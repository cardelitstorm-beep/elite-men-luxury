import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from validar_catalogo import validate_product,validate_catalog,ValidationError

def good():
 return {
  "id":"O001","external_id":"MLB1234567890","title":"Corrente teste",
  "marketplace":"mercado_livre","status":"published","validation_status":"approved",
  "affiliate_url":"https://meli.la/abc123","category":"Correntes e colares",
  "price_brl":89.9,"commission_percent":12,"rating":4.5,
  "seller_name":"Loja Teste","seller_country":"BR","shipping_origin":"BR",
  "affiliate_link_verified":True,"evidence_url":"https://example.com/evidence",
  "evidence_valid_until":"2099-12-31","source_snapshot_hash":"sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "validation_version":"ml-v1","validated_at":"2026-12-17T12:00:00Z",
  "validated_by":"MODAVO-AUDIT","source_commit":"abc123","source_branch":"build/modavo-marketplace-foundation",
  "source_environment":"production-check",
  "image_url":"https://example.com/image.jpg"
 }

class Tests(unittest.TestCase):
 def reject(self,key,value):
  product=good(); product[key]=value
  with self.assertRaises(ValidationError): validate_product(product)
 def test_valid(self): self.assertTrue(validate_product(good()))
 def test_price_below_minimum(self): self.reject("price_brl",79.99)
 def test_commission_below_minimum(self): self.reject("commission_percent",11.99)
 def test_commission_above_100(self): self.reject("commission_percent",101)
 def test_non_finite_price(self): self.reject("price_brl",float("inf"))
 def test_imported_shipping(self): self.reject("shipping_origin","CN")
 def test_foreign_seller(self): self.reject("seller_country","CN")
 def test_unverified_affiliate_link(self): self.reject("affiliate_link_verified",False)
 def test_missing_evidence(self): self.reject("evidence_url","")
 def test_missing_image(self): self.reject("image_url","")
 def test_invalid_snapshot_hash(self): self.reject("source_snapshot_hash","sha256:abc")
 def test_expired_evidence(self): self.reject("evidence_valid_until","2000-01-01")
 def test_missing_provenance(self): self.reject("source_commit","")
 def test_missing_branch(self): self.reject("source_branch","")
 def test_invalid_mlb(self): self.reject("external_id","ABC123")
 def test_pending_offer(self): self.reject("validation_status","pending")
 def test_invalid_affiliate_url(self): self.reject("affiliate_url","https://mercadolivre.com.br/item")
 def test_duplicate_external_id(self):
  product=good()
  with self.assertRaises(ValidationError): validate_product(product,set(),set(),{product["external_id"]})
 def test_duplicate_affiliate_url(self):
  product=good()
  with self.assertRaises(ValidationError): validate_product(product,set(),{product["affiliate_url"]},set())
 def test_rating_is_optional_metadata(self):
  product=good(); product["rating"]=None
  self.assertTrue(validate_product(product))
 def test_empty_catalog(self):
  self.assertEqual(validate_catalog({"schemaVersion":1,"marketplace":"mercado_livre","products":[]}),0)

if __name__=="__main__": unittest.main()
