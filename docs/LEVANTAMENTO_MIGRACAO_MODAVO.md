{
  "migrationAudit": {
    "reportDate": "2026-12-12",
    "baseBranch": "main",
    "workingBranch": "modavo-rebrand",
    "activeBrand": "MODAVO",
    "historyRewritten": false,
    "repositoryRename": {
      "status": "pendente_administracao_github",
      "createNewRepo": false
    },
    "themeDivergence": {
      "contractTheme": {
        "primary": "#000000",
        "accent": "#D4AF37",
        "surface": "#FFFFFF",
        "buyButtonAccent": "#DC2626"
      },
      "mainIndexReportedTheme": "azul, azul-marinho e branco/off-white",
      "classification": "divergente",
      "notes": "Reconciliar identidade visual do index.html na main com o contrato da vitrine MODAVO."
    },
    "githubActions": {
      "catalogValidationRun": { "id": "48907015419", "status": "passed" },
      "affiliateAuditRun": {
        "id": "48906660791",
        "status": "passed",
        "artifact": "auditoria-links-modavo",
        "artifactExpiresAt": "2027-01-11"
      },
      "mercadoLibreApiRun": {
        "id": "48906082768",
        "probeItem": "MLB3552269945",
        "httpStatus": 403,
        "secretInjected": true,
        "batchSyncAllowed": false
      }
    },
    "inventoryReconciliation": {
      "declaredTotal": 147,
      "auditCsvDataRows": 146,
      "distinctAffiliateUrls": 145,
      "missingUrlItems": ["Link 043"],
      "destMlIdPendingCount": 145,
      "reconciled": false,
      "commissionConfirmedFromAudit": false
    }
  }
}
