"""Testes de contrato para as travas comerciais da MODAVO."""
import unittest

from scripts.validar_catalogo import validate_product


def valid_product(**overrides):
    product = {
        "item_id": "MLB1234567890",
        "title": "Corrente masculina em aço",
        "marketplace": "Mercado Livre",
        "price_brl": 120.00,
        "affiliate_url": "https://meli.la/abc123",
        "affiliate_link_validated": True,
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

    def test_commission_does_not_approve_or_release_product(self):
        errors = validate_product(valid_product(product_approved=False, publication_eligible=False))
        self.assertTrue(any("product_approved" in error for error in errors))
        self.assertTrue(any("publication_eligible" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
