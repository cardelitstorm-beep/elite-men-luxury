import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from validar_catalogo import validate_product,validate_catalog,ValidationError
def good():
 return {"id":"T001","title":"Corrente teste","marketplace":"mercado_livre","status":"published","validation_status":"approved","affiliate_url":"https://meli.la/abc123","category":"Colares e correntes","price_brl":89.9,"commission_percent":12,"rating":4.5,"seller_name":"Loja Teste","seller_country":"BR","shipping_origin":"BR","return_policy_verified":True,"warranty_verified":True,"affiliate_link_verified":True,"evidence_url":"https://example.com/evidence","image_url":"https://example.com/image.jpg"}
class Tests(unittest.TestCase):
 def test_valid(self): self.assertTrue(validate_product(good()))
 def test_price(self): self.reject("price_brl",79.99)
 def test_commission(self): self.reject("commission_percent",11.99)
 def test_rating(self): self.reject("rating",3.99)
 def test_imported(self): self.reject("shipping_origin","CN")
 def test_affiliate(self): self.reject("affiliate_link_verified",False)
 def test_evidence(self): self.reject("evidence_url","")
 def test_pending(self): self.reject("validation_status","pending")
 def reject(self,key,value):
  p=good(); p[key]=value
  with self.assertRaises(ValidationError): validate_product(p)
 def test_duplicate_url(self):
  p=good()
  with self.assertRaises(ValidationError): validate_product(p,set(),{p["affiliate_url"]})
 def test_empty_catalog(self): self.assertEqual(validate_catalog({"schemaVersion":1,"marketplace":"mercado_livre","products":[]}),0)
if __name__=="__main__": unittest.main()
