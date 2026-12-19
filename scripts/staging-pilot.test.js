import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { filtrarItensElegiveisStaging, montarEstadoCTA } from "./staging-pilot.js";

const payload = JSON.parse(await readFile(new URL("../data/inventory/catalogo-staging-piloto.json", import.meta.url), "utf8"));

test("staging keeps four historical records, with three unique MLB ads", () => {
  assert.equal(payload.itens.length, 4);
  assert.equal(new Set(payload.itens.map(item => item.id_mlb)).size, 3);
  assert.equal(payload.metricas_controle.duplicidades_preservadas, 1);
});

test("pilot eligibility returns only R012, R015, R019, deduplicated by MLB", () => {
  const eligible = filtrarItensElegiveisStaging(payload);
  assert.deepEqual(eligible.map(item => item.id_modavo), ["R012", "R015", "R019"]);
  assert.equal(new Set(eligible.map(item => item.id_mlb)).size, 3);
});

test("R020 stays in history but cannot be displayed", () => {
  const duplicate = payload.itens.find(item => item.id_modavo === "R020");
  assert.equal(duplicate.duplicado_de, "R019");
  assert.equal(duplicate.exibir_no_piloto, false);
  assert.equal(filtrarItensElegiveisStaging({ itens: [duplicate] }).length, 0);
});

test("null affiliate link disables CTA and never emits a href", () => {
  const state = montarEstadoCTA(payload.itens[0]);
  assert.deepEqual(state, { ativo: false, href: null, label: "Link em validação" });
});

test("only Mercado Livre short affiliate URLs enable CTA", () => {
  assert.deepEqual(montarEstadoCTA({ link_afiliado_original: "https://meli.la/1pAvnrE" }), {
    ativo: true, href: "https://meli.la/1pAvnrE", label: "Ver no Mercado Livre"
  });
  assert.equal(montarEstadoCTA({ link_afiliado_original: "https://mercadolivre.com.br/item" }).ativo, false);
  assert.equal(montarEstadoCTA({ link_afiliado_original: "javascript:alert(1)" }).ativo, false);
});
