import assert from "node:assert/strict";
import fs from "node:fs";
import { buildImport, parseCsv } from "../scripts/importar_catalogo_staging.mjs";

const inventory = fs.readFileSync(new URL("../inventario.csv", import.meta.url), "utf8");
const audit = fs.readFileSync(new URL("../auditoria.csv", import.meta.url), "utf8");
const parsed = parseCsv(inventory);
assert.equal(parsed.length, 146, "146 linhas devem ser lidas sem quebrar campos com vírgula");
const result = buildImport(inventory, audit, {runId:"test-run-001"});
assert.equal(result.report.source_rows, 146);
assert.equal(result.report.expected_imported, 94);
assert.equal(result.report.rows_with_mlb, 104);
assert.equal(result.report.rows_without_mlb, 42);
assert.equal(result.report.mlb_occurrences, 105);
assert.equal(result.report.unique_mlbs, 103);
assert.equal(result.report.expected_quarantined, 52);
assert.deepEqual(result.report.reason_counts, {
  missing_mlb:36,
  missing_affiliate_url:1,
  missing_title:1,
  conflict_multi_mlb:1,
  duplicate_external_id:4,
  excluded_commercial:9
});
assert.ok(result.report.quarantined.some(row => row.id_link === "043" && row.reason === "missing_affiliate_url"));
assert.ok(result.report.quarantined.some(row => row.id_link === "128" && row.reason === "conflict_multi_mlb"));
for (const id of ["148","204","203","214"]) {
  assert.ok(result.report.quarantined.some(row => row.id_link === id && row.reason === "duplicate_external_id"));
}
assert.match(result.sql, /affiliate_link_verified,price_brl,commission_percent/);
assert.match(result.sql, /X'6472616674'/); // draft em UTF-8/hex.
assert.match(result.sql, /X'70656e64696e67'/); // pending em UTF-8/hex.
assert.doesNotMatch(result.sql, /ON CONFLICT DO NOTHING/i);
assert.deepEqual(result.report.invariants, {status:"draft",validation_status:"pending",affiliate_link_verified:0,commission_percent:null,affiliate_url_preserved:true});
console.log("OK: CSV 146 linhas; 94 ofertas draft; 52 quarentenas; MLBs e casos críticos reconciliados.");
