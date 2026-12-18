-- MODAVO: reforço de integridade para qualquer tentativa de publicação.
DROP TRIGGER IF EXISTS marketplace_offers_publication_insert;
DROP TRIGGER IF EXISTS marketplace_offers_publication_update;

CREATE TRIGGER marketplace_offers_publication_insert
BEFORE INSERT ON marketplace_offers
WHEN NEW.status='published' AND (
 COALESCE((SELECT enabled FROM marketplace_settings WHERE marketplace=NEW.marketplace),0) <> 1
 OR NEW.marketplace IS NOT 'mercado_livre'
 OR NEW.validation_status IS NOT 'approved'
 OR NEW.external_id IS NULL OR trim(NEW.external_id)='' OR length(NEW.external_id)<4
 OR upper(substr(NEW.external_id,1,3))<>'MLB'
 OR substr(NEW.external_id,4) GLOB '*[^0-9]*'
 OR NEW.price_brl IS NULL OR NEW.price_brl < 80 OR CAST(NEW.price_brl AS TEXT) IN ('Inf','-Inf','NaN')
 OR NEW.commission_percent IS NULL OR NEW.commission_percent < 12 OR NEW.commission_percent > 100
 OR (NEW.rating IS NOT NULL AND (NEW.rating < 0 OR NEW.rating > 5))
 OR NEW.seller_name IS NULL OR trim(NEW.seller_name)=''
 OR NEW.seller_country IS NOT 'BR' OR NEW.shipping_origin IS NOT 'BR'
 OR NEW.affiliate_link_verified IS NOT 1
 OR NEW.affiliate_url NOT LIKE 'https://meli.la/%'
 OR substr(NEW.affiliate_url,17)='' OR substr(NEW.affiliate_url,17) GLOB '*[^A-Za-z0-9]*'
 OR instr(NEW.affiliate_url,' ')>0
 OR NEW.image_url IS NULL OR NEW.image_url NOT LIKE 'https://%' OR instr(substr(NEW.image_url,9),'/')=0
 OR NEW.evidence_url IS NULL OR NEW.evidence_url NOT LIKE 'https://%' OR instr(substr(NEW.evidence_url,9),'/')=0
 OR NEW.evidence_valid_until IS NULL OR date(NEW.evidence_valid_until) IS NULL OR date(NEW.evidence_valid_until)<date('now')
 OR NEW.source_snapshot_hash IS NULL OR substr(NEW.source_snapshot_hash,1,7)<>'sha256:' OR length(NEW.source_snapshot_hash)<>71 OR substr(NEW.source_snapshot_hash,8) GLOB '*[^0-9a-f]*'
 OR NEW.validation_version IS NULL OR trim(NEW.validation_version)=''
 OR NEW.validated_at IS NULL OR trim(NEW.validated_at)=''
 OR NEW.validated_by IS NULL OR trim(NEW.validated_by)=''
 OR NEW.source_commit IS NULL OR trim(NEW.source_commit)=''
 OR NEW.source_branch IS NULL OR trim(NEW.source_branch)=''
 OR NEW.source_environment IS NULL OR trim(NEW.source_environment)=''
 OR NOT EXISTS(
  SELECT 1 FROM offer_validation_history h
  WHERE h.offer_id=NEW.id AND h.outcome='approved'
   AND h.source_snapshot_hash=NEW.source_snapshot_hash
   AND h.validation_version=NEW.validation_version
   AND h.evidence_url=NEW.evidence_url
   AND h.validated_by=NEW.validated_by
   AND h.validated_at=NEW.validated_at
   AND h.source_commit=NEW.source_commit
   AND h.source_branch=NEW.source_branch
   AND h.source_environment=NEW.source_environment
 )
 OR NOT EXISTS(SELECT 1 FROM catalog_products p WHERE p.id=NEW.product_id)
)
BEGIN SELECT RAISE(ABORT,'offer_commercial_validation_required'); END;

