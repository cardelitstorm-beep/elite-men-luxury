{
  "papReconciliation": {
    "recordDate": "2026-12-12",
    "branch": "main",
    "status": "auditoria_de_conciliacao_bloqueada",
    "importExecuted": false,
    "sourceWorkbooks": [
      { "file": "MODAVO_catalogo_50_produtos_PAP.xlsx", "sheet": "Curadoria 50", "role": "base_mestre_candidatos" },
      { "file": "MODAVO_50_PRODUTOS_SEO_PAP.xlsx", "sheet": null, "role": "seo_e_verificacoes_pendentes" },
      { "file": "MODAVO_PAP_33_PREPARACAO.xlsx", "sheets": ["PAP Importação", "Controle 33"], "role": "preparacao_parcial" }
    ],
    "crossMatchByAffiliateLink": {
      "control33Count": 33,
      "papImportRows": 30,
      "master50Count": 50,
      "matchedLinks": 23,
      "master50WithoutMatch": 27,
      "control33UnmatchedOrMissingLink": 10,
      "requiresDeduplicationBy": ["affiliateUrl", "mlb", "listingIdentity"]
    },
    "blockingConflicts": [
      {
        "type": "conflicting_pap_id",
        "product": "Grumet Flat 6 mm",
        "affiliateUrl": "https://meli.la/2twVDD5",
        "idsInConflict": ["71", "195"],
        "action": "bloquear_e_consultar_pap_diretamente"
      },
      {
        "type": "identity_conflict",
        "papId": "150",
        "historicalProduct": "Grumet Flat 6 mm",
        "master50Product": "Escapulário masculino São Jorge Rei18K",
        "master50AffiliateUrl": "https://meli.la/1AdfB79",
        "action": "nao_reutilizar_id_manter_vazio_ate_confirmacao"
      }
    ],
    "unconfirmedFields": [
      "currentPriceBRL",
      "panelCommissionPercent",
      "currentRatingAverage",
      "currentRatingCount",
      "currentSalesVolume",
      "usableImageUrl",
      "confirmedPapIds"
    ],
    "eligibilityRules": {
      "requireUsableImage": true,
      "requireValidAffiliateLink": true,
      "skipIncompleteInsteadOfCreatingPending": true,
      "minPriceBRL": 80,
      "minCommissionPercent": 12,
      "minRatingWhenAvailable": 4.0,
      "requireSellerAndNationalShippingCheck": true,
      "papImportColumns": 13
    }
  }
}
