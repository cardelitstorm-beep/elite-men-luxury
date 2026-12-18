-- MODAVO: separa o cadastro central do produto das ofertas por marketplace.
CREATE TABLE IF NOT EXISTS catalog_products (
  id TEXT PRIMARY KEY,
  canonical_key TEXT,
  title TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  category TEXT NOT NULL,
  attributes_json TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_catalog_products_canonical_key
ON catalog_products(canonical_key) WHERE canonical_key IS NOT NULL AND trim(canonical_key) <> '';

CREATE TABLE IF NOT EXISTS marketplace_settings (
  marketplace TEXT PRIMARY KEY CHECK (marketplace IN ('mercado_livre','shopee','amazon')),
  enabled INTEGER NOT NULL DEFAULT 0 CHECK (enabled IN (0,1)),
  rules_version TEXT NOT NULL,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
INSERT OR IGNORE INTO marketplace_settings(marketplace,enabled,rules_version) VALUES
 ('mercado_livre',1,'ml-v1'),
 ('shopee',0,'pending'),
 ('amazon',0,'pending');

CREATE TABLE IF NOT EXISTS marketplace_offers (
  id TEXT PRIMARY KEY,
  product_id TEXT NOT NULL,
  marketplace TEXT NOT NULL CHECK (marketplace IN ('mercado_livre','shopee','amazon')),
  external_id TEXT,
  title_override TEXT,
  affiliate_url TEXT NOT NULL,
  image_url TEXT,
  affiliate_link_verified INTEGER NOT NULL DEFAULT 0 CHECK(affiliate_link_verified IN (0,1)),
  price_brl REAL,
  commission_percent REAL,
  rating REAL,
  seller_name TEXT,
  seller_country TEXT,
  shipping_origin TEXT,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','published','paused')),
  validation_status TEXT NOT NULL DEFAULT 'pending' CHECK (validation_status IN ('pending','approved','rejected','inconclusive')),
  validation_notes TEXT NOT NULL DEFAULT '',
  evidence_url TEXT,
  evidence_valid_until TEXT,
  source_snapshot_hash TEXT,
  validation_version TEXT,
  validated_at TEXT,
  validated_by TEXT,
  source_branch TEXT,
  source_commit TEXT,
  source_environment TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY(product_id) REFERENCES catalog_products(id)
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_marketplace_offers_external_id
ON marketplace_offers(marketplace,external_id)
WHERE external_id IS NOT NULL AND trim(external_id) <> '';
CREATE UNIQUE INDEX IF NOT EXISTS idx_marketplace_offers_affiliate_url
ON marketplace_offers(marketplace,affiliate_url);
CREATE INDEX IF NOT EXISTS idx_marketplace_offers_publication
ON marketplace_offers(marketplace,status,validation_status,product_id);

CREATE TABLE IF NOT EXISTS offer_validation_history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  offer_id TEXT NOT NULL,
  outcome TEXT NOT NULL CHECK(outcome IN ('approved','rejected','pending','inconclusive')),
  criteria_json TEXT NOT NULL,
  evidence_url TEXT,
  source_snapshot_hash TEXT,
  validation_version TEXT,
  validated_by TEXT,
  validated_at TEXT,
  source_commit TEXT,
  source_branch TEXT,
  source_environment TEXT,
  notes TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY(offer_id) REFERENCES marketplace_offers(id)
);
CREATE INDEX IF NOT EXISTS idx_offer_validation_history_offer
ON offer_validation_history(offer_id,created_at);

-- Migração compatível: preserva os produtos legados e transforma cada registro em
-- produto central + oferta Mercado Livre. Publicações legadas sem prova completa
-- são pausadas, nunca promovidas automaticamente.
INSERT OR IGNORE INTO catalog_products(id,title,description,category,created_at,updated_at)
SELECT id,title,description,category,created_at,updated_at FROM products;

INSERT OR IGNORE INTO marketplace_offers(
 id,product_id,marketplace,external_id,title_override,affiliate_url,image_url,affiliate_link_verified,
 price_brl,commission_percent,rating,seller_name,seller_country,shipping_origin,
 status,validation_status,validation_notes,evidence_url,evidence_valid_until,
 validated_at,validated_by,created_at,updated_at
)
SELECT
 id,id,marketplace,CASE WHEN external_id IS NOT NULL AND (SELECT COUNT(*) FROM products p2 WHERE p2.marketplace=products.marketplace AND p2.external_id=products.external_id)=1 THEN external_id ELSE NULL END,title,affiliate_url,image_url,affiliate_link_verified,
 price_brl,commission_percent,rating,seller_name,seller_country,shipping_origin,
 CASE WHEN status='published' THEN 'paused' ELSE status END,
 CASE WHEN validation_status='approved' THEN 'approved'
      WHEN validation_status='rejected' THEN 'rejected' ELSE 'pending' END,
 validation_notes,evidence_url,evidence_valid_until,validated_at,validated_by,
 created_at,updated_at
FROM products;

-- Preserva a trilha legada, mas sem convertê-la em aprovação auditável nova.
INSERT INTO offer_validation_history(
 offer_id,outcome,criteria_json,evidence_url,notes,created_at
)
SELECT h.product_id,h.outcome,h.criteria_json,h.evidence_url,
 'Histórico migrado do modelo legado; exige nova validação para republicação.',
 h.created_at
FROM product_validation_history h
INNER JOIN marketplace_offers o ON o.id=h.product_id;

-- Gate único: somente ofertas aprovadas, nacionais, com evidência vigente,
-- vinculadas a produto central e a marketplace explicitamente habilitado.
CREATE TRIGGER IF NOT EXISTS marketplace_offers_publication_insert
BEFORE INSERT ON marketplace_offers
WHEN NEW.status='published' AND (
 COALESCE((SELECT enabled FROM marketplace_settings WHERE marketplace=NEW.marketplace),0) <> 1
 OR NEW.marketplace IS NOT 'mercado_livre'
 OR NEW.validation_status <> 'approved'
 OR NEW.external_id IS NULL OR trim(NEW.external_id)='' OR length(NEW.external_id)<4 OR upper(substr(NEW.external_id,1,3))<>'MLB' OR substr(NEW.external_id,4) GLOB '*[^0-9]*'
 OR NEW.price_brl IS NULL OR NEW.price_brl < 80 OR CAST(NEW.price_brl AS TEXT) IN ('Inf','-Inf','NaN')
 OR NEW.commission_percent IS NULL OR NEW.commission_percent < 12 OR NEW.commission_percent > 100
 OR (NEW.rating IS NOT NULL AND (NEW.rating < 0 OR NEW.rating > 5))
 OR NEW.seller_name IS NULL OR trim(NEW.seller_name)=''
 OR NEW.seller_country IS NOT 'BR'
 OR NEW.shipping_origin IS NOT 'BR'
 OR NEW.affiliate_link_verified IS NOT 1
 OR NEW.affiliate_url NOT LIKE 'https://meli.la/%'
 OR substr(NEW.affiliate_url,17)=''
 OR substr(NEW.affiliate_url,17) GLOB '*[^A-Za-z0-9]*'
 OR instr(NEW.affiliate_url,' ') > 0
 OR NEW.evidence_url IS NULL OR NEW.evidence_url NOT LIKE 'https://%'
 OR NEW.evidence_valid_until IS NULL
 OR date(NEW.evidence_valid_until) IS NULL
 OR date(NEW.evidence_valid_until) < date('now')
 OR NEW.source_snapshot_hash IS NULL OR trim(NEW.source_snapshot_hash)=''
 OR NEW.validation_version IS NULL OR trim(NEW.validation_version)=''
 OR NEW.validated_at IS NULL OR trim(NEW.validated_at)=''
 OR NEW.validated_by IS NULL OR trim(NEW.validated_by)=''
 OR NEW.source_commit IS NULL OR trim(NEW.source_commit)=''
 OR NEW.source_branch IS NULL OR trim(NEW.source_branch)=''
 OR NEW.source_environment IS NULL OR trim(NEW.source_environment)=''
 OR NEW.source_branch IS NULL OR trim(NEW.source_branch)=''
 OR NEW.source_environment IS NULL OR trim(NEW.source_environment)=''
 OR NOT EXISTS(SELECT 1 FROM offer_validation_history h WHERE h.offer_id=NEW.id AND h.outcome='approved' AND h.source_snapshot_hash=NEW.source_snapshot_hash AND h.validation_version=NEW.validation_version AND h.evidence_url=NEW.evidence_url AND h.validated_by=NEW.validated_by AND h.validated_at=NEW.validated_at AND h.source_commit=NEW.source_commit AND h.source_branch=NEW.source_branch AND h.source_environment=NEW.source_environment)
 OR NOT EXISTS(SELECT 1 FROM catalog_products p WHERE p.id=NEW.product_id)
)
BEGIN SELECT RAISE(ABORT,'offer_commercial_validation_required'); END;

CREATE TRIGGER IF NOT EXISTS marketplace_offers_publication_update
BEFORE UPDATE ON marketplace_offers
WHEN NEW.status='published' AND (
 COALESCE((SELECT enabled FROM marketplace_settings WHERE marketplace=NEW.marketplace),0) <> 1
 OR NEW.marketplace IS NOT 'mercado_livre'
 OR NEW.validation_status <> 'approved'
 OR NEW.external_id IS NULL OR trim(NEW.external_id)='' OR length(NEW.external_id)<4 OR upper(substr(NEW.external_id,1,3))<>'MLB' OR substr(NEW.external_id,4) GLOB '*[^0-9]*'
 OR NEW.price_brl IS NULL OR NEW.price_brl < 80 OR CAST(NEW.price_brl AS TEXT) IN ('Inf','-Inf','NaN')
 OR NEW.commission_percent IS NULL OR NEW.commission_percent < 12 OR NEW.commission_percent > 100
 OR (NEW.rating IS NOT NULL AND (NEW.rating < 0 OR NEW.rating > 5))
 OR NEW.seller_name IS NULL OR trim(NEW.seller_name)=''
 OR NEW.seller_country IS NOT 'BR'
 OR NEW.shipping_origin IS NOT 'BR'
 OR NEW.affiliate_url NOT LIKE 'https://meli.la/%'
 OR substr(NEW.affiliate_url,17)=''
 OR substr(NEW.affiliate_url,17) GLOB '*[^A-Za-z0-9]*'
 OR instr(NEW.affiliate_url,' ') > 0
 OR NEW.evidence_url IS NULL OR NEW.evidence_url NOT LIKE 'https://%'
 OR NEW.evidence_valid_until IS NULL
 OR date(NEW.evidence_valid_until) IS NULL
 OR date(NEW.evidence_valid_until) < date('now')
 OR NEW.source_snapshot_hash IS NULL OR trim(NEW.source_snapshot_hash)=''
 OR NEW.validation_version IS NULL OR trim(NEW.validation_version)=''
 OR NEW.validated_at IS NULL OR trim(NEW.validated_at)=''
 OR NEW.validated_by IS NULL OR trim(NEW.validated_by)=''
 OR NEW.source_commit IS NULL OR trim(NEW.source_commit)=''
 OR NEW.source_branch IS NULL OR trim(NEW.source_branch)=''
 OR NEW.source_environment IS NULL OR trim(NEW.source_environment)=''
 OR NOT EXISTS(SELECT 1 FROM offer_validation_history h WHERE h.offer_id=NEW.id AND h.outcome='approved' AND h.source_snapshot_hash=NEW.source_snapshot_hash AND h.validation_version=NEW.validation_version AND h.evidence_url=NEW.evidence_url AND h.validated_by=NEW.validated_by AND h.validated_at=NEW.validated_at AND h.source_commit=NEW.source_commit AND h.source_branch=NEW.source_branch AND h.source_environment=NEW.source_environment)
 OR (NEW.price_brl IS NOT OLD.price_brl OR NEW.commission_percent IS NOT OLD.commission_percent OR NEW.seller_name IS NOT OLD.seller_name OR NEW.seller_country IS NOT OLD.seller_country OR NEW.shipping_origin IS NOT OLD.shipping_origin OR NEW.affiliate_url IS NOT OLD.affiliate_url OR NEW.evidence_url IS NOT OLD.evidence_url OR NEW.evidence_valid_until IS NOT OLD.evidence_valid_until OR NEW.external_id IS NOT OLD.external_id) AND NEW.source_snapshot_hash IS OLD.source_snapshot_hash
 OR NOT EXISTS(SELECT 1 FROM catalog_products p WHERE p.id=NEW.product_id)
)
BEGIN SELECT RAISE(ABORT,'offer_commercial_validation_required'); END;

-- Se o marketplace for desativado, nenhuma oferta dele permanece publicada.
CREATE TRIGGER IF NOT EXISTS marketplace_disable_pauses_offers
AFTER UPDATE OF enabled ON marketplace_settings
WHEN NEW.enabled=0
BEGIN
 UPDATE marketplace_offers SET status='paused',updated_at=CURRENT_TIMESTAMP
 WHERE marketplace=NEW.marketplace AND status='published';
END;

-- Eventos separados para aceitar novos produtos centrais sem depender da tabela legada.
CREATE TABLE IF NOT EXISTS storefront_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  event_type TEXT NOT NULL CHECK(event_type IN ('page_view','product_click')),
  product_id TEXT,
  offer_id TEXT,
  source TEXT NOT NULL DEFAULT 'storefront',
  page_path TEXT NOT NULL DEFAULT '/',
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY(product_id) REFERENCES catalog_products(id),
  FOREIGN KEY(offer_id) REFERENCES marketplace_offers(id)
);
CREATE INDEX IF NOT EXISTS idx_storefront_events_created ON storefront_events(created_at);
CREATE INDEX IF NOT EXISTS idx_storefront_events_product ON storefront_events(product_id,event_type);

-- Histórico é append-only: uma aprovação publicada deve ter evidência imutável.
CREATE TRIGGER IF NOT EXISTS offer_validation_history_no_update
BEFORE UPDATE ON offer_validation_history
BEGIN SELECT RAISE(ABORT,'validation_history_is_immutable'); END;
CREATE TRIGGER IF NOT EXISTS offer_validation_history_no_delete
BEFORE DELETE ON offer_validation_history
BEGIN SELECT RAISE(ABORT,'validation_history_is_immutable'); END;
