#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath, pathToFileURL } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const MLB_RE = /\\bMLB-?(\\d{6,14})\\b/gi;
const AFFILIATE_RE = /^https:\\/\\/meli\\.la\\/[A-Za-z0-9]+$/;

export function parseCsv(input) {
  const text = String(input).replace(/^\\uFEFF/, "");
  const rows = [];
  let row = [], value = "", quoted = false;
  for (let i = 0; i < text.length; i++) {
    const char = text[i], next = text[i + 1];
    if (quoted) {
      if (char === '"' && next === '"') { value += '"'; i++; }
      else if (char === '"') quoted = false;
      else value += char;
    } else if (char === '"') quoted = true;
    else if (char === ",") { row.push(value); value = ""; }
    else if (char === "\n") {
      row.push(value.replace(/\\r$/, ""));
      rows.push(row); row = []; value = "";
    } else value += char;
  }
  if (value.length || row.length) { row.push(value.replace(/\\r$/, "")); rows.push(row); }
  const headers = rows.shift() || [];
  return rows.filter(item => item.some(cell => cell !== ""))
    .map(item => Object.fromEntries(headers.map((header, index) => [header, item[index] ?? ""])));
}

const sha256 = value => crypto.createHash("sha256").update(value).digest("hex");
const sqlText = value => value == null ? "NULL" : "CAST(X'" + Buffer.from(String(value), "utf8").toString("hex") + "' AS TEXT)";
const sqlNumber = value => Number.isFinite(value) ? String(value) : "NULL";
const clean = value => String(value ?? "").trim();

function parsePrice(value) {
  const normalized = clean(value).replace(/\\./g, "").replace(",", ".");
  if (!normalized) return null;
  const number = Number(normalized);
  return Number.isFinite(number) && number >= 0 ? number : null;
}

function categoryFor(title) {
  const value = clean(title).toLocaleLowerCase("pt-BR");
  if (/\\b(kit|conjunto)\\b/.test(value)) return "Kits e conjuntos";
  if (/pulseira|bracelete/.test(value)) return "Pulseiras";
  if (/\\banel\\b/.test(value)) return "Anéis";
  if (/pingente|medalha|escapul[aá]rio/.test(value)) return "Pingentes";
  if (/corrente|cord[aã]o|colar/.test(value)) return "Colares e correntes";
  return "Acessórios masculinos";
}

function classify(row, mlbs, mlbFrequency) {
  // Ordem deliberada: conflitos e dados ausentes nunca são resolvidos por heurística.
  if (!row.url_original) return "missing_affiliate_url";
  if (!clean(row.produto_identificado)) return "missing_title";
  if (mlbs.length > 1) return "conflict_multi_mlb";
  if (mlbs.length === 0) return "missing_mlb";
  if (mlbFrequency.get(mlbs[0]) > 1) return "duplicate_external_id";
  if (clean(row.status).toLocaleLowerCase("pt-BR") === "excluido comercial") return "excluded_commercial";
  if (!AFFILIATE_RE.test(row.url_original)) return "invalid_affiliate_url_format";
  return null;
}

function buildSqlValue(row, audit, mlb, sourceKey, rowHash) {
  const title = clean(row.produto_identificado);
  const productId = "P-" + mlb;
  const offerId = "O-" + sha256(sourceKey).slice(0, 20);
  const payload = JSON.stringify({ inventory: row, audit: audit || null });
  const sourceSnapshot = "sha256:" + rowHash;
  const price = parsePrice(row.preco_brl);
  return {
    productId, offerId, payload, sourceSnapshot, price,
    category: categoryFor(title), title,
    seller: clean(row.vendedor) || null,
    url: row.url_original
  };
}

