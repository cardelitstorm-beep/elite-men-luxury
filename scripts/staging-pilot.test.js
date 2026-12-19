import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { filtrarItensElegiveisStaging, montarEstadoCTA } from "./staging-pilot.js";

const payload = JSON.parse(await readFile(new URL("../data/inventory/catalogo-staging-piloto.json", import.meta.url), "utf8"));

test("staging preserves four records and the declared title/price/link from the unique read queue", () => {
  assert.equal(payload.itens.length, 4);
  assert.equal(new Set(payload.itens.map(item => item.id_mlb)).size, 3);
  assert.equal(payload.metricas_controle.duplicidades_preservadas, 1);
  const r012 = payload.itens.find(item => item.id_modavo === "R012");
  assert.equal(r012.titulo, "Pulseira Masculina 13mm Grumet Lacraia Banhada a Ouro 18k");
  assert.equal(r012.preco, 125.10);
  assert.equal(r012.link_afiliado_original, "https://meli.la/1syQ857");
  assert.equal(r012.status_dados_comerciais, "DECLARADOS_NAO_VERIFICADOS");
});

test("pilot eligibility returns only R012, R015, R019, deduplicated by MLB", () => {
  const eligible = filtrarItensElegiveisStaging(payload);
  assert.deepEqual(eligible.map(item => item.id_modavo), ["R012", "R015", "R019"]);
  assert.equal(new Set(eligible.map(item => item.id_mlb)).size, 3);
});

test("R020 remains in historical data and cannot be displayed", () => {
  const duplicate = payload.itens.find(item => item.id_modavo === "R020");
  assert.equal(duplicate.duplicado_de, "R019");
  assert.equal(duplicate.exibir_no_piloto, false);
  assert.equal(filtrarItensElegiveisStaging({ itens: [duplicate] }).length, 0);
});

test("affiliate short URL remains disabled until destination is independently resolved", () => {
  const item = payload.itens.find(item => item.id_modavo === "R012");
  assert.deepEqual(montarEstadoCTA(item), { ativo: false, href: null, label: "Link em validação" });
  assert.deepEqual(montarEstadoCTA({ link_afiliado_original: "https://meli.la/1pAvnrE", status_link_destino: "RESOLVIDO" }), {
    ativo: true, href: "https://meli.la/1pAvnrE", label: "Ver no Mercado Livre"
  });
});

test("ordinary marketplace URL and unsafe schemes are rejected even when status says resolved", () => {
  assert.equal(montarEstadoCTA({ link_afiliado_original: "https://mercadolivre.com.br/item", status_link_destino: "RESOLVIDO" }).ativo, false);
  assert.equal(montarEstadoCTA({ link_afiliado_original: "javascript:alert(1)", status_link_destino: "RESOLVIDO" }).ativo, false);
});
