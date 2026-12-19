{
  "monitoringPolicy": {
    "allowedStatuses": [
      "identificado",
      "em_analise",
      "apto_para_catalogo",
      "bloqueado",
      "suspenso",
      "publicado_ativo"
    ],
    "approvalGates": {
      "stage1_catalogReady": {
        "minPriceBRL": 100,
        "minCommissionPercent": 12,
        "requiresPanelCommissionProof": true,
        "blocksOnPublicRiskSignals": true,
        "requiresVerifiableEssentials": true
      },
      "stage2_publishedActive": {
        "requiresCompleteTechSheet": true,
        "requiresRevalidation": ["priceBRL", "availability", "seller", "affiliateIndividual"]
      }
    },
    "monitoringMode": {
      "currentMode": "parcial_publico",
      "oauthApiAuthorized": false,
      "officialEndpoints": {
        "sellerReputation": "GET /users/{USER_ID}",
        "purchaseExperience": "GET /reputation/items/{ITEM_ID}/purchase_experience/integrators",
        "claims": "/post-purchase/v1/claims",
        "affectsReputation": "/affects-reputation"
      },
      "alerts": [
        "preco_mudou",
        "anuncio_indisponivel",
        "estoque_baixo_ou_esgotado_informado",
        "reputacao_degradou",
        "experiencia_compra_ruim_ou_mediana",
        "reclamacao_recorrente",
        "caracteristicas_ou_fotos_divergentes",
        "comissao_abaixo_do_minimo"
      ]
    },
    "techSheetTemplate": {
      "titleExact": null,
      "pieceTypeAndAudience": null,
      "baseMaterial": "não informado",
      "finishAndDeclaredGold": "não informado",
      "measurements": {
        "length": "não informado",
        "widthOrThickness": "não informado",
        "weight": "não informado",
        "sizeOrFit": "não informado"
      },
      "claspAndChainType": "não informado",
      "stonesAndColor": "não informado",
      "packageContents": "não informado",
      "declaredWarranty": "não informado",
      "careInstructions": "não informado",
      "priceObserved": { "amountBRL": null, "capturedAt": null },
      "seller": { "name": null, "reputation": "não informado", "listingUrl": null },
      "imagesVerified": false,
      "evidenceByField": {},
      "buyerProtectionDisclaimer": "Compra Garantida não substitui verificação técnica, exatidão de anúncio nem responsabilidade de afiliado."
    }
  }
}