export function buildImport(inventoryText, auditText, options = {}) {
  const inventory = parseCsv(inventoryText);
  const audits = parseCsv(auditText);
  const auditById = new Map(audits.map(row => [row.id_link, row]));
  const sourceSha = sha256(inventoryText + "\\0" + auditText);
  const runId = options.runId || ("import-" + new Date().toISOString().replace(/[^0-9TZ]/g, ""));
  const rows = inventory.map(row => {
    const audit = auditById.get(row.id_link) || null;
    // MLB só é extraído do campo de observações, onde a origem do identificador fica explícita.
    const mlbs = [...new Set([...String(row.observacoes || "").matchAll(MLB_RE)]
      .map(match => "MLB" + match[1]))];
    const rowHash = sha256(JSON.stringify({ inventory: row, audit }));
    return { row, audit, mlbs, rowHash, sourceKey: row.id_link };
  });
  const frequency = new Map();
  for (const item of rows) for (const mlb of item.mlbs) frequency.set(mlb, (frequency.get(mlb) || 0) + 1);
  const classified = rows.map(item => ({
    ...item,
    reason: classify(item.row, item.mlbs, frequency),
    mlb: item.mlbs.length === 1 ? item.mlbs[0] : null
  }));
  const importable = classified.filter(item => !item.reason);
  const quarantined = classified.filter(item => item.reason);
  const reasonCounts = quarantined.reduce((counts, item) => {
    counts[item.reason] = (counts[item.reason] || 0) + 1;
    return counts;
  }, {});
  const sql = [];
  sql.push("PRAGMA foreign_keys=ON;");
  sql.push("INSERT INTO modavo_import_runs(run_id,source_sha256,source_rows,expected_imported,expected_quarantined,status) VALUES(" +
    [sqlText(runId), sqlText(sourceSha), inventory.length, importable.length, quarantined.length, sqlText("prepared")].join(",") + ");");

  for (const item of classified) {
    const key = sqlText(item.sourceKey), hash = sqlText(item.rowHash);
    const url = item.row.url_original === "" ? "NULL" : sqlText(item.row.url_original);
    const baseReason = item.reason;
    const changed = "EXISTS(SELECT 1 FROM modavo_import_rows old WHERE old.source_key=" + key + " AND old.source_hash<>" + hash + ")";
    const seen = "EXISTS(SELECT 1 FROM modavo_import_rows old WHERE old.source_key=" + key + ")";
    const same = "EXISTS(SELECT 1 FROM modavo_import_rows old WHERE old.source_key=" + key + " AND old.source_hash=" + hash + ")";
    const effectiveReason = "CASE WHEN " + changed + " THEN 'source_row_changed' ELSE " + (baseReason ? sqlText(baseReason) : "NULL") + " END";
    const effectiveAction = "CASE WHEN " + same + " THEN 'already_seen' WHEN " + changed + " THEN 'source_changed' WHEN " + (baseReason ? "1=1" : "1=0") + " THEN 'quarantined' ELSE 'imported' END";
    sql.push("INSERT INTO modavo_import_run_rows(run_id,source_key,source_hash,action,reason) SELECT " +
      [sqlText(runId), key, hash, effectiveAction, effectiveReason].join(",") +
      " WHERE NOT EXISTS(SELECT 1 FROM modavo_import_run_rows WHERE run_id=" + sqlText(runId) + " AND source_key=" + key + ");");

    if (!baseReason) {
      const value = buildSqlValue(item.row, item.audit, item.mlb, item.sourceKey, item.rowHash);
      sql.push("INSERT INTO catalog_products(id,canonical_key,title,description,category,attributes_json) SELECT " +
        [sqlText(value.productId), sqlText("mercado_livre:" + item.mlb), sqlText(value.title), sqlText(""), sqlText(value.category), sqlText("{}")].join(",") +
        " WHERE NOT " + seen + ";");
      sql.push("INSERT INTO marketplace_offers(id,product_id,marketplace,external_id,title_override,affiliate_url,affiliate_link_verified,price_brl,commission_percent,seller_name,status,validation_status,validation_notes,source_snapshot_hash) SELECT " +
        [sqlText(value.offerId), sqlText(value.productId), sqlText("mercado_livre"), sqlText(item.mlb), sqlText(value.title), sqlText(value.url), "0", sqlNumber(value.price), "NULL", value.seller ? sqlText(value.seller) : "NULL", sqlText("draft"), sqlText("pending"), sqlText("Importado em staging; atribuição, comissão e validação comercial não comprovadas."), sqlText(value.sourceSnapshot)].join(",") +
        " WHERE NOT " + seen + ";");
    }

    sql.push("INSERT INTO modavo_import_quarantine(id,source_key,source_hash,reason,first_run_id,original_affiliate_url,payload_json) SELECT " +
      [sqlText("Q-" + sha256(item.sourceKey + ":" + item.rowHash).slice(0, 24)), key, hash, effectiveReason, sqlText(runId), url, sqlText(JSON.stringify({inventory:item.row,audit:item.audit,mlbs:item.mlbs}))].join(",") +
      " WHERE (" + (baseReason ? "1=1" : "0=1") + " OR " + changed + ") AND NOT EXISTS(SELECT 1 FROM modavo_import_quarantine q WHERE q.source_key=" + key + " AND q.source_hash=" + hash + " AND q.reason=" + effectiveReason + ");");

    sql.push("INSERT INTO modavo_import_rows(source_key,source_hash,first_run_id,disposition,reason,product_id,offer_id,original_affiliate_url,payload_json) SELECT " +
      [key, hash, sqlText(runId), "CASE WHEN " + changed + " THEN 'quarantined' WHEN " + (baseReason ? "1=1" : "1=0") + " THEN 'quarantined' ELSE 'imported' END", effectiveReason,
       baseReason ? "NULL" : sqlText("P-" + item.mlb),
       baseReason ? "NULL" : sqlText("O-" + sha256(item.sourceKey).slice(0, 20)),
       url, sqlText(JSON.stringify({inventory:item.row,audit:item.audit}))].join(",") +
      " WHERE NOT " + same + ";");
  }
  sql.push("UPDATE modavo_import_runs SET status='applied', finished_at=CURRENT_TIMESTAMP WHERE run_id=" + sqlText(runId) + ";");
  sql.push("SELECT run_id,source_rows,expected_imported,expected_quarantined,status FROM modavo_import_runs WHERE run_id=" + sqlText(runId) + ";");
  sql.push("SELECT action,reason,COUNT(*) AS total FROM modavo_import_run_rows WHERE run_id=" + sqlText(runId) + " GROUP BY action,reason ORDER BY action,reason;");
  return {
    sql: sql.join("\\n") + "\\n",
    report: {
      run_id: runId, source_sha256: sourceSha, source_rows: inventory.length,
      expected_imported: importable.length, expected_quarantined: quarantined.length,
      reason_counts: reasonCounts,
      imported_source_ids: importable.map(item => item.sourceKey),
      quarantined: quarantined.map(item => ({id_link:item.sourceKey,reason:item.reason,mlbs:item.mlbs})),
      invariants: {status:"draft",validation_status:"pending",affiliate_link_verified:0,commission_percent:null,affiliate_url_preserved:true}
    }
  };
}

