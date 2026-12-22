import unittest
from scripts.validar_catalogo import validate_catalog

VALID_PRODUCT = {
    "item_id": "MLB1234567890", "title": "Pulseira masculina de aço inox", "category": "Pulseiras",
    "affiliate_url": "https://meli.la/abc123", "affiliate_link_validated": True,
    "affiliate_destination_item_id": "MLB1234567890", "affiliate_verified_at": "2026-12-22T10:00:00-03:00",
    "listing_url": "https://www.mercadolivre.com.br/p/MLB1234567890", "listing_item_id": "MLB1234567890",
    "commission_percent": 12, "commission_confirmed": True, "commission_verified_at": "2026-12-22T10:00:00-03:00",
    "price_brl": 89.90, "price_checked_at": "2026-12-22T10:00:00-03:00",
    "stock_quantity": 3, "stock_checked_at": "2026-12-22T10:00:00-03:00",
    "image_url": "https://http2.mlstatic.com/D_NQ_NP_test.webp", "image_verified": True,
    "image_source_item_id": "MLB1234567890", "image_verified_at": "2026-12-22T10:00:00-03:00",
    "details_verified": True, "details_source_item_id": "MLB1234567890",
    "details_verified_at": "2026-12-22T10:00:00-03:00",
}

class CatalogValidationTests(unittest.TestCase):
    def catalog(self, product=None):
        return {"minimumCommission": 12, "minimumPriceBRL": 80,
                "products": [dict(VALID_PRODUCT if product is None else product)]}

    def test_accepts_fully_evidenced_product(self):
        self.assertEqual(validate_catalog(self.catalog()), [])

    def test_rejects_unconfirmed_affiliate_destination(self):
        p = dict(VALID_PRODUCT, affiliate_link_validated=False)
        self.assertTrue(any("destino afiliado" in e for e in validate_catalog(self.catalog(p))))

    def test_rejects_lookalike_affiliate_domain(self):
        p = dict(VALID_PRODUCT, affiliate_url="https://meli.la.evil/abc123")
        self.assertTrue(any("link afiliado" in e for e in validate_catalog(self.catalog(p))))

    def test_rejects_affiliate_url_with_extra_path(self):
        p = dict(VALID_PRODUCT, affiliate_url="https://meli.la/abc123/redirect")
        self.assertTrue(any("link afiliado" in e for e in validate_catalog(self.catalog(p))))

    def test_rejects_affiliate_destination_id_mismatch(self):
        p = dict(VALID_PRODUCT, affiliate_destination_item_id="MLB999")
        self.assertTrue(any("ID de destino" in e for e in validate_catalog(self.catalog(p))))

    def test_rejects_commission_below_floor(self):
        p = dict(VALID_PRODUCT, commission_percent=11.99)
        self.assertTrue(any("comissão ausente" in e for e in validate_catalog(self.catalog(p))))

    def test_rejects_price_below_floor(self):
        p = dict(VALID_PRODUCT, price_brl=79.99)
        self.assertTrue(any("preço ausente" in e for e in validate_catalog(self.catalog(p))))

    def test_rejects_unavailable_stock(self):
        p = dict(VALID_PRODUCT, stock_quantity=0)
        self.assertTrue(any("estoque não confirmado" in e for e in validate_catalog(self.catalog(p))))

    def test_rejects_image_not_verified_for_listing(self):
        p = dict(VALID_PRODUCT, image_source_item_id="MLB999")
        self.assertTrue(any("imagem não está vinculada" in e for e in validate_catalog(self.catalog(p))))

    def test_rejects_unverified_product_details(self):
        p = dict(VALID_PRODUCT, details_verified=False)
        self.assertTrue(any("especificações do produto" in e for e in validate_catalog(self.catalog(p))))

    def test_rejects_duplicate_listing_ids(self):
        c = self.catalog()
        c["products"].append(dict(VALID_PRODUCT))
        self.assertTrue(any("duplicado" in e for e in validate_catalog(c)))

    def test_empty_public_catalog_is_valid(self):
        self.assertEqual(validate_catalog({"minimumCommission": 12, "minimumPriceBRL": 80, "products": []}), [])

if __name__ == "__main__":
    unittest.main()