CREATE TRIGGER marketplace_offers_publication_update
BEFORE UPDATE ON marketplace_offers
WHEN NEW.status='published' AND (
 COALESCE((SELECT enabled FROM marketplace_settings WHERE marketplace=NEW.marketplace),0) <> 1
 OR NEW.marketplace IS NOT 'mercado_livre'
 OR NEW.validation_status IS NOT 'approved'
 OR NEW.external_id IS NULL OR trim(NEW.external_id)='' OR length(NEW.external_id)<4
 OR upper(substr(NEW.external_id,1,3))<>'MLB'
 OR substr(NEW.external_id,4) GLOB '*[^0-9]*'
 OR NEW.price_brl IS NULL OR NEW.price_brl < 80 OR CAST(NEW.price_brl AS TEXT) IN ('Inf','-Inf','NaN')
 OR NEW.commission_percent IS NULL OR NEW.commission_percent < 12 OR NEW.commission_percent > 100
 OR (NEW.rating IS NOT NULL AND (NEW.rating < 0 OR NEW.rating > 5))
 OR NEW.seller_name IS NULL OR trim(NEW.seller_name)=''
 OR NEW.seller_country IS NOT 'BR' OR NEW.shipping_origin IS NOT 'BR'
 OR NEW.affiliate_link_verified IS NOT 1
 OR NEW.affiliate_url NOT LIKE 'https://meli.la/%'
 OR substr(NEW.affiliate_url,17)='' OR substr(NEW.affiliate_url,17) GLOB '*[^A-Za-z0-9]*'
 OR instr(NEW.affiliate_url,' ')>0
 OR NEW.image_url IS NULL OR NEW.image_url NOT LIKE 'https://%' OR instr(substr(NEW.image_url,9),'/')=0
 OR NEW.evidence_url IS NULL OR NEW.evidence_url NOT LIKE 'https://%' OR instr(substr(NEW.evidence_url,9),'/')=0
 OR NEW.evidence_valid_until IS NULL OR date(NEW.evidence_valid_until) IS NULL OR date(NEW.evidence_valid_until)<date('now')
 OR NEW.source_snapshot_hash IS NULL OR NEW.source_snapshot_hash NOT GLOB 'sha256:[0-9a-f]*' OR length(NEW.source_snapshot_hash)<>71
 OR NEW.validation_version IS NULL OR trim(NEW.validation_version)=''
 OR NEW.validated_at IS NULL OR trim(NEW.validated_at)=''
 OR NEW.validated_by IS NULL OR trim(NEW.validated_by)=''
 OR NEW.source_commit IS NULL OR trim(NEW.source_commit)=''
 OR NEW.source_branch IS NULL OR trim(NEW.source_branch)=''
 OR NEW.source_environment IS NULL OR trim(NEW.source_environment)=''
 OR NOT EXISTS(
  SELECT 1 FROM offer_validation_history h
  WHERE h.offer_id=NEW.id AND h.outcome='approved'
   AND h.source_snapshot_hash=NEW.source_snapshot_hash
   AND h.validation_version=NEW.validation_version
   AND h.evidence_url=NEW.evidence_url
   AND h.validated_by=NEW.validated_by
   AND h.validated_at=NEW.validated_at
   AND h.source_commit=NEW.source_commit
   AND h.source_branch=NEW.source_branch
   AND h.source_environment=NEW.source_environment
 )
 OR (NEW.price_brl IS NOT OLD.price_brl OR NEW.commission_percent IS NOT OLD.commission_percent
  OR NEW.seller_name IS NOT OLD.seller_name OR NEW.seller_country IS NOT OLD.seller_country
  OR NEW.shipping_origin IS NOT OLD.shipping_origin OR NEW.affiliate_url IS NOT OLD.affiliate_url
  OR NEW.affiliate_link_verified IS NOT OLD.affiliate_link_verified
  OR NEW.image_url IS NOT OLD.image_url OR NEW.evidence_url IS NOT OLD.evidence_url
  OR NEW.evidence_valid_until IS NOT OLD.evidence_valid_until OR NEW.external_id IS NOT OLD.external_id)
  AND NEW.source_snapshot_hash IS OLD.source_snapshot_hash
 OR NOT EXISTS(SELECT 1 FROM catalog_products p WHERE p.id=NEW.product_id)
)
BEGIN SELECT RAISE(ABORT,'offer_commercial_validation_required'); END;