function arg(name, fallback) {
  const index = process.argv.indexOf(name);
  return index >= 0 && process.argv[index + 1] ? process.argv[index + 1] : fallback;
}

async function main() {
  const inventoryPath = path.resolve(arg("--inventory", path.join(ROOT, "inventario.csv")));
  const auditPath = path.resolve(arg("--audit", path.join(ROOT, "auditoria.csv")));
  const outputPath = path.resolve(arg("--output", path.join(ROOT, "modavo-staging-import.sql")));
  const reportPath = path.resolve(arg("--report", path.join(ROOT, "modavo-staging-import-report.json")));
  const inventoryText = fs.readFileSync(inventoryPath, "utf8");
  const auditText = fs.readFileSync(auditPath, "utf8");
  const result = buildImport(inventoryText, auditText);
  fs.writeFileSync(outputPath, result.sql, {encoding:"utf8",flag:"w"});
  fs.writeFileSync(reportPath, JSON.stringify(result.report, null, 2) + "\\n", {encoding:"utf8",flag:"w"});
  process.stdout.write(JSON.stringify({output:outputPath,report:reportPath,source_rows:result.report.source_rows,expected_imported:result.report.expected_imported,expected_quarantined:result.report.expected_quarantined,reason_counts:result.report.reason_counts}) + "\\n");
}

if (process.argv[1] && pathToFileURL(path.resolve(process.argv[1])).href === import.meta.url) {
  main().catch(error => { process.stderr.write(String(error.stack || error) + "\\n"); process.exitCode = 1; });
}
