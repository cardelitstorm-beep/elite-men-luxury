import unittest

from scripts.auditar_snapshot_pap import audit_item, audit_snapshot, parse_brl, parse_percentage


class PapSnapshotAuditTests(unittest.TestCase):
    def test_parse_brl(self):
        self.assertEqual(parse_brl("R$ 1.234,56"), 1234.56)
        self.assertEqual(parse_brl("79,90"), 79.90)
        self.assertIsNone(parse_brl(""))

    def test_content_price_does_not_fill_structured_price(self):
        row = audit_item({
            "id": 100,
            "title": "Produto",
            "status": "publish",
            "content": "<p>R$ 200,64</p>",
            "meta": {"papafpro_affiliate_link": "https://meli.la/Ab123"}
        })
        self.assertIsNone(row["structured_price"])
        self.assertEqual(row["displayed_price"], 200.64)
        self.assertIn("preco_estruturado_ausente", row["issues"])
        self.assertIn("preco_no_conteudo_nao_substitui_campo_estruturado", row["issues"])
        self.assertIn("campo_comissao_nao_mapeado_no_pap", row["issues"])


    def test_live_pap_product_61_price_in_content_is_not_native_price(self):
        # Sanitized fixture based on the live PAP read for product 61.
        # The actual affiliate URL is intentionally not copied into the test.
        row = audit_item({
            "id": 61,
            "title": "Corrente Masculina Grumet 2,5mm 50 cm Banhada a Ouro 18K",
            "status": "publish",
            "featured_media": 335,
            "content": "<p class=\"modavo-card-price\"><strong>R$ 152,00</strong></p>",
            "meta": {
                "papafpro_affiliate_link": "https://meli.la/Test123",
                "papafpro_affiliate_price": "",
                "papafpro_marketplace": "mercadolivre",
                "_modavo_publicacao_aprovada": False
            }
        })
        self.assertIsNone(row["structured_price"])
        self.assertEqual(row["displayed_price"], 152.00)
        self.assertIn("preco_estruturado_ausente", row["issues"])
        self.assertIn("preco_no_conteudo_nao_substitui_campo_estruturado", row["issues"])
        self.assertEqual(row["decision"], "pendente")

    def test_confirmed_mapping_with_missing_seller_and_evidence_stays_pending(self):
        row = audit_item({
            "id": 101,
            "title": "Produto",
            "status": "publish",
            "content": "",
            "meta": {
                "papafpro_affiliate_link": "https://meli.la/Ab123",
                "papafpro_affiliate_price": "100,00",
                "papafpro_rating": 5,
                "_modavo_publicacao_aprovada": False,
                "commission_verified": "15",
                "seller_verified": "",
                "evidence_verified": ""
            }
        }, {
            "commission": "commission_verified",
            "seller": "seller_verified",
            "evidence": "evidence_verified"
        })
        self.assertEqual(row["decision"], "pendente")
        self.assertIn("vendedor_ausente", row["issues"])
        self.assertIn("evidencia_ausente", row["issues"])

    def test_duplicate_ids_are_flagged(self):
        result = audit_snapshot({"items": [
            {"id": 1, "status": "publish", "meta": {}},
            {"id": 1, "status": "publish", "meta": {}}
        ]})
        self.assertEqual(result["items_read"], 2)
        self.assertTrue(all("id_pap_duplicado_no_snapshot" in row["issues"]
                            for row in result["results"]))


    def test_percentage_parser_accepts_percent_and_decimal_comma(self):
        self.assertEqual(parse_percentage("12%"), 12.0)
        self.assertEqual(parse_percentage("15,5"), 15.5)

    def test_rating_five_without_provenance_is_not_verified(self):
        row = audit_item({
            "id": 102, "title": "Produto", "status": "publish",
            "featured_media": 55, "content": "<p>R$ 100,00</p>",
            "meta": {
                "papafpro_affiliate_link": "https://meli.la/Ab123",
                "papafpro_affiliate_price": "100,00",
                "papafpro_rating": 5,
                "_modavo_publicacao_aprovada": False,
                "jetpack_seo_html_title": "Título SEO",
                "advanced_seo_description": "Descrição SEO"
            }
        })
        self.assertIn("avaliacao_sem_evidencia_de_origem", row["issues"])
        self.assertIn("publicado_sem_liberacao_interna", row["issues"])
        self.assertNotIn("imagem_destacada_ausente", row["issues"])

    def test_fully_mapped_and_evidenced_item_is_only_human_reviewable(self):
        row = audit_item({
            "id": 103, "title": "Produto", "status": "draft",
            "featured_media": 99, "content": "<p>R$ 100,00</p>",
            "meta": {
                "papafpro_affiliate_link": "https://meli.la/Ab123",
                "papafpro_affiliate_price": "100,00",
                "papafpro_rating": 4.5,
                "_modavo_publicacao_aprovada": True,
                "jetpack_seo_html_title": "Título SEO",
                "advanced_seo_description": "Descrição SEO",
                "commission_verified": "12%",
                "seller_verified": "Loja confirmada",
                "evidence_verified": "Registro documental",
                "rating_source": "Avaliação do anúncio com data e contagem"
            }
        }, {
            "commission": "commission_verified",
            "seller": "seller_verified",
            "evidence": "evidence_verified",
            "rating_evidence": "rating_source"
        })
        self.assertEqual(row["decision"], "elegivel_para_revisao_humana")
        self.assertEqual(row["commission"], 12.0)
        self.assertEqual(row["featured_media"], 99)

    def test_audit_never_approves_or_publishes(self):
        result = audit_snapshot({"items": [{"id": 1, "status": "publish", "meta": {}}]})
        self.assertTrue(result["safety"]["read_only"])
        self.assertTrue(result["safety"]["does_not_approve"])
        self.assertTrue(result["safety"]["does_not_publish_restore_or_delete"])


if __name__ == "__main__":
    unittest.main()
