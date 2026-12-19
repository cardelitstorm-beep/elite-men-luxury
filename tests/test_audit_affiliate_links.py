from scripts import audit_affiliate_links as module


def test_extracts_mlb_from_mercado_livre_urls():
    assert module.extract_item_id(
        "https://produto.mercadolivre.com.br/MLB-3557995939-anel"
    ) == "MLB3557995939"


def test_rejects_non_meli_short_url_without_network():
    row = {"ref": "X", "source_batch": "test", "affiliate_url": "https://example.com/a"}
    result = module.audit_one(row)
    assert result.destination_status == "URL_CURTA_INVALIDA"
    assert result.affiliate_attribution_status == "NAO_COMPROVADA"


def test_expected_id_mismatch_is_not_silently_accepted():
    item_id = module.extract_item_id("https://produto.mercadolivre.com.br/MLB-1234567890-item")
    assert item_id == "MLB1234567890"
    assert item_id != "MLB3557995939"


def test_link_inbox_deduplicates_exact_duplicate_urls(tmp_path):
    path = tmp_path / "links.csv"
    path.write_text(
        "ref,source_batch,affiliate_url\nA,batch,https://meli.la/AbC123\nB,batch,https://meli.la/AbC123\n",
        encoding="utf-8",
    )
    rows = module.load_rows(path)
    assert len(rows) == 1
    assert rows[0]["ref"] == "A"


def test_link_codes_with_different_case_are_not_merged(tmp_path):
    path = tmp_path / "links.csv"
    path.write_text(
        "ref,source_batch,affiliate_url\nA,batch,https://meli.la/AbC123\nB,batch,https://meli.la/abc123\n",
        encoding="utf-8",
    )
    assert len(module.load_rows(path)) == 2


def test_manual_user_evidence_is_preserved_in_audit_result():
    row = {
        "ref": "A004",
        "source_batch": "confirmado_usuario",
        "affiliate_url": "https://meli.la/28JRSkp",
        "user_confirmed_destination": "true",
        "user_confirmed_product": "Corrente Masculina Grumet 15 mm",
        "notes": "Captura de tela: ganhos exibidos de 12%; comissão recebida não comprovada.",
    }
    result = module.audit_one(row)
    assert result.user_confirmed_destination == "true"
    assert result.user_confirmed_product == "Corrente Masculina Grumet 15 mm"
    assert "12%" in result.evidence_notes
