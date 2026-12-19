"""Testes de contrato para as travas comerciais da MODAVO."""
import unittest

from scripts.validar_catalogo import validate_product, validate_catalog


def valid_product(**overrides):
    product = {
        "item_id": overrides.get("item_id", "MLB1234567890"),
        "listing_id": overrides.get("listing_id", "MLB1234567890"),
        "title": "Corrente masculina em aço",
        "marketplace": "Mercado Livre",
        "price_brl": 120.00,
        "affiliate_url": "https://meli.la/abc123",
        "affiliate_link_validated": True,
        "image_url": "https://http2.mlstatic.com/D_NQ_NP_123456-MLA1234567890.jpg",
        "category": "Correntes e Cordões",
        "commission_percent": 12,
        "commission_confirmed": True,
        "product_approved": True,
        "publication_eligible": True,
    }
    product.update(overrides)
    return product


class CatalogContractTests(unittest.TestCase):
    def test_price_at_or_above_80_is_approved(self):
        self.assertEqual(validate_product(valid_product(price_brl=80.00)), [])

    def test_price_below_80_without_exception_is_rejected(self):
        errors = validate_product(valid_product(price_brl=79.99))
        self.assertTrue(any("exceção auditável" in error for error in errors))

    def test_price_below_80_with_incomplete_exception_is_rejected(self):
        product = valid_product(price_brl=79.99, price_exception={
            "reason": "Oferta excepcional",
            "evidence": "Registro de conferência",
            "responsible": "Auditoria MODAVO",
        })
        errors = validate_product(product)
        self.assertTrue(any("exceção auditável" in error for error in errors))

    def test_price_below_80_with_complete_exception_is_approved(self):
        product = valid_product(price_brl=79.99, price_exception={
            "reason": "Preço promocional confirmado no anúncio",
            "evidence": "Registro de conferência ML 2026-12-19",
            "responsible": "Auditoria MODAVO",
            "date": "2026-12-19",
        })
        self.assertEqual(validate_product(product), [])

    def test_commission_below_12_percent_is_rejected(self):
        errors = validate_product(valid_product(commission_percent=11.99))
        self.assertTrue(any("abaixo de 12%" in error for error in errors))

    def test_non_mercado_livre_marketplace_is_rejected(self):
        errors = validate_product(valid_product(marketplace="Shopee"))
        self.assertTrue(any("exclusivamente Mercado Livre" in error for error in errors))

    def test_commission_confirmation_is_independent(self):
        errors = validate_product(valid_product(commission_confirmed=False))
        self.assertTrue(any("commission_confirmed" in error for error in errors))

    def test_product_approval_is_independent(self):
        errors = validate_product(valid_product(product_approved=False, publication_eligible=True))
        self.assertTrue(any("product_approved" in error for error in errors))
        self.assertFalse(any("publication_eligible" in error for error in errors))

    def test_publication_eligibility_is_independent(self):
        errors = validate_product(valid_product(product_approved=True, publication_eligible=False))
        self.assertTrue(any("publication_eligible" in error for error in errors))

    def test_https_product_image_is_required(self):
        errors = validate_product(valid_product(image_url="http://images.example.test/item.jpg"))
        self.assertTrue(any("imagem HTTPS" in error for error in errors))

    def test_normalized_affiliate_url_duplicate_is_rejected(self):
        first = valid_product(item_id="MLB1111111111", listing_id="MLB1111111111", affiliate_url="https://meli.la/AbC123")
        second = valid_product(item_id="MLB2222222222", listing_id="MLB2222222222", affiliate_url=" https://MELI.LA/AbC123/ ")
        errors = validate_catalog({"minimumCommission": 12, "products": [first, second]})
        self.assertTrue(any("URL afiliada duplicada normalizada" in error for error in errors))

    def test_inverse_listing_affiliate_conflict_is_rejected(self):
        first = valid_product(item_id="MLB1111111111", listing_id="MLB9999999999", affiliate_url="https://meli.la/AbC123")
        second = valid_product(item_id="MLB2222222222", listing_id="MLB9999999999", affiliate_url="https://meli.la/Def456")
        errors = validate_catalog({"minimumCommission": 12, "products": [first, second]})
        self.assertTrue(any("conflito inverso" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
